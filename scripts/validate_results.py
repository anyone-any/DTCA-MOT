#!/usr/bin/env python3
"""Smoke-check the packaged code metadata.

This is intentionally lightweight: it verifies that the bootstrap JSON bundled
with the code contains the expected condition keys and core metric fields. It
does not validate manuscript claims or require paper artifacts.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "code" / "results_bootstrap.json"

REQUIRED_CONDITIONS = {
    "botsort_fullval",
    "botsort_fullval_hires1536_tile_m50",
    "rs2_mainline_soft_birth_fullval_hires1536_tile_m50",
}
REQUIRED_METRICS = {"HOTA", "IDF1", "MOTA", "IDs", "Frag", "primary_metric"}


def main() -> None:
    data = json.loads(RESULTS.read_text(encoding="utf-8"))
    conditions = data.get("conditions")
    if not isinstance(conditions, dict):
        raise AssertionError("code/results_bootstrap.json must contain a conditions object")

    missing_conditions = REQUIRED_CONDITIONS - set(conditions)
    if missing_conditions:
        raise AssertionError(f"Missing conditions: {sorted(missing_conditions)}")

    for condition in REQUIRED_CONDITIONS:
        metrics = conditions[condition].get("metrics")
        if not isinstance(metrics, dict):
            raise AssertionError(f"{condition} has no metrics object")
        missing_metrics = REQUIRED_METRICS - set(metrics)
        if missing_metrics:
            raise AssertionError(f"{condition} missing metrics: {sorted(missing_metrics)}")

    print("Code metadata validation passed.")


if __name__ == "__main__":
    main()
