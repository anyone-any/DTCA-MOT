# Bootstrap Code Package

This directory contains the bootstrap metadata utility used by the lightweight repository.

## Files

- `bootstrap_mmot_results.py` - creates an AutoResearchClaw-compatible Stage-14 run directory from structured MMOT result metadata.
- `results_bootstrap.json` - example structured payload with condition names, metric fields, and source metadata.
- `requirements.txt` - minimal dependency list for this bootstrap script.

## Usage

```bash
python code/bootstrap_mmot_results.py --config /path/to/config.mmot_hires_mainline.yaml
```

This script assumes that validated MMOT outputs already exist. It does not run detector inference, association tracking, or TrackEval itself. For full tracking deployment, use the upstream MMOT project and its association scripts.
