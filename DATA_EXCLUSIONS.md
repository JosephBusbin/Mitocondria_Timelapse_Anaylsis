# Data exclusion register

This file records every decision that removes or withholds image data from analysis: what was excluded, why, the evidence, and where to look to reproduce the decision. Exclusions are listed from the archive level down to individual movies. Machine-readable copies are named in each section. Raw `.sld` files are never deleted or modified. An exclusion only removes a file, series or movie from analysis, and each one can be reversed by editing the listed CSV.

**How to add an entry.**
1. Add a row to the run's `movie_exclusions.csv` (columns `movie_id,reason,kept_movie_id,evidence`).
   - `aggregate_results.py` reads it by default.
   - Excluded movies stay in `qc_dashboard.csv` (column `excluded`) but leave the complete/failed counts and the pooled tables.
2. Add a row to the tally below, plus a short entry with the evidence and its location.
3. Note the decision in `PROMPT_LOG.md`.

Paths:
- `<archive>` = `/sciclone/scr10/jeblab/bestman_lab_data/archive`
- `<manifests>` = `/sciclone/scr10/jeblab/bestman_lab_data/manifests`
- `<run1>` = `/sciclone/scr30/jbusbin/mito_runs/mito_run1_2026-12-02`. Its results are also copied to `/sciclone/data10/jbusbin/mito_pipeline/outputs/_runs/mito_run1_2026-12-02/`.

## Tally (MITO set, first full run `mito_run1_2026-12-02`)

| Level | Category | Count | Decided by | Machine-readable record |
|---|---|---|---|---|
| File | Empty slide (settings header only, no image data) | 5 MITO (+22 REVIEW) | scan | `<run1>/scan/merged/sld_health_audit.csv` (`status`) |
| File | Unreadable image records (damaged at source) | 2 MITO (+2 REVIEW) | scan + lab-PC size check | same; PROMPT_LOG 2026-12-02 |
| File | Other read error | 0 MITO (+1 REVIEW) | scan | same |
| Series | Out of scope: static z-stack (T = 1) | 1,935 | scope decision 2026-12 | `<run1>/scan/merged/sld_4d_inventory.csv` |
| Series | Not a 3D time-lapse: single plane / projection / Z < 15, T = 1 | 1,624 | collector criteria | same |
| Series | Thin or 2D time-lapse (Z < 15) | 182 | collector criteria (`min_z: 15`) | same |
| Series | Too short: T = 2–3 (short tier starts at T = 4) | 11 | collector criteria (`short_min_t: 4`) | same |
| Series | Time-lapse without a frame interval | 6 | collector criteria (dt > 0 required) | same |
| Series | Duplicate copy, same name + shape + dt | 32 (118 → 86 unique) | dedup key | `<run1>/dedup_map.csv` |
| Movie | Duplicate copy, same pixels under a different name | 2 | content + lab logs | `<run1>/movie_exclusions.csv` |
| Movie | Wrong target (mask chose an edge blob that drifts out of view) | 1 | investigation 2026-12-04 | `<run1>/movie_exclusions.csv` |
| Movie | QC stop: no mitochondrial signal (raw contrast < 3 σ) | 1 | Stage 3 QC gate (exit 3) | `<run1>/results/failures.csv` |
| Movie | **Analysed** | **82** | | `<run1>/results/qc_dashboard.csv` |

REVIEW-labelled files (322) are not part of this set yet. They will be added after the user's manual sort (`<manifests>/review_decisions.csv`).

## File level

### Empty slides: 5 MITO
- **Files:**
  - `MF legacy/MF_2019_Fall/Nov21 mlsEGFP_P117_UASRFP.sld`
  - `_SLD DATA FOLDERs_/2019summer/2019_june6_MF010_d1.sld`
  - `_SLD DATA FOLDERs_/2021Summer/2021summer_JEB/2021jul12_jeb009-uasmlsEGFP_100ng_d1.sld`
  - `…/2021jul12_jeb009-uasmlsEGFP_50ng_d1.sld`
  - `…/2021june1mon5.sld`
- **Why:** each is 156–198 KB and holds only the SlideBook settings header, with no image records.
- **Evidence:**
  - the scan status `EMPTY_SLIDE_HEADER_ONLY` in `sld_health_audit.csv`;
  - the user's search of the lab F: drive (2026-12-02) found only header-only copies, so no image data exists anywhere.
- **Reproduce:** rerun the `scan` phase, or open the files in SlideBook.

### Damaged image records: 2 MITO
- **Files:**
  - `_SLD DATA FOLDERs_/2021Fall/18dec2021_jeb08-21_jr19.sld` (11.1 GB)
  - `_SLD DATA FOLDERs_/2021Summer/2021summer_JEB/2021jul05_jeb009-uasmlsEGFPfront_d4-corrupt.sld` (7.7 GB)
- **Why:** the Bio-Formats SlideBook reader fails ("Failed with exception", status `SLIDEBOOK_IMAGE_RECORDS_ERR`).
- **Evidence:** the byte sizes on the lab F: drive and on SciClone are identical (11,622,546,808 and 8,024,936,871), so the damage happened at the source, not in transfer (PROMPT_LOG 2026-12-02).
- **Alternative:** `18dec2021_jeb08-21_jr19 (2).sld` is a readable copy of the first file and *is* used.
- **Reproduce:** `sld_health_audit.csv` (`error_summary`), or `showinf` on the file.

## Series level

### Out of scope or not 3D time-lapse
- **Rule:** the collector criteria in the run config are `min_z 15`, `min_c 1`, `min_t 10` (full tier) and `short_min_t 4` (short tier, dt > 0). See `hpc_run.collector` in `<run1>/pipeline_config_mito_run1.yaml`.
- **Scope decision (2026-12, user):** static z-stacks are left out of this project; the short-4D tier is included (memory `archive-data-scope-2026-12`).
- **Counts:** from `sld_4d_inventory.csv` (MITO label, 3,876 series). They are produced by the categorisation in PROMPT_LOG 2026-12-04, which can be re-derived from `size_z`, `size_t`, `time_interval_s` and `analysis_tier`.

### Duplicate copies (same name, shape and dt): 32
- **Why:** the same acquisition was saved in several slides (originals, `(2)` copies, compiled slides). Each must be analysed once.
- **Rule:** the key is `series_name | size_x | size_y | size_z | size_t | size_c | time_interval_s`. The kept copy is listed per key in `<run1>/dedup_map.csv` (`kept_sld_path`, `dropped_sld_paths`).
- **Limitation:** this key misses copies saved under a different series name; see the next section.

## Movie level

The machine-readable record is `<run1>/movie_exclusions.csv`.

### Duplicate copies under a different name: 2
Found because the two movies of each pair gave identical Stage 3–5 metrics in `qc_dashboard.csv`. The lab export logs then decided which copy carries the right label. Each log was found in `<manifests>/lab_records_index_2026-12-02/slidebook_export_logs.csv`; open the original `.log` under `<manifests>/lab_records_2026-12-02/` at the path given.

1. **Excluded** `Feb26th_P117_mlsEGFP_uasRFP_D4_45_b__S04_…_T7L_d4TL`. **Kept** `Feb26th_P117_mlsEGFP_uasRFP_D5_45__S03_…_T7L_d5TL`.
   - **Same data:** identical pixel dimensions and T = 45, dt 19.662 s, and identical outputs.
   - **Which day:**
     - The export log `JEB on BigBackup/FengKettelbergerBestman2023 FILES/RapidTL/p117uasRFPmlsEGFP_feb26th_45_t7L_d4/P117_uasRFP_mlsEGFP_Feb26th_45_T7L_d4TLBmax.log` shows T = 45, dt 19.662 s, Capture Date-Time 2020-03-02.
     - Day numbering comes from the same cohort's D3 movie (`MF legacy/Feb26/Feb 26 D3 time/P117_uasRFP_mlsEGFP_T7LT_Feb26th_45yl_…log`, captured 2020-02-29 = D3). So 2020-03-02 = **D5**.
   - The D4 label in one slide (and the log's file name) is therefore a misfile.
2. **Excluded** `P117_uasRFP_mlsEGFP_T7LT_Feb26th_45_compiled__S16_…_45yl_-_1`. **Kept** `Feb26th_P117_mlsEGFP_uasRFP_D3_45_b__S02_…_45yl`.
   - **Same data:** identical metrics; Z64, T30, dt 17.885 s.
   - **Why this copy:** the export log `MF legacy/Feb26/Feb 26 D3 time/P117_uasRFP_mlsEGFP_T7LT_Feb26th_45yl_XY1583017234_Z00_T0_C0.log` (Capture 2020-02-29 = D3) matches the original D3 slide. The compiled slide is a later re-save.
3. **Related, not an exclusion:** an extraction of the compiled-slide copy of the D6 movie (`…compiled__S29…D6_45_T7_L_-_1.ome.tif`) timed out mid-write (669 MB of about 0.95 GB). The partial file was deleted on 2026-12-04. It was never analysed, because dedup kept the D6 original.

### Wrong analysis target: 1
**Excluded** `02apr2025_73297-54282-t1d1__S12_02apr2025_73297-54282_t1l`.
- **Why:**
  - The field holds many small TOMM20-labelled cells. The mito-derived cell mask kept the largest of 6 cell-sized pieces, an edge blob: 1,066 µm³, only 19 % of the mask; crop x 836–952 of 952 px.
  - The sample then drifted steadily, 2.3 µm/frame (23 µm in total), carrying the blob out of view.
  - Result: 8 spots and 2 tracks in 10 frames. The output does not describe a cell.
- **Not a no-signal movie:**
  - Frame 0 shows clear mitochondria; contrast is 32.8 σ.
  - An earlier run's 0.75 σ was measured inside a golgi-channel mask that missed the mitochondria.
- **Evidence:**
  - provenance `…/outputs/2025 spring/02apr2025_73297-54282-t1d1__S12_…/…_provenance.json` (`cell_field`, `cell_mask`, crop);
  - `…_drift_shifts.csv`;
  - diagnostic images and metrics in `/sciclone/scr30/jbusbin/qc_contrast_diag/out/`;
  - PROMPT_LOG 2026-12-04.
- **Future:** per-cell analysis of multi-cell fields, with strict in-view criteria, is planned (2026-12-04). This movie should be re-evaluated then.

### QC stop: no signal: 1
`2021_feb25_MF12_UASmlsEGFP_47_D2__S06_feb25_MF012_UASmlsEGFP_T5_L_D2_-_1`
- **Why:** raw mito contrast 2.06 σ, below the 3 σ gate (`stage3_preprocessing.raw_signal_qc.min_contrast_sigma`). Stage 3 stops with exit 3.
- **Evidence:**
  - `<run1>/results/failures.csv`;
  - the Stage 3 log `/sciclone/scr30/jbusbin/mito_logs/mito_run1_2026-12-02/mito_mito_run1_2026-12-02_stage3_M_c1_741899_38.out`;
  - the provenance `stage3_preprocessing_metrics.raw_mito_contrast`.

## Lab-noted problems (checked, nothing excluded)
The F:-drive notes flag `2018FALL…/Nov17_EA/TubeB was scrapped` and `2021SPRING/BB_2021/coded files/groupC` ("3a bad fish orientation, 3b saving problem"). None of the run's movies come from those slides (checked 2026-12-04 against `<run1>/movie_list_dedup.txt`). Source: `<manifests>/lab_records_index_2026-12-02/FINDINGS.md`.

## Change history
- 2026-12-04: register created; it covers `mito_run1_2026-12-02` (MITO set).
