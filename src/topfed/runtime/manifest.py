"""Run manifests and per-round metric persistence.

The manifest captures everything needed to reproduce a run: the resolved
config, the git SHA of the code, and a short suite of provenance fields.
Per-round metrics land alongside as a JSON list. Parquet replacement is
left as a future optimisation once a tabular library is added.
"""

from __future__ import annotations

import json
import platform
import subprocess
import sys
from collections.abc import Mapping, Sequence
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from topfed.core.types import RoundOutcome


def git_sha(repo_root: str | Path | None = None) -> str:
    """Return the current ``HEAD`` commit SHA, or ``"unknown"`` if unavailable."""
    try:
        out = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=str(repo_root) if repo_root else None,
            capture_output=True,
            text=True,
            check=True,
        )
        return out.stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "unknown"


def write_manifest(
    output_dir: str | Path,
    *,
    resolved_config: dict[str, Any],
    cfg_hash: str,
    seed: int,
    extra: dict[str, Any] | None = None,
) -> Path:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest = {
        "config_hash": cfg_hash,
        "seed": seed,
        "git_sha": git_sha(),
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "started_at": datetime.now(timezone.utc).isoformat(),
        "config": resolved_config,
    }
    if extra:
        manifest.update(extra)
    path = output_dir / "manifest.json"
    path.write_text(json.dumps(manifest, indent=2, default=str))
    return path


def write_metrics(
    output_dir: str | Path, outcomes: list[RoundOutcome]
) -> Path:
    """Write a flat per-round metrics record.

    ``client_updates`` and ``aggregated_parameters`` are intentionally
    omitted — those are persisted separately via ``write_client_metrics``.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    rows = [
        {"round": o.round_num, **o.metrics}
        for o in outcomes
    ]
    path = output_dir / "metrics.json"
    path.write_text(json.dumps(rows, indent=2))
    return path


def write_client_metrics(
    output_dir: str | Path, rows: Sequence[Mapping[str, Any]]
) -> Path:
    """Persist per-round per-client behavioural metrics as JSON.

    Each entry corresponds to one (round, selected client) pair. The
    schema is whatever the caller supplies; the metric-extraction module
    produces rows matching ``RoundMetricRow``. Switch to parquet when a
    tabular library is added.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / "client_metrics.json"
    path.write_text(json.dumps(rows, indent=2, default=float))
    return path
