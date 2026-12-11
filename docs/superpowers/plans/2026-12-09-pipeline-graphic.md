# Pipeline Graphic Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** One tall PNG that shows every pipeline step (where it runs, software, files in -> out) beside the same frame of run 3 no. 22 after that step, with arrows for the data flow.

**Architecture:** A compute-node script replays Stage 3 with the pipeline's own functions, takes one frame after each step, checks the last one against the stored `mito_norm`, adds the stored Stage 4-5 products, and saves everything as one `.npz` + `specs.json`. A second script only draws (Pillow, DejaVu fonts). Pipeline scripts are not edited, because two test runs are using them now and their `.done` hashes include the code.

**Tech Stack:** Python 3.12 (`mito4d` venv: numpy, scipy, OpenCV, Pillow, tifffile; no matplotlib), Slurm on bora.

**Spec:** `docs/superpowers/specs/2026-12-09-pipeline-graphic-design.md`

## Global Constraints
- The movie must not be from 2025 or 2026; refuse when the year cannot be read (conservative).
- Printed capture information is limited to: voxel size, Z step, slices, frames, frame interval, channel (mito-EGFP), "Xenopus radial glia, spinning-disk, in vivo". No file name, date, construct or `t1`-style codes.
- Tool names are honest: "Fast4DReg method (Python)", "TrackMate-style LAP tracker (Python)", "MitoLandscape method (Python)"; real programs by name: SlideBook, Bio-Formats (bftools), Globus, ilastik 1.4.2, Slurm.
- Do not edit any existing pipeline script while the example tests run.
- Heavy work only in a Slurm job (account `<account>`, partition `batch`, `module load slurm/bora`); job files in `/sciclone/scr30/<owner>/pipeline_graphic/`.
- Output: `/sciclone/data10/<owner>/mito_pipeline/run3_results/pipeline_graphic/pipeline_graphic.png`. Copy to `docs/images/` (GitHub) only after the user has seen it.

## Review Focus
- Stage 3 replay drifts from `preprocess_movie` (order or arguments change) -> the test compares the replay's final frame with `preprocess_movie` output on a synthetic movie, and the job stops on any mismatch with the stored `mito_norm`.
- A 2025/2026 or unreadable-year movie passed in by mistake -> refused before any image is read.
- Private text leaking into the figure (file name, date, construct) -> test scans all drawn strings.
- Frame 0 chosen -> bleach correction would show no change; frame fixed at the middle frame (t = T // 2).
- Crop coordinates mixed between full field and cropped stack -> all images after "crop" use cropped coordinates; earlier ones draw the crop box; test checks equal panel sizes after cropping.

---

### Task 1: Image collection (`pipeline_graphic_data.py`)

**Files:**
- Create: `scripts/pipeline_graphic_data.py`
- Test: `scripts/test_pipeline_graphic.py`

**Interfaces:**
- Consumes: from `preprocess_4d_stack`: `load_config`, `parse_metadata`, `estimate_fast4dreg_drift`, `apply_drift_correction_inplace`, `compute_cell_mask_and_crop`, `measure_raw_mito_contrast`, `remove_haze_then_gate_inplace`, `match_histogram_fast_16bit`; `tiff_io.read_tiff`; from `run_arbor_and_mitolandscape`: `segment_soma_and_compartments`.
- Produces:
  - `cohort_year(path: Path) -> int | None` (first `19xx`/`20xx` in the folder names, then the file name).
  - `check_year(path: Path) -> int` (raises `SystemExit` if None or >= 2025).
  - `replay_stage3(ch_mito: np.ndarray[T,Z,Y,X] float32, calib: dict, cfg: dict, t: int) -> dict[str, np.ndarray]` keys: `raw` (Z-max of frame t, full field), `drift_before`/`drift_after` (Z-max of frames 0 and t, stacked `[2,Y,X]`), `crop_box` (int[4] y0,y1,x0,x1), `cell_mask` (2D), `haze_removed`, `bleach_before`, `bleach_after`, `mito_norm_frame` (3D frame t, uint16), `mito_norm` (Z-max), `contrast_sigma` (0-d). Mito-only path (cell mask from the mito channel, Z-attenuation skipped), exactly as `preprocess_movie` does for a single-channel movie.
  - `collect(movie: Path, work: Path, cfg_path: Path, out_dir: Path) -> Path` writes `images.npz` + `specs.json` (allowed keys only) and returns the npz path. Adds `probabilities` (Z-max of `_Probabilities.tif` frame t), `labels` (Z-max label ids), `tracks` (list of per-track pixel polylines from `_spots.csv`, positions / dx), `distance` (mean-through-Z geodesic map), `soma` (2D), `summary` (no. 22 row of `run3_results/per_movie.csv`: objects per frame, size, length, dots %, distance, in-body %).

- [ ] **Step 1: Write the failing tests**
  - `test_year_guard`: `check_year(Path("/x/2020Spring/m.ome.tif")) == 2020`; `/x/2025/m.ome.tif` and `/x/misc/m.ome.tif` raise `SystemExit`.
  - `test_replay_matches_preprocess`: synthetic single-channel movie (T=4, Z=6, Y=X=64, a few bright 3-px blobs drifting 2 px/frame, 20% bleach per frame), written with `tiff_io.write_tiff`; run `preprocess_movie` with `cell_mask.source: mito`; assert `replay_stage3(..., t=2)["mito_norm_frame"]` equals frame 2 of the written `_mito_norm.tif` exactly (`np.array_equal`).
  - `test_specs_only_allowed_keys`: `specs.json` keys ⊆ {`voxel_xy_um`, `z_step_um`, `slices`, `frames`, `frame_interval_s`, `channel`, `preparation`, `frame_shown`}.
- [ ] **Step 2:** Run `python -m unittest scripts/test_pipeline_graphic.py -v` inside `srun` (mito4d env) -> FAIL (module missing).
- [ ] **Step 3:** Implement the functions above. Normalisation: percentiles over all non-zero voxels of the whole movie (as in `preprocess_movie`), not one frame.
- [ ] **Step 4:** Re-run the tests -> PASS.
- [ ] **Step 5:** Commit `feat: collect step images for the pipeline graphic` (feature branch only; on the user's request).

### Task 2: Drawing (`make_pipeline_graphic.py`)

**Files:**
- Create: `scripts/make_pipeline_graphic.py`
- Test: `scripts/test_pipeline_graphic.py`

**Interfaces:**
- Consumes: `images.npz`, `specs.json` from Task 1; `describe_run.font`, `make_validation_panels.track_colour`, `stretch`.
- Produces: `ROWS: list[dict]` (one per step: `band`, `title`, `where`, `software`, `files_in`, `files_out`, `what`, `image_key` or None) and `draw(npz: Path, specs: Path, out_png: Path) -> list[str]` returning every string drawn (for the privacy test).

Rows (band): Transfer — 1 `.sld` + name filter + Globus (lab PC; file card, no image); 2 scan + extract (Bio-Formats, Slurm array) -> `raw`. Stage 3 — 3 contrast check (≥ 10σ, shows value) + drift correction (`drift_before`/`after` as magenta = frame 0, green = frame t); 4 crop + cell outline (`raw` with `crop_box`, cropped view with outline); 5 haze removal + gate; 6 bleach correction (before/after side by side); 7 normalisation -> `mito_norm`. Stage 4 — 8 ilastik probabilities (magma); 9 watershed labels (one colour per object). Stage 5 — 10 tracks (polylines on `mito_norm`); 11 cell body (orange) + distance (viridis). Results — 12 summary card (no. 22's numbers, `describe_run.py`).

Layout: width 1600 px; left 40% step boxes, right 60% images; band colour strip at the far left with stage name; arrows box -> box (labelled with the file passed on, e.g. `*.ome.tif`, `*_mito_norm.tif`) and box -> image; header with the specs; footer: "Every image: Z-max projection of frame t of one recording, same crop; 10 µm scale bar."

- [ ] **Step 1: Write the failing tests**
  - `test_draw_runs_and_sizes`: on a fake npz (random arrays of the right keys/shapes), `draw` writes a PNG 1600 px wide and returns strings.
  - `test_no_private_text`: no returned string matches `r"(19|20)\d\d|\.sld|P117|mls|Mar|t\d[lr]"` except the fixed tool names list.
- [ ] **Step 2:** Run -> FAIL.
- [ ] **Step 3:** Implement `ROWS` and `draw`.
- [ ] **Step 4:** Run -> PASS.
- [ ] **Step 5:** Commit `feat: draw the pipeline graphic`.

### Task 3: Real figure, check by eye, documentation

**Files:**
- Create: `/sciclone/scr30/<owner>/pipeline_graphic/graphic.sbatch` (1 cpu, 32 GB, 1 h; runs Task 1 `collect` on no. 22 then Task 2 `draw`)
- Modify: `README.md` (tools list + changelog), `PROMPT_LOG.md`
- Later, after the user's OK: `docs/images/pipeline_graphic.png` + README link

- [ ] **Step 1:** Submit; expected log line `replay matches stored mito_norm (frame t): True`.
- [ ] **Step 2:** Look at the PNG (Read tool); check: arrows reach every box, no clipped text, each image differs from the previous in the way its box says.
- [ ] **Step 3:** Show it to the user; on OK, copy to `docs/images/`, link it, record in README + PROMPT_LOG, commit `docs: add pipeline graphic`.
