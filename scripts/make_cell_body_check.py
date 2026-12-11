#!/usr/bin/env python3
"""
make_cell_body_check.py: one image per whole-cell recording, to check by eye that the cell body was found correctly.

Every MitoLandscape (Stage 5B) distance starts at the detected cell body, so a wrong one makes the distances wrong.
Draws the main-set recordings whose outline is a whole cell (copies left out), from describe_run.py's per_movie.csv:
  left    the original image, first frame, viewed from above (maximum through Z), nothing drawn on it
  middle  the same, with the analysed cell outline (cyan) and the detected cell body (orange)
  right   distance from the cell body, followed inside the cell (mean through Z)
The cell body is recomputed with the Stage 5B function. Before drawing, its distances are compared with those stored
for every tracked mitochondrion; a movie that does not match stops the script.

Outputs (--out-dir)
  images/<number>.png, START_HERE.md (gallery; open it in the VS Code preview)
  cell_body_check.csv   one row per recording to fill in (never overwritten if it exists)

Run on a compute node (mito4d environment). It only reads pipeline outputs; nothing is modified.
"""
import argparse
import csv
import json
import sys
from pathlib import Path

import cv2
import numpy as np
import tifffile

from make_validation_panels import bounds, read_csv, save_sheet, titled
from run_arbor_and_mitolandscape import load_config, segment_soma_and_compartments

CYAN, ORANGE, WHITE, FONT = (255, 255, 0), (48, 114, 244), (255, 255, 255), cv2.FONT_HERSHEY_SIMPLEX
TILE_PX, MARGIN_UM, MATCH_UM = 620, 12.0, 0.01


def first_frame_from_above(path, channel):
    """Maximum through Z of frame 0 of one channel; reads only that frame's pages."""
    with tifffile.TiffFile(path) as tf:
        s = tf.series[0]
        shape = dict(zip(s.axes, s.shape))
        lead = [a for a in s.axes if a not in "YX"]            # the non-YX axes, slowest first = page order
        pages = np.arange(len(s.pages)).reshape([shape[a] for a in lead])
        pick = tuple({"T": 0, "C": channel - 1}.get(a, slice(None)) for a in lead)
        return np.max([s.pages[int(i)].asarray() for i in pages[pick].ravel()], axis=0).astype(np.float32)


def contours(mask):
    return cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]


def check_against_stored(geo, folder, movie_id):
    """Largest difference (um) between the recomputed distance map and the distances stored by Stage 5B."""
    rows = read_csv(folder / f"{movie_id}_snt_mitolandscape_tracks.csv")
    z, y, x = (np.array([int(r[f"barycenter_{a}_px"]) for r in rows]) for a in "zyx")
    stored = np.array([float(r["geodesic_soma_dist_um"]) for r in rows])
    ok = np.isfinite(stored)
    return float(np.abs(geo[z, y, x] - stored)[ok].max()), int(ok.sum())


def draw(number, q, cutoff_um, out_png):
    movie_id, folder = q["movie_id"], Path(q["final_dir"])
    prov = json.loads((folder / f"{movie_id}_provenance.json").read_text())
    calib, (x0, y0, _) = prov["calibration"], prov["stage3_preprocessing_metrics"]["crop_origin_xyz_px"]
    cell = tifffile.imread(folder / f"{movie_id}_cell_mask.tif")
    cell = cell.reshape(-1, *cell.shape[-2:]) > 0
    soma, _, geo = segment_soma_and_compartments(cell, calib, cutoff_um)
    worst, n = check_against_stored(geo, folder, movie_id)
    if worst > MATCH_UM:
        raise SystemExit(f"[ERROR] no. {number}: distances differ from the stored ones by up to {worst:.3f} um")

    raw = first_frame_from_above(q["movie_path"], int(q["channel_mito"] or 1))

    def whole_field(a):
        full = np.zeros(raw.shape, np.float32)
        h, w = min(a.shape[0], raw.shape[0] - y0), min(a.shape[1], raw.shape[1] - x0)
        full[y0:y0 + h, x0:x0 + w] = a[:h, :w]
        return full

    inside = cell.sum(0)
    maps = [raw, whole_field(inside > 0), whole_field(soma.any(0)), whole_field((geo * cell).sum(0) / np.maximum(inside, 1))]
    ys, xs = bounds(maps[1] > 0, int(round(MARGIN_UM / calib["dx_um"])))
    lo, hi = np.percentile(raw[ys, xs], (2, 99.7))
    f = TILE_PX / max(raw[ys, xs].shape)
    size = tuple(max(1, int(round(d * f))) for d in raw[ys, xs].shape[::-1])
    img, outline, body, dist = (cv2.resize(m[ys, xs], size, interpolation=cv2.INTER_AREA if f < 1 else cv2.INTER_LINEAR) for m in maps)
    outline, body = outline > 0.5, body > 0.5

    grey = cv2.cvtColor((np.clip((img - lo) / max(hi - lo, 1), 0, 1) ** 0.6 * 255).astype(np.uint8), cv2.COLOR_GRAY2BGR)
    bar = int(round(10 / calib["dx_um"] * f))                  # 10 um scale bar
    cv2.line(grey, (14, size[1] - 14), (14 + bar, size[1] - 14), WHITE, 3)
    cv2.putText(grey, "10 um", (14, size[1] - 22), FONT, 0.5, WHITE, 1, cv2.LINE_AA)
    marked = grey.copy()
    cv2.drawContours(marked, contours(outline), -1, CYAN, 1)
    cv2.drawContours(marked, contours(body), -1, ORANGE, 3)

    top = max(float(geo.max()), 1.0)
    colour = cv2.applyColorMap((np.clip(dist / top, 0, 1) * 255).astype(np.uint8), cv2.COLORMAP_VIRIDIS)
    colour[~outline] = 0
    cv2.drawContours(colour, contours(body), -1, ORANGE, 3)
    ramp = np.zeros((size[1], 96, 3), np.uint8)
    ramp[:, 8:28] = cv2.applyColorMap(np.linspace(255, 0, size[1]).astype(np.uint8)[:, None].repeat(20, 1), cv2.COLORMAP_VIRIDIS)
    for frac, y in ((1.0, 14), (0.5, size[1] // 2 + 5), (0.0, size[1] - 5)):
        cv2.putText(ramp, f"{top * frac:.0f} um", (32, y), FONT, 0.45, WHITE, 1, cv2.LINE_AA)
    save_sheet(out_png, f"No. {number}   {movie_id}", [[
        titled(grey, "Original image", "first frame, from above", width=300),
        titled(marked, "Detected cell body (orange)", "cyan = analysed cell outline", width=300),
        titled(np.hstack([colour, ramp]), "Distance from the cell body", "dark = near, yellow = far", width=300)]])
    print(f"no. {number}: matches {n} stored distances (worst {worst:.4f} um); cell body {soma.sum() / cell.sum():.0%} of the "
          f"outline, farthest point {geo.max():.0f} um", flush=True)


GUIDE = """# Is the cell body in the right place?

{n} recordings. Write your answers in `cell_body_check.csv` (same order as this page): **right**, **too big**, **wrong** or **unsure**.

For each one, look at the **orange outline in the middle picture**:

- **right:** it sits on the real cell body. It doesn't have to follow the edge exactly.
- **too big:** it is on the cell body, but also covers a long stretch of the process.
- **wrong:** it sits somewhere else (on a branch, a bright clump or another cell), or no cell body is in view.

The left picture is the same view with nothing drawn on it. The right picture shows what the cell body is used for: the distance from it, following the cell.
"""


def main() -> int:
    repo = Path(__file__).resolve().parent.parent
    ap = argparse.ArgumentParser(description="Images for checking the detected cell bodies by eye.")
    ap.add_argument("--results", required=True, type=Path, help="the run's results folder (qc_dashboard.csv)")
    ap.add_argument("--per-movie", required=True, type=Path, help="per_movie.csv written by describe_run.py")
    ap.add_argument("--config", type=Path, default=repo / "pipeline_config.yaml")
    ap.add_argument("--out-dir", required=True, type=Path)
    args = ap.parse_args()

    stage5 = load_config(args.config)["stage5_tracking_and_mitolandscape"]["mitolandscape_integration"]
    dash = {r["movie_id"]: r for r in read_csv(args.results / "qc_dashboard.csv")}
    todo = sorted((int(r["number"]), r["movie_id"]) for r in read_csv(args.per_movie)
                  if r["main_set"] == "y" and r["outline"] == "whole_cell" and not r["copy_of"])
    for number, movie_id in todo:
        draw(number, dash[movie_id], float(stage5["minor_process_cutoff_um"]), args.out_dir / "images" / f"{number:02d}.png")

    page = [GUIDE.format(n=len(todo))] + [f"## No. {n}\n{m}\n\n![No. {n}](images/{n:02d}.png)\n" for n, m in todo]
    (args.out_dir / "START_HERE.md").write_text("\n".join(page), encoding="utf-8")
    sheet = args.out_dir / "cell_body_check.csv"
    if not sheet.exists():
        with open(sheet, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(["number", "movie_id", "cell_body (right/too big/wrong/unsure)", "notes"])
            w.writerows([n, m, "", ""] for n, m in todo)
    print(f"{len(todo)} recordings -> {args.out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
