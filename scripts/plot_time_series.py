#!/usr/bin/env python3
"""
plot_time_series.py: a minimal time series of one recording, as one figure.

  top left   the cell at --film times, from above, turned so that its long side is upright
  top right  kymograph: brightest mitochondrial signal at each distance from the cell body (dark = bright; straight from
             the Stage 3 image, no segmentation or tracking), with the tracks that moved at least 3 um drawn on it
  bottom  per frame: number of mitochondria, their median length, the median distance moved in about one minute, and
          the brightness of the original image. Fading alone can change the first three, so compare them with it.
Number and length use every segmented mitochondrion, not only the tracked ones: tracks need 4 frames, so counts of
tracked ones always drop at both ends of a movie. "Change" compares the medians of the first and the last third.
--minutes leaves out the end of a recording, for example where the drift correction failed (<movie>_drift_shifts.csv).

Outputs (--out-dir): time_series_<number>.png and time_series_<number>.csv (one row per frame).
Run on a compute node (mito4d environment). It only reads pipeline outputs; nothing is modified.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import tifffile
from PIL import Image, ImageDraw

from describe_run import BLUE, GRID, INK, MUTED, ORANGE, font, steps, ticks
from run_arbor_and_mitolandscape import load_config, profile_all_instances_fast, segment_soma_and_compartments
from tiff_io import read_tiff

S = 2                           # drawn at twice the size, then reduced, for smooth lines
BIN_UM = 0.5                    # kymograph
NET_UM = 3.0                    # a track that ends this much farther or nearer is coloured


def brightness(path, channel, n_t):
    """Per frame of the original image: 99.9th percentile above the median, viewed from above."""
    with tifffile.TiffFile(path) as tf:
        s = tf.series[0]
        shape = dict(zip(s.axes, s.shape))
        lead = [a for a in s.axes if a not in "YX"]            # the non-YX axes, slowest first = page order
        pages = np.arange(len(s.pages)).reshape([shape[a] for a in lead])
        out = []
        for t in range(n_t):
            pick = tuple({"T": t, "C": channel - 1}.get(a, slice(None)) for a in lead)
            mip = np.max([s.pages[int(i)].asarray() for i in pages[pick].ravel()], axis=0)
            out.append(float(np.percentile(mip, 99.9) - np.median(mip)))
    return np.array(out)


def change(y):
    """(median of the first third, median of the last third)"""
    y = np.asarray(y)
    k = max(1, len(y) // 3)
    return np.nanmedian(y[:k]), np.nanmedian(y[-k:])


def axes(d, box, title, sub, x_max, y_max, x_label="", tight=False):
    x0, y0, x1, y1 = (v * S for v in box)
    d.text((x0, y0), title, font=font(22 * S, True), fill=INK)
    d.text((x0, y0 + 30 * S), sub, font=font(17 * S), fill=MUTED)
    left, top, right, bottom = x0 + 62 * S, y0 + 68 * S, x1, y1 - 34 * S
    yt, xt = ticks(y_max), ticks(x_max)
    y_top = y_max if tight else yt[-1]
    yt = yt[yt <= y_top * 1.001]
    fx = lambda v: left + v / x_max * (right - left)
    fy = lambda v: bottom - v / y_top * (bottom - top)
    for v in yt:
        d.line((left, fy(v), right, fy(v)), fill=GRID, width=S)
        d.text((left - 8 * S, fy(v)), f"{v:,.4g}", font=font(15 * S), fill=MUTED, anchor="rm")
    for v in xt[xt <= x_max * 1.001]:
        d.text((fx(v), bottom + 7 * S), f"{v:g}", font=font(15 * S), fill=MUTED, anchor="ma")
    d.text((right, bottom + 24 * S), x_label, font=font(15 * S), fill=MUTED, anchor="ra")
    return fx, fy


def main() -> int:
    repo = Path(__file__).resolve().parent.parent
    ap = argparse.ArgumentParser(description="A minimal time series of one recording.")
    ap.add_argument("--results", required=True, type=Path, help="the run's results folder (qc_dashboard.csv)")
    ap.add_argument("--work-root", required=True, type=Path, help="the run's scratch folder (<cohort>/<movie>/)")
    ap.add_argument("--number", required=True, help="the recording's number in config/movie_conditions.csv")
    ap.add_argument("--conditions", type=Path, default=repo / "config/movie_conditions.csv")
    ap.add_argument("--config", type=Path, default=repo / "pipeline_config.yaml")
    ap.add_argument("--minutes", type=float, default=float("inf"), help="use only the first N minutes")
    ap.add_argument("--film", default="", help="times in minutes of the images, e.g. 0,2,4,6 (default: 4, evenly spaced)")
    ap.add_argument("--out-dir", required=True, type=Path)
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    cond = pd.read_csv(args.conditions, dtype=str).set_index("number")
    movie = cond.loc[args.number, "movie_id"]
    q = pd.read_csv(args.results / "qc_dashboard.csv", dtype=str, keep_default_na=False).set_index("movie_id").loc[movie]
    work = args.work_root / q["cohort"] / movie
    calib = json.loads((work / f"{movie}_provenance.json").read_text())["calibration"]
    dt = float(calib["dt_s"])
    cfg = load_config(args.config)["stage5_tracking_and_mitolandscape"]["mitolandscape_integration"]
    cell = read_tiff(work / f"{movie}_cell_mask.tif")[0] > 0
    labels = read_tiff(work / f"{movie}_mito_labels.tif", axes="TZYX")[0]
    image = read_tiff(work / f"{movie}_mito_norm.tif", axes="TZYX")[0]
    n_t = int(min(labels.shape[0], args.minutes * 60 // dt + 1))
    labels, image = labels[:n_t], image[:n_t]
    _, comp, geo = segment_soma_and_compartments(cell, calib, float(cfg["minor_process_cutoff_um"]))
    features = profile_all_instances_fast(labels, calib, geo, comp, cell)[0]
    objects = pd.DataFrame([{"t": t, "length": f["branch_length_um"], "volume": f["volume_um3"]} for (t, _), f in features.items()])
    tracks = pd.read_csv(work / f"{movie}_snt_mitolandscape_tracks.csv")
    tracks = tracks[tracks.FRAME < n_t]

    per = objects.groupby("t").agg(number=("length", "size"), length_um=("length", "median"), volume_um3=("volume", "median"))
    per = per.reindex(range(n_t))
    d, lag = steps(tracks, dt)
    per["moved_um_per_min"] = d.groupby("t").r.median() if d is not None else np.nan
    per["brightness"] = brightness(q["movie_path"], int(q["channel_mito"] or 1), n_t)
    per["brightness_pct"] = 100 * per.brightness / per.brightness.iloc[: max(1, n_t // 10)].median()
    per.insert(0, "minutes", np.arange(n_t) * dt / 60)
    per.round(4).to_csv(args.out_dir / f"time_series_{args.number}.csv", index_label="frame")

    minutes = float(per.minutes.iloc[-1])
    img = Image.new("RGB", (1640 * S, 1060 * S), "#ffffff")
    g = ImageDraw.Draw(img)
    g.text((40 * S, 22 * S), f"Mitochondria in one cell over {minutes:.0f} minutes", font=font(32 * S, True), fill=INK)
    g.text((40 * S, 66 * S), f"Recording no. {args.number}: {n_t} frames, one every {dt:.0f} s.", font=font(19 * S), fill=MUTED)

    # the cell at a few times
    film = [float(v) for v in args.film.split(",")] if args.film else np.linspace(0, minutes, 4).tolist()
    top_grey = float(np.percentile(image[0][image[0] > 0], 99.5))
    box_w, box_h, x = 175, 520, 40
    for m in film:
        a = image[min(n_t - 1, int(round(m * 60 / dt)))].max(0).astype(np.float32)
        a = np.rot90(a) if a.shape[1] > a.shape[0] else a
        tile = Image.fromarray((np.clip(a / top_grey, 0, 1) ** 0.6 * 255).astype(np.uint8))
        f = min(box_w * S / tile.width, (box_h - 34) * S / tile.height)
        tile = tile.resize((int(tile.width * f), int(tile.height * f)), Image.LANCZOS)
        img.paste("#000000", (x * S, 150 * S, (x + box_w) * S, (116 + box_h) * S))
        img.paste(tile, (x * S + (box_w * S - tile.width) // 2, 150 * S + ((box_h - 34) * S - tile.height) // 2))
        g.text((x * S, 120 * S), f"{m:.0f} min", font=font(19 * S, True), fill=INK)
        x += box_w + 8

    # kymograph from the image, then the tracks that moved
    inside = cell & (geo > 0)
    reach = float(geo.max())
    n_bin = int(np.ceil(reach / BIN_UM))
    bins = np.minimum((geo[inside] / BIN_UM).astype(int), n_bin - 1)
    kymo = np.zeros((n_bin, n_t), np.float32)
    for t in range(n_t):
        column = np.zeros(n_bin, image.dtype)
        np.maximum.at(column, bins, image[t][inside])
        kymo[:, t] = column
    lines = [t.sort_values("FRAME") for _, t in tracks.dropna(subset=["geodesic_soma_dist_um"]).groupby("TRACK_ID")]
    lines = [t for t in lines if len(t) >= 4]
    net = [t.geodesic_soma_dist_um.iloc[-1] - t.geodesic_soma_dist_um.iloc[0] for t in lines]
    groups = [("moved away", BLUE, [t for t, v in zip(lines, net) if v >= NET_UM]),
              ("moved toward it", ORANGE, [t for t, v in zip(lines, net) if v <= -NET_UM])]
    fx, fy = axes(g, (x + 20, 116, 1600, 670), "Distance from the cell body", "µm; dark bands = mitochondria", minutes, n_bin * BIN_UM, "minutes", tight=True)
    dark = 255 - (np.clip(kymo / max(np.percentile(kymo, 99), 1), 0, 1) ** 0.7 * 235).astype(np.uint8)
    area = (int(fx(0)), int(fy(n_bin * BIN_UM)), int(fx(minutes)), int(fy(0)))
    img.paste(Image.fromarray(dark[::-1]).resize((area[2] - area[0], area[3] - area[1]), Image.BILINEAR).convert("RGB"), area[:2])
    for _, colour, ts in groups:
        for t in ts:
            g.line([(fx(f * dt / 60), fy(v)) for f, v in zip(t.FRAME, t.geodesic_soma_dist_um)], fill=colour, width=3 * S // 2, joint="curve")
    x = 1600
    for name, colour, ts in groups[::-1]:
        text = f"{name} ({len(ts)})"
        x -= int(g.textlength(text, font=font(17 * S)) / S)
        g.text((x * S, 130 * S), text, font=font(17 * S), fill=INK, anchor="lm")
        g.line(((x - 36) * S, 130 * S, (x - 8) * S, 130 * S), fill=colour, width=4 * S)
        x -= 60

    panels = [("number", "Number", "mitochondria per frame"), ("length_um", "Length", "µm, median"),
              ("moved_um_per_min", "Movement", "µm in one minute, median"), ("brightness_pct", "Image brightness", "% of the start (check)")]
    print(f"no. {args.number}: {movie}\n{n_t} frames, {minutes:.1f} min; {len(lines)} tracks, " + ", ".join(f"{n} {len(t)}" for n, _, t in groups))
    for n, _, ts in groups:
        for t in sorted(ts, key=lambda t: -abs(t.geodesic_soma_dist_um.iloc[-1] - t.geodesic_soma_dist_um.iloc[0]))[:4]:
            print(f"    {n}: {t.FRAME.iloc[0] * dt / 60:.1f}-{t.FRAME.iloc[-1] * dt / 60:.1f} min, "
                  f"{t.geodesic_soma_dist_um.iloc[0]:.1f} -> {t.geodesic_soma_dist_um.iloc[-1]:.1f} um")
    for i, (c, title, unit) in enumerate(panels):
        box = (40 + i * 400, 710, 40 + i * 400 + 360, 1030)
        y = per[c].dropna()
        if y.empty:
            axes(g, box, title, "not measurable at this frame interval", minutes, 1, "minutes")
            continue
        a, b = change(y)
        fx, fy = axes(g, box, title, unit, minutes, y.max(), "minutes")
        xs = per.minutes[y.index] + (lag / 120 if c == "moved_um_per_min" else 0)
        for u, v in zip(xs, y):
            g.ellipse((fx(u) - 2 * S, fy(v) - 2 * S, fx(u) + 2 * S, fy(v) + 2 * S), fill="#b9d5f5" if i < 3 else "#d0d0d0")
        smooth = y.rolling(max(3, len(y) // 12), center=True, min_periods=1).median()
        g.line([(fx(u), fy(v)) for u, v in zip(xs, smooth)], fill=BLUE if i < 3 else MUTED, width=2 * S)
        g.text((box[2] * S, (box[1] + 4) * S), f"change {100 * (b / a - 1):+.0f}%", font=font(17 * S), fill=INK, anchor="ra")
        spread = (y - smooth).abs().median() / y.median()
        print(f"  {title}: first third {a:.3f}, last third {b:.3f} ({100 * (b / a - 1):+.1f}%); frame-to-frame scatter {100 * spread:.1f}%; "
              f"rank correlation with brightness {y.corr(per.brightness_pct[y.index], 'spearman'):+.2f}")
    img.resize((1640, 1060), Image.LANCZOS).save(args.out_dir / f"time_series_{args.number}.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
