#!/usr/bin/env python3
"""Visualize a track-ID trajectory case if local MMOT outputs are available.

Expected local inputs:
- MMOT dataset frames under $MMOT_DATASET_ROOT/test/npy
- Tracking outputs under $MMOT_EXP_ROOT/botsort and $MMOT_EXP_ROOT/rsbotpp

The released repository already includes the generated figure in charts/.
"""
from __future__ import annotations

import os
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Polygon

SEQ = "data36-10"
FRAME_CENTER = 120
WINDOW = 24
FRAME_START = FRAME_CENTER - WINDOW + 1
FRAME_END = FRAME_CENTER

DATASET_ROOT = Path(os.environ.get("MMOT_DATASET_ROOT", "/path/to/MMOT-dataset"))
EXP_ROOT = Path(os.environ.get("MMOT_EXP_ROOT", "/path/to/MMOT-main/exp"))
OUT = Path(__file__).resolve().parents[1] / "outputs" / "track_id_case.png"

TRACK_FILES = {
    "BoT-SORT baseline\nIDs=677, Frag=1143": EXP_ROOT / "botsort" / "botsort_fullval" / "track" / f"{SEQ}.txt",
    "BoT-SORT + hi-res\nIDs=604, Frag=1021": EXP_ROOT / "botsort" / "botsort_fullval_hires1536_tile_m50" / "track" / f"{SEQ}.txt",
    "Final H2+H3\nIDs=458, Frag=872": EXP_ROOT / "rsbotpp" / "rs2_mainline_soft_birth_fullval_hires1536_tile_m50" / "track" / f"{SEQ}.txt",
}


def load_img(path: Path) -> np.ndarray:
    arr = np.load(path)
    rgb = arr[..., :3].astype(float)
    lo = np.percentile(rgb, 1, axis=(0, 1))
    hi = np.percentile(rgb, 99, axis=(0, 1))
    return np.clip((rgb - lo) / (hi - lo + 1e-6), 0, 1)


def load_tracks(path: Path) -> dict[int, list[tuple[int, float, float, np.ndarray, float]]]:
    by_id: dict[int, list[tuple[int, float, float, np.ndarray, float]]] = {}
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            vals = line.strip().split(",")
            frame = int(float(vals[0]))
            track_id = int(float(vals[1]))
            if FRAME_START <= frame <= FRAME_END:
                pts = np.array([float(x) for x in vals[2:10]]).reshape(4, 2)
                cx, cy = pts[:, 0].mean(), pts[:, 1].mean()
                score = float(vals[10]) if len(vals) > 10 else 1.0
                by_id.setdefault(track_id, []).append((frame, cx, cy, pts, score))
    for track_id in by_id:
        by_id[track_id].sort(key=lambda item: item[0])
    return by_id


def main() -> None:
    image_path = DATASET_ROOT / "test" / "npy" / SEQ / f"{FRAME_CENTER:06d}.npy"
    missing = [str(p) for p in [image_path, *TRACK_FILES.values()] if not p.exists()]
    if missing:
        raise FileNotFoundError("Missing local MMOT inputs:\n" + "\n".join(missing))

    img = load_img(image_path)
    x0, y0, x1, y1 = 760, 80, 1120, 790
    colors = plt.cm.tab20(np.linspace(0, 1, 20))
    fig, axes = plt.subplots(1, 3, figsize=(12.6, 4.6), dpi=200)
    for ax, (title, track_file) in zip(axes, TRACK_FILES.items()):
        ax.imshow(img[y0:y1, x0:x1])
        candidates = []
        for track_id, obs in load_tracks(track_file).items():
            inside = [item for item in obs if x0 <= item[1] <= x1 and y0 <= item[2] <= y1]
            if len(inside) >= 4:
                candidates.append((len(inside), inside[-1][4], track_id, inside))
        for idx, (_, _, track_id, obs) in enumerate(sorted(candidates, reverse=True)[:18]):
            color = colors[idx % len(colors)]
            xs = [item[1] - x0 for item in obs]
            ys = [item[2] - y0 for item in obs]
            ax.plot(xs, ys, "-", lw=1.8, color=color, alpha=0.9)
            ax.scatter(xs[-1], ys[-1], s=13, color=color, edgecolor="black", linewidth=0.25, zorder=3)
            pts = obs[-1][3].copy()
            pts[:, 0] -= x0
            pts[:, 1] -= y0
            ax.add_patch(Polygon(pts, closed=True, fill=False, edgecolor=color, linewidth=1.0, alpha=0.9))
            if idx < 10:
                ax.text(xs[-1] + 2, ys[-1] - 2, str(track_id), fontsize=5.5, color="white",
                        bbox={"facecolor": color, "edgecolor": "none", "alpha": 0.75, "pad": 0.5})
        ax.set_title(title, fontsize=9)
        ax.set_xlim(0, x1 - x0)
        ax.set_ylim(y1 - y0, 0)
        ax.axis("off")
    fig.suptitle(f"Track-ID trajectory case on {SEQ}, frames {FRAME_START}-{FRAME_END}", fontsize=11, y=0.98)
    fig.text(0.5, 0.02, "Colored polylines trace recent track centers; labels show tracker-assigned IDs.", ha="center", fontsize=8)
    fig.tight_layout(rect=[0, 0.04, 1, 0.94], w_pad=0.2)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, bbox_inches="tight")
    print(f"Saved {OUT}")


if __name__ == "__main__":
    main()
