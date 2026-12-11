#!/usr/bin/env python3
"""Build an ilastik Pixel-Classification training sample from a finished run.

For each selected movie this script
  1. re-runs Stage 3 (preprocess_4d_stack.py) into an ISOLATED work dir, so the
     run's own work dirs, outputs and .done markers are never touched
     (the production Slurm wrapper deletes *_mito_norm.tif after Stage 4);
  2. cuts a few timepoints (default: first / middle / last) out of
     <movie>_mito_norm.tif -> <out-dir>/<movie>_mito_norm_t<a>-<b>-<c>.tif
     (ImageJ hyperstack TZYX, calibration kept: this is what ilastik is trained on,
     see manuals/ilastik_training_protocol.md);
  3. writes <out-dir>/training_manifest.csv with the selection reason, the
     run's QC/segmentation numbers for that movie (what v3 did), frames, shape,
     voxel size and sha256 of every training stack.

Run it on a compute node (it needs the mito4d venv and Stage 3 can use tens of GB):
  srun -A <account> -p batch -c 4 --mem=64G -t 04:00:00 bash -c \
    'source $MITO_TOOLS_DIR/activate_mito4d.sh && python3 scripts/make_ilastik_training_sample.py ...'

The selection file is a CSV with columns: movie_id,reason  (lines starting with # ignored).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
from tiff_io import read_tiff, write_tiff  # noqa: E402

DASH_COLS = ["cohort", "protocol", "size_t", "stage3_qc_status", "raw_mito_contrast_sigma",
             "estimated_snr", "cell_mask_source", "channel_mito", "n_cell_components",
             "mean_objects_per_frame", "total_tracks"]


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def pick_frames(n_t: int, mode: str) -> list[int]:
    if mode == "early-mid-late":
        idx = [0, n_t // 2, n_t - 1]
    else:  # explicit comma list, clipped to range
        idx = [min(max(int(x), 0), n_t - 1) for x in mode.split(",")]
    return sorted(set(idx))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True, type=Path, help="pipeline config used by the run")
    ap.add_argument("--dashboard", required=True, type=Path, help="<run>/results/qc_dashboard.csv")
    ap.add_argument("--selection", required=True, type=Path, help="CSV movie_id,reason")
    ap.add_argument("--work-root", required=True, type=Path, help="isolated Stage 3 work root")
    ap.add_argument("--out-dir", required=True, type=Path)
    ap.add_argument("--frames", default="early-mid-late", help="'early-mid-late' or e.g. '0,5,10'")
    a = ap.parse_args(argv)

    dash = {r["movie_id"]: r for r in csv.DictReader(open(a.dashboard))}
    sel = []
    for line in open(a.selection):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        row = next(csv.reader([line]))
        if row[0] == "movie_id":
            continue
        sel.append((row[0].strip(), row[1].strip() if len(row) > 1 else ""))
    missing = [m for m, _ in sel if m not in dash]
    if missing:
        print("[ERROR] not in dashboard:", *missing, sep="\n  ", file=sys.stderr)
        return 2

    a.out_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for movie_id, reason in sel:
        d = dash[movie_id]
        movie_path = Path(d["movie_path"])
        work = a.work_root / movie_id
        work.mkdir(parents=True, exist_ok=True)
        stem = movie_path.name.replace(".ome.tif", "").replace(".tif", "")
        norm = work / f"{stem}_mito_norm.tif"
        t0 = time.time()
        if not norm.exists():
            print(f"[{movie_id}] Stage 3 -> {work}", flush=True)
            rc = subprocess.call([sys.executable, str(SCRIPT_DIR / "preprocess_4d_stack.py"),
                                  "--config", str(a.config), "--input", str(movie_path),
                                  "--work-dir", str(work)])
            if rc != 0 or not norm.exists():
                print(f"[{movie_id}] Stage 3 failed (rc={rc}); skipped", flush=True)
                rows.append({"movie_id": movie_id, "reason": reason, "status": f"stage3_rc{rc}"})
                continue
        arr, meta = read_tiff(norm, axes="TZYX")
        idx = pick_frames(arr.shape[0], a.frames)
        sub = np.ascontiguousarray(arr[idx])
        out = a.out_dir / f"{movie_id}_mito_norm_t{'-'.join(map(str, idx))}.tif"
        write_tiff(out, sub, metadata={k: v for k, v in meta.items() if k != "axes"}, axes="TZYX")
        prov = {}
        if d.get("final_dir"):
            pj = sorted(Path(d["final_dir"]).glob("*_provenance.json"))
            if pj:
                prov = json.load(open(pj[0]))
        row = {"movie_id": movie_id, "reason": reason, "status": "ok",
               "training_stack": out.name, "frames": ";".join(map(str, idx)),
               "n_t_movie": arr.shape[0], "shape_tzyx": "x".join(map(str, sub.shape)),
               "dtype": str(sub.dtype), "size_mb": round(out.stat().st_size / 1e6, 1),
               "phys_x_um": meta.get("dx_um") or meta.get("PhysicalSizeX") or "",
               "phys_z_um": meta.get("dz_um") or meta.get("PhysicalSizeZ") or "",
               "v3_foreground_fraction_of_cell": prov.get("stage4a_foreground_fraction_of_cell", ""),
               "stage3_elapsed_s": round(time.time() - t0, 1),
               "sha256": sha256(out)}
        row.update({f"run_{k}": d.get(k, "") for k in DASH_COLS})
        rows.append(row)
        print(f"[{movie_id}] wrote {out.name} {row['shape_tzyx']} {row['size_mb']} MB", flush=True)
        del arr, sub

    keys = []
    for r in rows:
        keys += [k for k in r if k not in keys]
    with open(a.out_dir / "training_manifest.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    ok = sum(r["status"] == "ok" for r in rows)
    print(f"done: {ok}/{len(rows)} training stacks in {a.out_dir}")
    return 0 if ok == len(rows) else 1


if __name__ == "__main__":
    sys.exit(main())
