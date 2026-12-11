# Mitocondria_Timelapse_Anaylsis
Image analysis pipeline for in vivo rapid 3D timelapse imaging of albino Xenopus laevis tadpoles neural progenitor cells. In collaboration with the Bestman Lab at The College of William and Mary.

## Background

**The data.** Radial glia are the neural progenitor cells of the developing brain: long, thin cells with a cell body, a process that spans the tissue, and an endfoot at its far end. In living albino *Xenopus laevis* tadpoles, their mitochondria are labelled with a mitochondria-targeted GFP (mls-EGFP), often together with a red label, and recorded on a spinning-disk confocal microscope as 4D time-lapses: a 3D stack (pixels about 0.16–0.29 µm, Z-steps about 1 µm) typically every 5–30 s, for a few to tens of minutes. The lab's archive holds several years of these SlideBook (`.sld`) recordings. They are too many and too dense to measure by hand, and the coarse Z-step rules out tools that need near-isotropic voxels.

The in vivo 3D time-lapse imaging of live cells is challenging: imaging deep into tissue adds noise, the cells are alive and moving, the equipment has limits, and each session produces a large amount of data.

**The questions.** The pipeline turns each recording into per-mitochondrion measurements over time, which can address:
- **Amount and shape:** how many mitochondria a cell holds, and how large and elongated they are.
- **Position:** where they sit along the cell (cell body, process, endfoot) and how far they are from the cell body.
- **Movement:** how far and how fast they move, what fraction moves, and whether they move toward or away from the cell body.
- **Comparisons:** how these measures differ between developmental stages or experimental conditions, for example knockdown of PGC1α, a regulator of mitochondrial biogenesis.

Fission and fusion are not measured: in these recordings they cannot be told apart reliably by eye (see `DATA_EXCLUSIONS.md`).

**Runtime.** On SciClone's bora cluster a typical recording takes about 6 minutes in Stage 3 and 6 minutes in Stages 4–5 (the largest up to about 30 and 80 minutes). Recordings run in parallel, so the 97-recording set finished overnight; the single example file takes 1–2 hours end to end, mostly extraction and queue time.

---

## Pipeline at a glance

![The pipeline step by step: each step's software and files (left) and the same frame of one recording after that step (right)](docs/images/pipeline_graphic.png)

*One frame of one 2020 recording (run 3 no. 22) after every step.*

| Stage | Where | What it does | Script |
|---|---|---|---|
| 0. Construct filter | lab PC / SciClone | Classifies files by name (`mls`, lab plasmid IDs, common mito markers) → `MITO` / `MITO_PHOTOACTIVATABLE` / `NOT_MITO` / `REVIEW`, with mito colour | `scripts/construct_classifier.py` |
| 1–2. Scan + extract | SciClone (sharded arrays) | Health-audits `.sld` files, finds 4D series, extracts LZW OME-TIFF with checksums | `scripts/collect_4d_sld_timelapses.py` |
| 3. Preprocess | SciClone, 1 core | Drift registration (background-subtracted phase correlation), cell mask (glow-subtracted Triangle), **raw-signal QC (exit 3 = no mito signal)**, haze removal then gating, depth gain from the cell channel, bleach matching, normalisation | `scripts/preprocess_4d_stack.py` |
| 4A. Foreground | SciClone, 4 cores | ilastik Pixel Classification, headless → probability map; **exit 5 if it covers > 50% of the cell** (bad classifier) | `scripts/run_hybrid_segmentation.py` |
| 4B. Instances | same job | Splits **touching mitochondria**: seeded 3D watershed (default) or Cellpose (`engine: cellpose`, GPU on hima) | same |
| 5A. Tracking | same job | LAP linking and gap closing. Fission/fusion links are off (out of scope since 2026-12-08) | `scripts/run_trackmate_sparse_lap.py` |
| 5B. Profiling | same job | Soma/process/endfoot compartments, internal geodesic distance, morphology, 0.5 µm profiles | `scripts/run_arbor_and_mitolandscape.py` |
| Aggregate | 1 job | Cohort tables, QC dashboard (with the manual review's verdicts), failure list | `scripts/aggregate_results.py` |
| Describe | 1 job | Whole-set summary, figures and a small exploratory PGC1a section | `scripts/describe_run.py` |

## Running on SciClone

Run everything from `dev.sciclone.wm.edu` (never a login node). Heavy work goes through Slurm; run `module load slurm/bora` in every shell. The Python environment only works on compute nodes.

```bash
module load slurm/bora
source scripts/mito_env.bash                          # storage paths (change MITO_DATA_ROOT for lab storage)
srun -p batch -N1 -c4 --mem=16G -t 01:00:00 bash scripts/setup_hpc_env.bash      # one-time install
srun -p hima --gres=gpu:1 -c4 --mem=32G -t 01:00:00 bash scripts/setup_gpu_env.bash   # optional: GPU Cellpose env

# Whole archive: dry-run every phase first, then add --execute (manual: manuals/full_run_playbook.md)
bash scripts/submit_full_run.bash scan   --run-id RUN --source-dir <raw .sld dir> --plasmid-csv <plasmid table> --chain-extract
bash scripts/submit_full_run.bash canary --run-id RUN
bash scripts/submit_full_run.bash stage3 --run-id RUN
#   human gate: retrain ilastik on a stratified QC-PASS sample (manuals/ilastik_training_protocol.md); check + validate it
bash scripts/submit_full_run.bash stage45   --run-id RUN
bash scripts/submit_full_run.bash aggregate --run-id RUN
bash scripts/submit_full_run.bash status    --run-id RUN --execute
```

Exit codes worth knowing:
- **3**: Stage 3 found no mito signal (a result, not retried).
- **5**: the Stage 4 foreground is implausible, so retrain ilastik (not retried).
- **4**: extraction failure in shard mode.

Every stage writes a `.done` marker keyed to its config, code and `.ilp`, so re-submitting only redoes what changed.

## Manuals and tools
- `manuals/full_run_playbook.md`: data transfer (Globus), phases, checks, retry, etiquette (≤ 20% of bora).
- `manuals/windows_lab_extraction_guide.md`: lab PC guide: select mito movies by file name, remove duplicates, send them and their records to SciClone with Globus (optional on-PC extraction in an appendix).
- `manuals/construct_filter_guide.md`: the filename filter, review CSV and overrides.
- `manuals/ilastik_training_protocol.md`: training rules (in-cell Background!) and the pre-flight check (Step 7).
- **Example data to try the pipeline:** `/sciclone/data10/<owner>/mito_pipeline/EXAMPLE_COPY_test_data/` holds a checked COPY of one `.sld` with three main-set 4D series (run 3 nos. 22, 33, 43), the run 3 config, the expected results and step-by-step commands (`README_THIS_IS_A_COPY.md`).
- `mitochondria_hpc_pipeline_plan.md` and `pipeline_agent_spec.md` are the ORIGINAL plan and spec; a table at the top of the plan compares them with what was built.
- `DATA_EXCLUSIONS.md`: register of every exclusion (file / series / movie): what, why, evidence and where to look. Update it with each run's `movie_exclusions.csv`.
- QC and testing tools:
  - `scripts/qc_pipeline_outputs.py`: per-stage QC report.
  - `scripts/synthetic_benchmark.py`: ground-truth benchmark.
  - `scripts/plot_time_series.py`: kymograph and per-frame measures of one recording.
  - `scripts/make_cell_body_check.py`: images for checking the detected cell body, where every MitoLandscape distance starts.
  - `scripts/check_ilastik_project.py`: `.ilp` pre-flight check.
  - `scripts/test_pipeline_suite.py`: 54 tests (`scripts/test_construct_classifier.py`: 37 more); run on a compute node (node-local TMPDIR).
- Known limits (2026-12-08):
  - **Cell outline:** it is often not one whole cell. Of the 67 movies kept in run 3, the agent's reading of one frame each gives 22 whole cell, 21 part of a cell, 22 several cells, 2 unclear (no. 70 changed to several cells by the user). Report per-cell measures (count, total volume, distance from the cell body) only where `config/movie_conditions.csv` says `whole_cell`.
  - **Movement is an upper limit:** in the 25 main-set recordings with a frame interval of 20 s or less, the median distance is 0.32 µm after one frame and 0.59 µm after 60 s, so part of it may be position jitter.
  - **Alignment jumps inflate movement:** where the drift correction jumps in some frames (27 of the 50 main-set recordings), the median distance moved is 0.64 µm per minute, against 0.32 µm in the rest. Report movement only from recordings with `alignment_jumps` = 0 in `per_movie.csv`.
  - **Repeated cells:** some recordings show the same cell (38, 41 and 45; 33 and 43; others were not checked).
  - **Image quality changes size and movement:** the original and the sharpened copy of one recording (nos. 16 and 44) give 0.24 vs 0.69 µm³ and 1.31 vs 0.59 µm/min.
  - **Crowded regions:** in long strings and cell bodies, outlines are cut differently from frame to frame, so tracks and lengths are less reliable there.
  - **Fission/fusion** is out of scope: no counts are reported.

---

## Project history

- `CHANGELOG.md`: dated record of every change (user and agents), with reasons and effects on results.
- `PROMPT_LOG.md`: the agents' session log (requests, decisions, handoff notes).

---

## Acknowledgments
Special thanks go to:

- Professor Geoffrey Zahn, for an abundance of teaching and guidance; this project was conducted to fulfill the course requirements for APSC 424: Supercomputing.
- Professor Bestman, for sourcing the data, patient explanation, and phenomenal support throughout the project.
- William & Mary High Performance Computing support, for their help with the cluster.

The authors acknowledge William & Mary Research Computing for providing computational resources and/or technical support that have contributed to the results reported within this paper. URL: https://www.wm.edu/it/rc
