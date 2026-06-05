"""Core types for the federated learning loop.

These types form the contract between server, client, and scoring /
integration components.

TODO: extend with slots for trustworthiness metrics (M1-M5) and trust scores.
"""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol

import numpy as np

NDArrays = list[np.ndarray]
ClientId = str


@dataclass(frozen=True, slots=True)
class ClientUpdate:
    """One client's contribution for a single round."""

    client_id: ClientId
    parameters: NDArrays
    num_examples: int
    train_loss: float
    train_accuracy: float

    def delta(self, global_parameters: NDArrays) -> NDArrays:
        return [w - g for w, g in zip(self.parameters, global_parameters, strict=True)]


@dataclass(frozen=True, slots=True)
class RoundContext:
    """Per-round state visible to clients and server hooks.

    TODO: add history of past rounds when the temporal CV metric (M3) needs it.
    """

    round_num: int
    total_rounds: int
    global_parameters: NDArrays
    selected_clients: tuple[ClientId, ...]
    seed: int


@dataclass(frozen=True, slots=True)
class RoundOutcome:
    """Server-side artifact for one completed round.

    ``metrics`` carries whatever the configured ``ServerEvaluator`` produced
    after aggregation — typically ``val_loss`` and ``val_accuracy`` on a
    held-out clean validation set, plus attack-specific quantities such as
    ``asr`` (attack success rate on a triggered evaluation set).

    TODO: persist `client_updates` to a parquet ledger instead of keeping them
    in-memory.
    """

    round_num: int
    aggregated_parameters: NDArrays
    metrics: dict[str, float]
    client_updates: tuple[ClientUpdate, ...]


@dataclass(frozen=True, slots=True)
class FederationConfig:
    """Top-level run config.

    ``num_rounds`` is a hard cap. When ``early_stop_patience`` is
    positive, training also stops once ``early_stop_metric`` (a key in
    the server evaluator's output) has failed to set a new maximum for
    that many consecutive rounds.

    TODO: make Hydra-instantiable.
    """

    num_clients: int
    clients_per_round: int
    num_rounds: int
    local_epochs: int
    local_batch_size: int
    local_learning_rate: float
    local_momentum: float
    seed: int = 0
    early_stop_patience: int = 0
    early_stop_metric: str = "val_accuracy"


class FederatedClient(Protocol):
    """Behavioural contract for a participating client.

    TODO: implement adversarial clients against this same protocol so the
    server loop remains agnostic to client identity.
    """

    client_id: ClientId

    def local_train(
        self, ctx: RoundContext, config: FederationConfig
    ) -> ClientUpdate: ...

    def evaluate(
        self, parameters: NDArrays, config: FederationConfig
    ) -> tuple[float, int, dict[str, float]]: ...


class FederatedServer(Protocol):
    """Orchestrator contract.

    TODO: add a TOPSIS-aware impl satisfying the same protocol once metrics
    and integration land.
    """

    def run(self) -> list[RoundOutcome]: ...


class ServerEvaluator(Protocol):
    """Evaluates the aggregated global model on the server's held-out data.

    Implementations return a flat ``str -> float`` dict; the contract is
    that any of ``val_loss``, ``val_accuracy``, ``asr`` (attack success
    rate) may appear, depending on what the experiment is measuring.
    """

    def evaluate(self, parameters: NDArrays) -> dict[str, float]: ...


ClientFactory = Callable[[ClientId], FederatedClient]
