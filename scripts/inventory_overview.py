#!/usr/bin/env python3
"""
inventory_overview.py
Summarises a merged scan inventory (sld_4d_inventory.csv + sld_health_audit.csv) into the
"what is actually in the archive" tables used to plan canary / main runs. Stdlib only, read-only.

Acquisition classes (per series; '.Project Maximum Z' companion series are excluded):
  4D_2ch    Z >= min_z, T >= min_t, C >= 2   -> what Stages 3-5 process today
  4D_1ch    Z >= min_z, T >= min_t, C == 1   -> mito-only time-lapse (no cell-fill channel)
  4D_shortT Z >= min_z, 2 <= T < min_t        -> short time-lapse
  2D_TL     Z == 1, T >= min_t               -> single-plane time-lapse
  3D_static Z >= min_z, T == 1               -> snapshot z-stack (longitudinal day series)
  other     everything else (thin Z, 2D snapshots, ...)
Duplicate detection: the same series (name, X, Y, Z, T, C, dt) stored in several .sld files
(compiled copies, figure backups, "Cells arranged in SLD folders").

Outputs (in --out-dir):
  overview_classes.csv       class x channels: series, unique series, files, GB
  overview_cohorts.csv       cohort folder x class: unique series and GB
  overview_timelapses.csv    every unique time-lapse series (T >= 2) with calibration/channels/construct
  overview_health.csv        file health status counts
  overview_summary.json      headline numbers
Usage:
  python3 scripts/inventory_overview.py <merged_dir> --out-dir <dir> [--min-z 15] [--min-t 10]
"""
import argparse
import collections
import csv
import json
import sys
from pathlib import Path
from typing import Dict, List, Tuple


def acq_class(z: int, t: int, c: int, min_z: int, min_t: int) -> str:
    """Acquisition class of one series (see module docstring)."""
    if z >= min_z and t >= min_t:
        return "4D_2ch" if c >= 2 else "4D_1ch"
    if z >= min_z and 2 <= t < min_t:
        return "4D_shortT"
    if z == 1 and t >= min_t:
        return "2D_TL"
    if z >= min_z and t == 1:
        return "3D_static"
    return "other"


def series_key(r: Dict[str, str]) -> Tuple[str, ...]:
    """Identity of a series across copies of the same acquisition."""
    return tuple(r[k] for k in ("series_name", "size_x", "size_y", "size_z", "size_t", "size_c", "time_interval_s"))


def cohort_of(sld_path: str, source_root: str) -> str:
    """Top two folder levels below the archive root (e.g. '_SLD DATA FOLDERs_/2020Spring')."""
    rel = sld_path[len(source_root):].lstrip("/") if source_root and sld_path.startswith(source_root) else sld_path
    parts = Path(rel).parts[:-1]
    return "/".join(parts[:2]) if parts else "(root)"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("merged_dir", type=Path, help="scan/merged directory (sld_4d_inventory.csv, sld_health_audit.csv)")
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--min-z", type=int, default=15)
    ap.add_argument("--min-t", type=int, default=10)
    ap.add_argument("--source-root", default="", help="archive root to strip from paths (default: common prefix)")
    args = ap.parse_args()

    inv_path = args.merged_dir / "sld_4d_inventory.csv"
    if not inv_path.exists():
        print(f"[ERROR] {inv_path} not found", file=sys.stderr)
        return 1
    rows = [r for r in csv.DictReader(open(inv_path, newline="", encoding="utf-8"))
            if ".Project Maximum" not in r["series_name"] and ".Project Max" not in r["series_name"]]
    root = args.source_root
    if not root and rows:
        import os.path
        root = os.path.commonpath([r["sld_path"] for r in rows])
    args.out_dir.mkdir(parents=True, exist_ok=True)

    for r in rows:
        r["_class"] = acq_class(int(r["size_z"]), int(r["size_t"]), int(r["size_c"]), args.min_z, args.min_t)
        r["_cohort"] = cohort_of(r["sld_path"], root)
        r["_gb"] = float(r["estimated_uncompressed_gb"] or 0)

    # 1. classes x channel count
    by_cls: Dict[Tuple[str, str], List[Dict[str, str]]] = collections.defaultdict(list)
    for r in rows:
        by_cls[(r["_class"], r["size_c"])].append(r)
    with open(args.out_dir / "overview_classes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["class", "channels", "series", "unique_series", "files", "gb_uncompressed", "unique_gb"])
        for (cls, c), sel in sorted(by_cls.items()):
            uniq: Dict[Tuple[str, ...], float] = {}
            for r in sel:
                uniq.setdefault(series_key(r), r["_gb"])
            w.writerow([cls, c, len(sel), len(uniq), len({r["sld_path"] for r in sel}),
                        round(sum(r["_gb"] for r in sel), 1), round(sum(uniq.values()), 1)])

    # 2. cohorts x class (unique series)
    coh: Dict[Tuple[str, str], Dict[Tuple[str, ...], float]] = collections.defaultdict(dict)
    for r in rows:
        coh[(r["_cohort"], r["_class"])].setdefault(series_key(r), r["_gb"])
    with open(args.out_dir / "overview_cohorts.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["cohort", "class", "unique_series", "unique_gb"])
        for (c, cls), u in sorted(coh.items()):
            w.writerow([c, cls, len(u), round(sum(u.values()), 1)])

    # 3. unique time-lapses (first copy found; copies listed)
    tl: Dict[Tuple[str, ...], List[Dict[str, str]]] = collections.defaultdict(list)
    for r in rows:
        if int(r["size_t"]) >= 2:
            tl[series_key(r)].append(r)
    cols = ["class", "series_name", "size_x", "size_y", "size_z", "size_t", "size_c", "time_interval_s",
            "phys_size_x_um", "phys_size_z_um", "channel_names", "channel_roles_guess",
            "channel_assignment_confidence", "mito_label", "mito_fp", "mito_color", "cohort",
            "sld_path", "series_index", "n_copies", "gb_uncompressed", "extracted_ometiff_relpath"]
    with open(args.out_dir / "overview_timelapses.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for k, copies in sorted(tl.items(), key=lambda kv: (kv[1][0]["_class"], kv[1][0]["_cohort"], kv[0])):
            r = sorted(copies, key=lambda x: x["sld_path"])[0]
            w.writerow([r["_class"], r["series_name"], r["size_x"], r["size_y"], r["size_z"], r["size_t"], r["size_c"],
                        r["time_interval_s"], r["phys_size_x_um"], r["phys_size_z_um"], r.get("channel_names", ""),
                        r.get("channel_roles_guess", ""), r.get("channel_assignment_confidence", ""),
                        r.get("mito_label", ""), r.get("mito_fp", ""), r.get("mito_color", ""), r["_cohort"],
                        r["sld_path"], r["series_index"], len(copies), round(r["_gb"], 2),
                        r["extracted_ometiff_relpath"]])

    # 4. health
    health_path = args.merged_dir / "sld_health_audit.csv"
    health = collections.Counter()
    if health_path.exists():
        health = collections.Counter(r["status"] for r in csv.DictReader(open(health_path, newline="", encoding="utf-8")))
    with open(args.out_dir / "overview_health.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["status", "files"])
        for k, v in health.most_common():
            w.writerow([k, v])

    def uniq_count(cls: str) -> int:
        return len({series_key(r) for r in rows if r["_class"] == cls})

    dts = sorted(float(r["time_interval_s"]) for r in rows
                 if r["_class"] in ("4D_2ch", "4D_1ch") and r["time_interval_s"] not in ("", None))
    summary = {
        "source_root": root,
        "files": len({r["sld_path"] for r in rows}),
        "series_excl_projections": len(rows),
        "unique_series": len({series_key(r) for r in rows}),
        "unique_by_class": {c: uniq_count(c) for c in ("4D_2ch", "4D_1ch", "4D_shortT", "2D_TL", "3D_static", "other")},
        "dt_s_4d": {"min": dts[0], "median": dts[len(dts) // 2], "max": dts[-1]} if dts else {},
        "health": dict(health),
        "min_z": args.min_z,
        "min_t": args.min_t,
    }
    (args.out_dir / "overview_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
