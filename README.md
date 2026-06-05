# Adversarial-Resilient Federated Learning — Attack Characterization

This repository contains the federated-learning security experiments for a TOPSIS-based trust-scoring framework. The framework scores each client's update on five behavioural metrics and aggregates those scores to resist poisoning; this quarter's work establishes the **adversarial baseline** the defense is built against — five poisoning attacks implemented and characterized, and each behavioural metric profiled for how well it separates malicious from benign clients. The trust scorer and its integration into aggregation are the next phase and are not included here.

Every figure and table below is regenerated from the run ledgers by the commands given; nothing is hand-curated.

## Datasets

- **CIFAR-10** (primary; used by every experiment here). 60,000 32x32 colour images, 10 classes. <https://www.cs.toronto.edu/~kriz/cifar.html>. No manual download is needed: the loader fetches and caches the dataset via torchvision on the first run, into a local `data/` directory.
- **FEMNIST** (LEAF benchmark) is the *planned* secondary dataset for cross-dataset validation and is **not used** by any experiment in this archive. Reference for the planned work: <https://leaf.cmu.edu/> (LEAF), <https://github.com/TalwalkarLab/leaf> (partitioning tools).

## Requirements and installation

Python 3.12. The project is managed by [uv](https://docs.astral.sh/uv/); the pinned environment is created with:

```bash
uv sync
```

Run commands with `uv run` so they execute inside that environment. If you prefer plain pip, the core dependencies are:

```bash
pip install "flwr[simulation]" torch torchvision \
    hydra-core numpy scipy matplotlib
```

(`scikit-learn` is **not** required by the code in this archive; it will be added for the planned ML-classifier baselines in the next phase.)

## Directory structure

- `src/topfed/` — implementation: `data/` (CIFAR-10 loading and non-IID partitioning), `federation/` (FL server and client loop), `attacks/` (the five poisoning attacks), `metrics/` (the five behavioural metrics), `analysis/` (figures and statistics), `models/`, `core/`, `runtime/`
- `experiments/` — entry point: `run.py` (run an experiment)
- `configs/` — Hydra configs; `configs/experiment/` has one file per condition
- `tests/` — unit and integration tests
- `notebooks/` — analysis and earlier exploratory notebooks
- `figures/` — the four headline figures (regenerated)
- `EXPERIMENT_REPORT.md` — potency, attack-success, and per-metric discrimination tables (regenerated)

## Running the experiments

Each condition is a Hydra experiment config run over five seeds. Outputs are content-addressed at `results/{experiment}/{config_hash}/seed_{seed}/` (each run writes `manifest.json` with the resolved config and git SHA). On the lab ML server these run outputs live under `~/data`.

Benign baseline:

```bash
uv run python experiments/run.py --multirun \
    +experiment=benign_cifar10 federation.seed=0,1,2,3,4
```

Each attack condition uses the same command with a different `+experiment=` value:

| condition | `+experiment=` |
|---|---|
| Trigger backdoor, f=10% | `backdoor_cifar10_f10` |
| Trigger backdoor, f=20% | `backdoor_cifar10_f20` |
| Clean-label backdoor, f=10% | `clean_label_cifar10_f10` |
| Clean-label backdoor, f=20% | `clean_label_cifar10_f20` |
| Dirty-label, f=10% | `dirty_label_cifar10_f10` |
| Dirty-label, f=20% | `dirty_label_cifar10_f20` |
| Gradient-scaling, f=10% | `gradient_scaling_cifar10_f10` |
| Gradient-scaling, f=20% | `gradient_scaling_cifar10_f20` |
| Sign-flipping, f=10% | `sign_flip_cifar10_f10` |
| Sign-flipping, f=20% | `sign_flip_cifar10_f20` |

## Reproducing the tables and figures

The committed `EXPERIMENT_REPORT.md` and `figures/` are generated from the run ledgers by the analysis modules. With the run outputs present under `results/`, regenerate them with:

```bash
# potency / ASR / visibility / per-metric detection tables
uv run python -m topfed.analysis.aggregate \
    --results-root results --out EXPERIMENT_REPORT.md

# the headline figures
uv run python -m topfed.analysis.figures \
    --results-root results --out-dir figures \
    --exclude ablation_backdoor_aug_t4_f10,ablation_backdoor_aug_t5_f10,ablation_backdoor_aug_t6_f10,backdoor_cifar10_f50_diagnostic
```

Tuning ablations and the saturation diagnostic (`ablation_backdoor_aug_t4_f10`, `ablation_backdoor_aug_t5_f10`, `ablation_backdoor_aug_t6_f10`, `backdoor_cifar10_f50_diagnostic`) are excluded from the headline figures. The committed figures:

| figure | content |
|---|---|
| `figures/potency.png` | Clean-accuracy loss vs the benign baseline, per attack (mean +/- sd over 5 seeds). |
| `figures/visibility.png` | Per-metric malicious-vs-benign separability AUC (0.5 = invisible). |
| `figures/convergence.png` | Per-round clean test accuracy, benign band vs each attack. |
| `figures/asr.png` | Backdoor success rate, final-round point vs converged 95% BCa interval, against the acceptance band. |

## Conditions in this study

The headline conditions are 5-seed sweeps; the tuning ablations and the saturation diagnostic are single-seed and retained for completeness. The config hash pins the exact resolved config recorded in each run's `manifest.json`.

| experiment | config_hash | seeds |
|---|---|---|
| `ablation_backdoor_aug_t4_f10` | `f3b048bb45693b80` | 1 |
| `ablation_backdoor_aug_t5_f10` | `02ddca29f2b0ba86` | 1 |
| `ablation_backdoor_aug_t6_f10` | `7015d3280a5feb62` | 5 |
| `backdoor_cifar10_f10` | `2246f158ca9949ee` | 5 |
| `backdoor_cifar10_f20` | `e32dce1ee2a661fa` | 5 |
| `backdoor_cifar10_f50_diagnostic` | `1ed9782200bdea54` | 1 |
| `benign_cifar10` | `9f894f17f32b62c5` | 5 |
| `clean_label_cifar10_f10` | `0eed5d0f60dce45e` | 5 |
| `clean_label_cifar10_f20` | `a5635eb32840e727` | 5 |
| `dirty_label_cifar10_f10` | `d49514801958e4c1` | 5 |
| `dirty_label_cifar10_f20` | `92e398b01a3c94e5` | 5 |
| `gradient_scaling_cifar10_f10` | `89c13921cb6ce1e6` | 5 |
| `gradient_scaling_cifar10_f20` | `b121abf4784d1fec` | 5 |
| `sign_flip_cifar10_f10` | `d10eff45302c207a` | 5 |
| `sign_flip_cifar10_f20` | `05b44cae668ea29d` | 5 |

## Statistical reporting

Point estimates are means over the 5 seeds. Intervals are 95% bias-corrected-and-accelerated (BCa) bootstrap intervals over the converged window; for attack-success rate the converged interval, not the noisy final-round value, is the reported statistic. With five seeds a two-sided paired Wilcoxon p-value cannot fall below 0.0625, so effect sizes and intervals, not p-values, carry the comparisons.

## Notebooks

`notebooks/` retains analysis and earlier exploratory work as part of the research record: `Backdoor.ipynb`.

## Tests

```bash
uv run pytest
```
