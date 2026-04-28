# Deployment Guide

This guide describes how to use this lightweight code repository with a full MMOT checkout.

## Required External Components

You need the following outside this repository:

1. MMOT codebase, e.g. `<MMOT_ROOT>`.
2. MMOT dataset in the standard `train/test` layout.
3. Detector weights and prediction outputs compatible with MMOT association trackers.
4. BoT-SORT/adapted association tracker code from the MMOT project.
5. TrackEval dependencies for evaluation.

## Minimal Utility Deployment

For metadata validation only:

```bash
cd open_code
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/validate_results.py
```

This path does not require GPU, MMOT data, or raw tracker outputs.

## Full Local MMOT Deployment

Recommended workspace:

```text
workspace/
├── MMOT-main/
├── MMOT_DATASET/
└── open_code/
```

Install dependencies:

```bash
cd workspace/MMOT-main
pip install -r requirements.txt
pip install -r TrackEval/requirements.txt
pip install -e TrackEval
pip install -e mmot
```

Prepare dataset:

```bash
cd workspace/MMOT-main
ln -s ../MMOT_DATASET ./data
```

Run association tracking from the upstream MMOT project:

```bash
cd workspace/MMOT-main/TrackByDetection/association
bash run.sh
```

Then run optional utility scripts from this repository:

```bash
cd workspace/open_code
export MMOT_DATASET_ROOT=../MMOT_DATASET
export MMOT_EXP_ROOT=../MMOT-main/exp
python scripts/visualize_tracks.py
```

## Notes

- The full detector and tracking deployment is controlled by MMOT-main, not by this lightweight repository.
- This repository provides code utilities and metadata checks only.
- Respect the licenses and citation requirements of MMOT, BoT-SORT, TrackEval, Ultralytics, datasets, and pretrained models.
