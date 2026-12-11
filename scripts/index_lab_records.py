#!/usr/bin/env python3
"""Index the lab-PC record files (logs/notes/tables) collected from the F: drive.

Read-only over the records directory, the image archive and the scan inventory.
Stdlib only, so it runs on dev or a compute node without the pipeline venv.

What it does
------------
1. Classifies every record file (SlideBook TIFF-export log, ImageJ/TrackMate log,
   mask statistics, free-text note, manuscript/document, spreadsheet/table,
   Office lock file, pipeline record, ...).
2. Parses SlideBook export logs ("Export Date-Time: ..." header): capture date,
   Z/T/C, microns per pixel, z-step, channel laser lines, average time-lapse
   interval (or one derived from the per-plane elapsed times).
3. Links each export log to inventory series by name (the export file stem with
   the "_XY..._Z.._T.._C.." / "_C<n>" suffix removed == SlideBook series name),
   then compares dt, pixel size, z-step, Z/T/C and channel lines with the
   image metadata and flags disagreements.
4. Links every record (incl. free-text notes) to the .sld files in the same
   archive folder (or the nearest ancestor folder that holds .sld files).

Outputs (in --out-dir)
----------------------
  lab_records_index.csv        one row per record file (kind, size, linked slds, snippet)
  slidebook_export_logs.csv    parsed export-log fields + match + comparison flags
  lab_notes.csv                human-written notes (full text, <= 4 kB)
  lab_records_summary.json     counts and headline comparison numbers

Example
-------
  python3 scripts/index_lab_records.py \
      --records-dir /sciclone/scr10/<lab_group>/bestman_lab_data/manifests/lab_records_2026-12-02 \
      --archive-dir /sciclone/scr10/<lab_group>/bestman_lab_data/archive \
      --inventory   <run>/scan/merged/sld_4d_inventory.csv \
      --out-dir     /sciclone/scr10/<lab_group>/bestman_lab_data/manifests/lab_records_index_2026-12-02
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

EXPORT_SUFFIX_RES = [
    re.compile(r"_XY\d+_Z\d+_T\d+_C\d+$"),  # per-plane tiff export
    re.compile(r"_Z\d+_T\d+_C\d+$"),
    re.compile(r"_C\d+$"),                   # per-channel stack export
    re.compile(r"_timelapse$", re.I),
]
DOC_EXT = {".docx", ".doc", ".rtf"}
TABLE_EXT = {".csv", ".xlsx", ".xls"}
NOTE_MAX_BYTES = 4096
# relative tolerance for numeric comparisons
DT_TOL = 0.05
PX_TOL = 0.01
ZSTEP_TOL = 0.02


def norm(s: str) -> str:
    """Case/punctuation-insensitive key: lowercase alphanumerics only."""
    return re.sub(r"[^a-z0-9]", "", s.lower())


def read_text(p: Path, limit: int | None = None) -> str:
    with open(p, "rb") as fh:
        raw = fh.read() if limit is None else fh.read(limit)
    for enc in ("utf-8-sig", "utf-16") if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else ("utf-8-sig", "cp1252"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("latin-1", errors="replace")


def export_stem(filename: str) -> str:
    stem = filename[:-4] if filename.lower().endswith(".log") else filename
    for rx in EXPORT_SUFFIX_RES:
        stem = rx.sub("", stem)
    return stem.strip()


def parse_dt(s: str) -> str:
    s = s.strip()
    for fmt in ("%m/%d/%Y %H:%M:%S", "%m/%d/%y %H:%M:%S"):
        try:
            return datetime.strptime(s, fmt).isoformat()
        except ValueError:
            pass
    return ""


def parse_export_log(text: str) -> dict:
    """Parse a SlideBook TIFF-export log. Missing fields come back empty."""
    out: dict = {}
    header: dict = {}
    rows = []
    in_table = False
    cols: list[str] = []
    for line in text.splitlines():
        if not line.strip():
            continue
        if line.startswith("IFD\t"):
            in_table = True
            cols = line.split("\t")
            continue
        if in_table:
            parts = line.split("\t")
            if len(parts) >= len(cols) - 1 and parts[0].strip().isdigit():
                rows.append(dict(zip(cols, parts)))
                continue
            in_table = False  # a repeated header block may follow
        if ":" in line and not in_table:
            k, v = line.split(":", 1)
            header.setdefault(k.strip(), v.strip())

    def num(key, cast=float):
        try:
            return cast(header.get(key, "").split()[0])
        except (ValueError, IndexError):
            return None

    out["export_datetime"] = parse_dt(header.get("Export Date-Time", ""))
    out["capture_datetime"] = parse_dt(header.get("Capture Date-Time", ""))
    out["z"] = num("Z Planes", int)
    out["t"] = num("Time Points", int)
    out["c"] = num("Channels", int)
    out["um_per_px"] = num("Microns Per Pixel")
    out["z_step_um"] = num("Z Step Size Microns")
    chans = []
    for r in rows:
        ch = (r.get("Channel Name") or "").strip()
        if ch and ch not in chans:
            chans.append(ch)
    out["channel_names"] = ";".join(chans)
    out["n_rows"] = len(rows)

    dt_s, sd_s, method = None, None, ""
    avg = header.get("Average Timelapse Interval", "")
    m = re.match(r"([\d.]+)\s*ms.*?\+/-\s*([\d.]+)\s*ms", avg)
    if m:
        dt_s, sd_s, method = float(m.group(1)) / 1000.0, float(m.group(2)) / 1000.0, "avg_line"
    elif out["t"] and out["t"] > 1 and rows:
        # earliest elapsed time per timepoint; T index from the tiff name, else T-major order
        per_t: dict[int, float] = {}
        for i, r in enumerate(rows):
            try:
                el = float(r.get("Elapsed Time (ms)", ""))
            except ValueError:
                continue
            mt = re.search(r"_T(\d+)_", r.get("TIFF File Name", ""))
            if mt:
                ti = int(mt.group(1))
            elif len(rows) % out["t"] == 0:
                ti = i // (len(rows) // out["t"])
            else:
                continue
            per_t[ti] = min(el, per_t.get(ti, el))
        ts = [per_t[k] for k in sorted(per_t)]
        diffs = [b - a for a, b in zip(ts, ts[1:]) if b > a]
        if diffs:
            dt_s = statistics.median(diffs) / 1000.0
            sd_s = (statistics.pstdev(diffs) / 1000.0) if len(diffs) > 1 else 0.0
            method = "elapsed_per_T"
    out["interval_s"] = round(dt_s, 4) if dt_s is not None else None
    out["interval_sd_s"] = round(sd_s, 4) if sd_s is not None else None
    out["interval_method"] = method
    return out


def classify(path: Path, head: str) -> str:
    name = path.name
    ext = path.suffix.lower()
    if name.startswith("~$"):
        return "office_lock_file"
    if "HPC_staging" in path.parts:
        return "pipeline_record"
    if ext == ".log" or ext == ".txt":
        if head.startswith("Export Date-Time:"):
            return "slidebook_export_log"
        if "Mask Statistics" in name:
            return "mask_statistics"
        if re.search(r"Found \d+ candidates|Removed \d+ detections|^\s*\d+\s+\S+\s+[\d.]+\s+[\d.]+", head, re.M):
            return "imagej_analysis_log"
        if name.startswith("Assay_Info_"):
            return "vendor_assay_info"
        if ext == ".txt":
            return "free_text_note"
        return "other_log"
    if ext in DOC_EXT:
        return "document"
    if ext in TABLE_EXT:
        return "data_table"
    if ext == ".xml":
        return "assay_or_image_xml" if name.startswith("Assay_Info_") else "xml"
    if ext == ".json":
        return "json"
    if ext == ".ini":
        return "system_ini"
    return "other"


def load_inventory(paths: list[Path], archive_dir: Path):
    by_name: dict[str, list[dict]] = defaultdict(list)
    seen = set()
    for p in paths:
        with open(p, newline="") as fh:
            for r in csv.DictReader(fh):
                key = (r.get("sld_path", ""), r.get("series_index", ""))
                if key in seen:
                    continue
                seen.add(key)
                by_name[norm(r.get("series_name", ""))].append(r)
    return by_name, len(seen)


def index_archive_dirs(archive_dir: Path) -> dict[str, list[str]]:
    """archive-relative folder -> list of archive-relative .sld paths in it."""
    out: dict[str, list[str]] = defaultdict(list)
    for root, _dirs, files in os.walk(archive_dir):
        for f in files:
            if f.lower().endswith(".sld"):
                rel = os.path.relpath(os.path.join(root, f), archive_dir)
                out[os.path.dirname(rel)].append(rel)
    return out


def nearest_sld_folder(rel_dir: str, sld_dirs: dict[str, list[str]]):
    """Nearest folder (self or ancestor) holding .sld files. The archive root is
    never used: its loose slides (e.g. 'SHOW images.sld') are unrelated to
    records that merely have no closer slide."""
    d = rel_dir
    hops = 0
    while True:
        if d in ("", "."):
            return None, hops
        if d in sld_dirs:
            return d, hops
        d = os.path.dirname(d)
        hops += 1


def fnum(x):
    try:
        v = float(x)
        return v if v == v else None
    except (TypeError, ValueError):
        return None


def rel_diff(a, b):
    if a is None or b is None or b == 0:
        return None
    return abs(a - b) / abs(b)


def compare(log: dict, inv: dict) -> list[str]:
    flags = []
    inv_dt = fnum(inv.get("time_interval_s"))
    inv_t = fnum(inv.get("size_t"))
    if log["interval_s"] and (log["t"] or 0) > 1:
        if inv_dt is None or inv_dt <= 0:
            flags.append("dt_missing_in_image_metadata")
        else:
            rd = rel_diff(inv_dt, log["interval_s"])
            if rd is not None and rd > DT_TOL:
                flags.append(f"dt_mismatch(log={log['interval_s']:.3g}s,image={inv_dt:.3g}s)")
    rd = rel_diff(fnum(inv.get("phys_size_x_um")), log["um_per_px"])
    if rd is not None and rd > PX_TOL:
        flags.append(f"px_mismatch(log={log['um_per_px']},image={inv.get('phys_size_x_um')})")
    inv_z = fnum(inv.get("size_z"))
    if (log["z"] or 0) > 1 and (inv_z or 0) > 1:
        rd = rel_diff(fnum(inv.get("phys_size_z_um")), log["z_step_um"])
        if rd is not None and rd > ZSTEP_TOL:
            flags.append(f"zstep_mismatch(log={log['z_step_um']},image={inv.get('phys_size_z_um')})")
    for k, ik in (("z", "size_z"), ("t", "size_t"), ("c", "size_c")):
        iv = fnum(inv.get(ik))
        if log[k] is not None and iv is not None and int(iv) != log[k]:
            flags.append(f"{k}_differs(log={log[k]},image={int(iv)})")
    return flags


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--records-dir", required=True, type=Path)
    ap.add_argument("--archive-dir", required=True, type=Path)
    ap.add_argument("--inventory", required=True, type=Path, action="append",
                    help="merged sld inventory CSV (repeatable; rows de-duplicated by sld_path+series_index)")
    ap.add_argument("--out-dir", required=True, type=Path)
    a = ap.parse_args(argv)

    rec_dir = a.records_dir.resolve()
    inv_by_name, n_inv = load_inventory(a.inventory, a.archive_dir)
    sld_dirs = index_archive_dirs(a.archive_dir)
    a.out_dir.mkdir(parents=True, exist_ok=True)

    index_rows, log_rows, note_rows = [], [], []
    kinds = Counter()
    for root, _dirs, files in os.walk(rec_dir):
        for f in sorted(files):
            p = Path(root) / f
            rel = os.path.relpath(p, rec_dir)
            if rel.endswith(".robocopy.log") and os.path.dirname(rel) == "":
                continue
            size = p.stat().st_size
            head = read_text(p, 2048) if p.suffix.lower() in (".log", ".txt") else ""
            kind = classify(Path(rel), head)
            kinds[kind] += 1
            rel_dir = os.path.dirname(rel)
            sld_folder, hops = nearest_sld_folder(rel_dir, sld_dirs)
            linked = sld_dirs.get(sld_folder, []) if sld_folder is not None else []
            snippet = " ".join(head.split())[:160] if head else ""
            index_rows.append({
                "record_relpath": rel, "kind": kind, "ext": p.suffix.lower(), "size_bytes": size,
                "sld_folder": sld_folder if sld_folder is not None else "",
                "folder_hops_up": hops if sld_folder is not None else "",
                "n_sld_in_folder": len(linked),
                "sld_in_folder": " | ".join(sorted(os.path.basename(x) for x in linked)[:20]),
                "snippet": snippet,
            })
            if kind == "free_text_note":
                text = read_text(p, NOTE_MAX_BYTES) if size else ""
                note_rows.append({"record_relpath": rel, "size_bytes": size,
                                  "filename_is_note": "yes" if size == 0 else "",
                                  "text": " / ".join(l.strip() for l in text.splitlines() if l.strip()),
                                  "sld_folder": index_rows[-1]["sld_folder"],
                                  "sld_in_folder": index_rows[-1]["sld_in_folder"]})
            if kind == "slidebook_export_log":
                parsed = parse_export_log(read_text(p))
                stem = export_stem(f)
                cands = inv_by_name.get(norm(stem), [])
                level = "series_name" if cands else ""
                if not cands:
                    base = re.split(r"\.Project Maximum Z", stem, flags=re.I)[0]
                    cands = inv_by_name.get(norm(base), [])
                    level = "base_series" if cands else ""
                # prefer candidates in the same archive folder subtree
                same = [c for c in cands if sld_folder is not None and
                        os.path.dirname(os.path.relpath(c.get("sld_path", ""), a.archive_dir)).startswith(sld_folder)]
                pick = same or cands
                flags_all = sorted({fl for c in pick for fl in compare(parsed, c)}) if level == "series_name" else []
                first = pick[0] if pick else {}
                log_rows.append({
                    "record_relpath": rel, "export_stem": stem, **parsed,
                    "match_level": level, "n_matches": len(pick),
                    "matched_sld": " | ".join(sorted({os.path.basename(c.get("sld_path", "")) for c in pick})[:10]),
                    "matched_series": first.get("series_name", ""),
                    "image_size_zct": (f"{first.get('size_z')}/{first.get('size_c')}/{first.get('size_t')}" if first else ""),
                    "image_dt_s": first.get("time_interval_s", ""),
                    "image_um_per_px": first.get("phys_size_x_um", ""),
                    "image_channel_names": first.get("channel_names", ""),
                    "is_4d_timelapse": first.get("is_4d_timelapse", ""),
                    "flags": ";".join(flags_all),
                })

    def write(name, rows):
        if not rows:
            return
        with open(a.out_dir / name, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

    write("lab_records_index.csv", index_rows)
    write("slidebook_export_logs.csv", log_rows)
    write("lab_notes.csv", note_rows)

    tl = [r for r in log_rows if (r["t"] or 0) > 1]
    matched = [r for r in log_rows if r["match_level"]]
    tl_matched = [r for r in tl if r["match_level"] == "series_name"]
    flag_counts = Counter(re.sub(r"\(.*", "", fl) for r in log_rows for fl in r["flags"].split(";") if fl)
    summary = {
        "records_dir": str(rec_dir), "inventory": [str(p) for p in a.inventory],
        "inventory_series": n_inv, "n_records": len(index_rows), "kinds": dict(kinds.most_common()),
        "export_logs": len(log_rows), "export_logs_matched": len(matched),
        "export_logs_match_level": dict(Counter(r["match_level"] or "unmatched" for r in log_rows)),
        "timelapse_export_logs": len(tl), "timelapse_logs_matched_series": len(tl_matched),
        "timelapse_logs_matched_4d": sum(r["is_4d_timelapse"] in ("True", "true", "1") for r in tl_matched),
        "comparison_flag_counts": dict(flag_counts.most_common()),
        "capture_years": dict(sorted(Counter(r["capture_datetime"][:4] for r in log_rows if r["capture_datetime"]).items())),
        "records_linked_to_sld_folder": sum(1 for r in index_rows if r["sld_folder"] != ""),
        "free_text_notes": len(note_rows),
    }
    with open(a.out_dir / "lab_records_summary.json", "w") as fh:
        json.dump(summary, fh, indent=2)
    json.dump(summary, sys.stdout, indent=2)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
