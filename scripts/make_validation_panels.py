#!/usr/bin/env python3
"""
make_validation_panels.py: image panels for checking a finished pipeline run by eye.

For every analysed movie of a run it writes three PNG sheets (OpenCV only; the mito4d venv has no matplotlib):
  segmentation/  first and last frame, brightest Z-slice (chosen from the image, never from the detections):
                 what ilastik sees | previous run's outlines (red, if --compare-work has the movie) |
                 this run's outlines (cyan) | probability map P(mito) with a white line at P = 0.5.
                 Percentages are of the CELL's area in that slice.
  tracks/        four time points, maximum projection through Z; one colour per track, so the same
                 mitochondrion should keep its colour from left to right. White = not in any track.
  events/        up to --events fissions and as many fusions, evenly spaced through the movie's event list
                 (not hand-picked). Two frames before to two frames after; top: image, bottom: outlines.
                 Yellow = the single (parent / fused) object, cyan and magenta = the two parts, grey = others.
and, for the whole run:
  START_HERE.md     gallery with the legend and the per-movie numbers (open it in the VS Code preview)
  visual_check.csv  one row per movie to fill in (never overwritten if it exists)

Run on a compute node, after the aggregate:
  python3 scripts/make_validation_panels.py --run-dir RUN_DIR --work-root SCRATCH_ROOT --out-dir OUT \
      [--compare-work OLD_SCRATCH_ROOT --compare-dashboard OLD_RUN/results/qc_dashboard.csv] [--movies SUBSTRING ...]
It only reads pipeline outputs; nothing is modified.
"""
import argparse
import csv
import json
import re
import sys
import traceback
from pathlib import Path

import cv2
import numpy as np
import tifffile
from skimage.segmentation import find_boundaries

FONT = cv2.FONT_HERSHEY_SIMPLEX
GAP = 6
DIM_GAMMA = 0.6             # tracks and events sheets: brightens dim mitochondria next to saturated ones
YELLOW, CYAN, MAGENTA, GREY, RED, WHITE = (0, 255, 255), (255, 255, 60), (255, 0, 255), (130, 130, 130), (60, 60, 255), (255, 255, 255)


def safe_name(movie_id):
    """File name without spaces or brackets (they break Markdown image links)."""
    return re.sub(r"[^A-Za-z0-9._+-]+", "_", movie_id)


def read_frame(path, t):
    """Frame t (ZYX) of a TZYX TIFF: memory-mapped if uncompressed, else only its pages, else the whole file."""
    try:
        return np.array(tifffile.memmap(path, mode="r")[t])
    except (ValueError, OSError):
        pass
    with tifffile.TiffFile(path) as tf:
        s = tf.series[0]
        shape = dict(zip(s.axes, s.shape))
        n_z = shape.get("Z", 1)
        if len(s.pages) == shape.get("T", shape.get("I", 1)) * n_z:
            return np.stack([s.pages[i].asarray() for i in range(t * n_z, (t + 1) * n_z)])
    return tifffile.imread(path)[t]


def read_csv(path):
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def titled(rgb, line1, line2="", width=None):
    """The image under a two-line dark title bar; padded on the right to `width`."""
    w = max(rgb.shape[1], width or 0)
    if rgb.shape[1] < w:
        rgb = np.hstack([rgb, np.zeros((rgb.shape[0], w - rgb.shape[1], 3), np.uint8)])
    head = np.full((40, w, 3), 32, np.uint8)
    cv2.putText(head, line1, (5, 16), FONT, 0.45, (240, 240, 240), 1, cv2.LINE_AA)
    cv2.putText(head, line2, (5, 33), FONT, 0.38, (180, 180, 180), 1, cv2.LINE_AA)
    return np.vstack([head, rgb])


def save_sheet(path, banner, rows):
    """Writes rows of tiles (lists of BGR arrays) as one PNG with a banner."""
    width = max(sum(x.shape[1] + GAP for x in r) + GAP for r in rows)
    top = np.zeros((30, width, 3), np.uint8)
    cv2.putText(top, banner[: max(20, width // 9)], (GAP, 20), FONT, 0.5, WHITE, 1, cv2.LINE_AA)
    parts = [top]
    for r in rows:
        line = np.zeros((max(x.shape[0] for x in r) + GAP, width, 3), np.uint8)
        x0 = GAP
        for x in r:
            line[GAP:GAP + x.shape[0], x0:x0 + x.shape[1]] = x
            x0 += x.shape[1] + GAP
        parts.append(line)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(path), np.vstack(parts)):
        raise RuntimeError(f"could not write {path}")


def stretch(img, gamma=1.0):
    """Grey 8-bit image, 0 to the 99.5th percentile of the non-zero pixels; gamma < 1 brightens the dim parts."""
    nz = img[img > 0]
    hi = float(np.percentile(nz, 99.5)) if nz.size else 1.0
    return (np.clip(img.astype(np.float32) / max(hi, 1.0), 0, 1) ** gamma * 255).astype(np.uint8)


def enlarge(a, size):
    """Nearest-neighbour resize that keeps label values exact."""
    ys = np.minimum((np.arange(size[1]) * a.shape[0] / size[1]).astype(int), a.shape[0] - 1)
    xs = np.minimum((np.arange(size[0]) * a.shape[1] / size[0]).astype(int), a.shape[1] - 1)
    return a[ys][:, xs]


def bounds(mask, pad):
    """Slices around the True pixels of a 2D mask (the whole image when there are none)."""
    ys, xs = np.nonzero(mask)
    if ys.size == 0:
        return slice(None), slice(None)
    return (slice(max(0, ys.min() - pad), ys.max() + pad + 1), slice(max(0, xs.min() - pad), xs.max() + pad + 1))


def colour_bar(h):
    ramp = cv2.applyColorMap(np.linspace(255, 0, h).astype(np.uint8)[:, None].repeat(16, 1), cv2.COLORMAP_MAGMA)
    s = np.zeros((h, 56, 3), np.uint8)
    s[:, 4:20] = ramp
    cv2.line(s, (2, h // 2), (24, h // 2), WHITE, 1)
    for text, y in (("1.0", 11), ("0.5", h // 2 + 4), ("0.0", h - 3)):
        cv2.putText(s, text, (26, y), FONT, 0.38, (240, 240, 240), 1, cv2.LINE_AA)
    return s


def track_colour(track_id):
    """A fixed bright colour per track; golden-angle steps keep neighbouring ids apart."""
    hue = int((track_id * 137.508) % 180)
    return tuple(int(v) for v in cv2.cvtColor(np.uint8([[[hue, 190, 255]]]), cv2.COLOR_HSV2BGR)[0, 0])


class MovieData:
    """Paths and small tables of one finished movie."""

    def __init__(self, work, compare_dir):
        self.id = work.name
        self.f = lambda suffix: work / f"{self.id}_{suffix}"
        self.prov = json.loads(self.f("provenance.json").read_text(encoding="utf-8"))
        self.n_t = len(read_csv(self.f("drift_shifts.csv")))
        self.dt = float(self.prov["calibration"].get("dt_s") or 0)
        self.cell = tifffile.imread(self.f("cell_mask.tif")) > 0
        old = compare_dir / f"{self.id}_mito_labels.tif" if compare_dir else None
        self.old_labels = old if old and old.exists() else None
        self.spots = {int(float(s["ID"])): s for s in read_csv(self.f("spots.csv"))}
        self.edges = read_csv(self.f("edges.csv"))
        self.events = read_csv(self.f("remodeling_events.csv"))

    def spot(self, i):
        s = self.spots[i]
        return int(float(s["FRAME"])), int(float(s["label_id"]))


def segmentation_sheet(m, out):
    rows, tile_w = [], 470
    for t in (0, m.n_t - 1):
        img, new = read_frame(m.f("mito_norm.tif"), t), read_frame(m.f("mito_labels.tif"), t)
        prob = np.squeeze(read_frame(m.f("Probabilities.tif"), t))
        prob = prob[..., 0] if prob.ndim == 4 else prob
        old = read_frame(m.old_labels, t) if m.old_labels else None
        if old is not None and old.shape != new.shape:
            old = None
        z = int(np.argmax(img.reshape(img.shape[0], -1).sum(1, dtype=np.float64)))
        sl = bounds((img[z] > 0) | m.cell[z], 4)
        layers = [img[z][sl], new[z][sl], prob[z][sl].astype(np.float32), m.cell[z][sl]] + ([old[z][sl]] if old is not None else [])
        if layers[0].shape[0] > 1.3 * layers[0].shape[1]:
            layers = [np.ascontiguousarray(a.T) for a in layers]
        im, lab, p, c = layers[:4]
        size = (tile_w, max(1, int(round(im.shape[0] * tile_w / im.shape[1]))))
        area = max(int(c.sum()), 1)
        base = cv2.cvtColor(enlarge(stretch(im), size), cv2.COLOR_GRAY2BGR)

        def outlined(labels, colour):
            r = base.copy()
            r[find_boundaries(enlarge(labels.astype(np.int32), size), mode="inner")] = colour
            return r

        def describe(labels):
            return (f"{len(np.unique(labels[labels > 0]))} objects in this slice",
                    f"cover {100.0 * ((labels > 0) & c).sum() / area:.1f}% of the cell's area in this slice")

        tiles = [titled(base, f"frame {t}, z {z}: what ilastik sees", "no detections drawn; contrast stretched")]
        if old is not None:
            n, cover = describe(layers[4])
            tiles.append(titled(outlined(layers[4], RED), f"previous run (v3): {n}", cover))
        n, cover = describe(lab)
        tiles.append(titled(outlined(lab, CYAN), f"this run (v4): {n}", cover))
        pm = cv2.applyColorMap((np.clip(enlarge(p, size), 0, 1) * 255).astype(np.uint8), cv2.COLORMAP_MAGMA)
        pm[find_boundaries(enlarge((p > 0.5).astype(np.uint8), size), mode="inner")] = WHITE
        pm = titled(pm, "probability map P(mito)", f"white line: P = 0.5 | {100.0 * ((p > 0.5) & c).sum() / area:.1f}% of the cell is above it")
        tiles.append(np.hstack([pm, np.vstack([np.full((40, 56, 3), 32, np.uint8), colour_bar(size[1])])]))
        rows.append(tiles)
    save_sheet(out, m.id, rows)


def track_sheet(m, out):
    track_of = {}
    for s in m.spots.values():
        tid = s.get("TRACK_ID", "")
        track_of[(int(float(s["FRAME"])), int(float(s["label_id"])))] = int(float(tid)) if tid not in ("", "-1", "None") else -1
    cell_xy = m.cell.any(0)
    sl = bounds(cell_xy, 4)
    h, w = cell_xy[sl].shape
    transpose = h > 1.3 * w
    tiles = []
    for t in sorted({0, (m.n_t - 1) // 3, 2 * (m.n_t - 1) // 3, m.n_t - 1}):
        img, lab = read_frame(m.f("mito_norm.tif"), t)[:, sl[0], sl[1]], read_frame(m.f("mito_labels.tif"), t)[:, sl[0], sl[1]]
        # 2D label map: at each pixel, the label of the brightest labelled voxel along Z
        best = np.argmax(np.where(lab > 0, img.astype(np.int64) + 1, 0), axis=0)
        lab2d = np.take_along_axis(lab, best[None], 0)[0].astype(np.int64)
        mip = img.max(0)
        if transpose:
            mip, lab2d = np.ascontiguousarray(mip.T), np.ascontiguousarray(lab2d.T)
        size = (700, max(1, int(round(mip.shape[0] * 700 / mip.shape[1]))))
        rgb = cv2.cvtColor(enlarge(stretch(mip, DIM_GAMMA), size), cv2.COLOR_GRAY2BGR)
        big = enlarge(lab2d, size)
        edge = find_boundaries(big, mode="inner")
        n_free = 0
        for i in np.unique(lab2d[lab2d > 0]):
            tid = track_of.get((t, int(i)), -1)
            n_free += tid < 0
            rgb[edge & (big == i)] = track_colour(tid) if tid >= 0 else WHITE
        tiles.append(titled(rgb, f"frame {t} ({t * m.dt:.0f} s): {len(np.unique(lab2d[lab2d > 0]))} objects visible from above",
                            f"one colour per track; white = not in a track ({n_free})"))
    save_sheet(out, m.id, [tiles[:2], tiles[2:]] if len(tiles) > 2 else [tiles])


def event_parts(m, event):
    """(frame of the parent side, {(frame, label): colour}, zyx-frame/label to centre on) of one event, or None."""
    src, tgt = int(float(event["source_spot_id"])), int(float(event["target_spot_id"]))
    if src not in m.spots or tgt not in m.spots:
        return None
    fission = event["event_type"] == "SPLIT_FISSION"
    key_col, other_col, hub = ("SPOT_SOURCE_ID", "SPOT_TARGET_ID", src) if fission else ("SPOT_TARGET_ID", "SPOT_SOURCE_ID", tgt)
    parts = {tgt if fission else src: CYAN}
    for e in m.edges:
        if int(float(e[key_col])) == hub and int(float(e[other_col])) not in parts and int(float(e[other_col])) in m.spots:
            parts[int(float(e[other_col]))] = MAGENTA
    colours = {m.spot(hub): YELLOW}
    colours.update({m.spot(i): col for i, col in parts.items()})
    return m.spot(src)[0], colours, m.spot(hub)


def event_sheet(m, out, n_each):
    rows = []
    half, px = 22, 190          # crop half-width in voxels; tile size in pixels
    for kind, name in (("SPLIT_FISSION", "FISSION (one becomes two)"), ("MERGE_FUSION", "FUSION (two become one)")):
        events = [e for e in m.events if e["event_type"] == kind]
        if not events:
            continue
        pick = sorted({int(round(i)) for i in np.linspace(0, len(events) - 1, min(n_each, len(events)))})
        for k in pick:
            info = event_parts(m, events[k])
            if info is None:
                continue
            t0, colours, (hub_t, hub_label) = info
            zs, ys, xs = np.nonzero(read_frame(m.f("mito_labels.tif"), hub_t) == hub_label)
            if zs.size == 0:
                continue
            zc, yc, xc = int(zs.mean()), int(ys.mean()), int(xs.mean())
            tiles, hi = [], None
            frames = [t for t in range(t0 - 1, t0 + 4) if 0 <= t < m.n_t]
            crops = []
            for t in frames:
                zsl = slice(max(0, min(zs.min(), zc - 2)), max(zs.max(), zc + 2) + 1)
                ysl, xsl = slice(max(0, yc - half), yc + half + 1), slice(max(0, xc - half), xc + half + 1)
                crops.append((t, read_frame(m.f("mito_norm.tif"), t)[zsl, ysl, xsl], read_frame(m.f("mito_labels.tif"), t)[zsl, ysl, xsl]))
            hi = max(1.0, float(np.percentile(np.concatenate([c[1].ravel() for c in crops]), 99.8)))
            for t, img, lab in crops:
                best = np.argmax(np.where(lab > 0, img.astype(np.int64) + 1, 0), axis=0)
                lab2d = np.take_along_axis(lab, best[None], 0)[0].astype(np.int64)
                grey = (np.clip(img.max(0) / hi, 0, 1) ** DIM_GAMMA * 255).astype(np.uint8)
                size = (px, max(1, int(round(px * grey.shape[0] / grey.shape[1]))))
                base = cv2.cvtColor(enlarge(grey, size), cv2.COLOR_GRAY2BGR)
                marked, big = base.copy(), enlarge(lab2d, size)
                edge = find_boundaries(big, mode="inner")
                for i in np.unique(lab2d[lab2d > 0]):
                    marked[edge & (big == i)] = colours.get((t, int(i)), GREY)
                when = "before" if t <= t0 else "after"
                tiles.append(titled(np.vstack([base, np.full((3, px, 3), 60, np.uint8), marked]), f"frame {t}", when))
            label = np.zeros((tiles[0].shape[0], 190, 3), np.uint8)
            for j, text in enumerate((name.split(" (")[0], "(" + name.split(" (")[1], f"event {k + 1} of {len(events)}",
                                      f"at {float(events[k]['time_s']):.0f} s", events[k].get("compartment", ""))):
                cv2.putText(label, text, (6, 24 + 20 * j), FONT, 0.48, WHITE, 1, cv2.LINE_AA)
            rows.append([label] + tiles)
    if not rows:
        return False
    save_sheet(out, m.id, rows)
    return True


def number(row, key):
    try:
        return float(row.get(key) or "nan")
    except ValueError:
        return float("nan")


def fmt(x, digits=0):
    return "-" if x != x else f"{x:.{digits}f}"


def write_gallery(out_dir, run_id, dashboard, old, done, new_movies):
    """START_HERE.md (new movies first, then largest change against the previous run) and visual_check.csv."""
    def ratio(r):
        o = old.get(r["movie_id"])
        a, b = number(r, "mean_objects_per_frame"), number(o, "mean_objects_per_frame") if o else float("nan")
        return a / b if b == b and b > 0 else float("nan")

    rows = [r for r in dashboard if r["movie_id"] in done]
    groups = [("New movies (not in the previous run)", [r for r in rows if r["movie_id"] in new_movies])]
    known = sorted((r for r in rows if r["movie_id"] not in new_movies), key=lambda r: -(ratio(r) if ratio(r) == ratio(r) else 0))
    groups += [("Where v4 differs most from v3 (more than twice as many objects)", [r for r in known if ratio(r) > 2]),
               ("All other movies", [r for r in known if not ratio(r) > 2])]
    failed = sorted(r["movie_id"] for r in dashboard if r["movie_id"] not in done and not r.get("excluded"))
    lines = [f"# Visual check of {run_id}", "",
             f"{len(rows)} movies. Write your verdicts in `visual_check.csv` (same order as this page).", "",
             "**How to read the pictures** (tracks and events: dim areas are brightened for display)", "",
             "- **Segmentation:** red outlines = v3, cyan = v4. Both percentages are of the cell's area in that slice. "
             "The probability map is v4's certainty that a pixel is mitochondrion (black 0, yellow 1); the pipeline keeps what is inside the white line.",
             "- **Tracks:** view from above, four time points. The same mitochondrion should keep its colour.",
             "- **Events:** a sample of fissions and fusions, evenly spaced through the list. Yellow = the single object, "
             "cyan and magenta = the two parts. Does the top row (image only) really show a split or a merge?", ""]
    if failed:
        lines += ["**No panels (stopped or failed):** " + ", ".join(failed), ""]
    check = []
    for title, members in groups:
        if not members:
            continue
        lines += [f"## {title} ({len(members)})", ""]
        for r in members:
            o = old.get(r["movie_id"], {})
            name = safe_name(r["movie_id"])
            lines += [f"### {len(check) + 1}. {r['movie_id']}", "",
                      f"{r.get('cohort', '')} | contrast {fmt(number(r, 'raw_mito_contrast_sigma'))} sigma | objects/frame "
                      f"{fmt(number(r, 'mean_objects_per_frame'))} (v3: {fmt(number(o, 'mean_objects_per_frame'))}) | tracks "
                      f"{fmt(number(r, 'total_tracks'))} (v3: {fmt(number(o, 'total_tracks'))}) | fissions {fmt(number(r, 'fission_events'))}, "
                      f"fusions {fmt(number(r, 'fusion_events'))} | edge check: {r.get('edge_flag') or 'ok'}", ""]
            for kind in ("segmentation", "tracks", "events"):
                if (out_dir / kind / f"{name}.png").exists():
                    lines += [f"![{kind}]({kind}/{name}.png)", ""]
            check.append({"number": len(check) + 1, "movie_id": r["movie_id"], "segmentation (good/too many/too few)": "",
                          "tracks (good/bad)": "", "events (real/not real/unsure)": "", "keep (y/n)": "", "notes": ""})
    (out_dir / "START_HERE.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    sheet = out_dir / "visual_check.csv"
    if check and not sheet.exists():
        with open(sheet, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(check[0]))
            w.writeheader()
            w.writerows(check)


def main():
    ap = argparse.ArgumentParser(description="Image panels for checking a finished pipeline run by eye.")
    ap.add_argument("--run-dir", required=True, type=Path, help="run folder with results/qc_dashboard.csv")
    ap.add_argument("--work-root", required=True, type=Path, help="the run's MITO_SCRATCH_ROOT (mito_norm and Probabilities kept)")
    ap.add_argument("--out-dir", required=True, type=Path)
    ap.add_argument("--compare-work", type=Path, default=None, help="MITO_SCRATCH_ROOT of the previous run (its *_mito_labels.tif)")
    ap.add_argument("--compare-dashboard", type=Path, default=None, help="qc_dashboard.csv of the previous run")
    ap.add_argument("--events", type=int, default=3, help="fissions and fusions shown per movie (default 3 of each)")
    ap.add_argument("--movies", nargs="*", default=None, help="only movies whose id contains one of these strings")
    args = ap.parse_args()

    dashboard = read_csv(args.run_dir / "results" / "qc_dashboard.csv")
    if not dashboard:
        sys.exit(f"[ERROR] no {args.run_dir}/results/qc_dashboard.csv: run the aggregate first")
    old = {r["movie_id"]: r for r in read_csv(args.compare_dashboard)} if args.compare_dashboard else {}
    args.out_dir.mkdir(parents=True, exist_ok=True)
    done, errors = set(), 0
    for r in dashboard:
        mid = r["movie_id"]
        if r.get("excluded") or (args.movies and not any(k in mid for k in args.movies)):
            continue
        cohort = Path(r["movie_path"]).parent.name
        work = args.work_root / cohort / mid
        if not (work / f"{mid}_stage5.done").exists():
            print(f"[SKIP] {mid}: Stage 5 not complete", flush=True)
            continue
        try:
            m = MovieData(work, args.compare_work / cohort / mid if args.compare_work else None)
            name = safe_name(mid) + ".png"
            segmentation_sheet(m, args.out_dir / "segmentation" / name)
            track_sheet(m, args.out_dir / "tracks" / name)
            has_events = event_sheet(m, args.out_dir / "events" / name, args.events)
            done.add(mid)
            print(f"[OK] {mid}: {m.n_t} frames, {len(m.events)} events{'' if has_events else ' (no event sheet)'}", flush=True)
        except Exception:                       # one bad movie must not stop the others; it is listed and counted
            errors += 1
            print(f"[ERROR] {mid}", flush=True)
            traceback.print_exc()
    write_gallery(args.out_dir, args.run_dir.name, dashboard, old, done, {i for i in done if old and i not in old})
    print(f"{len(done)} movie(s) drawn, {errors} error(s) -> {args.out_dir}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
