"""Federated client.

A single ``TorchClient`` runs SGD-with-momentum on a local dataset and
returns a ``ClientUpdate``. Adversarial behavior is opt-in via four hooks:

- ``poisoner``           — transforms each training batch.
- ``loss_augmenter``     — combines the classification loss with an extra
                            term (e.g. anomaly-evasion regularizer).
- ``update_manipulator`` — transforms the finished update before it leaves
                            the client (e.g. delta boosting).
- ``schedule``           — gates whether the hooks fire on a given round.

When all hooks are ``None``, the client is benign. The convenience
constructor ``BenignTorchClient`` exists for that case so callers don't
have to spell out the optional arguments.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader

from topfed.attacks.protocols import (
    AttackSchedule,
    LossAugmenter,
    Poisoner,
    UpdateManipulator,
)
from topfed.core.types import (
    ClientId,
    ClientUpdate,
    FederationConfig,
    NDArrays,
    RoundContext,
)

ModelFactory = Callable[[], nn.Module]


def get_parameters(model: nn.Module) -> NDArrays:
    return [p.detach().cpu().numpy().copy() for p in model.state_dict().values()]


def set_parameters(model: nn.Module, parameters: NDArrays) -> None:
    keys = list(model.state_dict().keys())
    if len(keys) != len(parameters):
        raise ValueError(
            f"parameter count mismatch: model has {len(keys)} tensors, "
            f"received {len(parameters)}"
        )
    state_dict = {
        k: torch.from_numpy(np.asarray(v))
        for k, v in zip(keys, parameters, strict=True)
    }
    model.load_state_dict(state_dict, strict=True)


class TorchClient:
    """Local-training client with optional adversarial hooks."""

    def __init__(
        self,
        client_id: ClientId,
        model_factory: ModelFactory,
        train_loader: DataLoader,
        device: torch.device | str = "cpu",
        poisoner: Poisoner | None = None,
        loss_augmenter: LossAugmenter | None = None,
        update_manipulator: UpdateManipulator | None = None,
        schedule: AttackSchedule | None = None,
    ) -> None:
        self.client_id = client_id
        self._model_factory = model_factory
        self._train_loader = train_loader
        self._device = torch.device(device)
        self._poisoner = poisoner
        self._loss_augmenter = loss_augmenter
        self._update_manipulator = update_manipulator
        self._schedule = schedule

    def _is_attack_active(self, ctx: RoundContext) -> bool:
        if self._schedule is None:
            return any(
                h is not None
                for h in (
                    self._poisoner,
                    self._loss_augmenter,
                    self._update_manipulator,
                )
            )
        return self._schedule.is_active(ctx)

    def local_train(
        self, ctx: RoundContext, config: FederationConfig
    ) -> ClientUpdate:
        attack_active = self._is_attack_active(ctx)

        if attack_active and self._loss_augmenter is not None:
            set_ref = getattr(self._loss_augmenter, "set_reference", None)
            if callable(set_ref):
                set_ref(ctx.global_parameters)
        if attack_active and self._poisoner is not None:
            set_ref = getattr(self._poisoner, "set_reference", None)
            if callable(set_ref):
                set_ref(ctx.global_parameters)

        model = self._model_factory().to(self._device)
        set_parameters(model, ctx.global_parameters)
        optimizer = torch.optim.SGD(
            model.parameters(),
            lr=config.local_learning_rate,
            momentum=config.local_momentum,
        )
        criterion = nn.CrossEntropyLoss()
        model.train()

        total_loss = 0.0
        total_correct = 0
        total_seen = 0
        for _ in range(config.local_epochs):
            for x, y in self._train_loader:
                if attack_active and self._poisoner is not None:
                    x, y = self._poisoner.poison_batch(x, y)
                x = x.to(self._device)
                y = y.to(self._device)
                optimizer.zero_grad()
                logits = model(x)
                ce = criterion(logits, y)
                if attack_active and self._loss_augmenter is not None:
                    loss = self._loss_augmenter.combine(model, ce)
                else:
                    loss = ce
                loss.backward()
                optimizer.step()
                batch = y.size(0)
                # Reported metrics track the classification loss so that
                # benign and adversarial clients are comparable.
                total_loss += ce.item() * batch
                total_correct += int((logits.argmax(dim=1) == y).sum().item())
                total_seen += batch

        avg_loss = total_loss / max(total_seen, 1)
        avg_acc = total_correct / max(total_seen, 1)
        num_examples = len(self._train_loader.dataset)  # type: ignore[arg-type]

        update = ClientUpdate(
            client_id=self.client_id,
            parameters=get_parameters(model),
            num_examples=num_examples,
            train_loss=avg_loss,
            train_accuracy=avg_acc,
        )
        if attack_active and self._update_manipulator is not None:
            update = self._update_manipulator.manipulate(
                update, ctx.global_parameters, ctx
            )
        return update

    def evaluate(
        self, parameters: NDArrays, config: FederationConfig  # noqa: ARG002
    ) -> tuple[float, int, dict[str, float]]:
        model = self._model_factory().to(self._device)
        set_parameters(model, parameters)
        criterion = nn.CrossEntropyLoss()
        model.eval()

        total_loss = 0.0
        total_correct = 0
        total_seen = 0
        with torch.no_grad():
            for x, y in self._train_loader:
                x = x.to(self._device)
                y = y.to(self._device)
                logits = model(x)
                loss = criterion(logits, y)
                batch = y.size(0)
                total_loss += loss.item() * batch
                total_correct += int((logits.argmax(dim=1) == y).sum().item())
                total_seen += batch

        if total_seen == 0:
            return 0.0, 0, {"accuracy": 0.0}
        return (
            total_loss / total_seen,
            total_seen,
            {"accuracy": total_correct / total_seen},
        )


def BenignTorchClient(  # noqa: N802 — kept callable-as-class for back compat
    client_id: ClientId,
    model_factory: ModelFactory,
    train_loader: DataLoader,
    device: torch.device | str = "cpu",
) -> TorchClient:
    """Convenience constructor: ``TorchClient`` with no adversarial hooks."""
    return TorchClient(
        client_id=client_id,
        model_factory=model_factory,
        train_loader=train_loader,
        device=device,
    )
