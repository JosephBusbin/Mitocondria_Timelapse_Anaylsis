# Data exclusion register

This file records every decision that removes or withholds image data from analysis: what was excluded, why, the evidence, and where to look to reproduce the decision. Exclusions are listed from the archive level down to individual movies. Machine-readable copies are named in each section. Raw `.sld` files are never deleted or modified. An exclusion only removes a file, series or movie from analysis, and each one can be reversed by editing the listed CSV.

**How to add an entry.**
1. Add a row to the run's `movie_exclusions.csv` (columns `movie_id,reason,kept_movie_id,evidence`).
   - `aggregate_results.py` reads it by default.
   - Excluded movies stay in `qc_dashboard.csv` (column `excluded`) but leave the complete/failed counts and the pooled tables.
2. Add a row to the tally below, plus a short entry with the evidence and its location.
3. Note the decision in `PROMPT_LOG.md`.

Paths:
- `<archive>` = `/sciclone/scr10/<lab_group>/bestman_lab_data/archive`
- `<manifests>` = `/sciclone/scr10/<lab_group>/bestman_lab_data/manifests`
- `<run1>` = `/sciclone/scr30/<owner>/mito_runs/mito_run1_2026-12-02`. Its results are also copied to `/sciclone/data10/<owner>/mito_pipeline/outputs/_runs/mito_run1_2026-12-02/`.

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
| Movie | Cell out of view: the cell mask leaves the XY frame by > 1 µm in some frame | 18 | edge QC + exact-mask check; threshold set by the investigator 2026-12-04 | `<run1>/movie_exclusions.csv`, `<run1>/edge_mask_check.csv` |
| Movie | **Analysed** | **64** | | `<run1>/results/qc_dashboard.csv` |

REVIEW-labelled files (322 `.sld`) are not part of mito_run1. The investigator's manual sort (2026-12-05, below) adds **11 movies** for the next run via `<manifests>/review_decisions.csv`.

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
  - a search of the lab's F: drive (2026-12-02) found only header-only copies, so no image data for these files exists.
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
- **Scope decision (2026-12, investigator):** static z-stacks are outside the scope of this project; the short-4D tier is included.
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
  - diagnostic images and metrics in `/sciclone/scr30/<owner>/qc_contrast_diag/out/`;
  - PROMPT_LOG 2026-12-04.
- **Update 2026-12-04:** per-cell analysis was dropped as out of scope. This movie would also fail the edge rule below: its cell mask leaves the frame by 20.7 µm.

### QC stop: no signal: 1
`2021_feb25_MF12_UASmlsEGFP_47_D2__S06_feb25_MF012_UASmlsEGFP_T5_L_D2_-_1`
- **Why:** raw mito contrast 2.06 σ, below the 3 σ gate (`stage3_preprocessing.raw_signal_qc.min_contrast_sigma`). Stage 3 stops with exit 3.
- **Evidence:**
  - `<run1>/results/failures.csv`;
  - the Stage 3 log `/sciclone/scr30/<owner>/mito_logs/mito_run1_2026-12-02/mito_mito_run1_2026-12-02_stage3_M_c1_741899_38.out`;
  - the provenance `stage3_preprocessing_metrics.raw_mito_contrast`.

**Gate raised to 10 σ (investigator, 2026-12-07). Takes effect in the next run; the mito_run1 counts above are unchanged.** It will also stop:
- `Feb18th_P117_mlsEGFP_uasRFP_D4__S06…` (8.3 σ, 1,046 objects per frame with v3, 1,117 with v4);
- `Feb26th_P117_mlsEGFP_uasRFP_D6_45__S02…` (5.3 σ; 1,112 and 1,372). Visual inspection also found it to consist mostly of noise and false-positive detections.

On the mito_run1 set this leaves 62 analysed movies.

### Cell out of view (edge QC): 18
Decided 2026-12-04:
- Multi-cell fields are **not** split into separate cells; that is out of scope.
- Instead, every movie gets an edge QC flag, and the investigator set the rule: **exclude a movie when its analysed cell is out of the XY frame by more than 1 µm in any frame**.
- Why: mitochondria in the part of the cell that is out of view are not seen, so tracks are cut and counts per cell are biased.
- Why 1 µm: Stage 3's cell mask is slightly enlarged around the cell, so a graze below 1 µm is mostly that margin touching the edge.

**How it was measured (reproduce):**
1. `aggregate_results.py` writes `edge_margin_xy_um`, `edge_margin_z_um` and `edge_flag` to `qc_dashboard.csv`.
   - Method: the Stage 3 crop box minus its padding (`auto_crop_3d.padding_*`); a side clipped at the image edge counts as touching it.
   - Each frame's shift from `<movie>_drift_shifts.csv` is applied (raw = registered − shift).
   - Distances are to the image edge (size from the scan inventory). Negative = out of view.
   - Flags: `LEAVES_FRAME_XY` (< 0), `NEAR_EDGE_XY` (0–5 µm, `--near-edge-xy-um`), `AT_Z_END` (cell reaches the first or last slice).
2. The bounding box can only overstate how far a cell leaves the frame. Every flagged movie was therefore re-measured on the exact cell mask (`<movie>_cell_mask.tif` + drift) by `/sciclone/scr30/<owner>/qc_contrast_diag/mask_edge_check.py`. Output: `<run1>/edge_mask_check.csv` (`box_margin_xy_um`, `mask_margin_xy_um`, `frame0_mask_to_edge_um`).
3. A movie is excluded when **both** margins are below −1 µm.

**Excluded** (sorted by how far the cell leaves the frame; "touching" = the cell is already at the edge in frame 0, so the field cuts the cell from the start):

| # | Movie | Cohort | Out of view by (µm) | At frame 0 (µm from edge) | Max drift (µm) |
|---|---|---|---|---|---|
| 1 | `2021_jul05_mf12_mlsEGFP_5dpe_d1__S13_d1_2021_jul05-MF12_mlsE` | 2021summer_JEB | 58.22 | touching | 58.3 |
| 2 | `Mar1st_P117_mlsEGFP_uasRFP_D3_47__S06_Mar1st_P117_mlsEGFP_ua` | 2020Spring | 18.94 | 1.84 | 60.6 |
| 3 | `29October2020_MF12-JR19_S44_D3__S07_29Oct2020_MF12_JR19_d3_s` | 2020FALL | 14.36 | touching | 17.1 |
| 4 | `26mar2025_73297-54282__S23_26mar2025_73297-54282_t5l` | 2025 spring | 14.20 | touching | 27.0 |
| 5 | `18dec2021_jeb08-21_jr19_d3__S12_d3_18dec2021_jeb08-21_jr19_t` | 2021Fall | 13.58 | 3.12 | 17.0 |
| 6 | `2021_feb25_MF12_UASmlsEGFP_47_D1__S28_feb25_MF12_UASmlsEGFP_` | 2021SPRING | 13.46 | 18.56 | 50.2 |
| 7 | `Feb25th_P117_mlsEGFP_uasRFP_D1_49__S13_p117_uasRFP_mlsEGFP_T` | 2020Spring | 8.32 | 16.73 | 25.9 |
| 8 | `Mar10_P117_mlsEGFP_uasRFP_D1_45__S04_Mar10_P117_mlsEGFP_uasR` | 2020Spring | 7.96 | 2.02 | 16.1 |
| 9 | `Mar1st_P117_mlsEGFP_uasRFP_D3_47__S04_Mar1st_P117_mlsEGFP_ua` | 2020Spring | 7.25 | 13.60 | 28.3 |
| 10 | `2021jul05_jeb009-uasmlsEGFPfront_d2__S27_d2_2021jul05_jeb009` | 2021summer_JEB | 7.04 | touching | 16.9 |
| 11 | `18dec2021_jeb09_jr19_T1L_d1-3 (2)__S25_d3_18dec2021_jeb09_jr` | jeb009con | 6.28 | 1.10 | 13.8 |
| 12 | `02apr2025_73297-54282-t4-6d1__S09_02apr2025_73297-54282_t4l_` | 2025 spring | 5.08 | touching | 6.3 |
| 13 | `20201_feb21_ALR03_UASmlsEGFP_MON9__S02_Feb_21_ALR03_UASmlsEG` | 2021SPRING | 3.84 | touching | 20.8 |
| 14 | `18dec2021_jeb09_jr19_T1L_d1-3 (2)__S23_d3_18dec2021_jeb09_jr` | jeb009con | 3.82 | touching | 6.8 |
| 15 | `02apr2025_73297-54282-t2d1__S12_02apr2025_73297-54282_t2r_-_` | 2025 spring | 3.41 | touching | 7.1 |
| 16 | `26mar2025_73297-54282__S09_26mar2025_73297-54282_t2r_-_2` | 2025 spring | 2.85 | touching | 11.5 |
| 17 | `Feb18th_P117_mlsEGFP_uasRFP_D7__S06_P117_uasRFP_mlsEGFP_T2D7` | 2020Spring | 2.48 | touching | 4.6 |
| 18 | `18dec2021_jeb09_jr19_T1L_d1-3 (2)__S32_d3_18dec2021_jeb09_jr` | jeb009con | 1.39 | touching | 4.8 |

**Kept although the bounding box said < −1 µm** (the exact mask is inside the frame or within 1 µm):
  - `Feb18th_P117_mlsEGFP_uasRFP_D6__S08_P117_uasRFP_mlsEGFP_T2D6`: box -2.74 µm, mask 0.93 µm
  - `26mar2025_73297-54282__S20_26mar2025_73297-54282_t4l_-_1`: box -2.17 µm, mask 1.59 µm
  - `2021jul05_jeb009-uasmlsEGFPfront_d1__S40_d1_2021jul05_jeb009`: box -4.77 µm, mask -0.35 µm

**Not used for exclusion:** `AT_Z_END` (68 of the 82 previously complete movies). The z-stacks were framed on the cell, so it is informational only.

**Effect per cohort:** the largest losses are `2025 spring` (7 → 3) and `jeb009con` (5 → 2). Every cohort keeps at least one movie.

**Not affected:**
- the ilastik v4 training sample (no stack comes from an excluded movie);
- the Step 9 classifier validation, which keeps its two edge-excluded held-out canary movies on purpose.

## REVIEW files: manual sort (2026-12-05)
The name filter labelled 4,445 files REVIEW (no plasmid ID or mito keyword it could resolve); 322 of them are `.sld` slides, all transferred. The investigator reviewed `<manifests>/lab_pc_filter_results_2026-12-01/mito_review.csv` (row numbers below = data rows, header not counted). The agent then checked each decision against the scan of the REVIEW slides (`<run1>/scan/merged/sld_4d_inventory.csv`, `mito_label = REVIEW`, `analysis_tier` = full/short).

**Included (11 movies; label MITO in `<manifests>/review_decisions.csv`):**
- **Coded plasmid H and I, `_SLD DATA FOLDERs_/2021Fall/27oct2021_Plasmid{H,I}_d3/_d5/_d6.sld`** (+ the identical `PlasmidH_d3resave`), 11 unique 4D series.
- **Construct:** both groups carry JR19 = pUAS-mlsEGFP (mito). From the lab's `2021Fall/coded File names.txt`:
  - H = pgc1a MO + JEB009 + JR19;
  - I = conMO + JEB009 + conMOpp + JR19.
  - Plasmid IDs come from `Plasmid_Primer_List_Bestman_Lab.csv`.
- **Why they were REVIEW:** the names carry only the code letter, never a plasmid ID.
- **How they were found:** the first pass of the manual sort classed rows 1171–1179 as not relevant; the data check found qualifying 4D series there.
- **Decision:** the investigator then inspected every series in SlideBook. All show mitochondrial labelling of adequate or better quality (`d5…PlasmidH_t1r - 1` is slightly blurred but acceptable). Per-series verdicts and condition codes are in `<manifests>/review_manual_checks_2026-12-05.csv`.
- `d3_27oct2021_PlasmidH_t3rN tl` has T = 6 (short tier).

**Labelled MITO but no usable movie:**
- **Coded plasmid F and G, `_SLD DATA FOLDERs_/Cells arranged in SLD folders/plasmid{F,G}_e23jul_24jul2021_*.sld`** (rows 3096–3102):
  - mitochondria (F = pgc1a+: JEB008 + JR19; G = control: JEB009 + JR19), but day 1–3 **static z-stacks**, out of scope.
- **`d3_27oct2021_PlasmidI_t2r_TL.sld`** (row 3095): its only time-lapse duplicates `27oct2021_PlasmidI_d3` series 14.

**Excluded by the manual sort (no mitochondrial labelling, or outside the scope of this project):**

| Rows | Content | Reason (investigator's assessment) | Qualifying 4D series (scan) |
|---|---|---|---|
| 1–94 | `2018FALL_3i image files/2018-image analysis` exports | Outside the scope of this analysis (exported analysis files, not original recordings) | 0 |
| 95–212 | `2018summer_3i image files` (pgc1a MO slides) | Possibly mitochondrial labelling, but more than four cells per field | 3 in 2 slides. Not taken: multi-cell fields fail the edge QC |
| 213–230 | pgc1a slides (`2019_24July_pgc1aMO_D1`, `22Oct2021_pgc1aEXP`, `2021summer_PGC1a_RTC/*`, `2022spring/…pgc1a…`) | No recordings of usable quality | 0 |
| 231–630 | `2023_ImageAnalysis/…/Vector Analysis` exports | Not relevant to this analysis | 0 (no slides) |
| 631–3094, 3103–3519, 3558–4154, 4198–4445 | other material | Not relevant to this analysis | 61 in 40 slides, outside the H/I slides: GCaMP, GOLT golgi, zebrafish, IB4, Hoechst, yeast, slime, "AXON", photoactivatable tests. `MON_22october2021.sld` (2 series) and 2019summer `2019_jun28_d1` / `2019_june25_1-1` are of unknown construct and not taken |
| 3520–3557 | `radial process-update/SNT summer 2021` exports | Mitochondrial labelling, but not 4D time-lapse data | 0 (TIFF exports) |
| 4155–4197 | `<former student>'~'/…` (former student) | Not required; most likely re-exports of recordings already in `_SLD DATA FOLDERs_` | 0 |

Rule (investigator, 2026-12-05): REVIEW files are accepted only from `_SLD DATA FOLDERs_`.

## Manual review of every mito_run2 movie (investigator, 2026-12-08)
`<run2>` = `/sciclone/scr30/<owner>/mito_runs/mito_run2_2026-12-07`. Run 2 has 97 movies: 73 complete, 3 stopped by the 10 σ gate, 21 excluded (run 1's list).

**All 73 complete movies were reviewed visually by the investigator.** A second review at this scale is not planned, given the project timeline.

**How it was done**
- **Record:** `/sciclone/data10/<owner>/mito_pipeline/run2_visual_check/visual_check.csv` (one row per movie, sha256 `d7265714…`, finished 2026-12-08 10:50). Images and reading guide: `START_HERE.md` in the same folder, made by `scripts/make_validation_panels.py`.
- **Images per movie:**
  - segmentation: first and last frame, brightest Z-slice, v3 and v4 outlines, v4 probability map;
  - tracks: view from above at up to four time points;
  - events: up to 3 fissions and 3 fusions, evenly spaced through the movie's event list. Two movies (nos. 4 and 51) have no detected events, so no event image.
- **Verdicts per movie:** segmentation (good / too many / too few), tracks (good / bad), events (real / not real / unsure), keep (y / n), free-text notes.
- **Limits:** one reviewer, one pass; file names, object counts and the v3 comparison were visible (not blinded); still images, not the full movies; each verdict covers a whole movie, not single events.

**Result (73 movies)**

| Question | Verdicts |
|---|---|
| Segmentation | 56 good, 15 too many, 2 too few |
| Tracks | 63 good, 10 bad |
| Events | 19 real, 21 not real, 33 unsure |
| Keep | 70 yes, 3 no |

54 movies are good on both segmentation and tracks; all 54 are kept.

**Excluded by the review: 3** (investigator's decision; applied in run 3, below)

| No. | Movie | Reviewer's reason |
|---|---|---|
| 12 | `Feb26th_P117_mlsEGFP_uasRFP_D3_45_b__S02_P117_uasRFP_mlsEGFP_T7LT_Feb26th_45yl` | Very poor image quality; only three to four candidate mitochondria visible |
| 13 | `26mar2025_73297-54282__S15_26mar2025_73297-54282_t4r_-_1` | Over-segmentation (too many objects), unreliable tracks, and detected events not judged genuine |
| 60 | `02apr2025_73297-54282-t1d1__S10_02apr2025_73297-54282_t1R_-_6` | High noise; mitochondria difficult to distinguish from background |

No. 12 is also the kept copy of a duplicate pair, so that recording now leaves the analysis entirely.

**Fission and fusion are out of scope (investigator, 2026-12-08).** Image detail is not enough to tell most events by eye, so no detector, Cellpose included, can be checked against them. Do not report run 2's event counts (3,613 fissions, 3,454 fusions).

**Edge rule, run 2 (exact cell mask, 2026-12-08; both excluded by the investigator, applied in run 3):** two movies marked keep = y break the > 1 µm rule: `27oct2021_PlasmidH_d3__S46` (15.65 µm, 5 of 6 frames) and `27oct2021_PlasmidH_d5__S04` (1.44 µm, 1 of 10 frames). `27oct2021_PlasmidI_d3__S14` passes (its mask stays inside). Script: `/sciclone/scr30/<owner>/qc_contrast_diag/mask_edge_check_run2.py`.

## mito_run3: exclusions applied (2026-12-08)
`<run3>` = `/sciclone/scr30/<owner>/mito_runs/mito_run3_2026-12-08`. Same 97 movies and segmentation as run 2: **67 kept, 27 excluded, 3 stopped by the 10 σ gate.** The full list is `<run3>/movie_exclusions.csv`: run 1's 21 plus these 6.

| No. | Movie | Reason | Decided by |
|---|---|---|---|
| 12, 13, 60 | the 3 review rejects above | manual review | investigator |
| 7 | `27oct2021_PlasmidH_d3__S46` | cell out of view by 15.65 µm | investigator (edge rule) |
| 8 | `27oct2021_PlasmidH_d5__S04` | cell out of view by 1.44 µm, last frame only | investigator (edge rule, applied consistently) |
| 24 | `18dec2021_jeb09_jr19_T1L_d1-3 (2)__S31` (auto aligned) | wrong target | agent, on the investigator's condition below |

**No. 24** is a realigned copy of S25, which the edge rule already excludes (r = 1.0). Realignment was tested to see whether it would bring the cell within the rule. It does (0 µm out of view), but the outline holds only a hazy blob and none of the bright mitochondria. Image: `/sciclone/scr30/<owner>/qc_contrast_diag/run3_checks/no24.png`.

**Copies (kept in the run, counted once in the summaries):** 16 is the same recording as 44, and 32 the same as 30; 44 and 30 count. 26 and 34 are probably one recording (r 0.74–0.84), but different cells are outlined, so both count. This leaves **65 recordings kept, 50 in the main set.**

**Not excluded, only marked:** what each outline holds (whole cell, part, several) and other labels that are also green (nos. 36, 47, 55, 62, 73) are in `config/movie_conditions.csv`. The outline labels are the agent's reading of one frame per movie, not the investigator's review. Images: `run3_checks/targets_1.png` to `targets_5.png`.

## Lab-noted problems (checked, nothing excluded)
The F:-drive notes flag `2018FALL…/Nov17_EA/TubeB was scrapped` and `2021SPRING/BB_2021/coded files/groupC` ("3a bad fish orientation, 3b saving problem"). None of the run's movies come from those slides (checked 2026-12-04 against `<run1>/movie_list_dedup.txt`). Source: `<manifests>/lab_records_index_2026-12-02/FINDINGS.md`.

## Change history
- 2026-12-04: register created; it covers `mito_run1_2026-12-02` (MITO set).
- 2026-12-04: added the edge QC flag (no per-cell analysis); 18 movies excluded as cell out of view by > 1 µm (investigator's threshold); 64 analysed.
- 2026-12-07: raw-contrast gate raised from 3 σ to 10 σ for the next run (investigator); it stops 2 more movies.
- 2026-12-05: REVIEW manual sort recorded; 11 coded plasmid H/I movies included (checked by the investigator), the rest excluded with reasons.
- 2026-12-08: run 2 outcome and the investigator's manual review of all 73 complete movies recorded; 3 movies to exclude; fission/fusion out of scope.
- 2026-12-08: run 3; 6 more movies excluded (3 review rejects, 2 plasmid H, no. 24); copies counted once.
