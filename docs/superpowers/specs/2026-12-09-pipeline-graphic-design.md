# Pipeline graphic: design (short)

**Approved by the user 2026-12-09.**

## Intent
One graphic for pipeline users that shows (1) the architecture: every step, where it runs, the software,
and the files in and out; and (2) what each step does to the image, using the same frame of one movie.

## Goals / non-goals
- Goal: a tall image, read top to bottom. Pointer lines (arrows) show the data flow from step to step.
  Each row has a step box on the left (stage, place, software, file in -> out) and that step's image on the right.
- Goal: images are real pipeline products, or Stage 3 sub-steps recomputed with the pipeline's own
  functions (checked against the stored `mito_norm`).
- Non-goal: interactive page; new analysis; results beyond one small summary panel.
- Anti-goal: showing anything private. Only capture specifications are printed (voxel size, Z step, frame
  interval, frames, channel); no file name, date or construct code.

## Constraints
- **Data exemption (user, 2026-12-09):** this one figure may go on GitHub. The movie must not be from
  2025 or 2026; the script refuses such movies. Every other lab image stays private.
- `mito4d` venv has no matplotlib: draw with OpenCV + Pillow (DejaVu fonts), on a compute node (bora).
- Honest tool names: methods named after FIJI tools are Python implementations ("Fast4DReg method, Python").

## Approaches
1. **One tall static PNG (chosen):** works in README, write-up and slides.
2. Interactive HTML page: nicer to explore, but does not work in the README or the write-up.
3. Separate architecture diagram + image strip: easier to draw, but loses the one-to-one link between
   step and image that the user wants.

## Decided
- Example: run 3 no. 22 (2020 Spring, whole cell, cell body confirmed; also in the example folder).
- About 12 rows: `.sld` + name filter (lab PC) -> Globus -> scan/extract (Bio-Formats) -> raw contrast check
  -> drift correction -> crop + cell outline -> haze removal -> bleach correction -> normalisation
  -> ilastik probabilities -> watershed labels -> tracks -> distance from cell body -> results.
- Colour bands per stage; one fixed crop and frame throughout.
- Script `scripts/make_pipeline_graphic.py`; output to `run3_results/pipeline_graphic/`, plus a copy in
  `docs/` for GitHub after the user has seen it.

## Left to the builder
Exact crop, frame, colours, row heights, wording of the boxes.
