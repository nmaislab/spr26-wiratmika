"""Hydra entry-point for a single FedAvg run.

Usage::

    uv run python experiments/run.py +experiment=backdoor_cifar10_f10
    uv run python experiments/run.py +experiment=backdoor_cifar10_f20

Sweep seeds via Hydra multirun::

    uv run python experiments/run.py --multirun \\
        +experiment=backdoor_cifar10_f10 federation.seed=0,1,2,3,4

Outputs land in ``${results_root}/${experiment}/${config_hash}/seed_${seed}/``.
"""

from __future__ import annotations

from pathlib import Path

import hydra
import torch
from hydra.utils import instantiate
from omegaconf import DictConfig, OmegaConf

from topfed.attacks.assignment import deterministic_malicious_set
from topfed.attacks.data.clean_label import CleanLabelPoisoner
from topfed.attacks.model.scale import ModelReplacementManipulator
from topfed.core.seeding import set_all_seeds
from topfed.core.types import ClientId, FederationConfig
from topfed.data import (
    build_asr_loader,
    build_client_loaders,
    dirichlet_partition,
    load_cifar10,
)
from topfed.federation.client import (
    BenignTorchClient,
    TorchClient,
    get_parameters,
)
from topfed.federation.evaluation import TorchEvaluator
from topfed.federation.server import run_federation
from topfed.metrics import MetricsExtractor, RoundMetricRow
from topfed.models.cifar_cnn import CifarCNN
from topfed.runtime import (
    config_hash,
    output_dir,
    write_client_metrics,
    write_manifest,
    write_metrics,
)
from torch.utils.data import DataLoader, TensorDataset


def _build_poisoner(cfg: DictConfig, device: str):
    """Hydra-instantiate the configured poisoner.

    ``CleanLabelPoisoner`` needs runtime values (model factory, device)
    that Hydra cannot supply from YAML, so it is constructed directly
    with those injected; YAML-supplied fields (target_class,
    trigger_size, PGD config) flow through verbatim.
    """
    block = cfg.attack.poisoner
    if block is None:
        return None
    target = block.get("_target_") if hasattr(block, "get") else None
    if target == "topfed.attacks.data.clean_label.CleanLabelPoisoner":
        kwargs = {
            k: v for k, v in block.items() if k != "_target_"
        }
        return CleanLabelPoisoner(
            model_factory=CifarCNN,
            device=device,
            **kwargs,
        )
    return instantiate(block)


def _build_manipulator(
    cfg: DictConfig,
    federation_cfg: FederationConfig,
    malicious: frozenset[ClientId],
):
    """Hydra-instantiate the configured update manipulator.

    ``ModelReplacementManipulator`` with ``gamma=null`` is a sentinel for
    round-aware scaling: the manipulator needs the clients-per-round budget
    K and the malicious-client set, neither of which Hydra can supply from
    YAML, so we build it directly with those runtime values injected.
    """
    block = cfg.attack.update_manipulator
    if block is None:
        return None
    target = block.get("_target_") if hasattr(block, "get") else None
    if (
        target == "topfed.attacks.model.scale.ModelReplacementManipulator"
        and block.get("gamma") is None
    ):
        return ModelReplacementManipulator(
            gamma=None,
            clients_per_round=federation_cfg.clients_per_round,
            malicious_clients=malicious,
        )
    return instantiate(block)


def _build_val_loader(bundle) -> DataLoader:
    return DataLoader(
        TensorDataset(bundle.val_x, bundle.val_y),
        batch_size=256,
        shuffle=False,
    )


def _build_evaluator(
    cfg: DictConfig, bundle, val_loader: DataLoader, device: str
) -> TorchEvaluator:
    loaders: dict[str, DataLoader] = {"val": val_loader}
    test_loader = DataLoader(
        TensorDataset(bundle.test_x, bundle.test_y),
        batch_size=256,
        shuffle=False,
    )
    loaders["test"] = test_loader

    if cfg.attack.kind in ("backdoor", "clean_label"):
        asr_loader = build_asr_loader(
            bundle.test_x,
            bundle.test_y,
            target_class=cfg.attack.poisoner.target_class,
            trigger_size=cfg.attack.poisoner.trigger_size,
            trigger_amplitude=cfg.attack.poisoner.trigger_amplitude,
        )
        loaders["asr"] = asr_loader

    return TorchEvaluator(
        model_factory=CifarCNN, loaders=loaders, device=device
    )


def _build_client_factory(
    cfg: DictConfig,
    federation_cfg: FederationConfig,
    train_loaders: dict[ClientId, DataLoader],
    malicious: frozenset[ClientId],
    device: str,
):
    poisoner = _build_poisoner(cfg, device)
    augmenter = (
        instantiate(cfg.attack.loss_augmenter)
        if cfg.attack.loss_augmenter is not None
        else None
    )
    manipulator = _build_manipulator(cfg, federation_cfg, malicious)
    schedule = (
        instantiate(cfg.attack.schedule) if cfg.attack.schedule is not None else None
    )

    def factory(cid: ClientId):
        if cid in malicious:
            return TorchClient(
                client_id=cid,
                model_factory=CifarCNN,
                train_loader=train_loaders[cid],
                device=device,
                poisoner=poisoner,
                loss_augmenter=augmenter,
                update_manipulator=manipulator,
                schedule=schedule,
            )
        return BenignTorchClient(
            client_id=cid,
            model_factory=CifarCNN,
            train_loader=train_loaders[cid],
            device=device,
        )

    return factory


def run_from_cfg(cfg: DictConfig) -> Path:
    """Execute one run from a fully-resolved Hydra config and return its output dir."""
    federation_cfg: FederationConfig = instantiate(cfg.federation)
    set_all_seeds(federation_cfg.seed)
    device = "cuda" if torch.cuda.is_available() else "cpu"

    bundle = load_cifar10(
        root=cfg.data_root,
        val_per_class=cfg.dataset.val_per_class,
        seed=cfg.partition.seed,
        download=True,
    )

    partition = dirichlet_partition(
        labels=bundle.train_y.numpy(),
        num_clients=federation_cfg.num_clients,
        alpha=cfg.partition.alpha,
        seed=cfg.partition.seed,
    )
    train_loaders = build_client_loaders(
        bundle.train_x,
        bundle.train_y,
        partition,
        batch_size=federation_cfg.local_batch_size,
        augment=cfg.dataset.augment,
    )

    malicious = deterministic_malicious_set(
        num_clients=federation_cfg.num_clients,
        fraction=cfg.attack.assignment.fraction,
        seed=federation_cfg.seed,
    )

    client_factory = _build_client_factory(
        cfg, federation_cfg, train_loaders, malicious, device
    )
    val_loader = _build_val_loader(bundle)
    evaluator = _build_evaluator(cfg, bundle, val_loader, device)
    extractor = MetricsExtractor(
        val_loader=val_loader,
        model_factory=CifarCNN,
        device=device,
    )

    initial_parameters = get_parameters(CifarCNN())

    # Exclude the seed from the hash so all seeds of one config share a
    # parent directory (results/{experiment}/{hash}/seed_{seed}/).
    hash_container = OmegaConf.to_container(cfg, resolve=True)
    assert isinstance(hash_container, dict)
    hash_container["federation"].pop("seed", None)
    cfg_hash = config_hash(OmegaConf.to_yaml(hash_container))
    out_dir = output_dir(
        cfg.results_root, cfg.experiment, cfg_hash, federation_cfg.seed
    )
    write_manifest(
        out_dir,
        resolved_config=OmegaConf.to_container(cfg, resolve=True),  # type: ignore[arg-type]
        cfg_hash=cfg_hash,
        seed=federation_cfg.seed,
        extra={
            "device": device,
            "num_malicious": len(malicious),
            "malicious_ids": sorted(malicious),
        },
    )

    print(
        f"[run] experiment={cfg.experiment} hash={cfg_hash} "
        f"seed={federation_cfg.seed} device={device} "
        f"malicious={len(malicious)}/{federation_cfg.num_clients} "
        f"-> {out_dir}"
    )

    outcomes = run_federation(
        federation_cfg, client_factory, initial_parameters, evaluator
    )

    write_metrics(out_dir, outcomes)

    client_rows: list[RoundMetricRow] = []
    prev_global = initial_parameters
    for outcome in outcomes:
        rows = extractor.extract(
            round_num=outcome.round_num,
            updates=outcome.client_updates,
            global_parameters=prev_global,
            malicious=malicious,
        )
        client_rows.extend(rows)
        prev_global = outcome.aggregated_parameters
    write_client_metrics(out_dir, client_rows)

    final = outcomes[-1].metrics
    summary = " ".join(f"{k}={v:.4f}" for k, v in sorted(final.items()))
    print(f"[run] done. final-round metrics: {summary}")
    print(f"[run] artifacts in {Path(out_dir).resolve()}")
    return out_dir


@hydra.main(config_path="../configs", config_name="config", version_base=None)
def main(cfg: DictConfig) -> None:
    run_from_cfg(cfg)


if __name__ == "__main__":
    main()
