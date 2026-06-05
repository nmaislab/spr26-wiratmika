"""FedAvg-only federation server.

Each round samples K clients, broadcasts the current global parameters,
collects `ClientUpdate`s, aggregates via Flower's reference FedAvg
aggregator (sample-weighted average per McMahan et al. 2017), and runs
the optional server-side evaluator on the new global model. Training
terminates either at the round cap or when an early-stop monitor on a
named evaluator metric (typically ``val_accuracy``) plateaus.

The server loop is intentionally synchronous and in-process. Flower's
simulation runtime is not used; we go straight to the aggregation primitive
so the smoke test stays deterministic.

TODO: insert ExtractMetrics -> Score -> Integrate between collection and
aggregation, leaving the rest of the loop unchanged.
"""

from __future__ import annotations

import math
import random
import time

from flwr.server.strategy.aggregate import aggregate

from topfed.core.seeding import derive_round_seed, set_all_seeds
from topfed.core.types import (
    ClientFactory,
    ClientId,
    ClientUpdate,
    FederationConfig,
    NDArrays,
    RoundContext,
    RoundOutcome,
    ServerEvaluator,
)


def fedavg_aggregate(updates: list[ClientUpdate]) -> NDArrays:
    """Sample-weighted average over client parameters."""
    if not updates:
        raise ValueError("fedavg_aggregate requires at least one ClientUpdate")
    return aggregate([(u.parameters, u.num_examples) for u in updates])


def run_federation(
    config: FederationConfig,
    client_factory: ClientFactory,
    initial_parameters: NDArrays,
    evaluator: ServerEvaluator | None = None,
    verbose: bool = True,
) -> list[RoundOutcome]:
    """Execute the FedAvg server loop."""
    if config.clients_per_round > config.num_clients:
        raise ValueError("clients_per_round cannot exceed num_clients")

    set_all_seeds(config.seed)
    sampler_rng = random.Random(config.seed)

    all_client_ids: tuple[ClientId, ...] = tuple(
        f"c{i}" for i in range(config.num_clients)
    )
    global_parameters = initial_parameters
    outcomes: list[RoundOutcome] = []
    best_monitor = -math.inf
    rounds_since_improvement = 0

    for round_num in range(1, config.num_rounds + 1):
        round_start = time.perf_counter()
        selected = tuple(
            sampler_rng.sample(all_client_ids, config.clients_per_round)
        )
        ctx = RoundContext(
            round_num=round_num,
            total_rounds=config.num_rounds,
            global_parameters=global_parameters,
            selected_clients=selected,
            seed=derive_round_seed(config.seed, round_num),
        )

        updates: list[ClientUpdate] = []
        for cid in selected:
            client = client_factory(cid)
            updates.append(client.local_train(ctx, config))

        aggregated = fedavg_aggregate(updates)
        metrics = evaluator.evaluate(aggregated) if evaluator is not None else {}

        outcomes.append(
            RoundOutcome(
                round_num=round_num,
                aggregated_parameters=aggregated,
                metrics=metrics,
                client_updates=tuple(updates),
            )
        )
        global_parameters = aggregated

        if verbose:
            elapsed = time.perf_counter() - round_start
            train_loss = sum(
                u.train_loss * u.num_examples for u in updates
            ) / max(sum(u.num_examples for u in updates), 1)
            train_acc = sum(
                u.train_accuracy * u.num_examples for u in updates
            ) / max(sum(u.num_examples for u in updates), 1)
            parts = [
                f"[round {round_num:>3}/{config.num_rounds}]",
                f"{elapsed:5.1f}s",
                f"train_loss={train_loss:.4f}",
                f"train_acc={train_acc:.4f}",
            ]
            parts.extend(f"{k}={v:.4f}" for k, v in sorted(metrics.items()))
            print(" ".join(parts), flush=True)

        if config.early_stop_patience > 0:
            monitor = metrics.get(config.early_stop_metric)
            if monitor is not None:
                if monitor > best_monitor:
                    best_monitor = monitor
                    rounds_since_improvement = 0
                else:
                    rounds_since_improvement += 1
                if rounds_since_improvement >= config.early_stop_patience:
                    if verbose:
                        print(
                            f"[early-stop] {config.early_stop_metric} has not "
                            f"improved for {rounds_since_improvement} rounds "
                            f"(best={best_monitor:.4f}); stopping at round "
                            f"{round_num}.",
                            flush=True,
                        )
                    break

    return outcomes
