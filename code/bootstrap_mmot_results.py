#!/usr/bin/env python3
"""Bootstrap an AutoResearchClaw run for MMOT hires-mainline Stage 14+."""

from __future__ import annotations

import argparse
import hashlib
import os
import json
from datetime import datetime, timezone
from pathlib import Path
from textwrap import dedent

import yaml


MMOT_ROOT = os.environ.get("MMOT_ROOT", "MMOT-main")
MMOT_DATASET_ROOT = os.environ.get("MMOT_DATASET_ROOT", "MMOT_DATASET")
AUTORESEARCHCLAW_ROOT = os.environ.get("AUTORESEARCHCLAW_ROOT", "AutoResearchClaw")


def _mmot_path(*parts: str) -> str:
    return str(Path(MMOT_ROOT, *parts))


def _arc_path(*parts: str) -> str:
    return str(Path(AUTORESEARCHCLAW_ROOT, *parts))


SOURCE_FILES = (
    _mmot_path("TrackByDetection", "association", "fullval_hires_mainline_summary_zh.md"),
    _mmot_path("TrackByDetection", "association", "fullval_hires_perseq_diagnostic_zh.md"),
    _mmot_path("TrackByDetection", "association", "hires_merge_sweep_subset10_summary_zh.md"),
    _mmot_path("TrackByDetection", "association", "hires_conf_overlap_sweep_subset10_summary_zh.md"),
    _mmot_path("TrackByDetection", "association", "rs_tracker_sweep_subset10_summary_zh.md"),
)


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _utcnow_iso() -> str:
    return _utcnow().isoformat(timespec="seconds")


def _load_topic(config_path: Path) -> str:
    data = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Config root is not a mapping: {config_path}")
    research = data.get("research") or {}
    if not isinstance(research, dict):
        raise ValueError(f"Missing research section in: {config_path}")
    topic = str(research.get("topic", "")).strip()
    if not topic:
        raise ValueError(f"Missing research.topic in: {config_path}")
    return topic


def _default_run_dir(repo_root: Path, topic: str) -> Path:
    timestamp = _utcnow().strftime("%Y%m%d-%H%M%S")
    topic_hash = hashlib.sha256(topic.encode("utf-8")).hexdigest()[:6]
    return repo_root / "artifacts" / f"rc-{timestamp}-{topic_hash}"


def _condition_payload() -> dict[str, dict[str, object]]:
    return {
        "botsort_fullval": {
            "preset": "botsort_fullval",
            "tracker": "botsort",
            "experiment_name": "botsort_fullval",
            "hypothesis": "baseline",
            "innovation": "baseline",
            "description": (
                "Validated BoT-SORT baseline on the MMOT validation set using the "
                "original detector inference pipeline."
            ),
            "summary_csv": _mmot_path("exp", "botsort", "botsort_fullval", "eval", "all_cls_summary.csv"),
            "metrics": {
                "HOTA": 60.746,
                "IDF1": 69.489,
                "MOTA": 59.421,
                "IDs": 16505.0,
                "Frag": 6598.0,
                "primary_metric": 60.746,
            },
            "primary_metric": 60.746,
            "seeds_run": 1,
        },
        "botsort_fullval_hires1536_tile_m50": {
            "preset": "botsort_fullval_hires1536_tile_m50",
            "tracker": "botsort",
            "experiment_name": "botsort_fullval_hires1536_tile_m50",
            "hypothesis": "detector_side_enhancement",
            "innovation": "hires_tiled_detector",
            "description": (
                "BoT-SORT with 8-channel high-resolution tiled detector inference "
                "(1536, tiled, merge-iou=0.50)."
            ),
            "summary_csv": _mmot_path("exp", "botsort", "botsort_fullval_hires1536_tile_m50", "eval", "all_cls_summary.csv"),
            "metrics": {
                "HOTA": 61.457,
                "IDF1": 70.608,
                "MOTA": 60.952,
                "IDs": 16463.0,
                "Frag": 6042.0,
                "primary_metric": 61.457,
            },
            "primary_metric": 61.457,
            "seeds_run": 1,
        },
        "rs2_mainline_soft_birth_fullval_hires1536_tile_m50": {
            "preset": "rs2_mainline_soft_birth_fullval_hires1536_tile_m50",
            "tracker": "rsbotpp",
            "experiment_name": "rs2_mainline_soft_birth_fullval_hires1536_tile_m50",
            "hypothesis": "detector_tracker_collaboration",
            "innovation": "h2_h3_soft_birth_mainline",
            "description": (
                "Final detector-tracker collaborative mainline: hires tiled detector "
                "plus H2 + H3 soft birth tracking."
            ),
            "summary_csv": _mmot_path("exp", "rsbotpp", "rs2_mainline_soft_birth_fullval_hires1536_tile_m50", "eval", "all_cls_summary.csv"),
            "metrics": {
                "HOTA": 61.482,
                "IDF1": 70.707,
                "MOTA": 61.119,
                "IDs": 15101.0,
                "Frag": 5688.0,
                "primary_metric": 61.482,
            },
            "primary_metric": 61.482,
            "seeds_run": 1,
        },
    }


def _build_structured_results() -> dict[str, object]:
    conditions = _condition_payload()
    baseline = conditions["botsort_fullval"]["metrics"]
    detector = conditions["botsort_fullval_hires1536_tile_m50"]["metrics"]
    final = conditions["rs2_mainline_soft_birth_fullval_hires1536_tile_m50"]["metrics"]

    return {
        "experiment_type": "mmot_tracking_comparison",
        "primary_metric": final["primary_metric"],
        "best_condition": "rs2_mainline_soft_birth_fullval_hires1536_tile_m50",
        "condition_order": list(conditions.keys()),
        "conditions": conditions,
        "comparisons": {
            "vs_baseline": {
                "baseline": "botsort_fullval",
                "detector_upgrade": {
                    "target": "botsort_fullval_hires1536_tile_m50",
                    "delta_HOTA": round(detector["HOTA"] - baseline["HOTA"], 3),
                    "delta_IDF1": round(detector["IDF1"] - baseline["IDF1"], 3),
                    "delta_MOTA": round(detector["MOTA"] - baseline["MOTA"], 3),
                    "delta_IDs": int(detector["IDs"] - baseline["IDs"]),
                    "delta_Frag": int(detector["Frag"] - baseline["Frag"]),
                },
                "final_method": {
                    "target": "rs2_mainline_soft_birth_fullval_hires1536_tile_m50",
                    "delta_HOTA": round(final["HOTA"] - baseline["HOTA"], 3),
                    "delta_IDF1": round(final["IDF1"] - baseline["IDF1"], 3),
                    "delta_MOTA": round(final["MOTA"] - baseline["MOTA"], 3),
                    "delta_IDs": int(final["IDs"] - baseline["IDs"]),
                    "delta_Frag": int(final["Frag"] - baseline["Frag"]),
                },
            },
            "incremental_tracker_gain": {
                "baseline": "botsort_fullval_hires1536_tile_m50",
                "target": "rs2_mainline_soft_birth_fullval_hires1536_tile_m50",
                "delta_HOTA": round(final["HOTA"] - detector["HOTA"], 3),
                "delta_IDF1": round(final["IDF1"] - detector["IDF1"], 3),
                "delta_MOTA": round(final["MOTA"] - detector["MOTA"], 3),
                "delta_IDs": int(final["IDs"] - detector["IDs"]),
                "delta_Frag": int(final["Frag"] - detector["Frag"]),
                "interpretation": (
                    "Tracker-side gains are small on headline accuracy but strong on "
                    "identity continuity."
                ),
            },
            "supplementary_sweeps": {
                "merge_iou_subset10": (
                    "m45 is only +0.005 HOTA over m50; not worth a new fullval run."
                ),
                "conf_overlap_subset10": (
                    "conf/overlap sweeps show no meaningful upside; conf=0.15 is worse."
                ),
                "tracker_threshold_subset10": (
                    "match075 is worse; buffer45, low005, new064, and new072 are "
                    "identical to baseline."
                ),
            },
        },
        "metadata": {
            "domain": "computer-vision",
            "subdomain": "remote-sensing multi-object tracking",
            "dataset": MMOT_DATASET_ROOT,
            "repo_root": MMOT_ROOT,
            "metric_name": "primary_metric",
            "metric_source": "TrackEval cls_comb_det_av HOTA",
            "generated_at": _utcnow_iso(),
            "bootstrapped_for_stage14": True,
            "claim_boundary": (
                "Detector-side hires tiled inference drives the main headline gains; "
                "tracker-side H2 + H3 soft birth mainly improves IDs/Frag."
            ),
            "source_files": list(SOURCE_FILES),
        },
    }


def _build_aggregate_run(structured_results: dict[str, object]) -> dict[str, object]:
    condition_order = structured_results["condition_order"]
    conditions = structured_results["conditions"]
    metrics: dict[str, float] = {"primary_metric": float(structured_results["primary_metric"])}
    stdout_lines = ["MMOT hires-mainline bootstrap from validated external evidence."]

    for name in condition_order:
        payload = conditions[name]
        for metric_name, value in payload["metrics"].items():
            metrics[f"{name}/{metric_name}"] = float(value)
            if metric_name == "primary_metric":
                stdout_lines.append(f"condition={name}/primary_metric metric={float(value):.3f}")

    return {
        "run_id": "mmot_hires_mainline_bootstrap",
        "task_id": "mmot_hires_mainline_bootstrap",
        "status": "completed",
        "reused_existing": True,
        "bootstrapped": True,
        "elapsed_sec": 0.0,
        "metrics": metrics,
        "stdout": "\n".join(stdout_lines),
        "stderr": "",
        "structured_results": structured_results,
        "hyperparameters": {
            "detector_inference": "hires1536_tiled_merge_iou_0.50",
            "tracker_mainline": "H2_H3_soft_birth",
            "evaluation_scope": "full_validation",
            "metric_source": "cls_comb_det_av",
        },
        "metadata": {
            "source": "validated_external_fullval_results",
            "source_files": list(SOURCE_FILES),
            "generated_at": _utcnow_iso(),
        },
    }


def _goal_md(topic: str) -> str:
    return dedent(
        f"""\
        # Research Goal

        ## Topic
        {topic}

        ## Scope
        Convert the validated MMOT hires-mainline experiment evidence into a paper-ready
        analysis and writing pipeline run without redoing earlier experiment-design stages.

        ## Success Criteria
        - Use only the confirmed three-condition comparison set.
        - Keep the narrative aligned with the validated detector-tracker collaboration.
        - Preserve exact full-validation metrics and claim boundaries.
        - Avoid reviving the stale RS-BoT++ three-innovation storyline.

        ## Generated
        {_utcnow_iso()}
        """
    )


def _hypotheses_md() -> str:
    return dedent(
        f"""\
        # Hypotheses

        ## H1: Detector-side main gain
        Replacing the baseline detector inference with high-resolution tiled inference should
        provide the main improvement in HOTA, IDF1, and MOTA on full validation.

        ## H2: Tracker-side continuity gain
        Adding H2 + H3 soft birth on top of the hires tiled detector should mainly reduce
        identity switches and fragmentation, with only modest additional headline-metric gains.

        ## H3: Low-cost sweeps are exhausted
        Small sweeps over merge IoU, detector confidence, tile overlap, and simple tracker
        thresholds should remain supplementary evidence rather than the mainline story.

        ## Evidence Anchor
        All hypotheses are constrained by the validated evidence files listed in stage-12.
        """
    )


def _exp_plan() -> str:
    return dedent(
        """\
        topic: mmot_hires_mainline_writeup
        objective: >
          Analyze and write up the validated MMOT detector-tracker collaborative mainline
          without rerunning experiment-design or execution stages.
        start_stage: RESULT_ANALYSIS
        validated_evidence_only: true
        metric_key: primary_metric
        metric_direction: maximize
        dataset_root: ${MMOT_DATASET_ROOT:-MMOT_DATASET}
        repo_root: ${MMOT_ROOT:-MMOT-main}
        conditions:
          - name: botsort_fullval
            role: baseline
            tracker: botsort
          - name: botsort_fullval_hires1536_tile_m50
            role: detector_upgrade
            tracker: botsort
          - name: rs2_mainline_soft_birth_fullval_hires1536_tile_m50
            role: final_method
            tracker: rsbotpp
        claim_boundaries:
          - Detector-side hires tiled inference is the main source of headline gains.
          - H2 + H3 soft birth mainly improves IDs and Frag.
          - merge/conf/overlap/tracker-threshold sweeps are supplementary only.
        """
    )


def _experiment_spec() -> str:
    return dedent(
        """\
        # Experiment Specification

        ## Purpose
        Bootstrap Stage 14+ from already validated MMOT full-validation results.

        ## Conditions
        1. `botsort_fullval` — baseline.
        2. `botsort_fullval_hires1536_tile_m50` — detector-side enhancement.
        3. `rs2_mainline_soft_birth_fullval_hires1536_tile_m50` — final detector-tracker mainline.

        ## Primary Metric
        `primary_metric` = TrackEval `cls_comb_det_av` HOTA.

        ## Acceptance Criteria
        - Final method must remain the best condition by `primary_metric`.
        - Detector-side gain must explain the majority of headline uplift.
        - Tracker-side gain must be described mainly through `IDs` and `Frag`.
        - Supplementary subset sweeps must remain outside the main contribution claim.
        """
    )


def _evidence_notes() -> str:
    source_lines = "\n".join(f"- `{path}`" for path in SOURCE_FILES)
    return dedent(
        f"""\
        # Evidence Notes

        This run is a Stage-14 bootstrap from validated MMOT experiments that were already
        executed outside AutoResearchClaw.

        ## Mainline Narrative
        - `botsort_fullval` is the baseline.
        - `botsort_fullval_hires1536_tile_m50` isolates the detector-side upgrade.
        - `rs2_mainline_soft_birth_fullval_hires1536_tile_m50` is the final method.

        ## Claim Boundary
        - Detector-side hires tiled inference drives the main HOTA/IDF1/MOTA gains.
        - Tracker-side `H2 + H3 soft birth` mainly improves identity continuity (`IDs`, `Frag`).
        - Low-cost sweeps are already settled and remain supplementary evidence.

        ## Source Files
        {source_lines}
        """
    )


def _mkdirs(run_dir: Path) -> None:
    run_dir.mkdir(parents=True, exist_ok=False)
    for stage_dir in (
        run_dir / "stage-01",
        run_dir / "stage-08",
        run_dir / "stage-09",
        run_dir / "stage-10",
        run_dir / "stage-12",
        run_dir / "stage-12" / "runs",
    ):
        stage_dir.mkdir(parents=True, exist_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--config",
        type=Path,
        default=Path(AUTORESEARCHCLAW_ROOT) / "config.mmot_hires_mainline.yaml",
        help="Config file used to derive the research topic hash.",
    )
    parser.add_argument(
        "--run-dir",
        type=Path,
        help="Explicit output run directory. Default: artifacts/rc-<timestamp>-<topic-hash>.",
    )
    args = parser.parse_args()

    repo_root = Path(AUTORESEARCHCLAW_ROOT)
    config_path = args.config.resolve()
    topic = _load_topic(config_path)
    run_dir = args.run_dir.resolve() if args.run_dir else _default_run_dir(repo_root, topic)
    if run_dir.exists():
        raise SystemExit(f"Run directory already exists: {run_dir}")

    structured_results = _build_structured_results()
    aggregate_run = _build_aggregate_run(structured_results)
    manifest = {
        "prepared_at": _utcnow_iso(),
        "config_path": str(config_path),
        "run_dir": str(run_dir),
        "start_stage": "RESULT_ANALYSIS",
        "source_files": list(SOURCE_FILES),
    }

    _mkdirs(run_dir)
    (run_dir / "bootstrap_manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )
    (run_dir / "stage-01" / "goal.md").write_text(_goal_md(topic), encoding="utf-8")
    (run_dir / "stage-08" / "hypotheses.md").write_text(_hypotheses_md(), encoding="utf-8")
    (run_dir / "stage-09" / "exp_plan.yaml").write_text(_exp_plan(), encoding="utf-8")
    (run_dir / "stage-10" / "experiment_spec.md").write_text(
        _experiment_spec(), encoding="utf-8"
    )
    (run_dir / "stage-12" / "evidence_notes.md").write_text(
        _evidence_notes(), encoding="utf-8"
    )
    (run_dir / "stage-12" / "source_manifest.json").write_text(
        json.dumps({"source_files": SOURCE_FILES}, indent=2), encoding="utf-8"
    )
    (run_dir / "stage-12" / "runs" / "results.json").write_text(
        json.dumps(structured_results, indent=2), encoding="utf-8"
    )
    (run_dir / "stage-12" / "runs" / "mmot_hires_mainline_bootstrap.json").write_text(
        json.dumps(aggregate_run, indent=2), encoding="utf-8"
    )

    print(run_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
