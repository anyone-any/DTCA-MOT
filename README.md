# MMOT Tracking Code Utilities

This repository contains code-side utilities extracted from an MMOT tracking project. It is intended as a lightweight companion repository for deployment, metadata validation, and optional local visualization. Manuscript files, figures, citation files, paper PDFs, LaTeX sources, and article verification reports are intentionally not included.

## Contents

- `code/bootstrap_mmot_results.py` - bootstrap utility for creating an AutoResearchClaw-compatible Stage-14 evidence directory from validated MMOT result metadata.
- `code/results_bootstrap.json` - structured example input used by the bootstrap utility and smoke tests.
- `scripts/validate_results.py` - lightweight consistency check for the packaged code metadata.
- `scripts/visualize_tracks.py` - optional utility to visualize a track-ID trajectory case when local MMOT data and tracking outputs are available.
- `requirements.txt` - minimal Python dependencies for the scripts in this repository.
- `.github/workflows/smoke.yml` - GitHub Actions smoke test.

## Deployment

This repository does not vendor the full MMOT benchmark codebase. It is designed to work alongside a local MMOT checkout such as `<MMOT_ROOT>`.

### 1. Clone or place the MMOT codebase

Recommended layout:

```text
/path/to/workspace/
├── MMOT-main/
└── open_code/
```

The original project should contain the MMOT modules, TrackEval, association trackers, detector outputs, and experiment directories. In the local development machine this path was:

```bash
<MMOT_ROOT>
```

### 2. Create a Python environment

For the lightweight utilities in this repository:

```bash
cd /path/to/workspace/open_code
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

For full MMOT tracking/evaluation, install the dependencies from the MMOT project as well:

```bash
cd /path/to/workspace/MMOT-main
pip install -r requirements.txt
pip install -r TrackEval/requirements.txt
pip install -e TrackEval
pip install -e mmot
```

If you use the detector code under `TrackByDetection/ultralytics`, follow the dependency instructions in the upstream MMOT repository.

### 3. Prepare the MMOT dataset

Follow the dataset preparation instructions in `MMOT-main/readme.md`. The expected standard layout is:

```text
MMOT_DATASET/
├── train/
│   ├── npy/
│   └── mot/
└── test/
    ├── npy/
    └── mot/
```

A typical local setup uses a symlink from the MMOT project root:

```bash
cd /path/to/workspace/MMOT-main
ln -s /path/to/MMOT_DATASET ./data
```

### 4. Generate or provide detector outputs

Association-based trackers require detector prediction files before tracking. Use the detector pipeline from `MMOT-main/TrackByDetection/ultralytics` or provide compatible prediction files under the expected experiment directory, for example:

```text
MMOT-main/exp/yolo11l_8ch_3dstem/predict_test/
MMOT-main/exp/yolo11l_8ch_3dstem_hires1536_tile_fullval_m50/predict_test/
```

### 5. Run MMOT association tracking and evaluation

Use the association scripts from the upstream MMOT project:

```bash
cd /path/to/workspace/MMOT-main/TrackByDetection/association
bash run.sh
```

The upstream MMOT association README states that outputs are written to:

```text
MMOT-main/exp/<tracker>/<experiment_name>/track/
MMOT-main/exp/<tracker>/<experiment_name>/eval/
```

### 6. Run this repository's smoke check

```bash
cd /path/to/workspace/open_code
python scripts/validate_results.py
```

Expected output:

```text
Code metadata validation passed.
```

### 7. Optional local visualization

The visualization script requires local MMOT frames and tracking outputs. It does not ship any dataset, model weights, raw detections, raw tracking outputs, or generated figures.

```bash
cd /path/to/workspace/open_code
export MMOT_DATASET_ROOT=/path/to/MMOT_DATASET
export MMOT_EXP_ROOT=/path/to/MMOT-main/exp
python scripts/visualize_tracks.py
```

Default output:

```text
outputs/track_id_case.png
```

## Environment Used for Local Checks

The utility repository was checked on:

- OS: Ubuntu 22.04.5 LTS
- CPU: Intel Core i7-12700K
- GPU: NVIDIA GeForce RTX 4090, 24 GB memory
- Python: 3.12.13
- PyTorch: 2.11.0+cu130 installed locally, but GPU execution is not required for `scripts/validate_results.py`

For full MMOT training or detector inference, use a PyTorch/CUDA build compatible with your NVIDIA driver.

## Acknowledgements

This code organization is based on and should be used together with the MMOT project located locally at `<MMOT_ROOT>`. We thank the MMOT authors for releasing the benchmark, dataset tooling, TrackEval integration, and tracking code structure.

If you use the MMOT dataset, code, or benchmark results in your research, please cite the MMOT benchmark:

```bibtex
@inproceedings{li2025mmot,
  title     = {MMOT: The First Challenging Benchmark for Drone-based Multispectral Multi-Object Tracking},
  author    = {Li, Tianhao and Xu, Tingfa and Wang, Ying and Qin, Haolin and Lin, Xu and Li, Jianan},
  booktitle = {NeurIPS 2025 Datasets and Benchmarks Track},
  year      = {2025},
  url       = {https://github.com/Annzstbl/MMOT}
}
```

The association tracking logic builds on the BoT-SORT family of trackers. We thank the BoT-SORT authors and the official BoT-SORT project for the original tracking design and implementation basis.

Please cite and follow the licenses of MMOT, BoT-SORT, TrackEval, and any detector/tracker dependencies when using this repository.

## Not Included

The following are intentionally excluded:

- Paper PDF, Markdown, LaTeX, BibTeX, and style files.
- Paper figures and generated chart images.
- Citation and manuscript verification reports.
- Dataset files, model weights, raw detector outputs, and raw tracking outputs.

## License

See `LICENSE`. This repository does not override the licenses of MMOT, BoT-SORT, TrackEval, Ultralytics, datasets, or model weights.
