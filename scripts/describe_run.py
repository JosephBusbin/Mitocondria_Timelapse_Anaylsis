#!/usr/bin/env python3
"""
describe_run.py
Describes the mitochondria of one finished run: one value per recording for shape and movement over the whole
set, amount and position where one whole cell was outlined, and a small exploratory look at the PGC1a conditions.

Inputs
  --results     the run's results folder (qc_dashboard.csv, all_spots_profiled.csv, all_process_profiles.csv),
                aggregated with a manual review CSV (columns main_set and excluded)
  --conditions  config/movie_conditions.csv: group, day, outline, cell_body, same_cell, copy_of and note per movie.
                name_code (the "t1", "t2" part of the file name) is not used: its meaning is unknown, so animals
                are not counted, and some recordings may come from the same animal.
                copy_of: a processed copy of that recording, left out of every summary (each counts once).
                outline: what the Stage 3 cell outline holds (whole_cell, part_of_cell, several_cells, unclear).
                cell_body: the user's verdict on the detected cell body (right, too big, wrong; empty = not checked).
                same_cell: recordings with the same tag show one cell; per-cell measures average them first.
                note: "also green" marks movies whose other label is green too, so it may show as mitochondria.

Outputs (--out-dir)
  per_movie.csv      every analysed recording (and the copies, marked in copy_of) and its measures
  summary.csv        median, quartiles and range per measure, for the main set, all kept recordings, the
                     main-set recordings with a 1 um Z step (Z step affects volume, length and the dot share),
                     the main set without the "also green" movies, and the main set with steady alignment
  exploratory.csv    the same by PGC1a group (main set); medians and ranges only, the groups are too small to test
  whole_set.png, exploratory.png
  mitolandscape.png  where the mitochondria sit along each cell (cell_body = right)

Measures (fixed before any result was seen; then, also before, the first two and soma_distance_um were
restricted to outline = whole_cell, because they mean nothing for part of a cell or for several cells)
  objects_per_frame    segmented mitochondria per frame, averaged over the movie
  mito_volume_um3      total mitochondrial volume inside the cell mask, averaged over the movie
  volume_um3, length_um, dot_pct   size, length and share of small dots (< 1 um long); each track counts once
  soma_distance_um     distance from the cell body, measured inside the cell; each track counts once. This and the
                       next two only where cell_body = right
  in_body_pct          share of tracks inside the cell body
  away_pct             of the moving steps (below) that change the distance from the cell body by more than 0.6 um,
                       the share going away from it: 50 = no preferred direction. Steps that stay inside the cell body
                       are left out; empty with fewer than 20 steps.
  moved_um_per_min     XY distance between two positions of one track about 60 s apart (45-75 s): the same lag
                       for every movie, so different frame intervals can be compared. The frame's median shift
                       (leftover drift) is removed first. Empty when no frame gap falls within 45-75 s.
                       The figures show only recordings with steady alignment (alignment_jumps = 0): the others give
                       about twice the movement.
  alignment_jumps      frames whose drift correction is off by > 1 um in XY or > 1.5 um in Z from the median of the two
                       frames before and after
  moving_pct           share of those steps longer than 1.2 um (the pipeline's 0.02 um/s threshold)

Needs numpy, pandas and Pillow (compute node, mito4d environment).
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

LAG_S, LAG_RANGE_S, MOVING_UM = 60.0, (45.0, 75.0), 1.2
ALONG_UM, MIN_STEPS = 0.6, 20
JUMP_UM = (1.0, 1.5)  # XY, Z
MEASURES = [  # column, title, unit
    ("volume_um3", "Size of one mitochondrion", "µm³"),
    ("length_um", "Length of one mitochondrion", "µm"),
    ("dot_pct", "Small dots (under 1 µm long)", "% of mitochondria"),
    ("moved_um_per_min", "Distance moved in one minute", "µm"),
    ("moving_pct", "Moving (over 1.2 µm in a minute)", "% of one-minute steps"),
]
CELL_MEASURES = [  # only where the outline holds one whole cell
    ("objects_per_frame", "Mitochondria per cell", "objects per frame"),
    ("mito_volume_um3", "Total mitochondrial volume", "µm³ per cell"),
]
POSITION_MEASURES = [  # only where the detected cell body was confirmed by eye
    ("soma_distance_um", "Distance from the cell body", "µm"),
    ("in_body_pct", "Inside the cell body", "% of mitochondria"),
    ("away_pct", "Moving away from the cell body", "% of moving steps; 50 = no preference"),
]
GROUPS = [("pgc1a_knockdown", "PGC1a knockdown (H)"), ("control_mo", "its control (I)"),
          ("pgc1a_overexpression", "PGC1a overexpression"), ("control_oe", "its control (jeb009)")]
BLUE, ORANGE, INK, MUTED, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e4e4e4"


def steps(spots: pd.DataFrame, dt_s: float):
    """(one row per step of one track over about LAG_S: t, track, x, y, r, moving and the distances from the cell
    body d0, d1; lag in s), or (None, nan) when no frame gap fits LAG_RANGE_S."""
    lag = max(1, int(round(LAG_S / dt_s)))
    if not LAG_RANGE_S[0] <= lag * dt_s <= LAG_RANGE_S[1]:
        return None, np.nan
    a = spots[["TRACK_ID", "FRAME", "POSITION_X", "POSITION_Y", "geodesic_soma_dist_um"]]
    if a.duplicated(["TRACK_ID", "FRAME"]).any():
        raise SystemExit("[ERROR] a track has two objects in one frame: run Stage 5 with splitting and merging off")
    m = a.merge(a.assign(FRAME=a.FRAME - lag), on=["TRACK_ID", "FRAME"], suffixes=("", "_later"))
    if m.empty:
        return None, np.nan
    d = pd.DataFrame({"t": m.FRAME, "track": m.TRACK_ID, "x": m.POSITION_X_later - m.POSITION_X,
                      "y": m.POSITION_Y_later - m.POSITION_Y, "d0": m.geodesic_soma_dist_um, "d1": m.geodesic_soma_dist_um_later})
    many = d.groupby("t").x.transform("size") >= 5
    for c in ("x", "y"):
        d[c] -= d.groupby("t")[c].transform("median").where(many, 0.0)
    d["r"] = np.hypot(d.x, d.y)
    d["moving"] = d.r > MOVING_UM
    return d, lag * dt_s


def alignment_jumps(path: Path) -> int:
    """Frames whose drift correction stands out from its four neighbours (Stage 3's <movie>_drift_shifts.csv)."""
    d = pd.read_csv(path)[["dx_um", "dy_um", "dz_um"]].to_numpy()
    n = len(d)
    off = [d[i] - np.median([d[j] for j in (i - 2, i - 1, i + 1, i + 2) if 0 <= j < n], axis=0) for i in range(n)]
    return int(sum(np.hypot(x, y) > JUMP_UM[0] or abs(z) > JUMP_UM[1] for x, y, z in off))


def movement(spots: pd.DataFrame, dt_s: float):
    """(median distance moved, % moving, lag in s, % of moving steps going away from the cell body) of one movie."""
    d, lag = steps(spots, dt_s)
    if d is None:
        return np.nan, np.nan, np.nan, np.nan
    per_track = d.groupby("track")[["r", "moving"]].mean()
    change = (d.d1 - d.d0)[d.moving & ((d.d0 > 0) | (d.d1 > 0))]
    away, toward = (change > ALONG_UM).sum(), (change < -ALONG_UM).sum()
    away_pct = 100 * away / (away + toward) if away + toward >= MIN_STEPS else np.nan
    return per_track.r.median(), 100 * per_track.moving.mean(), lag, away_pct


def per_movie(results: Path, conditions: Path):
    """(one row per analysed movie, {movie_id: distance from the cell body of each of its tracks})"""
    dash = pd.read_csv(results / "qc_dashboard.csv", keep_default_na=False)
    if "main_set" not in dash:
        raise SystemExit("[ERROR] qc_dashboard.csv has no main_set column: aggregate with the manual review CSV")
    cond = pd.read_csv(conditions, keep_default_na=False, dtype=str).set_index("movie_id")
    kept = dash[(dash.excluded == "") & (dash.main_set != "") & (dash.stage5_done != "")]
    missing = sorted(set(kept.movie_id) - set(cond.index))
    if missing:
        raise SystemExit(f"[ERROR] no row in {conditions} for: {missing}")
    cols = ["movie_id", "TRACK_ID", "FRAME", "POSITION_X", "POSITION_Y", "volume_um3", "branch_length_um",
            "geodesic_soma_dist_um", "morphology_class"]
    spots = dict(list(pd.read_csv(results / "all_spots_profiled.csv", usecols=cols).groupby("movie_id")))
    profile = pd.read_csv(results / "all_process_profiles.csv").groupby("movie_id").mean_mito_volume_um3.sum()
    rows, places = [], {}
    for r in kept.itertuples():
        c = cond.loc[r.movie_id]
        s = spots[r.movie_id]
        s = s.assign(dot=s.morphology_class == "punctus")
        t = s.groupby("TRACK_ID").agg(v=("volume_um3", "median"), l=("branch_length_um", "median"),
                                      d=("geodesic_soma_dist_um", "median"), dot=("dot", "mean"))
        dt, dz = (float(p[2:]) for p in r.protocol.split("_")[:2])
        moved, moving, lag, away = movement(s, dt)
        rows.append({"movie_id": r.movie_id, "number": c["number"], "group": c["group"],
                     "day": c["day"], "outline": c["outline"], "cell_body": c["cell_body"], "same_cell": c["same_cell"], "copy_of": c["copy_of"], "also_green": "y" if "also green" in c["note"] else "",
                     "main_set": r.main_set, "frame_interval_s": dt, "z_step_um": dz,
                     "frames": r.size_t, "tracks": len(t), "objects_per_frame": float(r.mean_objects_per_frame),
                     "mito_volume_um3": profile[r.movie_id], "volume_um3": t.v.median(), "length_um": t.l.median(),
                     "dot_pct": 100 * t["dot"].mean(), "soma_distance_um": t.d.median(), "moved_um_per_min": moved,
                     "moving_pct": moving, "movement_lag_s": lag, "in_body_pct": 100 * (t.d <= 0).mean(), "away_pct": away,
                     "alignment_jumps": alignment_jumps(Path(r.final_dir) / f"{r.movie_id}_drift_shifts.csv")})
        places[r.movie_id] = t.d.dropna().to_numpy()
    return pd.DataFrame(rows), places


def one_per_cell(df: pd.DataFrame) -> pd.DataFrame:
    """One row per cell: recordings of the same cell are averaged."""
    cols = [m for m, _, _ in MEASURES + CELL_MEASURES + POSITION_MEASURES]
    return df[cols].groupby(df.same_cell.where(df.same_cell != "", df.movie_id)).mean()


def summarise(df: pd.DataFrame, label: str, measures=MEASURES) -> list:
    out = []
    for m, title, unit in measures:
        x = df[m].dropna()
        q = x.quantile([0, .25, .5, .75, 1]).round(3).tolist() if len(x) else [np.nan] * 5
        out.append(dict(zip(["set", "measure", "unit", "recordings", "min", "q1", "median", "q3", "max"],
                            [label, m, unit, len(x), *q])))
    return out


# ------------------------------------------------------------------ figures

def font(size, bold=False):
    for d in ("/usr/share/fonts/dejavu-sans-fonts", "/usr/share/fonts/dejavu", "/usr/share/fonts/truetype/dejavu"):
        p = Path(d) / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default(size)


def ticks(hi):
    step = 10 ** np.floor(np.log10(hi)) if hi > 0 else 1
    step = next(s for s in (step / 5, step / 2, step, step * 2) if hi / s <= 5)
    return np.arange(0, hi + step * 0.999, step)


def swarm(values, scale, radius):
    """Vertical offsets that keep dots from overlapping (nearest free slot above/below the line)."""
    placed = []
    for v in sorted(values):
        x = v * scale
        for k in range(200):
            y = (k + 1) // 2 * (1 if k % 2 else -1) * radius
            if all((x - a) ** 2 + (y - b) ** 2 >= (2 * radius) ** 2 for a, b in placed):
                break
        placed.append((x, y))
    return placed


def panel(draw, box, title, unit, rows):
    """One measure: rows = [(label, values, colour)], zero-based axis, every recording a dot, bar = median."""
    x0, y0, x1, y1 = box
    draw.text((x0, y0), title, font=font(26, True), fill=INK)
    draw.text((x0, y0 + 34), unit, font=font(20), fill=MUTED)
    vals = [v for _, vs, _ in rows for v in vs]
    tk = ticks(max(vals) if vals else 1)
    left = x0 + (290 if rows[0][0] else 10)
    scale = (x1 - left - 20) / tk[-1]
    top, bottom = y0 + 74, y1 - 34
    for v in tk:
        x = left + v * scale
        draw.line((x, top, x, bottom), fill=GRID, width=2)
        draw.text((x, bottom + 6), f"{v:g}" if v < 1 else f"{v:,.4g}", font=font(18), fill=MUTED, anchor="ma")
    h = (bottom - top) / len(rows)
    # the largest dots (4-8 px radius) whose stacks fit the row in every row
    radius = next((q for q in range(8, 4, -1) if all(abs(y) <= h / 2 - q for _, vs, _ in rows for _, y in swarm(vs, scale, q))), 4)
    for i, (label, vs, colour) in enumerate(rows):
        cy = top + h * (i + 0.5)
        if label:
            draw.text((x0, cy), f"{label}, n={len(vs)}", font=font(19), fill=INK, anchor="lm")
        if not vs:
            draw.text((left + 10, cy), "no comparable recordings", font=font(18), fill=MUTED, anchor="lm")
            continue
        for x, y in swarm(vs, scale, radius):
            x, y = left + x, cy + float(np.clip(y, -h / 2 + radius, h / 2 - radius))
            draw.ellipse((x - radius - 1, y - radius - 1, x + radius + 1, y + radius + 1), fill="#ffffff")
            draw.ellipse((x - radius + 1, y - radius + 1, x + radius - 1, y + radius - 1), fill=colour)
        m, half = left + float(np.median(vs)) * scale, min(h / 2 - 3, 46)
        draw.line((m, cy - half, m, cy + half), fill=INK, width=4)


def figure(path, heading, sub, panels, ncol, size):
    w, h = size
    n = (len(panels) + ncol - 1) // ncol
    img = Image.new("RGB", (w * ncol + 60, h * n + 120), "#ffffff")
    d = ImageDraw.Draw(img)
    d.text((40, 24), heading, font=font(34, True), fill=INK)
    d.text((40, 70), sub, font=font(21), fill=MUTED)
    for i, (title, unit, rows) in enumerate(panels):
        x, y = 40 + (i % ncol) * w, 120 + (i // ncol) * h
        panel(d, (x, y, x + w - 50, y + h - 30), title, unit, rows)
    img.save(path)


def landscape_figure(path, cells):
    """Where the mitochondria sit: one row per cell, bars = share of its mitochondria per 5 um from the cell body."""
    bin_um, row_h, left, right, top = 5.0, 62, 330, 1500, 190
    reach = max(d.max() for _, d in cells)
    tk = ticks(reach)
    scale = (right - left) / tk[-1]
    img = Image.new("RGB", (1560, top + row_h * len(cells) + 60), "#ffffff")
    g = ImageDraw.Draw(img)
    g.text((40, 24), "Where mitochondria sit along the cell", font=font(34, True), fill=INK)
    g.text((40, 70), f"{len(cells)} cells. Bars: share of the cell's mitochondria in each 5 µm outside the cell body; grey line: to the farthest one.",
           font=font(20), fill=MUTED)
    g.text((40, top - 46), "In the cell body", font=font(19, True), fill=INK)
    g.text((left, top - 46), "Distance from the cell body (µm)", font=font(19, True), fill=INK)
    base = top + row_h * len(cells)
    for v in tk:
        g.line((left + v * scale, top - 12, left + v * scale, base), fill=GRID, width=2)
        g.text((left + v * scale, base + 8), f"{v:g}", font=font(18), fill=MUTED, anchor="ma")
    shares = [np.histogram(d[d > 0], np.arange(0, tk[-1] + bin_um, bin_um))[0] / len(d) for _, d in cells]
    tall = max(h.max() for h in shares)
    for i, ((name, d), h) in enumerate(zip(cells, shares)):
        y = top + row_h * (i + 1) - 8
        g.text((40, y - 22), f"{100 * (d <= 0).mean():.0f}%", font=font(20, True), fill=INK)
        g.text((120, y - 21), name, font=font(17), fill=MUTED)
        g.line((left, y, left + d.max() * scale, y), fill="#b4b4b4", width=2)
        for k in np.nonzero(h)[0]:
            x = left + k * bin_um * scale
            g.rectangle((x + 1, y - max(2, h[k] / tall * (row_h - 16)), x + bin_um * scale - 1, y), fill=BLUE)
    img.save(path)


def main() -> int:
    ap = argparse.ArgumentParser(description="Describe the mitochondria of one finished run.")
    ap.add_argument("--results", required=True, type=Path)
    ap.add_argument("--conditions", type=Path, default=Path(__file__).resolve().parent.parent / "config/movie_conditions.csv")
    ap.add_argument("--out-dir", required=True, type=Path)
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    df, places = per_movie(args.results, args.conditions)
    df.round(4).to_csv(args.out_dir / "per_movie.csv", index=False)
    df = df[df.copy_of == ""]
    main_set = df[df.main_set == "y"]
    whole = main_set[main_set.outline == "whole_cell"]
    placed = whole[whole.cell_body == "right"]
    cells, placed_cells = one_per_cell(whole), one_per_cell(placed)
    summary = summarise(main_set, "main set") + summarise(df, "all kept") + \
        summarise(main_set[main_set.z_step_um == 1.0], "main set, 1 um Z step") + \
        summarise(main_set[main_set.also_green == ""], "main set, without the also-green movies") + \
        summarise(main_set[main_set.alignment_jumps == 0], "main set, steady alignment") + \
        summarise(cells, "whole cells (one value per cell)", MEASURES + CELL_MEASURES) + \
        summarise(placed_cells, "whole cells, cell body confirmed (one value per cell)", POSITION_MEASURES)
    pd.DataFrame(summary).to_csv(args.out_dir / "summary.csv", index=False)
    expl = [row for g, name in GROUPS for row in summarise(main_set[main_set.group == g], name)]
    pd.DataFrame(expl).to_csv(args.out_dir / "exploratory.csv", index=False)

    n = len(main_set)
    steady = main_set[main_set.alignment_jumps == 0]
    moving = ("moved_um_per_min", "moving_pct")
    blank = [(t, u + (f" ({steady[m].notna().sum()} recordings with steady alignment)" if m in moving else ""),
              [("", (steady if m in moving else main_set)[m].dropna().tolist(), BLUE)]) for m, t, u in MEASURES]
    cell = [(t, u + f" ({x[m].notna().sum()} whole cells)", [("", x[m].dropna().tolist(), BLUE)])
            for x, ms in ((cells, CELL_MEASURES), (placed_cells, POSITION_MEASURES)) for m, t, u in ms]
    figure(args.out_dir / "whole_set.png", "Mitochondria in the whole set",
           f"Each dot is one recording ({n} recordings) or, where it says so, one cell. Black bar: median.", blank + cell, 2, (760, 270))
    tag = placed.same_cell.where(placed.same_cell != "", placed.movie_id)
    rows = [("no. " + ", ".join(q.number.astype(str)), np.concatenate([places[m] for m in q.movie_id])) for _, q in placed.groupby(tag)]
    landscape_figure(args.out_dir / "mitolandscape.png", sorted(rows, key=lambda c: c[1].max()))
    small = [x for x in MEASURES if x[0] in ("volume_um3", "length_um", "moved_um_per_min")]
    figure(args.out_dir / "exploratory.png", "Exploratory: PGC1a",
           "Each dot is one recording. Black bar: median. Too few recordings to draw conclusions.",
           [(t, u + (" (recordings with steady alignment)" if m in moving else ""),
             [(name, x.loc[x.group == g, m].dropna().tolist(), BLUE if i % 2 else ORANGE) for i, (g, name) in enumerate(GROUPS)])
            for m, t, u in small for x in [steady if m in moving else main_set]], 1, (1050, 360))
    print(f"{len(df)} recordings kept, {n} in the main set -> {args.out_dir}")
    print(pd.DataFrame(summary).to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
