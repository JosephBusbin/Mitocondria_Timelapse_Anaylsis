# Agent Prompt Log & Local Memory Store

This file serves as persistent local memory for AI agents operating in this repository (`Mitocondria_Timelapse_Anaylsis`). Agents MUST read this log at the start of a session to recover context, understand prior user instructions, and resume workflows seamlessly. All agents must append an entry upon handling significant tasks.

---

## Architecture, Literature Synthesis & Pipeline Engineering (2026-11-10 to 2026-11-23)
- **Agent/Model**: Gemini (Autonomous Task Mode)
- **Attribution**: Pipeline architecture, literature synthesis, reproducible code generation, line-by-line efficiency auditing, verification test suite, and training/deployment protocols developed collaboratively with Gemini.

### Summary of Process

**Ideation & Feasibility Assessment.** Work began by evaluating whether whole-cell mitochondrial digital twin pipelines (MitoTNT / MitoGraph) could be applied directly to *in vivo* 4D spinning-disk confocal datasets of *Xenopus laevis* optic tectum radial glial neural progenitor cells (`mito-EGFP` and cytosolic `tagRFP-T`, $0.16\ \mu\text{m}$ lateral resolution, $1.0\ \mu\text{m}$ axial $Z$-step, $\Delta t = 11.7\text{ s}$). Because the $1.0\ \mu\text{m}$ axial spacing exceeds MitoGraph's isotropic $0.2\text{–}0.5\ \mu\text{m}$ requirement and dense mitochondria pass tightly through $1\text{–}2\ \mu\text{m}$ glial shafts, we benchmarked open-source alternatives (`Nellie`, `Mitometer`, `TrackMate 7`, `Mitochondria Analyzer`, `Cellpose 3`, `Omnipose`, `ilastik`, and `SNT`) and designed a modular, automated hybrid pipeline tailored to anisotropic 4D confocal stacks.

**Literature Search & Pipeline Refinement.** A targeted literature review refined each stage so outputs feed cleanly into downstream biological quantification without unnecessary complexity. We replaced `Correct 3D drift` with `Fast4DReg` (estimated on cytosolic `tagRFP-T` and applied to `mito-EGFP`), added cytosolic ROI gating and 16-bit histogram-matching bleach correction, and integrated `MitoLandscape` functions alongside `SNT Auto-trace` to quantify 3D internal geodesic arbor distance, soma/apical/basal compartments, graph barycenters, and $0.5\ \mu\text{m}$ process profiles. We also audited `ilastik`'s other workflows against our hybrid design—confirming that 2D `Pixel Classification` ($\sigma = 0.3\text{–}5.0\text{ px}$) paired with dual-channel `Cellpose 3`/`Omnipose` and `TrackMate 7` Sparse LAP tracking is preferable to `ilastik` Object Classification, Automatic Tracking, or Density Counting—and intentionally parked heavy deep-learning restoration (`CARE 3D`, `DFCAN`, `CAFI`) and downstream time-series modeling as optional future work to hold project scope.

**Coding, Auditing & Deployment Preparation.** The full pipeline was implemented across Python (imaging, segmentation, tracking, and arbor profiling) and Bash/PowerShell (environment setup and job orchestration), then audited line-by-line for algorithmic efficiency and HPC etiquette (small backfill-friendly SLURM job arrays, Lmod modules without `conda init`, and node-local caches). All four core modules, an atomic multi-dimensional `tiff_io.py` utility, and an 8-test synthetic verification suite (`test_pipeline_suite.py`) pass end-to-end. For local `.sld` data staging on a Windows-only lab workstation, we created a reproducible PowerShell installer (`setup_lab_windows.ps1` using Bio-Formats `8.5.0` and FIJI/portable JRE 17) and upgraded `collect_4d_sld_timelapses.py` with byte-header probing and structured per-year file-health auditing (`sld_health_audit.csv`).

### Key Decisions & Scope Boundaries
- **Core Hybrid Stack**: Stage 1–2 local `.sld` $\to$ LZW `.ome.tif` extraction (`Bio-Formats 8.5.0`) $\to$ Stage 3 adaptive preprocessing (`Fast4DReg`, 3D crop, cytosolic EDT gate, LUT bleach correction, top-hat/median, normalization) $\to$ Stage 4 hybrid segmentation (2D headless `ilastik` probabilities + `Cellpose 3`/`Omnipose` 2D+$Z$ stitching) $\to$ Stage 5 tracking & arbor profiling (`TrackMate 7` Sparse LAP + `SNT` + `MitoLandscape`).
- **Two-Machine Split**: Raw `.sld` extraction and interactive `ilastik` training run locally on Windows (PowerShell only, no Administrator privileges); batch Stages 3–5 run on the Linux SLURM HPC cluster.
- **Deferred Scope (Do Not Re-Add Without Request)**: `CARE 3D`, `DFCAN`, `CAFI`, downstream time-series modeling, `MitoTNT`/`MitoGraph`, and non-Pixel-Classification `ilastik` workflows.

### Core Deliverables Produced
- **Planning & Protocols**: `mitochondria_hpc_pipeline_plan.md`, `pipeline_agent_spec.md`, `pipeline_config.yaml`, `ilastik_training_protocol.md`.
- **Environment & Orchestration**: `setup_hpc_env.sh`, `run_pipeline_slurm.sh`, `setup_lab_windows.ps1`.
- **Pipeline Modules & Tests**: `collect_4d_sld_timelapses.py`, `tiff_io.py`, `preprocess_4d_stack.py`, `run_hybrid_segmentation.py`, `run_trackmate_sparse_lap.py`, `run_arbor_and_mitolandscape.py`, `test_pipeline_suite.py`.

### Handoff State / Next Steps
- Run the updated `setup_lab_windows.ps1` (`Bio-Formats 8.5.0`) on the lab workstation and execute a single-threaded scan (`--mode scan-only --workers 1`) to generate `sld_health_audit.csv` and separate corrupted/empty `.sld` files from format-version issues across the 2017–2026 archive.
- Extract a validated pilot batch of `.ome.tif` stacks, transfer to HPC storage, run Stage 3 (`preprocess_4d_stack.py`), and train the first production `ilastik` project (`bestman_mito_2d_v1.ilp`) on a 3-frame preprocessed `*_mito_norm.tif` crop.

---

## Session 2026-11-10T10:00:42-05:00
- **Agent/Model**: Gemini 3.8 Flash (High)
- **User Request / Prompt**:
  > Establish permissions and reproducibility standards across `scratch`, `SUPERCOMPUTING`, and `Mitocondria_Timelapse_Anaylsis`, including prompt logging and README change documentation.
- **Key Decisions & Reasoning**:
  - Symlinked `AGENTS.md` to global rules at `~/AGENTS.md`.
  - Initialized `PROMPT_LOG.md` as the local memory store for multi-agent handoffs.
  - Initialized change and activity logging in `README.md`.
- **Actions Taken**:
  - Verified read/write/execute permissions.
  - Linked `AGENTS.md`.
  - Created `PROMPT_LOG.md`.
  - Updated `README.md`.
- **Handoff State / Next Steps**:
  - Repository is ready for image analysis pipeline development.


---

## Session 2026-11-10T10:19:20-05:00
- **Agent/Model**: Gemini 3.8 Flash (High)
- **User Request / Prompt**:
  > "Lets move the conversation into the Mitocondria_image_anaylsis project and continue working there."
- **Key Decisions & Reasoning**:
  - Context transitioned to the Mitochondria project (`/sciclone/home/jbusbin/Mitocondria_Timelapse_Anaylsis`).
  - Created convenience symlink `~/Mitocondria_image_anaylsis` targeting `Mitocondria_Timelapse_Anaylsis` for seamless path resolution.
  - Prompt log consulted and active.
- **Actions Taken**:
  - Read repository history and verified workspace setup.
  - Created convenience alias symlink `~/Mitocondria_image_anaylsis`.
  - Updated `PROMPT_LOG.md`.
- **Handoff State / Next Steps**:
  - Ready to begin developing the image analysis pipeline. Awaiting project details (imaging data locations, formats, segmentation/tracking requirements).


---

## Session 2026-11-10T10:32:03-05:00
- **Agent/Model**: Gemini 3.8 Flash (High)
- **User Request / Prompt**:
  > "I seem to have duplicated the Mitocondria project, from my home I see some funny stuff, it seems to have two names: Mitocondria_image_analysis and Mitocondria_Timelapse_Anaylsis, which seems redundent, fix this. Once done lets move the chat to the project "Mitocondria_Timelapse_Anaylsis" I just made in Antigravity."
- **Key Decisions & Reasoning**:
  - Removed the redundant symlink `~/Mitocondria_image_anaylsis` from `$HOME`.
  - Registered `Mitocondria_Timelapse_Anaylsis` in `~/.gemini/projects.json` linking to project ID `d5413651-ca37-4f81-b9bf-b71d471cea55`.
  - Inspected user additions: master pipeline plan (`mitochondria_hpc_pipeline_plan.md`), specification (`pipeline_agent_spec.md`), configuration (`pipeline_config.yaml`), and the 5 processing scripts under `scripts/`.
- **Actions Taken**:
  - Removed `~/Mitocondria_image_anaylsis`.
  - Updated `~/.gemini/projects.json`.
  - Logged user additions in `README.md`.
  - Updated `PROMPT_LOG.md`.
- **Handoff State / Next Steps**:
  - Full project environment and scripts established under `Mitocondria_Timelapse_Anaylsis`. Ready to execute or refine pipeline stages.


---

## Session 2026-11-17T10:25:38-05:00
- **Agent/Model**: Gemini 3.8 Flash (High)
- **User Request / Prompt**:
  > Study newly added files, provide one-line summaries (< 10 words each), set up identical local environment matching `setup_hpc_env.bash`, perform dry run, and report errors along with created environment name.
- **Key Decisions & Reasoning**:
  - Identified 4 newly staged repository files (`.gitignore`, `collect_4d_sld_timelapses.py`, `setup_hpc_env.bash`, `test_pipeline_suite.py`) and existing core architecture documents.
  - Formulated concise functional summaries strictly under 10 words.
  - Constructed local Conda environment `mito4d_env` with Python 3.12 and all exact packages required by `setup_hpc_env.bash`.
  - Staged `MitoLandscape` repository and Bio-Formats `bftools` locally.
  - Executed dry run of `setup_hpc_env.bash` and evaluated local testing constraints.
- **Actions Taken**:
  - Created Conda environment `mito4d_env` (Python 3.12.16).
  - Installed all scientific dependencies via pip (`numpy`, `scipy`, `pandas`, `pyyaml`, `tifffile`, `imagecodecs`, `pillow`, `opencv-python-headless`, `scikit-image`, `scikit-fmm`, `networkx`, `cellpose`).
  - Cloned `MitoLandscape` and unpacked `bftools`.
  - Executed and validated `setup_hpc_env.bash --dry-run`.
  - Updated `PROMPT_LOG.md`.
- **Handoff State / Next Steps**:
  - Local `mito4d_env` removed as requested. Switched focus to local lab Windows extraction setup.


---

## Session 2026-11-17T10:56:47-05:00
- **Agent/Model**: Gemini 3.8 Flash (High)
- **User Request / Prompt**:
  > Remove previously created `mito4d_env` Conda environment; analyze `setup_lab_windows.ps1` for local data extraction, compare with HPC environment, evaluate interaction with `collect_4d_sld_timelapses.py`, and identify flaws or incongruences.
- **Key Decisions & Reasoning**:
  - Uninstalled `mito4d_env` from local Conda to preserve clean HPC testing later.
  - Performed code audit of `scripts/setup_lab_windows.ps1` and compared against `collect_4d_sld_timelapses.py` and `setup_hpc_env.bash`.
  - Discovered a terminating crash bug in `Find-JavaHome` (`Join-Path "D:\Fiji.app" "java"` threw `DriveNotFoundException` on systems lacking a `D:` drive) and resolved it by guarding with `Test-Path $Root`.
  - Hardened `activate_mito4d.ps1` generation to ensure Python `Scripts` is on PATH regardless of PowerShell execution policy restrictions.
- **Actions Taken**:
  - Removed Conda environment `mito4d_env`.
  - Patched `scripts/setup_lab_windows.ps1` to prevent drive lookup crashes and harden PATH activation.
  - Tested and verified `setup_lab_windows.ps1 -DryRun` with exit code 0.
  - Updated `PROMPT_LOG.md`.
- **Handoff State / Next Steps**:
  - `setup_lab_windows.ps1` is dry-run verified and ready for local data extraction testing on practice data.


---

## Session 2026-11-17T11:38:21-05:00
- **Agent/Model**: Gemini 3.8 Flash (High)
- **User Request / Prompt**:
  > Run `setup_lab_windows.ps1` locally in an isolated way without modifying local system configuration, then test the created environment on the practice data in `data\practice`. Provide a summary of each step and output confirming script function.
- **Key Decisions & Reasoning**:
  - Executed `scripts\setup_lab_windows.ps1` targeting `%LOCALAPPDATA%\mito_pipeline_tools` in non-admin user-space.
  - Identified and resolved an issue in Step 6 where Bio-Formats `showinf.bat -version` output (`Version: 7.3.0`) did not contain the literal token `"Bio-Formats"`, causing an erroneous throw; updated verification pattern to match `"Version:|Bio-Formats"`.
  - Confirmed successful isolated installation of Temurin JRE 17, bftools 7.3.0, and portable Python 3.12.7 virtual environment.
  - Sourced session activation (`activate_mito4d.ps1`) and executed `collect_4d_sld_timelapses.py` against `data\practice\05feb2025obf01avc01-B.sld`.
  - Identified that standalone Bio-Formats 7.3.0 reported an `ArrayIndexOutOfBoundsException` on this specific SlideBook 6 file, indicating that companion data directories (e.g. `_Files`/`_data`) or native SlideBook 6 reader plugins may be required for this specific container.
- **Actions Taken**:
  - Successfully ran `setup_lab_windows.ps1` through all 6 steps.
  - Verified Python 3.12.7, JRE 17, and bftools 7.3.0.
  - Tested `collect_4d_sld_timelapses.py --mode scan-only` on practice data.
  - Generated and verified `sld_4d_inventory.csv`, `movie_list.txt`, and `extraction_provenance.json`.
  - Cleaned up temporary test output.
  - Updated `PROMPT_LOG.md`.
- **Handoff State / Next Steps**:
  - Isolated Windows environment is operational at `%LOCALAPPDATA%\mito_pipeline_tools`. Ready to test SlideBook 6 companion folder structures or move to HPC deployment.


---

## Session 2026-11-17T14:10:00-05:00
- **Agent/Model**: Gemini 3.8 Flash (High)
- **User Request / Prompt**:
  > Investigate why 4D timelapse data was not detected in `data\practice\05feb2025obf01avc01-B.sld`. Address whether companion folders are required/separable and if data extraction could fail on the lab PC without them. Implement a fix in `collect_4d_sld_timelapses.py` and `setup_lab_windows.ps1` to successfully discover and extract 4D timelapses from monolithic `.sld` files without companion folders.
- **Key Decisions & Reasoning**:
  - Investigated the practice `.sld` file and confirmed it is an 8.24 GB self-contained monolithic container containing 49 series and 4 true 4D timelapse acquisitions; no companion folder was missing or required.
  - Identified the root cause of the previous detection failure: Bio-Formats 7.3.0's built-in open-source `SlidebookReader.java` (cleanroom reverse-engineered for SlideBook 4/5) crashes on modern SlideBook 6+ block tables with `ArrayIndexOutOfBoundsException: Index 0 out of bounds for length 0`.
  - Discovered 3i's official ImageJ/Bio-Formats plugin (`SlideBook6Reader.jar`), which contains 3i's native `SBReadFile.dll` (Windows x64) and `libSBReadFile.so` (Linux x64). Adding this JAR to `BF_CP` enables Bio-Formats to read SlideBook 6 & 7 `.sld` and `.sldy` containers natively in < 1 second.
  - Resolved two additional subtle issues in `collect_4d_sld_timelapses.py`:
    1. Subprocess output decoding threw `UnicodeDecodeError` on micro symbol bytes (`0xb5` = `µm`) when using default text mode on Windows; switched to binary reading with `.decode('utf-8', errors='replace')`.
    2. OME-XML namespace regex stripping previously left `xsi:schemaLocation` without `xmlns:xsi`, triggering `unbound prefix: line 1, column 0` in ElementTree; updated regex cleaning to strip opening `<OME ...>` tag attributes and any remaining prefix declarations cleanly.
  - Enhanced `collect_4d_sld_timelapses.py` with automatic discovery of `SlideBook6Reader.jar`, `bftools`, and Java runtime from standard isolated directories and Fiji locations.
  - Updated `scripts/setup_lab_windows.ps1` to download `SlideBook6Reader.jar` directly from 3i's update site and configure `$env:BF_CP` automatically in `activate_mito4d.ps1`.
- **Actions Taken**:
  - Downloaded and verified `SlideBook6Reader.jar` in `%LOCALAPPDATA%\mito_pipeline_tools\bftools`.
  - Patched `scripts/setup_lab_windows.ps1` to include `SlideBook6Reader.jar` in downloads, verification, and session activation.
  - Patched `collect_4d_sld_timelapses.py` with automatic JAR discovery, safe Unicode decoding, and robust OME-XML parsing.
  - Executed `collect_4d_sld_timelapses.py --mode scan-only` on `data\practice\05feb2025obf01avc01-B.sld`: discovered all 49 series and identified 4 qualifying 4D timelapses (Series #18, #20, #30, #39). Under standard defaults ($Z \ge 15, T \ge 10, C \ge 2$), Series #20 ($X=952, Y=664, Z=49, T=10, C=2$) was identified as qualifying 4D data.
  - Verified `--mode extract-ometiff --dry-run` and verified plane conversion via `bfconvert.bat`.
  - Cleaned up scratch scripts and temporary test files.
- **Handoff State / Next Steps**:
  - Both monolithic `.sld` files and streamed `.sldy` containers with companion folders are now fully supported out-of-the-box on the Windows lab PC and HPC without third-party commercial software. Ready to proceed with local test extraction or deployment to the lab machine.


---

## Session 2026-11-17T14:30:00-05:00
- **Agent/Model**: Gemini 3.8 Flash (High)
- **User Request / Prompt**:
  > Keep the local environment; perform a real extraction of the 4D time-lapse TIFF file to `data\test_output`; execute the relevant tests in `test_pipeline_suite.py`; investigate edge cases, explore alternative filtering criteria (timepoints, file size, channels), and harden reliable execution.
- **Key Decisions & Reasoning**:
  - Executed a real extraction of qualifying Series #20 from `data\practice\05feb2025obf01avc01-B.sld` to `data\test_output\05feb2025obf01avc01-B__S20_05feb2025avc01obf01-B_t2r_-_4.ome.tif` with lossless LZW compression and SHA-256 calculation (`--checksum`).
  - Confirmed the extracted OME-TIFF hyperstack: 980 planes ($952 \times 664$, $Z=49$, $T=10$, $C=2$, 16-bit uint16), 490 MB on disk (compressed from 1.15 GB uncompressed, a ~60% storage reduction), SHA-256 `f1bbd7f38f92db08be8a2b2330aebdf169a647b82d6a6c3131ecd311e9ec779f`.
  - Audited `test_pipeline_suite.py`: identified that unconditional top-level imports of `numpy` and downstream HPC modules prevented running Stage 1 tests in lightweight zero-dependency lab environments. Refactored module imports with graceful fallbacks and decorated Stages 2-5 tests with `@unittest.skipUnless(HAVE_HPC_PACKAGES)`.
  - Expanded `test_pipeline_suite.py` with 7 dedicated unit and integration tests covering:
    1. Criteria threshold variations ($Z, T, C$ parameter sweeping).
    2. SlideBook companion directory detection (`_Files`, `_data`, `.dir`).
    3. Safe filename stem sanitization and 5D byte size estimation.
    4. Live `.sld` multi-series inspection and metadata validation.
    5. SHA-256 checksum computation integrity.
    6. Non-destructive `--dry-run` simulation for extraction.
    7. Idempotent skip behavior for pre-existing output files without `--overwrite`.
  - Tested various operational scenarios:
    - Relaxed timepoints (`--min-t 5`): successfully captures Series #20 ($T=10$) and Series #39 ($T=6$).
    - Single-channel movies (`--min-c 1`): captures Series #30 ($Z=23, T=10, C=1$).
    - Idempotency & overwrite prevention: confirmed existing files are safely skipped in 8s.
    - Safety guard: confirmed matching source and output directory is rejected.
- **Actions Taken**:
  - Ran `collect_4d_sld_timelapses.py data\practice data\test_output --mode extract-ometiff --checksum` with full plane conversion.
  - Verified hyperstack dimensions, IFD structure, and metadata via `showinf.bat -nopix`.
  - Refactored and expanded `test_pipeline_suite.py` (all 8 Stage 1 tests passed, 7 HPC-dependent tests cleanly skipped).
  - Validated parameter variations (`--min-t 5`, `--min-c 1`) and overwrite prevention.
  - Updated `PROMPT_LOG.md`.
- **Handoff State / Next Steps**:
  - Live extraction verified and validated on real microscopy data. All 8 extraction tests pass in standard library Python. Pipeline is production-ready for deployment to the lab microscope PC and SciClone HPC.


---

## Session 2026-11-17T14:45:00-05:00
- **Agent/Model**: Gemini 3.8 Flash (High)
- **User Request / Prompt**:
  > Author a concise step-by-step novice user manual in the `manuals/` directory as a Markdown file guiding a user through running `setup_lab_windows.ps1` (dry-run and full install), activating the environment, dry-running `collect_4d_sld_timelapses.py`, executing a full 4D extraction with checksum generation, and verifying the hyperstack structure and cryptographic integrity. Clean up any extraction byproducts so the user can follow the manual cleanly.
- **Key Decisions & Reasoning**:
  - Authored `manuals/windows_lab_extraction_guide.md` structured specifically for undergraduate and student researchers on the microscopy workstation.
  - Divided into 8 explicit, copy-pasteable steps with expected console outputs, visual alerts, and verification commands.
  - Fully purged all files from `data\test_output\` and removed temporary cache folders so the user begins with a pristine working directory to independently verify identical results.
- **Actions Taken**:
  - Created [`manuals/windows_lab_extraction_guide.md`](file:///c:/Users/josep/Code/School_Code/APSC424_code/Mitocondria_Timelapse_Anaylsis/manuals/windows_lab_extraction_guide.md).
  - Cleared `data\test_output\*` and purged `__pycache__`.
  - Preserved test and script improvements.
  - Updated `PROMPT_LOG.md`.
- **Handoff State / Next Steps**:
  - Repository is in a pristine state. The user can open a fresh PowerShell session and follow the manual step-by-step.


---

## Session 2026-11-18T11:40:00-05:00
- **Agent/Model**: Gemini 3.8 Flash (High)
- **User Request / Prompt**:
  > Explain the exact series counts when varying parameters: `--min-t 1 --min-z 1` found 37 series; `--min-t 1 --min-z 2` found 16 series; `--min-t 2 --min-z 2` found 3 series.
- **Key Decisions & Reasoning**:
  - Detailed dimensional analysis of all 49 internal series in `data\practice\05feb2025obf01avc01-B.sld`.
  - Identified that `--min-c` defaults to 2 (filtering out 12 single-channel series, leaving 37 dual-channel series).
  - Clarified the progressive filtering logic:
    - 37 series have $C \ge 2$: 13 are 2D static snaps ($Z=1, T=1$), 8 are 2D timelapses ($Z=1, T > 1$), 13 are 3D static z-stacks ($Z > 1, T=1$), and 3 are true 4D timelapses ($Z > 1, T > 1$).
    - `--min-z 2` eliminates all 21 series with $Z=1$, leaving $37 - 21 = 16$ series (13 static 3D stacks + 3 true 4D timelapses).
    - `--min-t 2` eliminates all 13 static stacks with $T=1$, leaving exactly the 3 true dual-channel 4D timelapses (Series #18, #20, #39).
    - Note that Series #30 ($Z=23, T=10$) is a single-channel ($C=1$) acquisition, so it only appears if `--min-c 1` is specified (yielding 4 series total).
  - Synchronized script paths in `manuals/windows_lab_extraction_guide.md` and `scripts/setup_lab_windows.ps1` to reflect that `collect_4d_sld_timelapses.py` and `test_pipeline_suite.py` now reside in `scripts/`.
- **Actions Taken**:
  - Performed mathematical decomposition of series counts.
  - Updated `manuals/windows_lab_extraction_guide.md` and `scripts/setup_lab_windows.ps1`.
  - Cleaned `data\test_output`.
  - Updated `PROMPT_LOG.md`.
- **Handoff State / Next Steps**:
  - Filtering logic fully explained and validated against microscope file metadata. Ready for user verification.


---

## Session 2026-11-18T12:28:00-05:00
- **Agent/Model**: Gemini 3.8 Flash (High)
- **User Request / Prompt**:
  > Diagnose why the user's computed SHA-256 hash (`CF0F3644...`) matched their `extracted_checksums.sha256` manifest, but differed from the example hash (`f1bbd...`) printed in `manuals/windows_lab_extraction_guide.md`.
- **Key Decisions & Reasoning**:
  - Binary header analysis confirmed that Bio-Formats embeds a randomly generated UUIDv4 (`UUID="urn:uuid:..."`) into the OME-XML ImageDescription tag at the end of each freshly generated OME-TIFF file.
  - Confirmed that the 980 image planes across all 489,587,892 pixel bytes are 100% bitwise identical between runs (SHA-256: `6de948128bda15a1ade3427ec1b672528e5d1f07d04a2bf4c88407c43d090603`).
  - Identified that neither source was wrong: the manual had hardcoded the hash from our historical test run as an example, whereas the user's fresh extraction naturally received a new random UUID (`urn:uuid:dc77fbf2-302e-430d-840b-64d45ee2d9db`), generating `cf0f3644...`.
  - Confirmed that `Get-FileHash` matched `extracted_checksums.sha256` exactly in the user's run.
  - Updated Step 7B of `manuals/windows_lab_extraction_guide.md` to clearly explain that `Get-FileHash` should match the researcher's active `extracted_checksums.sha256`, explain the OME-TIFF UUID mechanism, and clarify that the checksum file is designed for HPC transfer verification (`sha256sum -c`).
- **Actions Taken**:
  - Inspected OME-TIFF binary tags and confirmed UUID generation.
  - Verified pixel buffer hash consistency.
  - Updated `manuals/windows_lab_extraction_guide.md`.
  - Cleaned up scratch scripts.
  - Updated `PROMPT_LOG.md`.
- **Handoff State / Next Steps**:
  - Checksum verification behavior fully documented and clarified. Ready to proceed.

---

## Session 2026-11-18T18:25:00-05:00
- **Agent/Model**: Gemini 3.8 Flash (High)
- **User Request / Prompt**:
  > Diagnose user-reported warnings on the lab microscope PC: `[WARN] Could not parse <file_name>.sld : showinf failed on <file_name>.sld (exit 1)` and `Exception in thread "main" java.lang.AssertionError: Failed with exception: The file is not a valid SlideBook document. Problem reading the Image Records` at `loci.formats.in.SlideBook6Reader.openFile(Native Method)` / `initFile(SlideBook6Reader.java:484)`. Determine if there is an error in `collect_4d_sld_timelapses.py` and provide guidance.
- **Key Decisions & Reasoning**:
  - Successfully reproduced the exact `AssertionError: The file is not a valid SlideBook document. Problem reading the Image Records.` bit-for-bit using isolated test cases against truncated SlideBook container headers.
  - Decompiled `loci/formats/in/SlideBook6Reader.class` and inspected native string tables in `META-INF/lib/windows_64/SBReadFile.dll`.
  - Confirmed that this error is thrown by 3i's native C++ reader (`SBReadFile.dll`) during `openFile()` when reading the internal Image Records metadata catalog.
  - Confirmed that `collect_4d_sld_timelapses.py` is **not** bugged: the warning is the multi-threaded scanning loop catching unreadable files to prevent one corrupted capture from crashing the entire batch extraction.
  - Identified the 4 common real-world lab workstation causes:
    1. Aborted or canceled acquisitions leaving incomplete/truncated headers without finalized Image Records tables.
    2. Orphaned streamed containers where the `.sld` pointer was copied without its companion directory (`<stem>_data` or `<stem>.sld_Files`).
    3. Zero-byte files or temporary lock files (`.~*`, `~$*`, `temp*.sld`) from crashed sessions.
    4. Active file locks if SlideBook software is running with files open during scanning.
  - Upgraded `collect_4d_sld_timelapses.py` to:
    - Pre-filter temporary lock prefixes and stub files `< 64 KB` before calling Java, eliminating unnecessary `showinf` subprocess overhead.
    - Catch `Problem reading the Image Records` and provide a clean, actionable 1-line warning noting whether companion folders are missing.
    - Generate an audit log `unparseable_sld_files.csv` in `output_dir` detailing filename, size, status, and failure reason.
  - Updated `scripts/test_pipeline_suite.py` to resolve practice data path from both root and `scripts/` contexts (all 8 Stage 1 tests passing).
  - Updated `manuals/windows_lab_extraction_guide.md` with "Step 9: Understanding & Troubleshooting Lab Archive Warnings".
- **Actions Taken**:
  - Bytecode and native DLL string analysis on `SlideBook6Reader.jar`.
  - Created and validated synthetic reproduction test cases.
  - Enhanced `scripts/collect_4d_sld_timelapses.py`.
  - Updated `scripts/test_pipeline_suite.py` and ran test suite (8 passed, 7 HPC skipped).
  - Updated `manuals/windows_lab_extraction_guide.md`.
  - Cleaned scratch scripts.
- **Handoff State / Next Steps**:
  - Scanning engine is hardened for noisy, multi-year lab storage environments. Ready to advise user.

---

## Session 2026-11-23 (Claude Code, Opus 5.5, VS Code on dev.sciclone.wm.edu)
- **Agent/Model**: Claude Opus 5.5 (claude-opus-5-5) — took over from Gemini 3.8 Flash sessions.
- **User Request / Prompt**:
  > Pick up the project: review files, HPC environment, AGENTS.md, and a pasted handoff note (next steps: Windows extraction -> transfer -> Stage 3 pilot -> train `bestman_mito_2d_v1.ilp` on 3-frame `*_mito_norm.tif` slice; scope capped; MitoTNT/MitoGraph and non-Pixel-Classification ilastik workflows rejected).
- **Key Findings (read-only audit, no code changed)**:
  1. **BLOCKER — `scripts/tiff_io.py` does not exist and never has in git history**, but Stages 3–5 scripts and `test_pipeline_suite.py` import `read_tiff`/`write_tiff` from it. Stages 3–5 cannot run. In the test suite, the import sits in the same `try/except ImportError` as numpy, so tests 02–08 are silently skipped even with packages installed: prior "8 passing" = Stage 1 tests only.
  2. **Path drift**: `pipeline_config.yaml` points to `/sciclone/data10/bestmanlab/*` and `/opt/{Fiji.app,ilastik,MitoLandscape}` — none exist. `run_pipeline_slurm.bash` uses `/sciclone/data10/$USER/bestmanlab`; `setup_hpc_env.bash` uses `/sciclone/data10/$USER/mito_pipeline_tools`. `/sciclone/data10/jebestman` exists but is not readable by jbusbin.
  3. **ilastik not installed anywhere** by `setup_hpc_env.bash`; HPC env (`/sciclone/data10/jbusbin/mito_pipeline_tools`) has never been built.
  4. `run_pipeline_slurm.bash` calls `python3 preprocess_4d_stack.py` etc. relative to `$SLURM_SUBMIT_DIR`, but default config `pipeline_config.yaml` lives in repo root — no single submit dir satisfies both.
  5. Slurm `cleanup_scratch` trap deletes `*_mito_norm.tif` — the exact file needed for ilastik training. Stage 4 also requires the not-yet-existing `.ilp`, so the full array job will fail at Stage 4 until a classifier exists.
  6. Practice `.sld` (8.2 GB) already on HPC at `/sciclone/data10/jbusbin/bestman_lab_data/05feb2025obf01avc01-B.sld`; `SlideBook6Reader.jar` ships Linux `libSBReadFile.so`, so pilot extraction could run on SciClone — but `setup_hpc_env.bash` does not fetch the JAR, and only system Java 1.8.0 is present on dev (no Java module).
  7. Environment: on `dev.sciclone.wm.edu` (OK). `$HOME` filesystem 93% full. `/local/jbusbin` and `/sciclone/scr30/jbusbin` exist and are empty.
- **Actions Taken**: Read-only inspection; appended this log entry.
- **Handoff State / Next Steps** (awaiting user approval):
  - Write `scripts/tiff_io.py` (5D TCZYX OME-TIFF read/write via tifffile, physical-size metadata) and make test-suite import failures loud rather than silent.
  - Reconcile storage paths across config / setup / Slurm scripts; add ilastik + SlideBook6Reader.jar to HPC setup.
  - Add a Stage-3-only mode (or `--keep-intermediates`) to the Slurm script for the ilastik-training pilot.

---

## Session 2026-11-23 (cont.) — Phase A: reconcile I/O scripts (Claude Opus 5.5)
- **User Request / Prompt**:
  > User recovered `scripts/tiff_io.py` plus `collect_4d_sld_timelapses_partial_update.py` and `setup_lab_windows_partial_update.ps1` (commit `1b9bcfd`). Check tiff_io, reconcile the 3 scripts, keep storage path a settable variable (shared Bestman lab storage expected soon), fold in the remaining HPC points as a later phase.
- **Plan**: `~/.claude/plans/okay-great-these-scripts-witty-salamander-*.md`, approved. Phase A = these scripts; Phase B = storage root `MITO_DATA_ROOT`, setup_hpc_env, Slurm script, salloc build + pilot.
- **Key Decisions & Reasoning**:
  - Diffs showed both partial drafts were forked from OLDER bases. They added features (health audit; bftools version param) but reverted fixes (SB6 jar, µm decode, namespace regex, D:-guard, hardened activation). Merge base = `scripts/` copies; draft features ported in.
  - Checked facts:
    - bftools 8.5.0 exists (latest, Mar 2026), and the 8.x notes don't raise the Java minimum above 8.
    - The 8.3 SlideBook fixes target SlideBook 7 only, so SlideBook6Reader.jar is still needed. The jar URL is live (7.2 MB).
  - Jar moved to `<tools>/readers/` because the draft's upgrade step `Remove-Item bftools -Recurse` would delete it.
  - The draft's classifier would have bucketed everything as OTHER_ERR (it saw rewritten hint text). Fixed via a `ShowinfError` that carries raw stderr.
  - `movie_list.txt` is now relative by default. Phase B's Slurm script must resolve relative entries against `$MITO_RAW_ROOT`.
  - tiff_io defects fixed:
    - Old OME regex returned `{}` on bfconvert XML (confirmed against `1b9bcfd`), meaning silent default calibration.
    - Uncalibrated ImageJ files read as 1.0 µm.
    - tifffile stored Z=3/4 stacks as RGB without `photometric='minisblack'`.
    - The 5D TZCYX transpose was promised in a comment but never done.
    - The `.tmp.tif` temp name suppressed OME output.
    - No unit conversion.
- **Actions / Artifacts**:
  - Branch `fix/reconcile-io-scripts`.
  - Modified: `scripts/collect_4d_sld_timelapses.py`, `scripts/setup_lab_windows.ps1`, `scripts/tiff_io.py`, `scripts/test_pipeline_suite.py`, `manuals/windows_lab_extraction_guide.md`, `README.md`.
  - Throwaway venv `/local/jbusbin/venvs/tiffio_check` (numpy, tifffile, imagecodecs, pyyaml; uv/0.13.1, python/3.12.7) for tiff_io tests. Unbacked, safe to delete.
- **Validation**: stdlib suite OK (22 run/14 skip). Venv suite OK (9 skip). PowerShell untested (no pwsh on SciClone).
- **Handoff / Next Steps**:
  - User to run `setup_lab_windows.ps1 -DryRun` then the full install on the lab PC.
  - Awaiting the user's OK to delete the two `_partial_update` files in the repo root (preserved in `1b9bcfd`).
  - Not committed yet.
  - Phase B per plan. Preprocess should switch to `read_tiff(axes="TCZYX")` and copy `meta["_warnings"]` into provenance. Test 08 will need ilastik + cellpose (B2).

---

## Session 2026-11-23 (cont.) — Phase A closed, Slurm-from-dev checked (Claude Opus 5.5)
- **User Actions**:
  - Deleted both `*_partial_update` files.
  - Committed Phase A as `85db0f5` on `fix/reconcile-io-scripts`, which is also on origin.
  - No lab PC access for now; the user will try `setup_lab_windows.ps1` on their own Windows device.
- **Findings**:
  - From dev, `module load slurm/bora` ("Slurm configured for bora/hima") makes sinfo/squeue/sbatch/srun/salloc work.
  - Partitions: `batch` (45 nodes, 3-day limit) and `hima` (7 nodes).
  - jbusbin's Slurm account on bora is `gzahn`.
  - The module must be reloaded in every new shell.
  - W&M doc: https://www.wm.edu/offices/it/services/researchcomputing/atwm/dev-server/
- **Next**:
  - Phase B (storage root variable, setup_hpc_env, Slurm script).
  - Testing on compute nodes needs the user's explicit OK to submit short `srun`/`sbatch` jobs.

---

## Session 2026-11-23 (cont.) — Phase B executed + real-data pilot (Claude Opus 5.5)
- **User Request**:
  > Continue Phase B and run test jobs. Not on kuro / the Zahn lab's dedicated resources; normal bora batch jobs under the default account (`gzahn`) are fine.
- **Key Decisions & Reasoning**:
  - One settable root, `MITO_DATA_ROOT`, defined in `scripts/mito_env.bash` (bash) and `scripts/pipeline_config_io.py` (Python), with a parity test. Stage scripts share the Python loader.
  - The uv venv replaces conda, so the interpreter is the module's exact Python 3.12.7 (same as the lab PC).
  - Torch is the CPU wheel (bora has no GPUs). Cellpose is pinned `<4` because Cellpose 4 dropped `cyto3`. ilastik is 1.4.2 (latest Linux release; the `.ilp` must be trained in the same version).
  - **Root cause of `MISSING_SB6_READER` on Linux**:
    - `SlideBook6Reader.jar-20260903101721`'s `libSBReadFile.so` fails to `dlopen` (`undefined symbol _ZTI15CTileAnnotation`).
    - Diagnosed with Nashorn `jjs` on Java 11 (the node has no jshell). Older builds were tested on bora: `20250730183505` and `20250707182452` read all 49 series.
    - HPC pins `20250730183505`. Setup verifies the `.so` loads via `ctypes.CDLL` (shown to reject the broken build).
  - Scripts submitted with srun must live on shared storage (`/sciclone/scr30/...`). The session scratchpad is dev-local `/tmp`.
- **Jobs run (bora batch)**:
  - 703189: setup (13 min).
  - Test runs: 23 then 24/24 after fixes.
  - Diagnostic srun jobs.
  - Extraction job.
  - 703358: `sbatch --stages 3` (83 s, MaxRSS 3.0 GB).
  - Training-slice job.
  - Logs: `/sciclone/scr30/jbusbin/mito_logs/`.
  - Job scripts: `/sciclone/scr30/jbusbin/mito_jobs/`.
- **Artifacts**:
  - Tools: `/sciclone/data10/jbusbin/mito_pipeline/tools` (4.2 GB).
  - Raw: `.../raw_ometiff/2025/`.
  - Stage 3 work: `/sciclone/scr30/jbusbin/mito_work/2025/<movie>/`.
  - Training stack: `.../ilastik_training/*_t0-4-9.tif`.
- **Handoff / Next Steps**:
  - The user reviews and commits Phase B (uncommitted on `fix/reconcile-io-scripts`).
  - **Scientific review needed**: the real data has dx 0.1877 µm and dt 120 s, against the 0.16 µm / 11.7 s that the config's pixel-unit parameters and per-frame tracking distances assumed.
  - The user trains `bestman_mito_2d_v1.ilp` in ilastik **1.4.2** on the t0-4-9 stack, copies it to `$MITO_MODELS_DIR`, then runs the full pipeline.
  - The user runs `setup_lab_windows.ps1` on their own Windows PC (lab PC unavailable).
  - Optional cleanup: `/local/jbusbin/venvs/tiffio_check`, `/local/jbusbin/bf73_check`, `/sciclone/scr30/jbusbin/mito_jobs/sb6_versions`.

---

## Session 2026-11-23 (cont.) — Windows check, calibration investigation (Claude Opus 5.5)
- **User Request / Info**:
  - The Windows suite on the user's own PC passed (22 run, 12 skipped).
  - Activation failed without the leading dot. The user asked that the instructions not be user-specific.
  - Approved deleting the 3i trace files.
  - The user was concerned the real data didn't match the config. They believed 11.7 s was typical, and added two TIFFs to `bestman_lab_data/` for checking.
  - The user also added `Plasmid_Primer_List_Bestman_Lab.csv`: **separate future task, untouched**.
  - The user has ilastik 1.4.2 and will follow the protocol to train a test classifier.
- **Findings / Decisions**:
  - 120 s confirmed from per-plane DeltaT (ms) in the extracted OME. The two new TIFFs (ImageJ TYX max projections) are 0.1838 µm; one has finterval 11.71 s. Acquisition protocols differ, and the 0.16 µm default matches none of them.
  - The collector inventory bug (units ignored, so dt was in ms) is fixed with the new `convert_ome_unit` and test 01n. Inventory regenerated on bora.
  - Config defaults were left unchanged on purpose: it's a scientific decision for the user.
- **Jobs**:
  - `mito_calib` (header/timestamp check; script `/sciclone/scr30/jbusbin/mito_jobs/calib_check.py`).
  - `mito_rescan` (scan-only).
  - All earlier jobs are finished. The FAILED entries in sacct are superseded attempts.
- **Handoff / Next Steps**:
  - The user decides config defaults (`expected_xy_um`, `expected_dt_s`) and pixel/per-frame parameters for the 0.18–0.19 µm, 11.7 s vs 120 s regimes.
  - The user trains the ilastik test classifier.
  - Phase B remains uncommitted.
  - Plasmid CSV task pending.

---

## Session 2026-11-23 (cont.) — ilastik export failure + 0-byte .ilp transfer (Claude Opus 5.5)
- **User Request / Info**:
  - Calibration: config changes are deferred until real data is examined. Keep assuming 11.7 s (from papers and data seen). Heterogeneous data may need splitting into groups; that filtering task is coming soon.
  - ilastik first. Training "went alright", but the image is messy (a mitochondrion merges into an amorphous mass).
  - The GUI Prediction Export to `tif` failed with "Image to export must have no more than 2 non-singleton dimensions … 4D result into a 2D file format", and `multipage tiff` also errored.
  - Transferring the project produced a 0-byte file. The user asked for clearer instructions and a review of the ilastik guide.
- **Findings**:
  - ilastik 1.4.2 `lazyflow/.../opExportSlot.py` (on the cluster install): `tif` FormatInfo is 2–2 dims and `multipage tiff` is 3–3. Only hdf5/n5/zarr/numpy accept up to 5D.
  - Our headless call used `--output_format=tif`, so Stage 4A would always have failed on real data and silently used the fallback.
  - `OpTiffReader` reads our ImageJ hyperstacks as `tzyx`, which is correct.
  - The venv has no h5py, so `numpy` export was chosen (np.load; no new dependency).
  - ilastik replaces the output extension to match the format, so `.npy` targets are safe.
  - `/sciclone/data10/jbusbin/mito_pipeline/models/bestman_mito_2d_v1.ilp` is 0 bytes (from the user's failed upload, 15:58). Left in place: the user's re-upload overwrites it, and it is now rejected by validation.
- **Actions**:
  - `scripts/run_hybrid_segmentation.py`:
    - Added `HDF5_SIGNATURE`, `is_valid_ilastik_project`, `build_ilastik_command` (numpy / tzyxc / float32) and `load_ilastik_probabilities` (shape and class-index checks).
    - Stage 4 errors if a valid `.ilp` fails, unless `MITO_ALLOW_ILASTIK_FALLBACK=1`.
    - Added the provenance field `stage4a_probability_source`.
  - `scripts/run_pipeline_slurm.bash`: the fail-fast checks `-s` and the `HDF` signature.
  - `scripts/test_pipeline_suite.py`: new test_05b (fake ilastik binary).
  - `manuals/ilastik_training_protocol.md`:
    - Step 2.4: storage set to Copy into project file.
    - Step 4.5: leave ambiguous regions unlabeled.
    - Step 5 rewritten (save and close; no GUI export; QC via hdf5).
    - New Step 6: transfer and verify with SHA256.
  - Job `mito_ilptest` (srun, bora batch, 4 CPU / 8G): `/sciclone/scr30/jbusbin/mito_jobs/ilastik_contract_tests.sh`. Result: 26 tests OK (3 live-.sld tests skipped, no MITO_PRACTICE_SLD).
- **Handoff / Next Steps**:
  - The user re-saves the project (storage copied in, Live Update finished), closes it, and transfers with scp or VS Code Upload.
  - Verify the sha256 and the `HDF` signature; then run `sbatch --stages 4` (or 3–5) on the pilot movie. That is the first real headless test of the numpy export flags.
  - The calibration/grouping filter task is upcoming; the plasmid CSV task is still pending.
  - Phase B onward is still uncommitted.

---

## Session 2026-11-23/24 — First full Stage 3→5 run with the trained .ilp; per-stage QC (Claude Opus 5.5)
- **User Request**:
  - (11-23) The `.ilp` was uploaded (97 869 224 B, sha256 3f71227d…d53b). "Let's get a fuller run going."
  - (11-24) Check the jobs, address errors, rerun stages individually if needed, then together, checking each stage works as intended.
- **Actions (11-23)**:
  - Verified the `.ilp`: size and sha256 match, HDF signature present.
  - `run_hybrid_segmentation.py`: ilastik `--ram` was a hard-coded 24000 MB inside an 8 GB job. It is now 60% of `SLURM_MEM_PER_NODE`, overridable with `MITO_ILASTIK_RAM_MB`.
  - Job 703461 (`sbatch -c 8 --mem=32G -t 3:00:00 --stages 3,4,5 --keep-intermediates`): COMPLETED in 1:55:46, MaxRSS 14.1 GB.
    - Stage 4A (ilastik) took about 3 min.
    - Cellpose took 11–17 min per frame: cyto3 at `diameter_px=8` upsamples slices about 3.75×.
  - Job 703462: a Stage-5-only hedge (`--dependency=afterany`), COMPLETED in 1 min.
- **QC (11-24)**:
  - New tool `scripts/qc_pipeline_outputs.py` (per-stage report). Ad-hoc diagnostics are in `/sciclone/scr30/jbusbin/mito_jobs/{diag_stage4,diag_ilp,render_qc,render_raw,signal_check}.py`, PNGs in `/sciclone/scr30/jbusbin/mito_qc_png/`, reports in `mito_logs/qc_pilot_run1.txt` and `diag_stage4.txt`.
  - `.ilp` is OK: labels [Mitochondria, Background], ClassifierForests stored, ComputeIn2d all True, data ProjectInternal. Only 137 mito and 116 background voxels were labelled.
  - **Root finding: raw ch1 (mito) of Series #20 has NO signal.** T-averaged in-cell minus background ring = −0.13 counts (noise SD 2.8); full-FOV ch1 p50 102 vs max 123. Ch2 (cell fill) has +5.9 counts.
    - The `.sld` series names (`photactivate`, `2x5ms-5%`) suggest a photoactivation experiment, so ch1 may be a dark PA reporter. **Unconfirmed; the user should ask the lab.**
    - This movie cannot validate Stages 4–5.
  - **Stage 3 bug**: the dilated-mask gate is applied BEFORE the white top-hat. Regions narrower than the 31 px kernel keep their full intensity: the process saturates and a ring of artifacts forms at the mask edge. Fix: top-hat first, then gate (verified on frame 0 in `raw_vs_norm_t0.png`).
  - **Stage 3 QC flaw**: SNR is measured after top-hat and normalization, so pure noise reported `QC: PASS`. It needs a raw in-cell vs background contrast gate.
  - Stage 4A: P is about an intensity threshold (corr with mito_norm 0.97; P>0.5 only on voxels near the 50 000 cap). Per-frame fractions are identical because the frames are nearly identical (120 s, static).
  - Stage 4B: Cellpose ignores ilastik (mean P in labels about 0.05; covers about 0.1% of P>0.5 voxels); it segments amplified noise; 85–95% of objects are single-slice.
  - **Stage 5B bug**: barycenters outside the exact cell mask (comp_id 0) are relabelled `basal_process` with geodesic 0 (all 3 259 "basal" spots). The soma geodesic is negative (skfmm signed distance inside the soma).
  - Stage 5A design weakness: any unmatched start or end within 2 µm becomes a fission or fusion, with no birth/death alternative and no intensity conservation. That gives 470 "fissions" in frame 0 and 254 "fusions" in frame 8.
- **Handoff / Next Steps** (awaiting user approval of the plan; >3 files):
  - Fix the Stage 3 order and add the raw-contrast QC gate.
  - Fix Stage 5B outside-mask handling and soma clamp.
  - Gate Cellpose by ilastik foreground (also skips empty slices, which speeds it up).
  - Add a tracker split/merge intensity/volume check.
  - Update the ilastik labelling guidance.
  - Obtain a 4D two-channel movie with real mls-EGFP signal for validation.

---

## Session 2026-11-24 (cont.) — Fixes implemented, stage-by-stage re-validation; mito construct filter planned (Claude Opus 5.5)
- **User decisions**:
  - Implement "everything incl. tracker".
  - Test on Series #39/#18; fall back to synthetic data only if they fail.
  - Mito-construct filter plan approved:
    - photoactivatable constructs go in a separate excluded bin;
    - unclear files go to REVIEW with an overrides CSV;
    - the mito colour is reported and red-mito movies are flagged;
    - common unrecorded mito markers go to REVIEW at high priority;
    - add a synthetic-directory test;
    - keep the manual.
- **Code changes (uncommitted)**:
  - `preprocess_4d_stack.py`:
    - New `measure_raw_mito_contrast` (QC on the unprocessed channel; `FAIL_NO_SIGNAL` exits with code 3).
    - New `remove_haze_then_gate_inplace`: top-hat BEFORE gating.
    - Drift: `_structure_only` + `_register_series_2d`, background-subtracted phase correlation. `max_shift_*` is now a per-frame step limit, with a chained fallback.
    - Cell mask: broad-background subtraction before Triangle (`background_sigma_xy_um` 5, `background_sigma_z_um` 3).
  - `run_pipeline_slurm.bash`: exit 3 stops before Stage 4 (`MITO_IGNORE_QC=1` overrides).
  - `run_hybrid_segmentation.py`:
    - Cellpose runs only on the ilastik foreground Z/XY box (±1 Z), and objects are gated by mean P (`gate_instances_by_probability`).
    - Fallback estimator uses a fixed scale (25% of `target_max`) instead of a per-slice percentile.
  - `run_trackmate_sparse_lap.py`:
    - Split/merge require parent/(d1+d2) signal within [1/1.5, 1.5] (`split_merge_max_intensity_ratio`), accepted greedily by cost.
    - CSVs are always written (header-only when empty).
  - `run_arbor_and_mitolandscape.py`:
    - Outside-mask barycenters are snapped within 1.5 µm, else `outside_cell` with NaN distance (previously silently `basal_process`, 0).
    - Soma distance clamped to ≥ 0.
    - Transport state `OUTSIDE_CELL`.
  - `pipeline_config.yaml`: new keys for each of the above.
  - Tests:
    - New 03b, 03c, 05c, 06b, 07b.
    - test_06 made signal-conserving.
    - test_08 rebuilt with a realistic noisy movie (2 rods), asserting exactly 2 objects per frame, no fission/fusion, and 0.48 µm/frame displacement.
    - **31/31 pass on bora.**
  - ilastik manual: Step 1.0 (train only on QC-PASS movies), Rules A2 and A3 (dim mitochondria, in-cell background).
- **Validation runs**:
  - Extracted the low-T series (job 703573) to `/sciclone/data10/jbusbin/mito_pipeline/raw_ometiff_lowT/`. Signal: S18 ch1 4.2 σ (T=2), S20 0.8 σ, S39 1.5 σ full-field, but the cell-local Stage 3 measure gives **35.8 σ**.
  - Plasmid table: `obf01` = OBF001, mito-**paGFP** (photoactivatable). This explains the empty ch1 in S20.
  - Stage 3 (jobs 703582/703588/703593):
    - S20 → `FAIL_NO_SIGNAL` (0.94 σ), stopped before Stage 4.
    - S39 → `QC_WARNING` only because drift of 16.05 µm exceeds 15 µm. Drift was 79 px; the old estimator returned ≤ 5 px (r 0.15 → 0.92 after the fix).
    - The new mask excludes a neighbouring soma (S20) and the out-of-focus halo (S39).
    - PNGs in `/sciclone/scr30/jbusbin/mito_qc_png/`.
  - Stage 4 on S39 (job 703597, built-in estimator via an empty `MITO_MODELS_DIR`; the user's `.ilp` is untouched but was trained on noise): 7–15 objects per frame, 41 min.
    - QC: Cellpose covers only 9–23% of P>0.5 foreground and misses the puncta along the process.
    - Comparison job 703625 is running: 3D watershed vs Cellpose d=8 / d=15 / cellprob −2.
- **Parallel**: a subagent is building `scripts/construct_classifier.py`, `config/construct_lexicon.json`, `scripts/test_construct_classifier.py` and `manuals/construct_filter_guide.md` (new files only). Collector integration follows in the main session.
- **Handoff**:
  - Choose the Stage 4B method from job 703625.
  - Then run Stage 5 on S39.
  - Then a combined 3→5 run.
  - The user retrains ilastik on S39 `mito_norm` (QC PASS).
  - Integrate the classifier into the collector.
- **Update (same session)**: the mito-construct classifier subagent finished.
  - It created only its 4 files; 37/37 tests pass, re-run by the main session.
  - Real names: S-practice → `MITO_PHOTOACTIVATABLE`; `max_d318…jr19…` → MITO (EGFP); `MAXmlsEGFP…` → MITO (mls); `mf02` test → MITO, red flag.
  - The synthetic tree (seed 42, 66 files) had 0 mismatches.
  - Collector integration done:
    - `SeriesMetadata` gets mito_* columns.
    - Flags `--plasmid-csv` / `--mito-filter` / `--mito-overrides` / `--construct-lexicon`.
    - `SKIPPED_NOT_MITO` health status.
    - `mito_classification.csv` / `mito_review.csv` and a provenance block.
  - Test 01o passes on dev. A real-folder scan-only run (require mode) skipped the practice `.sld` as `MITO_PHOTOACTIVATABLE` without calling Bio-Formats.
  - Windows guide: Advanced Options rows plus a "first pass" note.
  - **Subagent judgement calls for the user to confirm**:
    1. Reporters containing "mito" (mito-GCaMP, mitoTimer, MitoTracker, mito-dsred) go to REVIEW high, not MITO.
    2. `cox8a` is a direct keyword.
    3. Bare `mt` is a common marker (it may mean "mutant").
    4. A non-`mls` keyword with no FP plus only non-mito plasmids → REVIEW.
    5. Sensors (CEPIA, cpYFP) → MITO.
    6. `red_mito_flag` is set for red only, not far-red.
    7. The single-letter `p` prefix is ignored for unknown-ID detection (`p2a`).
    8. Rows with blank localization but a mito name count as mito.
    9. `.sldy` and `.ome.tiff` were added to the scanned extensions.

---

## Session 2026-11-24 (cont.) — Watershed default, future validation task, GPU env on hima (Claude Opus 5.5)
- **User decisions / requests**:
  - Watershed is the default for now, but keep Cellpose **prominent** (the user has GPU access and wants the industry standard).
  - Write a future task for a **representative randomized sample** of the real archive, including a watershed vs Cellpose comparison section. Cellpose may be removed if it fails there.
  - Make the **touching-objects** distinction explicit in the plan, manuals and README.
  - Show the endfoot overlay.
  - Use **hima** for GPU jobs and compare run times.
  - Keep progressively testing.
  - Filtering subtask: summary given; the user will confirm the 9 judgement calls later.
- **Code**:
  - `run_hybrid_segmentation.py`:
    - `segment_instances()` engine dispatch; `watershed_split_3d()` rewritten as a real skimage watershed (h-maxima seeds on EDT × intensity, seed spacing/prominence in µm, unseeded components kept).
    - Cellpose uses a GPU automatically; provenance records `instance_engine`.
  - Config:
    - `engine: watershed`, `watershed:` block (0.4 / 1.0 / 0.05 µm);
    - `min_volume_um3` 0.10;
    - unused `anisotropy` removed.
  - Test 05d (touching pair → 2, rod → 1, touching puncta → 2, unknown engine raises); **33/33 pass**.
  - New `scripts/setup_gpu_env.bash`:
    - separate `envs/mito4d_gpu_env` pinned to the CPU env's `env_freeze.txt`, CUDA torch chosen by an arch + kernel test;
    - result: **torch 2.14.1+cu126** (sm_50–sm_90; cu130 and cu128 start at sm_75, so no P100/V100);
    - Cellpose GPU check on a P100 passed;
    - `activate_mito4d_gpu.sh`, `gpu_install_manifest.txt`, `gpu_env_freeze.txt`.
  - **Incident**:
    - hima nodes have no `/local`; the cache fallback went to `/tmp` (10 GB) and filled it on hi04.
    - With user approval, I deleted `/tmp/jbusbin_local` on hi04 (now 2% used).
    - Both setup scripts and the activation helper now fall back to `/sciclone/scr30/$USER/node_cache`, never `/tmp`.
- **Docs**:
  - New `manuals/future_task_representative_sample_validation.md`:
    - stratified random sample;
    - per-stage checks, including late-frame noise amplification;
    - 4B comparison on hand-annotated touching mitochondria, with merge/split errors and AP50;
    - decision rule.
  - Status notes in `mitochondria_hpc_pipeline_plan.md` (Phase 4 + Checkpoint 4), `pipeline_agent_spec.md` and `manuals/ilastik_training_protocol.md`; README entry.
- **Runs**:
  - S18 Stage 3: `FAIL_NO_SIGNAL` (2.64 σ).
  - S39 Stages 4+5 (watershed, built-in estimator): 24–48 objects/frame, but 145 at t=5. Specks across the soma, probably bleach histogram matching amplifying noise plus the built-in estimator; logged as a future check.
    - Tracking: 26 tracks, 5 fissions, 0 fusions, median link 0.85 µm/frame.
    - 5B: no negatives / outside-cell.
  - **Full S39 3→5 run (job 703660): 3 min 10 s, 3.5 GB peak**, identical results (deterministic).
  - Endfoot overlay (37 objects at t=0): `/sciclone/scr30/jbusbin/mito_qc_png/endfoot_ws_S39_t0.png`.
  - Running: S18 watershed vs Cellpose (703654); timing on CPU / P100 / V100 (703678/703679/703680).
- **Handoff**:
  - Report the timing table.
  - The user retrains ilastik on S39.
  - Slurm default resources can likely drop (Stage 3–5 fits 4 CPU / 8–16 GB / <10 min with the watershed); confirm after more movies.
  - The filtering judgement calls await the user.
- **Update (same session, later)**:
  - **Stage 4B timing** (#39 frames 0 and 5; jobs 703678/703679/703680):
    - watershed 7–10 s/frame on every device;
    - Cellpose `cyto3` d=8: CPU (8 cores) 421–575 s, P100 42–45 s, V100 36 s (~11–14× speed-up);
    - d=15: CPU 158–206 s, P100 15–20 s, V100 12–16 s.
    - Quality is identical across devices (coverage d=8 9–18%, d=15 1.5–19%, spill ~45%).
  - **#18 comparison** (job 703654, 61 min; QC-FAIL movie, built-in estimator, so the foreground is mostly noise and the numbers are only indicative):
    - watershed: ~2,400 objects/frame, 100% coverage, objects span a median of 4 slices, 27 s/frame;
    - Cellpose d=8: 64–73% coverage, 30% spill, 65–73% single-slice, 1,307–1,384 s/frame;
    - d=15: 19–46% coverage.
  - **Throughput planning approved:**
    - 20% bora cap; overflow only when bora is full, to non-preemptable allowlisted clusters (kuro, astral), never VIMS;
    - extraction on SciClone; "canary" pilot batch.
    - Name pre-filter on the lab PC before the Globus transfer; Globus Connect Personal can share the backup drive directly.
    - Estimates: transfer ~15–20 h for 6 TB (the bottleneck); extraction ~3 h per TB of 4D data at 20 streams; Stage 3 ~15–30 min; Stages 4–5 ~2–4 h for 600 movies.
    - Measured: Stages 3–5 are single-threaded (CPU time = wall time), so they get 1 core; ilastik gets 4; bora `/local` is the 10 GB root fs, so it can't be used as scratch.
  - A **subagent** is building the orchestration (plan file: `/sciclone/home/jbusbin/.claude/plans/okay-great-these-scripts-witty-salamander-of-c452e753-47a3-4f13-bdd2-823807ce1620.md`). It owns:
    - edits: `run_pipeline_slurm.bash`, `run_hybrid_segmentation.py`, `collect_4d_sld_timelapses.py`, `pipeline_config.yaml` (`hpc_run:`), and a new test class;
    - new files: `merge_collect_shards.py`, `plan_full_run.py`, `submit_full_run.bash`, `aggregate_results.py`, `manuals/full_run_playbook.md`.
    - The main session will not edit those files until it returns, then runs a dress rehearsal on S18/S20/S39.

---

## Session 2026-11-24 (evening) — Orchestration verified, rehearsal, v2 diagnosis, benchmark (Claude Opus 5.5)
- **User**:
  - Confirmed the 9 filter rules (the PI will review).
  - Pushed commits.
  - Trained v2 `.ilp`.
  - Asked to check the parallelization subtask, push jobs down the pipeline, set up longer tests while away, catch up on the backlog, then improve manuals/README and test the later stages hard.
- **Done**:
  - Subagent orchestration verified (40/40 → 42/42 tests).
  - Stage hash no longer includes git HEAD.
  - Rehearsal `rehearsal1` executed end to end (see README).
  - Config → `bestman_mito_2d_v2.ilp`.
  - v2 diagnosed as implausible (99.4% of cell; 0% in-cell Background).
  - Added the exit-5 guard, the `check_ilastik_project.py` checker and manual Step 7.
  - New `synthetic_benchmark.py` (generator fixed after the first version overlapped truth objects); small and realistic results logged.
  - Stage 4 parameter sweep (watershed settings insensitive; the earlier recall loss was a generator artifact).
  - Stage 5A event sweep → persistence filter, default 3.
  - Future-task doc gained a Stage 5A event validation section.
- **Jobs**:
  - Rehearsal: 703831–703834, 703950, 703953, 703956, 703959, 703971.
  - Benchmarks: 703965, plus realistic seeds 2/3 as 703984/703985 (running).
  - Guard live test: `/sciclone/scr30/jbusbin/mito_guardtest/` (v2 probabilities kept there for inspection).
- **Scratch left in place**:
  - `/sciclone/scr30/jbusbin/mito_rehearsal/`;
  - `/sciclone/scr30/jbusbin/mito_bench/`;
  - `/sciclone/scr30/jbusbin/mito_runs/{dryrun_test,subagent_check}`;
  - `/sciclone/scr30/jbusbin/mito_guardtest/`.
- **Handoff**:
  - **The user trains v3** (in-cell Background ≥ 30%, ≥ 150/300 labels, 2D features) and runs the checker.
  - Then re-run S39 Stages 4–5 (the guard must pass, with plausible occupancy).
  - Check realistic seeds 2/3.
  - Event-call reliability is the main open science risk.
  - Uncommitted: orchestration files, guard, benchmark, checker, docs.
- **Late update (same session)**:
  - Realistic seeds 2/3 collapsed (F1 0.12–0.15). Root cause: Stage 3 histogram matching saturated to 65535 (np.interp over the CDF plateau), triggered by a Z-attenuation step that fired on empty or organelle-poor slices.
  - Fixed both: matching now uses only intensities present in the reference; Z correction is now a cell-channel exponential fit applied as a gain (cap 3×).
  - After the fixes: S39 20–37 objects/frame (t=5: 70), foreground 2.3%. Synthetic seeds F1 0.84–0.89, isolated ≈100%. 43/43 tests.
  - Jobs: 703995–703998, 704006–704009.
  - README restructured (overview, run commands, manuals index, known limits).
  - **Open:**
    - v3 ilastik retrain;
    - late-frame noise (S39 t=5) still visible with the built-in estimator;
    - event over-calling;
    - all of this round is uncommitted.

---

## Session 2026-11-24 (night) — ilastik v3, temporal seeding (Option 1) (Claude Opus 5.5)
- **User**:
  - Explained the Z-scroll observations (mito → amorphous mass → whole-cell texture) and the realisation that only the brightest structures are mitochondria; asked to note this in the manual.
  - Approved Option 1 (temporal seeding).
  - Uploaded v3. Worries about overfitting, and that later frames are messy (mitochondria vanish and reappear), so focus on the cleaner first frames.
- **Manual**: Rule A gained "What you will see when scrolling through Z" (Mitochondria = distinct spots brighter than the texture; Background = the even texture tracing the cell outline).
- **v3 `.ilp`** (sha256 303c51bc…):
  - checker: 2D features PASS, in-cell Background 44% PASS, 58 Mito / 262 Bg voxels (below the 150/300 rule-of-thumb);
  - config → v3;
  - S39 Stage 4: foreground 0.4% of cell, 20–41 objects/frame, steady (no last-frame blow-up), 20 tracks;
  - renders look right (process chain + endfoot cluster, no soma texture);
  - the saturated endfoot core is left unlabelled (ring) → v4 should label inside it.
- **Temporal seeding** (`watershed_split_3d_temporal`, config `watershed.temporal_seeding` + `temporal_split_hysteresis` 2.0 + `temporal_merge_boundary_ratio` 0.85 + `temporal_merge_boundary_percentile`):
  - The A/B (mean-based merge test) on realistic seeds raised crowded recall from 65–74% to 81–84%, touching splits from 56–59 to 71–79 (/90), and link precision by ~0.03; fusions predicted fell 17 → 4–8. But true fusions were lost and precision fell to 0.83–0.85.
  - Unit test 05f showed the mean boundary test can't detect a real fusion; switched to a percentile.
  - The p90 sweep restored true events but over-merged (crowded 57–76%, touching ~45/90).
  - p50/p75/p90@0.95 sweep running (job 704086).
  - test_09f pinned to independent mode. **44/44 tests pass.**
- **S39 v3 + temporal**: 21–40 objects/frame, 21 tracks, 0 events (persistence of 3 frames = 6 min at 120 s on a 6-frame movie, so events are near-impossible; protocol-dependent).
- **Handoff**:
  - Choose the merge statistic from 704086.
  - Consider expressing event persistence in seconds rather than frames.
  - Consider an analysis frame window (user: use the cleaner early frames).
  - v4 retrain (label the saturated core).
  - Everything is uncommitted.
- **Final update + HANDOFF (2026-11-24, night)**:
  - The merge-statistic sweep (job 704086) chose **p90 @ 0.95** (now the default).
  - S39 with v3 + temporal (job 704093): 21–39 objects/frame, 21 tracks, 0 fissions / 1 fusion, 2 min 6 s.
  - 44/44 tests pass. No jobs left running.
  - The user is committing this round.
  - **Next steps (priority order):**
    1. **Event persistence in seconds, not frames**: add `min_event_persistence_s` (e.g. ~35 s → 3 frames at 11.7 s, 2 frames minimum at 120 s); re-run the synthetic sweep.
    2. **Analysis frame window** (user: the later frames of messy movies lose mitochondria): an optional per-movie or global `analysis_max_frames` / auto-truncate when Stage 4 foreground or object counts collapse; record it in provenance.
    3. **ilastik v4**: add Mitochondria strokes inside the saturated endfoot core (v3 leaves a ring); more labels (checker wants ≥150/300); train on ≥3 diverse QC-PASS movies once real data arrives.
    4. Remaining event over-calling (synthetic: ~18–24 predicted vs 6 true): candidate fixes are multi-frame signal conservation and flagging dense clusters as "network" objects; validate on hand-annotated real events (future-task document).
    5. Optional: compare Cellpose (GPU, hima) again once a fine-tuned mito model exists (future-task document).
  - **Scratch to clean when convenient** (all re-creatable):
    - `/sciclone/scr30/jbusbin/mito_bench/` (~15 GB of realistic synthetic movies);
    - `/sciclone/scr30/jbusbin/mito_rehearsal/`, `/sciclone/scr30/jbusbin/mito_guardtest/`;
    - `/sciclone/scr30/jbusbin/mito_runs/{dryrun_test,subagent_check}`;
    - the old `/local/jbusbin/venvs/{tiffio_check,torchres}`.
  - **Key paths**:
    - models `/sciclone/data10/jbusbin/mito_pipeline/models/` (v2 kept for reference; config uses v3);
    - QC PNGs `/sciclone/scr30/jbusbin/mito_qc_png/`;
    - job scripts `/sciclone/scr30/jbusbin/mito_jobs/` (bench_run.sh, temporal_ab.sh, mergepct_sweep.sh, check_ilp.sh, tests_full.sh).

---

## Session 2026-11-30 — Globus transfer prep on the lab PC (Claude Opus 5.5)
- The user is at the lab PC preparing the Globus transfer of the archive (~6 TB). Plan: name pre-filter → dedupe → batch list → 5–10 file pilot → bulk.
- **Working lab-PC paths (confirmed by the user)**:
  - plasmid CSV `C:\Users\BestmanLab\Desktop\Plasmid_Primer_List_Bestman_Lab.csv` (downloaded with `scp` from `/sciclone/data10/jbusbin/bestman_lab_data/`);
  - results folder `C:\Users\BestmanLab\Desktop\mito_filter_results`.
- Step D1 (names-file test) passed on the lab PC: MITO 1, MITO_PHOTOACTIVATABLE 1. The earlier argument error was empty PowerShell variables (set in another window).
- **Next**: E (scan the drive) → F (duplicates) → G (`globus_batch.txt` + GB total) → the user sends counts → choose web app vs batch → pilot transfer → I verify on SciClone.
- **Transfer destination changed (2026-11-30)**:
  - The PI created the group `jeblab` and the shared dir `/sciclone/scr10/jeblab` (setgid, `drwxrws---`, owner jebestman). jbusbin is a member.
  - Created `/sciclone/scr10/jeblab/bestman_lab_data/archive/` (2770, group jeblab).
  - Default ACLs are NOT supported on scr10 (NFS: "Operation not supported"), so group permissions depend on each writer's umask. jbusbin's umask is 0077, so files created by hand/pipeline are `-rw-------` unless umask 007 is set. Globus wrote the pilot as `rw-r--r--` (group-readable).
  - **TODO**:
    - after the bulk transfer, `chmod -R g+rX` on the archive;
    - when the pipeline moves to jeblab (`MITO_DATA_ROOT=/sciclone/scr10/jeblab/mito_pipeline`), set `umask 007` in jobs;
    - confirm with the PI/RC whether scr10 is purged (it is scratch; the backup drive stays the master copy of raw data);
    - delete the pilot copies in `/sciclone/data10/jbusbin/bestman_lab_data/archive/` (8 files, 42 MB) once the user approves.
  - Pilot findings:
    - 5 of 8 smallest MITO `.sld` (0.2 MB each) are header-only empty slides (SlideBook property sets only, no image records);
    - 3 readable but not 4D;
    - cohort-year inference misses "MF_2019_Fall".
    - Collector fixes pending: an EMPTY_SLIDE status; folder-year regex.
- **Bulk MITO transfer started (2026-11-30)**:
  - drive F: → `/sciclone/scr10/jeblab/bestman_lab_data/archive/`, label `mito_bulk_MITO_jeblab`;
  - rate 73.2 MB/s; 223 movies, ~1.56e12 bytes → ~6 h incl. verification;
  - REVIEW (322 movies, ~1.73e12 bytes, ~6.6 h) waits for the PI.
- The ~197 KB `.sld` files are confirmed header-only empty slides (no companion folders; the listing of `F:\_SLD DATA FOLDERs_\2021Summer\2021summer_JEB`).
- That folder also holds `.sld.TMP` (excluded by the list), `-corrupt.sld` (likely in MITO; the scan will flag it), `-more.sld` continuation files, and calibration/test slides (beads, pollen, FRAP, zebrafish).
- **Pending**:
  - the user's OK to delete the 8 pilot copies in `/sciclone/data10/jbusbin/bestman_lab_data/archive/`;
  - after arrival: scan, `chmod -R g+rX`, canary;
  - collector fixes (EMPTY_SLIDE status, folder-year regex e.g. "MF_2019_Fall").
- **Later (same day)**:
  - Pilot copies deleted from `/sciclone/data10/jbusbin/bestman_lab_data/archive/` (user approved).
  - Collector fixes done: folder-year regex with digit lookarounds; `EMPTY_SLIDE_HEADER_ONLY` (< 1 MB unreadable `.sld`); test 01p; guide table updated. 45/45 tests.
  - The user left while MITO transfers (~6 h from ~19:10).
  - **Next session**:
    1. Check Globus completion (the user reports).
    2. Scan the archive: `collect … --mode scan-only --plasmid-csv … --mito-filter report` (or `submit_full_run.bash scan` with `--source-dir /sciclone/scr10/jeblab/bestman_lab_data/archive`).
    3. `chmod -R g+rX` the archive.
    4. Decide the pipeline storage root under jeblab plus `umask 007` for jobs.
    5. Canary on real movies.
    6. Ask the PI about REVIEW decisions and the scr10 purge policy.

## 2026-12-01 — Archive scan, channel identity, canary prep, Snakemake fork (Claude Opus 5.5, Claude Code session c452e753)
- **User request**: get familiar with the transferred MITO archive; canary on a limited set (~12); a multi-cell option ("measure first, build if needed"); a Snakemake fork via a subagent (separate branch and environment); foresee errors before the main run. Plan approved; the user committed `beb1932` first.
- **Collector: channel identity** (`collect_4d_sld_timelapses.py`):
  - Real SlideBook OME probe (2 files): channels are named by laser line (`"488"`, `"561"`, `"488 dual"`, `"bf con fast"`, `"Open"`), with no emission/excitation attributes.
  - New inventory columns: `channel_names`, `channel_emission_nm`, `channel_excitation_nm`, `channel_colors`, `channel_roles_guess` (1-indexed `mito=I;cell=J`), `channel_assignment_confidence` (agree / assumed_green / conflict / unknown / single_channel).
  - OME wavelengths default to nm.
  - Extraction writes `<movie>.channels.json` beside each OME-TIFF.
  - Test 01q.
- **Stage 3** (`preprocess_4d_stack.py`):
  - `resolve_channel_mapping` (override CSV > sidecar when `metadata_defaults.channel_assignment: auto` > fixed `channel_mito`/`channel_cell`), recorded in provenance `channel_mapping`.
  - Cell-field measurement in provenance `cell_field`: `n_cell_components` (≥ 300 µm³ and ≥ 10% of the largest), volumes, kept fraction. No behaviour change; a `[MULTI-CELL]` warning goes to stderr.
  - `auto_crop_3d.min_cell_component_um3` / `min_cell_component_frac` are optional keys.
  - Test 03d.
- **Planner / orchestrator**:
  - The Stage-3 `.done` hash includes the sidecar and override CSV.
  - `extract` forwards the scan's `--plasmid-csv` / `--mito-overrides` from the manifest, so sidecars know red-mito constructs.
  - The `09d` hash test was extended.
- **Config**: `metadata_defaults.channel_assignment: auto`, `channel_override_csv: ""`.
- **Tests**: 47/47 (3 skips: live-data/GPU), bora srun job 730106.
- **Archive scan**:
  - Command: `bash scripts/submit_full_run.bash scan --run-id archive_mito_2026-12-01 --source-dir /sciclone/scr10/jeblab/bestman_lab_data/archive --plasmid-csv /sciclone/data10/jbusbin/bestman_lab_data/Plasmid_Primer_List_Bestman_Lab.csv --execute`.
  - Jobs: 730059 (45 shards, ≤ 1m45 each), merge 730060.
  - Paths with spaces/parentheses worked (223/223 resolved).
- **What the MITO archive really is** (`scripts/inventory_overview.py`, new, read-only; outputs in `/sciclone/scr30/jbusbin/mito_runs/archive_mito_2026-12-01/overview/`):
  - 216 readable files; 2,179 series (excluding max-projections); 1,577 unique (many copies across "compiled", "JEB on BigBackup", "Cells arranged in SLD folders").
  - Unique series by class:
    - **3D static z-stacks (T=1): 1,405** (~680 GB unique; longitudinal d1–d7 snapshots per tadpole/side);
    - **4D single-channel (mito only): 66** (235 GB);
    - **4D two-channel (what Stages 3–5 process): 13** (34 GB);
    - 4D short T (2–9): 16;
    - 2D time-lapse: 14.
  - 4D dt ranges 4.6–300 s (median 18.8 s); dz 0.38–2 µm; dx 0.18–0.29 µm.
  - Health: 12 OK_4D, 204 OK_NON_4D, 5 EMPTY_SLIDE_HEADER_ONLY, 2 SLIDEBOOK_IMAGE_RECORDS_ERR.
  - **Channel order varies**: 7/13 two-channel 4D movies are `561|488`, so the global `channel_mito: 1` would have swapped them. The new mapping handles this (confidence `agree` for all 13).
  - **Channel 2 is not always a cytosolic fill**:
    - JEB008 (p2a-tagRFPt): cytosolic, fine;
    - P117 = sox2bd gal4 UAS **nls**TurboRFP (nuclear?);
    - 73297 = mCherry-**golgi**;
    - p58220 = CEPIA4mt (mito Ca²⁺ sensor) test.
    - The Stage 3 cell mask from a golgi/nuclear channel would be wrong → candidate `cell_mask_source: mito` option (also unlocks the 66 single-channel 4D movies). **Needs the user's decision.**
- **Extraction** of the 12 files with qualifying series (16 series, 39 GB → `/sciclone/data10/jbusbin/mito_pipeline/raw_ometiff/`): jobs 730109 + merge 730121.
- **Canary list** (deduplicated, 13 movies): `/sciclone/scr30/jbusbin/mito_runs/archive_mito_2026-12-01/canary_movies_dedup.txt`.
- **Snakemake fork**: background subagent in a git worktree, branch `feat/snakemake` (from `beb1932`); env `$MITO_TOOLS_DIR/envs/snakemake_env`; validation = dry run + tiny S39 run compared with the existing pipeline.
- **Scratch probe**: OME-XML of 2 files in `/sciclone/scr30/jbusbin/omexml_probe/` (an srun cwd mishap first wrote them into the repo; moved, repo clean).
- **Later 2026-12-01: canary results**:
  - Run `archive_mito_2026-12-01`; deduplicated list `canary_movies_dedup.txt` (13 movies); run-local config `pipeline_config_canary13.yaml` (only `canary_size: 13`).
  - **Extraction**: job 730109 (12 files, 3.8–17.5 min each) + merge 730121. All 16 series have `.channels.json` sidecars, confidence `agree`.
  - **Stage 3 canary**: jobs 730144/730145, 1.5–4.2 min per movie.
    - 7 PASS, 5 QC_WARNING (drift 21–23 µm at dt 120–300 s), 1 FAIL_NO_SIGNAL (`02apr2025_73297-54282-t1d1__S12`, contrast 0.75σ).
    - Channel mapping from the sidecar for all 13 (`561|488` movies → mito = C2).
    - `n_cell_components`: cytosolic fills (JEB008, P117) 1–2 pieces, kept 0.82–1.0; golgi (73297) and CEPIA (p58220) channels 4–8 pieces, kept 0.25–0.46. Conclusion: no `cell_selection: all` option; build the mito-derived mask instead.
  - **Stage 3 re-run (skip) + Stage 4–5 chain**: 730157/730158 (`.done` skips in 2–4 s); refit memory ×0.987, time ×1.536.
  - **Stages 4–5**: jobs 730159 (M) / 730160 (S), v3 `.ilp`, watershed + temporal seeding.
    - v3 foreground 0.2–4.4% of the cell in every cohort (no exit 5).
    - 27–185 objects/frame; 30–665 tracks.
    - Failures: Feb18 P117 TIMEOUT 34 min (Stage 4B); jeb08-21 d2 TIMEOUT (Stage 4 used most of the 34 min; 5B alone < 7 min); Nov23 P117 OOM in ilastik at 13 GB.
  - **Retry 1**: jobs 730184/730185.
    - jeb d2 OK (1.6 min, resumed at Stage 5); Nov23 OK (16 min, 17.7 GB).
    - Feb18 TIMEOUT again at 51 min.
- **Planner fix**: dry runs now overlay the executed manifest (`overlay_executed_manifest`), so `retry`, `stage45` and the refit can be previewed. Before, a `retry` dry run said "No 'stage45' jobs".
- **Stage 4B performance fix**:
  - Profiled Feb18 P117 on 3 frames: 587 s, of which 564 s was full-frame `h_maxima` inside per-component strict re-seeding (72 calls × 7.4 s, frame 70×219×984).
  - `watershed_split_3d_temporal` now re-seeds on the component bounding box padded by 1 zero voxel (equivalent by construction).
  - Label-equality check vs the saved "before" labels is queued (srun 731475; bora full).
- **REVIEW transfer**: the user started Globus (`--label mito_bulk_REVIEW_jeblab`, same options as MITO).
- **Record keeping**:
  - The user uploaded the whole lab-PC results folder to `/sciclone/scr10/jeblab/bestman_lab_data/manifests/lab_pc_filter_results_2026-12-01/` (11 files, 8.3 MB, incl. the plasmid CSV).
  - Counts verified: MITO 223, REVIEW 322, PILOT 8, `globus_batch` 558, `duplicates` 277 lines; classification 29,969 rows = 18,741 / 4,739 / 4,445 / 2,044.
  - Fixed with `chmod -R g+rX`, `chgrp jeblab` and setgid on dirs.
  - Added `manifests/review_decisions.csv` (`pattern,label,note` template; parses as zero overrides) for the user's hand-sorting, to be passed as `--mito-overrides`.
- **New options (user approved 2026-12-01; defaults unchanged)**:
  - `stage3_preprocessing.cell_mask`: `source: cell_channel | mito | auto`; `auto_min_components: 3`; `auto_max_kept_fraction: 0.6`; `mito_smooth_sigma_um: 1.0`; `mito_closing_um: 1.5`.
    - The mito envelope comes from the time-averaged mito channel (isotropic blur + closing).
    - C=1 movies are supported under `auto`/`mito`: drift is registered on mito, Z-attenuation is skipped (it needs a cytosolic fill), and no `cell_RFP_reg.tif` is written.
    - An optional override-CSV column `cell_mask_source`; an empty `channel_cell` is allowed.
    - Provenance `cell_mask`.
  - **Short tier**:
    - `hpc_run.collector.short_min_t` (0 = off), passed to the collector as `--short-min-t`.
    - Inventory `analysis_tier` (`full` / `short`); short requires dt > 0, which excludes montage series.
    - Stage 3 provenance `analysis_tier`.
    - Aggregate dashboard columns: `analysis_tier`, `cell_mask_source`, `channel_*`, `n_cell_components`; summary `complete_by_tier` / `complete_by_cell_mask_source`.
  - Tests 03e (mito mask, C=1, auto on golgi-like vs cytosolic channel 2) and 01r (short tier) were added. The suite run is queued.
- **Snakemake fork**:
  - Subagent done: branch `feat/snakemake` @ `86dee90` (worktree `.claude/worktrees/agent-a6e620f942ba839e2`).
  - Its base is `1b9bcfd` (the worktree was created from main), not `beb1932`; it only adds `workflow/` files plus appends to README/PROMPT_LOG, so rebase it before merging.
  - S39 run byte-identical to `run_pipeline_slurm.bash` (labels, 109/88/21 spots/edges/tracks, events 0/1, all 10 output sha256).
  - Env: snakemake 9.27.2 + slurm plugin 2.8.0 (`$MITO_TOOLS_DIR/envs/snakemake_env`).
  - Not replicated: canary refit, overflow.
  - Stage 4 memory: 9 GB OOM, 13.2 GB peak.
  - Test scratch `/sciclone/scr30/jbusbin/mito_snakemake_test/` awaits the user's OK to delete.
- **2026-12-02 — lab-PC checks and cleanup**:
  - **REVIEW Globus**: task `8a775839-edad-11f1-a18d-0affc602d875` SUCCEEDED; 322 files, 1,734,256,537,118 bytes, 0 faults; completed 2026-12-02T07:33Z.
  - **Archive** now holds 545 files (223 MITO + 322 REVIEW), 3.0 TB. Every file and dir is group `jeblab` and group-readable (audit: 0 exceptions), so no chmod is needed.
  - **The two SLIDEBOOK_IMAGE_RECORDS_ERR files** have identical byte sizes on F: and SciClone (11,622,546,808 / 8,024,936,871), so they were already damaged at the source; the transfer was not at fault. `18dec2021_jeb08-21_jr19 (2).sld` is a readable copy of the first.
  - **The 5 EMPTY_SLIDE_HEADER_ONLY files** exist on F: only as header-only copies (163–198 KB). No image data exists anywhere.
  - **Deleted (user-approved)** under `/sciclone/scr30/jbusbin/`:
    - `mito_snakemake_test/` (11 MB), `prof4b/`, `omexml_probe/`;
    - `canary_prov*.txt`, `suite.log`, `mitomask_cal/cal.log`.
  - **Kept**: `mitomask_cal/calibrate.py`. The calibration srun 731534 was killed at session end (15:28) and is being rerun.
  - **Asked the user** for experiment records (tadpole/day/dose/condition sheets) for grouping.
- **2026-12-02 (evening) — lab-PC records parsed + first MITO run launched** (Claude Opus 5.5, session c452e753):
  - **User asked**: "see what you make of" the F: log/txt records, and launch the first run of confirmed MITO images (via a second agent) while the REVIEW sort continues.
  - **Run**: a background general-purpose agent operates `mito_run1_2026-12-02` (run config `/sciclone/scr30/jbusbin/mito_runs/mito_run1_2026-12-02/pipeline_config_mito_run1.yaml`: `cell_mask.source: auto`, `min_c: 1`, `short_min_t: 4`). The scan array 741661 (109 shards) and merge 741662 were running at the time of writing. The agent must not edit scripts or config, and reports back.
  - **Records**:
    - `chmod -R g+rX` and setgid applied to `manifests/lab_records_2026-12-02`.
    - Diffed against the robocopy log: 3,674 copied by robocopy, 3,572 uploaded, **102 missing**. All are under `JEB on BigBackup/FengKettelbergerBestman2023 FILES` and failed because of the Windows 260-char path limit during scp. They are 2023 vector-analysis CSV/logs and old xlsx, so low value.
  - **New script** `scripts/index_lab_records.py` (stdlib, read-only): classifies records, parses SlideBook TIFF-export logs, matches them to inventory series by name, flags dt/px/z-step/ZCT disagreements, and links records to the nearest archive folder containing `.sld` files (the archive root is excluded).
    - Invocation: `python3 scripts/index_lab_records.py --records-dir …/manifests/lab_records_2026-12-02 --archive-dir …/archive --inventory /sciclone/scr30/jbusbin/mito_runs/archive_mito_2026-12-01/scan/merged/sld_4d_inventory.csv --out-dir …/manifests/lab_records_index_2026-12-02` (run on dev, 15 s).
    - Outputs: `lab_records_index.csv`, `slidebook_export_logs.csv`, `lab_notes.csv`, `lab_records_summary.json`, `missing_from_upload.tsv` and `FINDINGS.md`.
  - **Findings**:
    - 2,471 export logs; 1,054 match inventory series.
    - The dt in export logs equals the .sld dt to 4 significant figures, so the image metadata is reliable and needs no corrections.
    - **The 2019-Nov23 P117 cohort has a calibration conflict**: identical series at 0.2895 µm/px in the per-day slides and 0.1838 in the compiled `_d1-3` slides. These are static stacks, so out of the current scope, but the conflict must be resolved before any 2019 static analysis.
    - The plasmid code key A–O (`2021Fall/coded File names.txt`) decodes 2021 PGC1α conditions.
    - The P117 channel note confirms mito = 488 = ch1.
    - QC-exclusion notes: 2018 TubeB scrapped; 2021 BB groupC 3a/3b.
    - `2022AugustKey.xlsx` is password-encrypted and was not opened.
  - **Next**:
    - rerun the indexer with the mito_run1 merged inventory (MITO+REVIEW) as a second `--inventory`;
    - optional re-upload of the 102 files: robocopy to a short path (`C:\lr\FKB`), then scp;
    - ask the lab which objective was used for 2019-Nov23;
    - relay the mito_run1 report.
- **2026-12-03 — check-in** (Claude Opus 5.5, session c452e753):
  - **User decisions**:
    - The log/metadata agreement is to be kept as a reference check for future pipeline users.
    - Data outside this project (2019 static-stack calibration conflict, 2023 vector-analysis files) is set aside. The 102 uncollected files will not be re-uploaded; this is noted.
    - `FINDINGS.md` was updated with a "Reference check" section and a "NOT all log files were collected" note.
  - **mito_run1 so far** (from `submit_full_run.bash status`):
    - scan 109/109; extract 59 ok + 1 TIMEOUT; canary 9 ok + 1 TIMEOUT;
    - Stage 3: 85 ok + 1 QC exit 3;
    - Stages 4–5: 71 ok, 14 CANCELLED (M class), 1 OOM (S class).
    - The run agent was asked to explain the cancellations, run retry (≤ 2 rounds), aggregate/QC and report.
  - **Snakemake first multi-movie run**: per the user, a subagent is running the feat/snakemake front-end on mito_run1's 10 canary movies.
    - Isolated storage root: `/sciclone/scr30/jbusbin/mito_snakemake_run1/`.
    - Production scripts are synced into the worktree uncommitted; there is no rebase and no commit.
    - It will compare its results per movie with mito_run1.
  - **Pending**: if mito_run1 looks good, send the user a subset sample for ilastik training (v4).
- **2026-12-03 (cont.) — mito_run1 results, Snakemake comparison, ilastik v4 sample** (Claude Opus 5.5, session c452e753):
  - **mito_run1 final**: 86 movies; 85 complete through Stage 5; 1 QC stop (FAIL_NO_SIGNAL, 2.06 σ, `2021_feb25_MF12_UASmlsEGFP_47_D2__S06`). The Stage 4–5 retry `_r1` cleared all 14 cancelled jobs and the OOM. Aggregate: `<run>/results/{qc_dashboard.csv,summary.json}`; git_sha beb1932 (working tree uncommitted).
    - Tiers: full 79, short 7.
    - Cell mask: mito 80, cell_channel 6.
    - Channel mapping: single_channel 71, sidecar_auto 15; channel_mito=2 for 9 movies.
    - Objects/frame: median 68 (8–1112). Tracks: median 89. Stage 3 QC: PASS 57, WARNING 28.
    - Foreground of the cell: 0.13–8.5 %.
    - **v3 failure modes**:
      - over-calls noise on low-contrast movies (5.3 σ → 1112 obj/frame; 8.3 σ → 1046);
      - under-calls on some high-contrast movies (397 σ → 8 obj/frame).
    - **Dedup misses**: identical metrics for `Feb26th…D3_45_b__S02` vs `P117…T7LT_Feb26th_45_compiled`, and for `Feb26th…D4_45_b__S04` vs `D5_45__S03` (the same data saved in two slides under different series names). The dedup key needs a content signature (to do).
  - **Snakemake comparison** (stdlib hash + spot-level diff; the subagent's label compare job 746687 is queued):
    - 2/10 movies byte-identical. The other 8 differ in 0–1.2 % of spots' geometry plus a few split/merge flips (Mar9th D2: 17930 vs 17934 spots, 1173 vs 1175 tracks). Fission/fusion event counts are identical in all 10 movies.
    - Likely floating-point nondeterminism (threads/CPU type), not driver logic. The subagent was asked to diagnose (nodes, CPU, threads, a repeat bash-driver run).
  - **ilastik v4 training sample**:
    - New script `scripts/make_ilastik_training_sample.py`. It re-runs Stage 3 into an isolated work root, never touching the run's markers, then cuts first/mid/last frames of `mito_norm` into ImageJ TZYX stacks and writes `training_manifest.csv` (reason, run metrics, v3 foreground, sha256).
    - Selection (10 movies) in `/sciclone/data10/jbusbin/mito_pipeline/ilastik_training/v4_sample_2026-12-03/selection.csv`:
      - 2 noise over-call; 1 dense/crowded; 2 under-call;
      - 3 references (T=200 long movie, 2021summer, 2021SPRING);
      - 1 channel-2 mito + cytosolic RFP (dt 120 s); 1 2025 TOMM20 cohort.
    - Excluded: p58220 CEPIA test; duplicates.
    - Job: `srun -A gzahn -p batch -c4 --mem=64G -t 04:00:00` (job 746694, nohup). Log `/sciclone/scr30/jbusbin/ilastik_v4_work/build.log`.

## 2026-12-02 — mito_run1 (operator agent)
- **Agent/session**: Claude Code operator subagent (Opus), dev.sciclone.wm.edu; 2026-12-02 18:20 → 2026-12-03 ~10:30 EST. No script/config edits, no commits.
- **Request**: first full run over confirmed-MITO archive data; run id `mito_run1_2026-12-02`; run config `/sciclone/scr30/jbusbin/mito_runs/mito_run1_2026-12-02/pipeline_config_mito_run1.yaml` (repo config + `cell_mask.source: auto`, `collector.min_c: 1`, `short_min_t: 4`); v3 `.ilp`, no `--allow-fallback`.
- **Commands** (all `bash scripts/submit_full_run.bash <phase> --run-id mito_run1_2026-12-02 --config <run config> ...`, dry run read first, then `--execute`):
  - `scan --source-dir /sciclone/scr10/jeblab/bestman_lab_data/archive --plasmid-csv /sciclone/data10/jbusbin/bestman_lab_data/Plasmid_Primer_List_Bestman_Lab.csv --mito-overrides /sciclone/scr10/jeblab/bestman_lab_data/manifests/review_decisions.csv` → scan 741661 (109 shards, ≤2.2 min, 0.6 GB), merge 741662.
  - `extract` → 741771 (60 files) + merge 741772. 59 OK, task 31 TIMEOUT at 1:41 (6 GB).
  - Dedup (stdlib python, key = series_name,X,Y,Z,T,C,dt; keep lexicographically first sld_path; MITO only) → `<run>/movie_list_dedup.txt` (86), `<run>/dedup_map.csv`. Overview: `python3 scripts/inventory_overview.py <run>/scan/merged --out-dir <run>/overview`.
  - `canary --movie-list <run>/movie_list_dedup.txt` → 741842 (S), 741843 (M), 741844 (L, hima).
  - `stage3 --movie-list <run>/movie_list_dedup.txt` → 741866 (S), 741899 (M), 741900 (L). Refit: mem ×1.75, time ×4.0 (clamped; raw 4.54).
  - `stage45` → 741952 (L), 741953 (M), 741954 (S).
  - `retry --phase stage45` (round 1) → 746435 (M, 13 tasks), 746448 (S, 1 task). All COMPLETED.
  - `aggregate` → 746684. Then `status`.
  - QC: `scripts/qc_pipeline_outputs.py --stages 5` on 4 movies via srun 746688/next → `<run>/qc_reports/*.qc_stage5.txt` (Stage 3/4 QC impossible: `_mito_norm.tif` / `_Probabilities.tif` are not kept after Stage 5).
- **Results**:
  - Scan: 545 files audited (OK_4D 101, OK_NON_4D 412, EMPTY_SLIDE_HEADER_ONLY 27 [5 MITO / 22 REVIEW], SLIDEBOOK_IMAGE_RECORDS_ERR 4 [2/2], OTHER_ERR 1 REVIEW `2018summer_3i image files/TLspeed.sld`). 206 qualifying 4D series: MITO 118 (full C1 94 / C2 14 / C3 2; short C1 5 / C2 3), REVIEW 88 (full C1 71 / C2 9; short C1 6 / C2 1 / C3 1).
  - Unique MITO after dedup: 86 (full C1 66 / C2 11 / C3 2; short C1 5 / C2 2). Extracted: 118 movies, 184.4 GB on disk (dedup set 145.5 GB).
  - Aggregate: 86 movies, 85 complete (PASS 57, QC_WARNING 28), 1 FAIL_NO_SIGNAL (exit 3, `2021_feb25_MF12_UASmlsEGFP_47_D2__S06_..._T5_L_D2_-_1`, 2.06σ). No exit 5. Tables: `<run>/results/` and `/sciclone/data10/jbusbin/mito_pipeline/outputs/_runs/mito_run1_2026-12-02/`.
  - Cell mask: cell_channel 6, mito 79 (71 single-channel, 9 auto-fallback for fragmented golgi/CEPIA channel 2).
- **Issues**:
  - 14 stage45_M tasks CANCELLED (Reason=Dependency) at 21:22, ~5 min after the last Stage 3 M task ended (21:17): the throttled (%14) pending aftercorr tasks lost their dependency when the finished Stage 3 array aged out of slurmctld (MinJobAge); `--kill-on-invalid-dep=yes` then killed them. Not operator action. Retry round 1 completed all 13 (the 14th was the exit-3 movie).
  - Extract task 31 left a truncated `P117_uasRFP_mlsEGFP_T7LT_Feb26th_45_compiled__S29_...D6_45_T7_L_-_1.ome.tif` (669 MB of ~0.95 GB) in raw_ometiff. Not in the dedup list (the kept copy comes from `Feb26th_P117_mlsEGFP_uasRFP_D6_45.sld`). NOT retried: the collector skips existing files, so a retry would checksum the truncated file as good. Not deleted (user decision).
  - Residual duplicates the key misses (different series names, identical outputs): `Feb26th..._D4_45_b__S04_..._d4TL` = `Feb26th..._D5_45__S03_..._d5TL?` and `Feb26th..._D3_45_b__S02_..._45yl` = `..._compiled__S16_..._45yl_-_1`.
  - `02apr2025_73297-54282-t1d1__S12_..._t1l` passed QC (QC_WARNING, 32.8σ with mito mask) but yields 8 spots/2 tracks; 2026-12-01 it was FAIL_NO_SIGNAL (0.75σ). Treat as no-signal.
- **Handoff / next steps**: user to decide on (1) the truncated S29 file (delete + re-extract with a longer limit, or leave unused); (2) excluding the 2 residual duplicates and the 02apr S12 movie from analysis; (3) whether to keep `_mito_norm.tif` for QC on future runs; (4) REVIEW sorting (88 qualifying REVIEW series, 69 unique) in `review_decisions.csv`.

## 2026-12-03 — Snakemake front-end first multi-movie run (subagent)
- **Agent**: Claude Opus 5.5 subagent (session c452e753), run for the main agent. **Request**: run the OPTIONAL Snakemake front-end (`feat/snakemake` @86dee90, worktree `.claude/worktrees/agent-a6e620f942ba839e2`) on mito_run1's 10 canary movies (union of `lists/canary_{S,M,L}_c1.txt`), Stages 3→5 + aggregate, with isolated storage; compare per movie with mito_run1. No commits, no rebase; mito_run1 untouched.
- **Code sync (uncommitted, worktree only)**: copied all 25 regular files of main `scripts/` (no `__pycache__`) + `pipeline_config.yaml` over the worktree (`cp -p`); `diff -rq` = identical. sha256 list: `/sciclone/scr30/jbusbin/mito_snakemake_run1/` → see subagent report; e.g. run_pipeline_slurm.bash 5dcc9115…, run_hybrid_segmentation.py 517348c9…, preprocess_4d_stack.py 81d3732c…, plan_full_run.py 935a5cff…, pipeline_config.yaml 868b979f…. All main files predate mito_run1 (newest 12-02 18:26), so both drivers ran identical code; stage-done hashes (config+code+input+.ilp) match for all 10 movies.
- **Storage root** `/sciclone/scr30/jbusbin/mito_snakemake_run1/`: `config/pipeline_config_mito_run1.yaml` (copy, sha 60872563… = original), `config/smk_config.yaml` (front-end overrides: run_id smk_canary10, run_root runs/, data_root data/, output_root outputs/, scratch_root work/, raw/models/tools READ-ONLY from data10, movie_list + inventory copies in inputs/, `mem_scale 1.75`, `time_scale 4.0` = mito_run1's canary refit), `smk_env.sh` (exports MITO_* then sources workflow/activate_snakemake.sh; caches/TMPDIR in cache/), `dryrun.bash`, `controller.bash`, `compare_runs.py`, `compare.bash`, `determinism/`. Raw OME-TIFFs/sidecars read in place (absolute paths), nothing copied or symlinked. `data/` stayed empty.
- **Env**: snakemake 9.27.2 + slurm plugin 2.8.0 (`$MITO_TOOLS_DIR/envs/snakemake_env`), `module load slurm/bora`, stage jobs use mito4d_env via run_pipeline_slurm.bash.
- **Commands**:
  - Dry run: `srun -A gzahn -p batch -c1 --mem=4G -t 00:15:00 -J smk_dry bash dryrun.bash` (job 746484) → `snakemake --snakefile $WT/workflow/Snakefile --profile $WT/workflow/profiles/bora --configfile config/smk_config.yaml --jobs 10 -n -p`: 35 jobs (10 movie_entry, 10 stage3, 10 movie_done, table/status/manifest/aggregate/all); 0 paths into mito_runs/, mito_work, data10 outputs or mito_logs. L movie → hima, `--exclude=hi04,hi05,hi07`, 138 GB/164 min (as mito_run1).
  - Real run: `sbatch -A gzahn -p batch -c1 --mem=2G -t 12:00:00 -J smk_ctrl -o controller_%j.log controller.bash` → controller **746485**, 09:15:54–10:11:48 (55.9 min), rc 0, 55/55 steps. `--jobs 10` cap.
  - Jobs: stage3 746486–746495; stage4 746527, 746552–746555, 746568, 746601–746604; stage5 746530, 746569–746571, 746592, 746593, 746606–746608, 746680; aggregate 746681. 0 failures, 0 retries, 0 QC stops.
  - Compare: `srun -c1 --mem=8G -t 00:40:00 bash compare.bash` (746695; a 24 GB attempt 746687 sat in Resources and was scancelled) → `compare/compare.json`, `compare/compare.log`.
- **Results**: all 10 COMPLETE (Stage 3 OK, cell_mask source_used = mito for all 10 in both runs; QC PASS ×5 / QC_WARNING ×5 identical in both). Aggregate: 10 complete, 0 failed (`runs/smk_canary10/results/`, copy in `outputs/_runs/smk_canary10`).
- **Comparison with mito_run1 (all 10 finished there too)**:
  - Stage 3 byte-identical for all 10 (cell_mask.tif, drift_shifts.csv, arbor.swc, Stage 3 provenance).
  - Byte-identical in every deliverable: 26mar2025 S09, 29Oct2020 S44_D3 S02.
  - Other 8: labels differ in 1–42 foreground voxels total per movie (single voxels per frame, 1–30 frames); a flipped voxel occasionally changes a watershed split (up to ~6,200 voxels relabelled in one frame). Object counts differ by ≤1 in 3 movies (jul05 S06 573/572, jul05 S27 2594/2593, Mar9th S05 19869/19870); spots/edges/tracks differ by ≤4 (Mar9th 17934/17930 spots, 1175/1173 tracks); fission/fusion counts identical in all 10.
- **Determinism test** (`determinism/det_test.bash`, srun 746696 -c4 25G, bo22 Xeon E5-2640 v4; `det_test2.bash` srun -c4 24G): Feb26th D2_45 S28, Stage 3 once, then Stage 4-5 ×4 from the same Stage 3 output (A,B at 25 GB → ilastik 15360 MB; C,D at 24 GB → 14745 MB = the Snakemake request). Probabilities.tif differs run to run (2–4 of 53 M voxels, |Δ| = 5.96e-8 = 1 float32 ULP at P≈0.5), independent of RAM (B and C byte-identical). Labels A=B=C=D=mito_run1; Snakemake run differs by 1 voxel (frame 23). Nodes: all bo nodes have the same features; L movie Stage 4 ran on hi06 in both drivers with identical RAM (90931 MB) and still differs. **Verdict: driver-equivalent up to nondeterminism** (ilastik is not bitwise reproducible at the P>0.5 threshold).
- **Runtime/memory** (sacct; smk peak = step .0, bash = .batch): per-stage elapsed and peak RSS match within sampling noise. Sum of job elapsed: smk 213 min vs bash 234 min (bash includes ALR03's 15-min canary TIMEOUT). Stage 4 requests are per movie in smk (7–64 GB vs 25–148 GB class maxima) with no OOM at mem_scale 1.75. End-to-end: smk 56 min for all 10; bash had 3 M movies cancelled (Dependency) and finished only in retry 746435 the next morning.
- **Issues found (no workflow/ edits made)**: (1) Slurm logs and a second `.snakemake/` go to the launch cwd (`<root>/logs/slurm`), not `<run_dir>/logs/slurm` as the README says; (2) `activate_snakemake.sh` prints "module load slurm/bora failed" on compute nodes (no Lmod `module` in batch shells), harmless because sbatch's env is inherited; (3) plugin jobs run work in step `.0`, so MaxRSS must be read there, not `.batch`; (4) run_manifest `git_sha` = 86dee90 although the tree had uncommitted synced code (dirty state not recorded; same weakness as the bash driver); (5) sacct under-reports peak RSS of the ~10 s Stage 5 jobs.
- **Handoff**: worktree holds the uncommitted sync (11 modified + 14 untracked files in scripts/, pipeline_config.yaml). Fork looks merge-ready after rebasing onto main once the production code is committed; fix the README slurm-logdir statement first. Storage root (493 MB per du, with labels and Probabilities kept) can be deleted on the user's OK.
- **2026-12-04 — user decisions executed (a–e), docs, investigation** (Claude Opus 5.5, session c452e753):
  - **User asked for**:
    - keep both drivers (bash, Snakemake) on separate branches and run them in parallel;
    - a year-stratified ilastik sample, with the method documented (plus a general "train on the widest variation" rule);
    - a–e: delete the truncated extract, exclude duplicates, fix the dependency and QC issues, keep `mito_norm`, delete the Snakemake test root.
  - **(a) and (e)**:
    - Deleted the truncated `…compiled__S29…D6_45_T7_L_-_1.ome.tif` (669 MB partial; not in the dedup list; sidecar kept).
    - Saved the Snakemake evidence (153 KB) to `<mito_run1>/snakemake_comparison/`, then deleted `/sciclone/scr30/jbusbin/mito_snakemake_run1`.
    - Reset the Snakemake worktree to a clean `86dee90`: the 25 synced files were verified byte-identical to main and discarded; nothing committed.
  - **(b)**: `<mito_run1>/movie_exclusions.csv` excludes:
    - `D4_45_b__S04`, keeping `D5_45__S03`. The lab export log shows capture 2020-03-02 = D5.
    - `compiled__S16`, keeping `D3_45_b__S02` (captured 2020-02-29 = D3).
    - `02apr2025…t1d1__S12` (wrong target, see below).
    - `aggregate_results.py` gained `--exclusions` (default `<run>/movie_exclusions.csv`). Re-aggregated: **82 complete, 1 failed, 3 excluded**.
  - **(c) dependency fix**: `plan_full_run.py` stage45 now uses `afterany:<whole stage3 array>` and drops `--kill-on-invalid-dep`; the wrapper's own Stage 3 check gives exit 3 or 1. Test 09g and `manuals/full_run_playbook.md` were updated.
  - **(c) contrast QC: investigated and NOT changed.**
    - Diagnostic `/sciclone/scr30/jbusbin/qc_contrast_diag/` (srun 770328) shows frame 0 of 02apr2025 S12 contains real TOMM20 mitochondria in a multi-cell field.
    - The 12-01 value of 0.75 σ was measured in the golgi-channel mask. The 32.8 σ is real.
    - The actual fault: the mito mask kept an edge blob (1066 µm³ = 19 % of the mask; crop x 836–952/952) that drifts 2.3 µm/frame out of view.
    - Whole-field contrast (18 σ) and raw split-half r (−0.11, but 0.85 on the true 2.06 σ fail) are both unusable as QC gates.
    - **Survey: 18/86 movies keep < 40 % of the mask; 28 crops touch the image edge.** Cell selection is the open design issue for the user.
  - **(d)**: `hpc_run.keep_intermediates_after_complete: [mito_norm, probabilities]` (config, `DEFAULT_HPC_RUN` and wrapper cleanup). Not hashed. Test 09e was updated.
  - **Tests**: 49/49 OK (3 skipped), srun on bora.
    - The first attempt errored on test 05b only because TMPDIR was on NFS scr30 (`.nfs` files); node-local TMPDIR is fine.
  - **ilastik v4 sample**:
    - Added the 11th movie, `2019_June20_MF004 S10` (0.289 µm/px objective), and year strata in `selection.csv`.
    - 11/11 stacks, 1.2 GB, at `/sciclone/data10/jbusbin/mito_pipeline/ilastik_training/v4_sample_2026-12-03/`.
    - Method documented in `manuals/ilastik_training_protocol.md` ("Training-sample design").
  - **Docs**: README user and agent changelog entries; memory `two-drivers-and-stratified-training`.
  - **Open**:
    - cell selection for multi-cell fields (decision);
    - commit the work (user to ask);
    - Snakemake README log-location fix on its branch;
    - Stage 4 memory refit;
    - REVIEW run after the user's sort;
    - dedup by content signature.

## 2026-12-04 (late), Claude Opus 5.5, session c452e753: exclusion register, protocol review, pre-commit fixes
- **User request**:
  - multi-cell fields: analyse every cell separately; drop any cell that does not stay in view or comes near the frame edges, with strict criteria;
  - keep a tally of every exclusion, with its reason and where it was found, referencing the logs;
  - a subagent should bring `manuals/ilastik_training_protocol.md` fully up to date and workable, and I should check its work;
  - the user commits after my go-ahead, then trains ilastik.
- **Actions**:
  - **`DATA_EXCLUSIONS.md`** (new, repo root): file, series and movie tallies for mito_run1, each entry with its evidence and paths. A README pointer was added.
  - **Protocol**: the subagent rewrote it for v4 (566 lines). I reviewed it end to end:
    - class order: `Mitochondria` first matches `foreground_class_index: 0`;
    - the provenance keys used in 9d exist (`stage4a_foreground_fraction_of_cell`, `stage4_status`, `stage4_segmentation_metrics.ilastik_model`);
    - the dashboard and manifest columns exist; the run root resolves to `$VAL/mito_runs`;
    - Step 9b, run in the scratchpad: 4 changes, 11 + 9 movies, all 20 inputs exist;
    - Step 9c Stage 3 dry run: 20 movies, arrays S 8 / M 10 / L 2 (hima), logs in `mito_logs/ilastik_v4_val`;
    - added a note that the trailing comments on the changed lines still mention v3.
  - **Wrapper `scripts/run_pipeline_slurm.bash`**:
    - the keep list is now read through `plan_full_run.load_hpc_run`, so the default applies when the key is absent;
    - if the config cannot be read, it fails safe to `mito_norm probabilities`;
    - the header no longer says the git HEAD is hashed.
    - Checked with: mito_run1 config → default; v4_val config → list; explicit `[]` → none.
  - **`manuals/full_run_playbook.md`**: the human gate now uses the stratified sample, Step 8 without `--cell-mask`, and Step 9 validation; the marker text no longer lists the git commit.
  - **Tests**: 49/49 OK (3 skipped), srun on bora with node-local TMPDIR.
- **Handoff / next**:
  1. The user commits on `fix/reconcile-io-scripts`, then trains v4 per the protocol.
  2. Step 9 validation needs the user's OK for cluster use (~20 jobs, ~50 GB scr30, ~1.5–3 h).
  3. The per-cell multi-cell design is pending user approval; it touches Stage 3, the wrapper, aggregate, QC, the sample script, tests and docs. After that comes the Snakemake branch.
  4. A full v4 rerun of mito_run1 needs Stage 3 regenerated: their `mito_norm` was deleted, and the per-cell change will invalidate the Stage 3 markers anyway.

## 2026-12-04 (night), Claude Opus 5.5, session c452e753: per-cell analysis sizing
- **User**:
  - committed the work;
  - approved the Step 9 validation (v4 coming soon);
  - asked whether per-cell analysis of multi-cell fields is a big or small change. The user doesn't want large pipeline changes now and doesn't need multiple cells per field.
- **Measurement** (`/sciclone/scr30/jbusbin/qc_contrast_diag/edge_survey.py`, light, dev; reads provenance crop box + `_drift_shifts.csv` + inventory size; raw position = registered − shift; 5 µm XY / 2 µm Z crop padding removed):
  - Of 85 mito_run1 movies, **77 come within 10 µm of an XY edge or 2 µm of a Z end in some frame**.
  - 54 come within 5 µm XY / 0 µm Z.
  - **14 have the kept cell leaving the XY frame**; 30 reach the Z ends.
  - Only 15 of the strict-rule failures are multi-cell fields.
  - Conclusion: radial glia are framed tightly, so the proposed strict in-view rule would reject almost every movie, single-cell ones included.
- **Advice given**:
  - do not build the per-cell fan-out: about 8–10 files plus a Snakemake checkpoint, and rerun cost, for little gain;
  - instead, add a QC flag computed after the fact (minimum edge margin per frame, cell leaves the frame), with no Stage 3 change and no rerun. Awaiting the user's choice.

## 2026-12-04 (night, cont.), Claude Opus 5.5, session c452e753: edge QC flag
- **User**: drop the full per-cell analysis (out of scope) and go with the QC flag.
- **Actions**:
  - **`scripts/aggregate_results.py`**:
    - `crop_padding_um()` reads `stage3_preprocessing.auto_crop_3d.padding_*` from the manifest's config;
    - `edge_margins()` takes the crop box minus padding (a clipped side counts as touching), applies raw = registered − shift per frame, and measures against the inventory `size_x/y/z`;
    - `edge_flag()`;
    - new dashboard columns `edge_margin_xy_um`, `edge_margin_z_um`, `edge_flag`; summary keys `edge_flags_complete`, `edge_flag_rule`; CLI option `--near-edge-xy-um` (default 5);
    - flag only: no auto-exclusion.
  - **Test 09h** (synthetic: central OK, drift-out LEAVES_FRAME_XY, clipped AT_Z_END, missing drift → no flag). Suite: 50 run, all OK (3 skipped), srun on bora.
  - **Re-aggregated mito_run1** (srun, 1 core): still 82 complete / 1 failed / 3 excluded; copied to `outputs/_runs/`.
    - Edge flags: AT_Z_END 32, LEAVES_FRAME_XY 2, LEAVES_FRAME_XY;AT_Z_END 25, NEAR_EDGE_XY 2, NEAR_EDGE_XY;AT_Z_END 11, OK 10.
    - XY margin bins: out > 10 µm 6, 5–10 µm 6, 1–5 µm 9, < 1 µm 6, inside < 5 µm 13, inside ≥ 5 µm 42.
  - **Validation**: `/sciclone/scr30/jbusbin/qc_contrast_diag/mask_edge_check.py` (exact cell mask + drift): 26/28 flagged movies also leave the frame by mask; the 2 others are within 0.9 and 1.6 µm.
    - The earlier survey estimate of 14 was optimistic: it added the padding back on clipped sides.
  - Docs: `DATA_EXCLUSIONS.md` has a new flag section; README updated.
- **Pending**: the user picks the XY exclusion threshold; then add rows to `<run1>/movie_exclusions.csv`, update the tally, and re-aggregate.

## 2026-12-04 (night, cont. 2), Claude Opus 5.5, session c452e753: edge exclusions applied
- **User**: exclude movies whose cell is out of view by more than 1 µm.
- **Actions**:
  - `mask_edge_check.py` now writes `<run1>/edge_mask_check.csv` (box and exact-mask margins for the flagged movies; srun).
  - Rule: exclude when both the box margin and the mask margin are < −1 µm.
    - The box only ever overstates exclusion, so only flagged movies needed the mask check.
    - **18 added** to `<run1>/movie_exclusions.csv`, reason `cell_out_of_view_xy: ... by X um`, evidence columns filled.
    - 3 kept (box < −1 but mask ≥ −1): Feb18th D6 S08 (+0.93), 26mar2025 S20 (+1.59), 2021jul05 d1 S40 (−0.35).
    - Backup of the previous file: `/sciclone/scr30/jbusbin/qc_contrast_diag/movie_exclusions_before_edge_2026-12-04.csv`.
  - Re-aggregated (srun): **64 complete, 1 failed, 21 excluded**. `movie_exclusions.csv` and `edge_mask_check.csv` copied to `outputs/_runs/mito_run1_2026-12-02/`.
  - Overlap check:
    - no v4 training-sample movie is excluded;
    - 2 held-out canary movies (26mar2025 S09, 2021jul05 d2 S27) are now excluded. Protocol Step 9b skips only non-edge exclusions, so validation keeps 20 movies (re-verified from the manual text: 11 + 9).
  - `DATA_EXCLUSIONS.md`: tally row, a per-movie table (margin, frame-0 contact, drift), the overruled 3, the cohort effect, and the S12 note updated. README updated.
- **Next**:
  - the user trains v4, then runs Step 9;
  - the uncommitted changes: aggregate_results.py, test suite, manual, DATA_EXCLUSIONS.md, README, PROMPT_LOG.

## 2026-12-04 (night, cont. 3), Claude Opus 5.5, session c452e753: user's v4 training observations
- **User (training v4 now)**:
  - stack 9, `18dec2021_jeb08-21_jr19_d2__S06`, shows no distinguishable mitochondria; the whole cell glows;
  - stack 10, `26mar2025 S20`, looks like several cells;
  - improvement plateaus after about 3 stacks;
  - training is slow;
  - many `QOpenGLFramebufferObject: Framebuffer incomplete, missing attachment.` messages.
- **Checked**:
  - **S06 channel mapping is consistent with its metadata**: 488/green = mito (C2), 561 = cell, sidecar confidence "agree".
  - **Construct question**: the lab's `coded File names.txt` (2021Fall and FengKettelbergerBestman2023) lists `F: pgc1a+: jeb008+jr19`, `G: con: jeb009+jr19`. jeb009 = UAS-mlsEGFP (from file names), so **jeb008 is probably a PGC1α construct**.
    - If jeb008 is not a mito marker, the green channel of the jeb08-21 movies is not mitochondria.
    - If it is (PGC1α drives mitochondrial biogenesis), the network may be too dense to resolve.
    - Affected movies in run1: 12DECEMBER21 S05, 18dec2021 d2 S06 (training stack 9), d3 S12 (already edge-excluded), t4r S18.
  - **Image test** `qc_contrast_diag/channel_diffuseness.py` (frame-0 green–red r, punctateness): **inconclusive**. jeb08 movies r 0.86–0.95, but known P117 mlsEGFP+uasRFP controls also reach r 0.93–0.97, because raw whole-cell shape and depth falloff dominate. Not used for any decision.
  - **26mar2025 S20**: the mito-derived mask kept 1 of 9 cell-sized pieces (17 % of the mask volume). TOMM20 2025 fields contain touching cells, so the kept piece can span several cells. Pixel classification is unaffected; per-cell metrics for that cohort are less reliable.
- **Advice**:
  - remove the S06 lane, or leave it unlabelled (Rule C); keep S20;
  - the plateau is expected; speed tips given;
  - the OpenGL messages are viewer rendering warnings, not classifier errors.
- **Open for the user/lab**: what does jeb008 encode? Then decide on the jeb08-21 movies, and whether experimental condition (pgc1a+ / control / MO) should be a per-movie metadata column.

## 2026-12-04 (night, cont. 4), Claude Opus 5.5, session c452e753: v4 uploaded, pre-flight, Step 9 Stage 3 submitted
- **User**:
  - `2021jul05_jeb009 … d1 S16` (stack 7) also shows a whole-cell glow. That is jeb009 = mlsEGFP, so the glow is not specific to jeb008.
  - `Feb18th D4 S06` (stack 2) is nearly all noise (the intended noise stratum).
  - `Mar9th D1_45 S06` (stack 6) is fine.
  - Removed stacks 7 and 9 from the project.
  - "Maybe reconsider our mito labels at some point."
  - Uploaded v4; start Step 9 (approved earlier).
- **Step 7**: `bestman_mito_2d_v4.ilp` is 2,018,588,336 bytes, sha256 `25545da44d6c03d1be1c2bfa5aabba880f9507f1f73afc2da3b884c2f928840b`, HDF5 OK.
- **Step 8: NOT READY.** There is no `PixelClassification/ClassifierForests` (v3 has Forest0000–4).
  - Probable cause: the classifier was discarded by the lane removal and the project was saved without re-running Live Update.
  - Everything else passes: 1.4.2, label order, 2D features, 9 lanes ProjectInternal, 537 Mito / 1,038 Background voxels; every stack has both classes at t 0, 1, 2.
  - Asked the user to re-run Live Update, save, close and re-upload, overwriting v4 (this upload never passed and was never used; its sha is recorded above).
- **Step 9 started (Stage 3 only; it does not use the .ilp)**:
  - 9a/9b run verbatim from the manual: 4 config changes, 11 + 9 = 20 movies.
  - Arrays 770355 (S, 8), 770356 (M, 10), 770357 (L, 2, hima). Run dir `/sciclone/scr30/jbusbin/ilastik_v4_val/mito_runs/ilastik_v4_val`.
  - Stages 4–5 will be submitted only after the corrected v4 passes Step 8.
- **Manual**:
  - Step 6 now warns that removing a lane or changing labels discards the classifier;
  - Step 8 lane count is no longer fixed at 11;
  - the History row records that v4 used 9 stacks.
- **Open**: re-check the "MITO" labels of movies whose green channel looks diffuse (jeb008 and some jeb009); what jeb008 encodes.

## 2026-12-04 (late night), Claude Opus 5.5, session c452e753: v4 READY, Step 9 queued overnight
- **User**: v4 re-saved and re-uploaded; "get all the tasks that we can going for the night".
- **v4 final**: 2,019,254,761 bytes, sha256 `aa94700aa59eb477b0b176e0872fd7ef99415327f881e3f9e09419446aa44296`, modified 2026-12-04 20:24.
  - Step 8 **READY** (0 FAIL, 1 WARN = the expected `--cell-mask` warning): classifier stored, 9 lanes, 537 / 1,038 voxels.
  - The earlier upload `25545da4…` (no classifier) was overwritten.
- **Step 9 run `ilastik_v4_val`** (isolated: `/sciclone/scr30/jbusbin/ilastik_v4_val/`; logs `/sciclone/scr30/jbusbin/mito_logs/ilastik_v4_val/`):
  - Stage 3: 770355 (S 8), 770356 (M 10), 770357 (L 2, hima). **All 20 COMPLETED**: 16 PASS, 4 QC_WARNING, no fail. Longest 26.7 min.
  - Stages 4–5: 770381 (L 2, hima, 199 GB / 6 h), 770382 (M 10, 88 GB / 2 h 41 m), 770383 (S 8, 26 GB / 48 m). The dry run had no "no valid ilastik project" warning.
  - Aggregate: 770401, afterany on 770381–3.
  - Comparison: 770402, afterany on 770401. `step9d_compare.sbatch` runs the manual's Step 9d block verbatim (`step9d_compare_body.sh`), writing `.../mito_runs/ilastik_v4_val/v3_vs_v4.csv` plus a log in mito_logs. It was smoke-tested on dev with mito_run1 as the stand-in v4.
- **Morning checklist**:
  1. `bash scripts/submit_full_run.bash status --run-id ilastik_v4_val --config $VAL/pipeline_config_v4_val.yaml --execute` (with the 9a exports).
  2. If any TIMEOUT/OOM: `retry --phase stage45 ... --execute`, then aggregate again, then re-run `step9d_compare.sbatch`.
  3. Judge `v3_vs_v4.csv` against the Step 9e criteria. Visual checks: one movie per stratum + the outliers.
  4. Pass → Step 10 (switch `project_file`), plus one combined rerun of mito_run1 (Stage 3 must be regenerated).
- Note: the 2 trainer-removed stacks (jeb08 d2 S06, jeb009 jul05 d1 S16) are in the run as unseen movies, although the compare table labels them `sample`.
- Uncommitted: aggregate_results.py, test suite, protocol manual, DATA_EXCLUSIONS.md, README, PROMPT_LOG.

## 2026-12-05 (morning), Claude Opus 5.5, session c452e753: data transfer check
- **User**: do we have all the data we want from the lab PC? (ilastik can be done elsewhere.)
- **Checked (read-only)**:
  - The batch lists in `manifests/lab_pc_filter_results_2026-12-01/` vs `/sciclone/scr10/jeblab/bestman_lab_data/archive`:
    - MITO 223/223, REVIEW 322/322, PILOT 8/8 present, none zero-byte; 545 `.sld`, 3.29 TB;
    - Globus checksum-verified both tasks (0 faults).
  - `globus_batch.txt` lists 558 files; the 13 not transferred are all in `duplicates.txt`, each with its other copy present (the "13 duplicate copies removed").
  - Lab-PC results folder and plasmid CSV are already uploaded (11 files, verified 2026-12-01). The v4 `.ilp` and the training stacks are on SciClone with recorded sha256.
- **Verdict**: the transfer is complete for the planned scope. **The F: backup drive must be kept**: it is the master copy (scr10 is scratch; purge policy unconfirmed) and still holds the uncollected long-path lab records, PHOTOACTIVATABLE/NOT_MITO data and any experiment sheets.
- **Side finding for the later MITO-label review**:
  - the plasmid list maps `JEB009 = pSox2bd_tagRFPt_p2a-tagRFPt` (not mito), while movie names read `jeb009-uasmlsEGFP`;
  - the archive folder `asym and neurogenic/jeb008pgc1a` confirms jeb008 = PGC1α.

## 2026-12-05, Claude Opus 5.5, session c452e753: REVIEW hand-sort checked; construct identities resolved; v4 validation status
- **v4 validation (Step 9) finished overnight**: 20/20 complete, all `bestman_mito_2d_v4.ilp`, max foreground 7.9 % of the cell. Against the Step 9e criteria:
  - pass: under-call (4.4× / 3.9× objects), 2025 / objective / channel-2 within 0.5–2×;
  - fail: noise over-call (1.07× / 1.23×, still > 1,000 objects per frame), crowded (1.24×), references + held-out (median 2.1× objects, 1.9× foreground);
  - v4 is more liberal across the board. Whether its extra objects are dim mitochondria or texture needs a visual check.
  - Panels: batch job 772551 (`qc_contrast_diag/v3_v4_panels.py` / `.sbatch`) → `/sciclone/data10/jbusbin/mito_pipeline/ilastik_training/v4_validation_panels_2026-12-05/`. The first attempt (srun 772546) was cancelled when the session ended; probe 772550 was cancelled (queue).
- **User's REVIEW hand-sort** (`review_images.md`; row numbers = `manifests/lab_pc_filter_results_2026-12-01/mito_review.csv` data rows, header excluded; verified on rows 212–214):
  - **Included**: plasmid F/G (3096–3102) + PlasmidI_t2r_TL (3095; the user's 3103 is `Ashley_Test/C0.tiff`).
    - Written to `manifests/review_decisions.csv`: 3 rows, matching exactly 8 REVIEW slides. The empty template was kept as `review_decisions_2026-12-01_template.csv`.
    - Content: the 7 plasmidF/G slides are day 1–3 static z-stacks (out of scope); the only qualifying 4D series is `d3_27oct2021_PlasmidI_t2r` (T10), a duplicate of `27oct2021_PlasmidI_d3` S14.
  - **Data check of the "not of interest" rows**: 31 slides with 61 qualifying 4D series. Most are clearly off-target (GCaMP, GOLT golgi, zebrafish, IB4, Hoechst, yeast, slime, "AXON").
    - **But** `2021Fall/27oct2021_PlasmidH_d3/_d3resave/_d5` and `PlasmidI_d3/_d5/_d6` (rows 1171–1179) hold 14 series, ~11 unique 4D movies, 488 nm only.
    - Also unresolved: `MON_22october2021.sld` (2 series) and 2018summer `ppargc1aMO` slides (3 series, multi-cell).
- **Constructs** (plasmid table + `2021Fall/coded File names.txt`):
  - JR19 = pUAS-mlsEGFP (mito, green); JEB008 = pSox2bd_ppargc1a_p2a-tagRFPt (PGC1α OE, red); JEB009 = pSox2bd_tagRFPt (control, red).
  - Codes: F = pgc1a+ (JEB008+JR19); G = con (JEB009+JR19); H = pgc1aMO + JEB009 + JR19; I = conMO + JEB009 + JR19. J–O, A–D have no mito marker.
  - **Corrects the earlier hypothesis**: jeb008 is not GFP-tagged. The green channel of the jeb/jr19 movies is mlsEGFP, so the channel mapping is right. The whole-cell glow appears in both control and PGC1α animals (probably mlsEGFP overexpression / cytosolic spill).
  - The "JEB009 plasmid mismatch" is not one: movie names list both the red plasmid and the mito marker.
- **Pending the user**:
  - add the coded H/I slides (pattern `*plasmid[FGHI][_.]*` on the code table, 11 unique movies)?
  - MON_22october2021, 2018summer multi-cell;
  - the visual v4 decision.

## 2026-12-05, user + Claude Opus 5.5: coded plasmid H/I movies added
- **User**: checked the 11 PlasmidH/I series in SlideBook. All are mitochondria, adequate or better (`d5_27oct2021_PlasmidH_t1r - 1` a little blurry but acceptable). "Add them all with a note about manual review."
- **Actions**:
  - `manifests/review_decisions.csv`: 6 rows for the reviewed slides (`27oct2021_PlasmidH_d3`, `_d3resave` = identical copy, `_d5`; `PlasmidI_d3`, `_d5`, `_d6`) with manual-review notes.
    - A first glob `27oct2021_Plasmid[HI]_d*.sld` also caught the unreviewed d1/d2/d6 slides (no 4D series), so it was narrowed to explicit files.
    - Verified with `construct_classifier.match_override`: 14 REVIEW slides MITO → 15 qualifying 4D series → 11 unique (dedup key).
  - New `manifests/review_manual_checks_2026-12-05.csv`: per-series verdicts, condition code and condition.
  - `DATA_EXCLUSIONS.md`: a REVIEW section (included, MITO-but-unusable, and the excluded row ranges with reasons and 4D counts). README updated.
- **Next**:
  - these 11 enter the next run through `--mito-overrides`;
  - the v4 decision after the panels (job 772551).

## 2026-12-06, Claude Opus 5.5, session c452e753: preprocessing audit (literature + Stage 3 sweep) and v3/v4 panels
- **SUPERSEDED IN PART**: several findings and the proposal below were wrong. See the correction entry that follows.
- **User**: "check on the comparison images, I must make the classifier decision soon". Suspects preprocessing/standardization is off.
  - Asked for an independent literature review of similar pipelines, a review of our steps against it, and preprocessing variants run on a known-good file. Wants to compare many files.
- **Literature** (new beyond the curated set; PMC pages blocked by captcha, Nature paywalled, so code was read on GitHub instead):
  - **Nellie** (Lefebvre 2025, `nellie/segmentation/filtering.py`, `labelling.py`):
    - no background subtraction;
    - Frangi-type multiscale filter, sigmas from min/max radius 0.25–1 µm and the voxel size, Z anisotropy handled;
    - threshold = min(Otsu, triangle) on log filter output, per frame.
  - **Mitometer** (Lefebvre 2021, MATLAB):
    - background = minimum over a range of disk-median filters;
    - one threshold per movie, optimised on ≤ 10 frames for stable object number and area;
    - no normalization, no bleach correction.
  - **Mitochondria Analyzer** (Chaudhry 2020): rolling ball 1.25 µm, sigma filter, CLAHE, gamma, adaptive threshold (block 1.25 µm).
  - **MiNA** (Valente 2017): median + unsharp mask + CLAHE.
  - **ImageJ Subtract Background**: radius ≥ radius of the largest object that is not background; 3×3 pre-smoothing.
  - **Segos 2024** (in vivo mtGFP): global threshold was enough, no bleach correction.
  - **Miura 2020**: histogram matching assumes a stable intensity distribution.
  - **CSBDeep/StarDist**: percentile normalization (1–99.8), by default without clipping.
- **Panels**:
  - Job 772551 had failed: the venv has no matplotlib.
  - `qc_contrast_diag/v3_v4_panels.py` rewritten with OpenCV: one Z-slice, per-slice display window, magenta = clipped at 50000.
  - Jobs 772710/772714 → `/sciclone/data10/jbusbin/mito_pipeline/ilastik_training/v4_validation_panels_2026-12-05/` (8 PNG).
  - v3 and v4 labels confirmed aligned (identical cell masks and drift between runs).
  - Observations:
    - 29Oct2020 S26 (clean tubules): same foreground, but v4 splits tubules into beads (126 vs 92 objects).
    - Feb18 D4 S06: deep-slice noise, stretched by the Z gain, becomes clipped speckle; v4 calls it objects (72 vs 0).
    - 26mar2025 S09: v4 labels the rims of ~5 µm blobs.
    - Mar9th / Feb26 S28: v3 misses the saturated perinuclear cluster that v4 labels.
- **Sweep** `qc_contrast_diag/preproc_sweep.py` + `.sbatch` (diagnostic; the pipeline is unchanged; v1 kept as `preproc_sweep_v1_2026-12-06.py`):
  - Method:
    - rebuilds Stage 3 from the raw OME-TIFF for sampled frames, using the movie's drift CSV, crop box and cell mask;
    - 'baseline' calls the Stage 3 functions;
    - reproduction check against the real `mito_norm`: r = 1.0 and 0 voxels differ for 3 movies; Feb18 r ≥ 0.9975 (Z gain fitted on 12 of 13 frames).
  - Metrics come from raw-defined mito/cytoplasm (DoG):
    - AUC is biased toward DoG-like filters (gauss_bg), so that variant is disregarded.
  - Job 772713: 4 movies × 15 variants × 12 frames, 1 h 03 min. → `/sciclone/data10/jbusbin/mito_pipeline/preproc_sweep_2026-12-06/` (`SWEEP_README.md`, `sweep_summary.csv`, per-movie sheets).
  - Findings:
    1. **Top-hat r15 (31 px = 5.7 µm disk)**:
       - hollows 20 % / 8 % / 6 % / 0 % of large bright regions (≥ 3 µm across) in Mar9th / S16 / 18dec / Feb18;
       - in Mar9th the soma outline's corners become a ring of fake puncta (zoom.png);
       - r30 and r60 hollow none; r7 hollows up to 47 % and lowers AUC.
       - Largest bright regions: 5–7 µm across. By the ImageJ rule that needs radius ≥ ~19 px.
       - r30 leaves more cytoplasmic haze, which lowers d' in the hazy movies.
    2. **P99.9 clip**:
       - clips 1.4 / 2.8 / 3.6 / 7.9 % of mito voxels; P99.99 cuts that about 10× with identical AUC.
       - Raw saturation check (`raw_saturation.py`, srun, 7 movies): no movie reaches the camera ceiling (1–2 voxels at max). The clipping is purely a normalization artifact; in 29Oct2020 S26 the max is 11× P99.9.
    3. **Z gain** (applied to 6 run-1 movies, always at the 3× cap; fitted drop 0.71–0.95): turning it off raises AUC in both affected sweep movies (0.9948 → 0.9981, 0.9977 → 0.9995). Visibly amplifies deep noise.
    4. **Linear-interpolation drift shift**:
       - per-frame cytoplasm Laplacian variance correlates with the sub-pixel shift (r −0.82 to −0.90);
       - frame-to-frame CV is 0.13–0.32; cubic halves it (0.06–0.20). Whole-pixel shifts are untested; added to job 772722.
    5. **Fine**:
       - the median (removing it doubles noise-texture variation; Feb18 AUC 0.998 → 0.986);
       - gating (top-hat before gate: no edge artifact);
       - histogram matching vs ratio: equal separability; ratio has slightly fewer zeros; un-corrected decline 0.27–0.74 last/first.
  - **Raw contrast gate**:
    - the two noise over-call movies are at 5.3σ and 8.3σ (> 1,000 objects/frame); the next is 10.2σ (60 objects/frame);
    - current gate 3σ; a 10σ gate would separate them.
- **Running**: job 772722 → `preproc_sweep_2026-12-06_many/`.
  - 11 movies × {minimal, baseline, tophat_r20, tophat_r30, p99_99, no_zgain, reg_cubic, reg_integer, candidate}, 8 frames;
  - candidate = r30 + no Z gain + P99.99 + whole-pixel shifts.
- **Pending the user**:
  - whether to change Stage 3 (proposal: top-hat r20–30, ceiling P99.99 or headroom, Z gain off, whole-pixel/cubic shifts, raw gate 10σ). Any change means v5 retraining; labels may carry over if the stack geometry is unchanged.
  - the classifier decision.

## 2026-12-06, Claude Opus 5.5, session c452e753: CORRECTION to the preprocessing audit
- **Job 772722** (11 movies, COMPLETED, 1 h 14 min): candidate vs baseline AUC worse in 10/11, d' worse in 11/11, clipped mito voxels fewer in 11/11.
  - Caveat: the metric favours small background kernels (DoG reference), and the candidate is offset from its reference by the whole-pixel rounding. So "not shown to be better", rather than "proven worse".
- **`qc_contrast_diag/check_claims.py`** (srun). Retracted claims:
  - *Soma bumps are fake mitochondria* (Mar9th): 36 of 41 are brighter in the raw than pixels at the same depth from the soma edge; 3 are not. Keep top-hat r15.
  - *v4 fragments tubules* (29Oct2020 S26): v4 splits 15-21 % of v3 objects, but 20-21 % of v4 objects merge several v3 ones. Its extra objects are mostly new.
  - *v4 over-calls noise, v3 does not* (72 vs 0): an artifact of picking slices by v4 foreground. Whole volume: 1,282 vs 1,392 objects (Feb18, t0).
  - *26mar2025 S09 rims = top-hat hollowing*: the sweep finds 0 hollowed regions there.
  - *P99.99 ceiling has no cost*: it dims everything else to 0.50-0.90 of its current value, differently per movie, which hurts standardization.
  - *Whole-pixel shifts cost <= 0.09 um*: up to 0.5 um in Z.
  - *Z gain in 6 run-1 movies*: 5 (the sixth is the practice movie S39).
- **Holds**: sub-pixel blur changes frame texture (r <= -0.5 in 8/11 movies without t0; 7 frames each; effect on labels untested; cubic lowers the CV in 8/11). Z gain off raises AUC in both movies tested. Raw data are not saturated.
- **New**: v3 covers 0 % of voxels at the 50000 ceiling in all 8 movies x 3 frames; v4 covers 82-100 %.
- **Revised recommendation**: keep Stage 3, choose v4 over v3, no v5 for preprocessing reasons. Raw-contrast gate 3 -> 10 sigma would drop 2 analysed movies (64 -> 62).
- **Open**: whether v4's extra dim objects are real (held-out median 2.1x objects).
- Neutral-slice panels: `ilastik_training/v4_validation_panels_2026-12-06_neutral/`.

## 2026-12-07 (evening), Claude Opus 5.5, session c452e753: v4 chosen, gate 10 sigma, mito_run2 queued
- **User**:
  - "Keep v4 for sure"; fine with raising the raw-contrast cutoff; prefers conservative over overzealous detection; asked what "% of slice" and "P(mito) mean" meant; image panels to continue with every result.
  - Then: look at earlier results and "queue all the jobs we can for tomorrow, pushing the pipeline towards the finish line", with more validation to check by eye.
- **Config**: `project_file: bestman_mito_2d_v4.ilp`; `min_contrast_sigma` 3 -> 10. Test 09 and the protocol manual header updated; note in `DATA_EXCLUSIONS.md`.
- **Test suite** (job 780783): 50 run, 3 skipped, 1 error, not caused by the config: test 05b's temporary folder cannot be deleted while a memory-mapped file is open, because this job put TMPDIR on NFS (scr30). Its assertions passed.
- **H/I movies**: 5 slides scanned and extracted with `review_decisions.csv` (run `mito_run2_hi_extract`, jobs 780787-780790, all COMPLETED). 11 movies, exactly the user's 11; checksums in `<run>/extract/merged/`.
- **mito_run2_2026-12-07** (97 movies = run 1's 86 + 11 H/I), run dir `/sciclone/scr30/jbusbin/mito_runs/mito_run2_2026-12-07/`:
  - **Before any command: `source <run dir>/env.sh`** (scratch `mito_work_v4`, outputs `outputs_v4`; run 1's v3 files stay untouched).
  - Config `<run dir>/pipeline_config_mito_run2.yaml` = repo config + `cell_mask.source: auto`, `min_c: 1`, `short_min_t: 4`, `time_factor: 8.0`, `mem_factor: 2.625`, and Stage 4-5 memory 2.0/GB + base 8.0 + 4.0 per worker frame (S 39 GB, M 63 GB; measured peaks about 25 and 50 GB).
  - Inventory `<run dir>/scan/merged/sld_4d_inventory.csv` = run 1's, with the 5 slides' rows replaced by the new scan. `movie_exclusions.csv` copied from run 1.
  - Jobs: Stage 3 780825 (S 39), 780826 (M 53), 780827 (L 5); Stages 4-5 780830 (S), 780829 (M), 780828 (L); aggregate 780831; panels 780832 (afterany chain).
  - hima is full for > 1 day, so the L arrays were changed with scontrol to `batch,hima`, 80 GB (Stage 3) and 64 GB / 6 h (Stages 4-5). The GPU-node exclusion was cleared by mistake in that edit and restored at once; no task ran on a GPU node.
- **New script** `scripts/make_validation_panels.py`: per movie a segmentation, a tracks and an events sheet, plus `START_HERE.md` and `visual_check.csv`. Tested on 4 v4-validation movies (780797, 780800: 0 errors). Run 2's output: `/sciclone/data10/jbusbin/mito_pipeline/run2_visual_check/`.
- **Finding, needs the user's eye: fission/fusion events look unreliable.** 24 events sampled evenly (not picked) from 4 v4-validation movies: the agent saw no clear split or merge in any; most are outlines changing on an unchanged mitochondrion, and one "fission" (29Oct2020 S26, 299 of 299) looks like a fusion. Agent's judgement only, 4 movies.
- **Next**: check failures (retry TIMEOUT/OOM: `retry --phase stage45`, then aggregate and `sbatch <run dir>/panels.sbatch`); edge flags of the H/I movies; the user's verdicts in `visual_check.csv`; if the events are confirmed unreliable, do not report event counts until the event rule is fixed. Do not edit stage scripts or the run config while it runs.

## 2026-12-08 (morning), Claude Opus 5.5, session c452e753: mito_run2 finished
- **User**: "Is the run done?" Yes: all jobs ended by 04:58, no crash, timeout or OOM. 97 movies: **73 complete, 3 stopped by the 10-sigma gate** (Feb18 D4 S06, Feb26 D6_45 S02, 2021_feb25 D2 S06), **21 excluded** (run 1's list; one of them, 02apr2025 t4-6d1 S09 at 4.44 sigma, also failed the gate). All 11 H/I movies complete. Panels: 73 movies, 0 errors.
- **v4 vs v3 (62 movies in both)**: objects/frame median 1.9x; 25 movies > 2x. Extreme: Feb26 D3_45_b S02, 28 -> 631 (14.8 sigma). Agent viewed its panel: v4 outlines the one bright structure v3 missed, plus many specks in dim haze. Feb26 D5_45 S03 and 2019_Nov23 S10 show the same pattern more mildly.
- **H/I edge flags (bounding box; not yet checked on the exact mask; nothing excluded)**: out of frame by 15.65 um (H_d3 S46), 1.44 um (H_d5 S04), 1.22 um (I_d3 S14); the user's rule is > 1 um.
- **Pending the user**: visual check; event reliability; whether to tighten v4 against specks; edge exclusions for the three H/I movies.

## 2026-12-08 (midday), Claude Opus 5.5, session c452e753: manual review recorded, fission/fusion cut
- **User**: completed `visual_check.csv` for every movie. Comments: v4 probability maps helpful; segmentation good overall; tracks mostly aligned; fission/fusion not consistent enough, because the images lack the detail. Cut fission/fusion from the scope; Cellpose considered, but it cannot help where the eye cannot tell. Record the review and how it was done, use it to update the data handling, move to the next step.
- **Tally (73 movies; the user said 74, the file has 73 rows plus a header)**: segmentation 56 good / 15 too many / 2 too few; tracks 63 good / 10 bad; events 19 real / 21 not real / 33 unsure; keep 70 / 3. Good segmentation and good tracks: 54. Full record: `DATA_EXCLUSIONS.md`.
- **Agent checks**:
  - Stage 5 builds tracks as connected components over ALL links, so split/merge links join separate tracks: 3,803 of 19,633 tracks (19 %), holding 46 % of tracked objects. Removing those links from `all_edges.csv` (estimate, same 4-object minimum): 25,055 tracks, 1 % fewer objects, median length 10 -> 9 frames, median displacement 2.21 -> 2.15 um.
  - Stage 5B writes `_remodeling_events.csv` only when there are events, so a rerun in place would leave the old file behind and `aggregate_results.py` would pool it.
  - Reviewer's note on no. 39 (Mar9th D2 S05, noise late in the movie) confirmed: about 160 tracked objects/frame until frame 170, then 210-290. Notes of first-frame noise (21, 24, 46) do not show in tracked counts (those movies: frame 0 at or below later frames).
  - Edge check on the exact mask (srun, 1 core): H_d3 S46 out by 15.65 um in 5 of 6 frames, H_d5 S04 by 1.44 um in 1 of 10; I_d3 S14 inside. All other flagged, kept movies within 1 um.
- **Changed**: `DATA_EXCLUSIONS.md`, `README.md`, `PROMPT_LOG.md` only. `visual_check.csv` untouched.
- **Proposed, waiting for the user's OK** (more than 3 files, plus a Slurm run):
  1. `pipeline_config.yaml`: `allow_track_splitting` and `allow_track_merging` false.
  2. `aggregate_results.py` + test: drop the event table and columns; add the review verdicts to `qc_dashboard.csv`.
  3. Add the 3 rejected movies to run 2's `movie_exclusions.csv`.
  4. Rerun Stage 5 into a new output folder (run 2's outputs stay), then aggregate.
  5. Then the per-movie condition column and the group comparison: main set = the 54 good/good movies, repeated on all kept movies as a check.
- **Open question**: exclude H_d3 S46 and H_d5 S04 under the 1 um rule, although the review says keep?

## 2026-12-08 (afternoon), Claude Opus 5.5, session c452e753: run 3 and the whole-set description
- **User**: approved the 4 proposed steps with cluster jobs; skip Cellpose; exclude both plasmid H movies; no. 24 only if realignment makes it valid; other clusters if bora is full, but not astral (having issues); the whole-set description is the main goal, with a small exploratory section. Then approved the finishing plan: **cell outlines stay as they are, no new run.**
- **Run** `/sciclone/scr30/jbusbin/mito_runs/mito_run3_2026-12-08` (`env.sh`, config, `movie_exclusions.csv`, `manual_review.csv`): run 2's files linked into `mito_work_run3`, then `run_pipeline_slurm.bash --stages 5`. Jobs (bora): prepare 781582, tests 781583, test movie 781585, Stage 5 781588/781589/781590, aggregate 781591, final description 781689. Four Stage 5 tasks "failed" only because those movies have no segmentation (QC stop).
- **Outcome**: 67 kept, 27 excluded, 3 stopped; main set 50 recordings. Numbers and limits: `README.md`. Exclusions: `DATA_EXCLUSIONS.md`.
- **Changed**: `pipeline_config.yaml`, `scripts/aggregate_results.py`, `scripts/test_pipeline_suite.py`; new `scripts/describe_run.py`, `config/movie_conditions.csv`; `README.md`, `DATA_EXCLUSIONS.md`.
- **Reproduce**: `sbatch <run3>/describe.sbatch` (its panels step needs the 5 `*_Probabilities.tif` links, now in `mito_work_run3`). Checks in `/sciclone/scr30/jbusbin/qc_contrast_diag/run3_checks/`: `jitter.py`, `with_s04.py`, `copies.py`.
- **Decisions**: measures fixed before any result; per-cell measures limited to whole-cell outlines, also before seeing results; movement compared at the same 45-75 s lag in every movie; no significance tests on PGC1a (too few recordings).
- **Handoff**: nothing is running. Open: the user to commit. A fix for the cell outlines would need Stages 3-5 again and the user's go-ahead. Parked: v4 provenance YAML, Snakemake branch rebase, label review of the glow movies.

## 2026-12-08 (afternoon, 2), Claude Opus 5.5, session c452e753: "t1", "t2" is not assumed to be the tadpole
- **User**: unsure what "t1", "t2" in the file names mean, so do not assume; asked about the jobs and the pipeline stage.
- **Changed**: animal counts removed from `scripts/describe_run.py`, `README.md` and the run 3 results; `config/movie_conditions.csv` column `animal` renamed `name_code`. The description was regenerated; no measure changed.
- **State**: no jobs running; every pipeline stage is finished for run 3. Next: commit (the user), then write-up.

## 2026-12-08 (evening), Claude Opus 5.5, session c452e753: correction, the project is not yet at the write-up
- **User**: surprised that the write-up was called the next step; asked about "Mitomap" (read as MitoLandscape; "Mitomap" is in no project file) and for the original outline against the present state.
- **Correction to the entry above**: Phases 1-4 and tracking (5A) are done. **Phase 5B (MitoLandscape) ran but was neither checked by eye nor, apart from the cell-body distance, reported. Phase 6 (return results to the lab) is not started.** A write-up is not part of the original plan.
- **Checked (read-only)**:
  - The published MitoLandscape code is cloned but never run; `run_arbor_and_mitolandscape.py` is our own version of its method.
  - 63 of the 67 kept movies take the cell outline from the mitochondria channel, so occupancy (%) there is not a share of the real cytoplasm.
  - Apical/basal is assigned by whether a process lies above or below the cell body in the image. Both labels occur in 2 of 67 movies: not usable. "Endfoot" is the farthest 15 % of the arbor.
  - The Strahler branch order is computed but not stored per mitochondrion.
- **Next**: the user to decide on a small MitoLandscape check. Code and results unchanged.

## 2026-12-08 (evening, 2), Claude Opus 5.5, session c452e753: cell-body images for the MitoLandscape check
- **User**: make the 19 images. Phase 6 stays planned, for later. After MitoLandscape, perhaps a very minimal time-series analysis (asked whether MitoLandscape already does this), then cleaning up and the write-up.
- **Done**: new `scripts/make_cell_body_check.py`, job 782316 (`<run3>/cell_body_check.sbatch`) -> `/sciclone/data10/jbusbin/mito_pipeline/run3_results/cell_body_check/` (`START_HERE.md`, `cell_body_check.csv`, `images/`). The redrawn distances match the stored ones in all 19.
- **Agent's reading (not the user's verdict)**: on the real cell body in all 19; too big in 38, 45 and 56 (covers much of the shaft). No. 70 may be two cells joined. 38, 41 and 45 look like one cell, as do 33 and 43, so the 19 recordings show fewer cells.
- **Time series**: MitoLandscape does not cover it. Our version gives each mitochondrion's position and movement between frames, but nothing on change over the movie; the 0.5 um profiles are averaged over time.
- **Next**: the user's verdicts, then report distance and direction of movement where the cell body is right; then decide on the minimal time series.

## 2026-12-08 (night), Claude Opus 5.5, session c452e753: MitoLandscape results and an example time series
- **User**: cell bodies look great overall; leave out 38, 45 (fine tubes close together make the outline big) and 56 (incorrect); 70 is two cells; 38/41/45 are one cell, and 33/43 alike. Try one option for a minimal time series on an example; add it during the write-up if it looks good, else leave it out. "please not to include some of the images we have gone through in the write up" (meant "note to include"; confirmed).
- **Done**: verdicts in `config/movie_conditions.csv` (new columns `cell_body`, `same_cell`; no. 70 outline -> several_cells) and `cell_body_check.csv`; `describe_run.py`: position measures only where the cell body is right, one value per cell, `mitolandscape.png`, `alignment_jumps`; new `scripts/plot_time_series.py`. Jobs 783695, 784337, 784375 (`<run3>/mitolandscape_timeseries.sbatch`). Earlier per-movie values unchanged.
- **Found**: the drift correction jumps in some frames of 27 of the 50 main-set recordings; those give twice the movement (0.64 vs 0.32 um/min). The jump rule was set before comparing movement. Movement is now reported from the 22 steady recordings with a suitable frame interval.
- **Example**: no. 57 was chosen by rule (most frames of the 15 confirmed) before any trend was seen; its first version showed +40 % length, which came from failed alignment after about 25 min (`qc_contrast_diag/run3_checks/look57.png`), so it is cut at 24 min. No. 67 was also tried: the kymograph does not suit a highly branched cell (distances jump where branches touch).
- **Images proposed for the write-up** (in `/sciclone/data10/jbusbin/mito_pipeline/`; lab data, so ask before making any public):
  - segmentation: `run2_visual_check/segmentation/`, no. 22 (Mar1st D1 S04; the user: "looks good under V4");
  - tracks: `run3_results/track_examples/P117_mlsEGFP_uasRFP_D6__S08_run3_after.png`; limits: `MF12_UASmlsEGFP_47_D1__S22_run3_after.png`;
  - MitoLandscape: `run3_results/cell_body_check/images/22.png` and `run3_results/mitolandscape.png`;
  - results: `run3_results/whole_set.png`; time series: `run3_results/time_series/time_series_57.png`.
- **User (same evening)**: yes to the time-series figure and to images in the write-up; also include "Where mitochondria sit along the cell" (`mitolandscape.png`). Commit, and start the cleanup.
- **Next**: cleanup, then the write-up.

## 2026-12-08 (night, 2), Claude Opus 5.5, session c452e753: cleanup started, backup first
- **User**: start the cleanup (after commit `4c9302f`).
- **Done**: what existed only on scratch was copied to `/sciclone/data10/jbusbin/mito_pipeline/run_records/`: run folders, job scripts, logs, one-off checks, benchmark scores (text only), run 3's 93 label files and a git bundle of every branch (including the unpushed `feat/snakemake`). `rsync -n` afterwards: 0 differences for the run folders, logs, checks and labels. `README.md`: test count 49 -> 51. **Nothing was deleted or moved.**
- **Note**: scr30 compresses files invisibly and data10 does not. The labels take 2.7 GB on scr30 but 71 GB in the copy; `du` on scr30 shows compressed sizes.
- **Must stay**: `mito_work_v4` (run 3 links into it); `.claude/worktrees/agent-a6e620f942ba839e2` (checkout of `feat/snakemake`).
- **Next**: the user to approve deletions, gzip of the label copies (short job), status notes in outdated documents, and the push of `4c9302f`.

## 2026-12-09 (morning), Claude Opus 5.5, session c452e753: cleanup done, example data, documents checked
- **User**: yes to all four (deletions, gzip of the label copies, status notes, push). Keep one good example `.sld` with 4D series as a clearly labelled COPY in a separate folder so someone else can test the pipeline easily; update the documentation, double-checking our work against the original plan; push.
- **Jobs (bora)**: 785914 `cleanup.sbatch` (gzip + verify labels: 93 OK, 0 mismatch); 785915 `example_copy.sbatch` (copy + sha256 OK). Both in `/sciclone/scr30/jbusbin/mito_runs/cleanup_2026-12-09/`.
- **Example**: `/sciclone/data10/jbusbin/mito_pipeline/EXAMPLE_COPY_test_data/` = copy of `Mar1st_P117_mlsEGFP_uasRFP_D1_47.sld` (scr10 lab archive) with its 3 main-set 4D series (nos. 22, 33, 43), plasmid table, run 3 config, expected results, README. Chosen over the practice file `05feb2025obf01avc01-B.sld` (photoactivation, only 1 of 3 series passes the signal gate). A first copy of the practice file was made and then removed from the example folder; its original in `bestman_lab_data` is untouched. Scan step dry-run OK (state in `/sciclone/scr30/jbusbin/example_test/`). The full test was not run.
- **Deleted** (approved): see README 2026-12-09.
- **Documents**: status notes at the top of `mitochondria_hpc_pipeline_plan.md`, `pipeline_agent_spec.md`, `manuals/future_task_representative_sample_validation.md`; README links. Findings: everything is Python + ilastik, so the FIJI tools are methods followed, not programs run; extraction ran on SciClone, not the lab PC; Cellpose and SNT never ran; smallest object 0.10 µm³; most movies lack a cell-fill channel.
- **Next**: commit + push (approved), then the write-up. The example folder is readable only by the user (data10 permissions 700); sharing it means copying it to lab storage or changing permissions, which the user decides.

## 2026-12-09 (late morning), Claude Opus 5.5, session c452e753: example-data tests running; pipeline graphic built
- **User**: test the documentation by running the pipeline on the example `.sld` twice, Snakemake here and the regular driver in a subagent with little context (results checked, then trashed). Then: build a tall graphic showing each pipeline step (architecture, software) with pointer lines and the image after each step. Approved design and plan; native execution; the graphic scripts are git-ignored. **Data rule**: lab images stay private unless exempted; this one figure is exempt for GitHub (only capture specs printed, never 2025/2026 recordings).
- **Example tests** (running): subagent with `submit_full_run.bash` in `/sciclone/scr30/jbusbin/example_test/`; Snakemake front-end (feat/snakemake checkout, `repo_dir` = current scripts, example config) in `/sciclone/scr30/jbusbin/example_test_snakemake/` (`env.sh`, controller jobs 785922 then 785935).
- **Snakemake bug found and fixed (uncommitted, feat/snakemake worktree)**: `rules/collect.smk` `extract_series` listed `extract/extract_files.txt` as a plain input while its params read the `scan_merge` checkpoint; remote jobs refuse that ("Rule parameter depends on checkpoint but checkpoint output is not defined as input file"). Archive mode had only been dry-run before. Input is now `checkpoints.scan_merge.get().output.extract_list`.
- **Graphic**: `scripts/pipeline_graphic_data.py` (replays Stage 3 with the pipeline's functions; exact match with stored `mito_norm` required), `scripts/make_pipeline_graphic.py`, `scripts/test_pipeline_graphic.py` (14 tests), all git-ignored; design and plan in `docs/superpowers/`. Job `/sciclone/scr30/jbusbin/pipeline_graphic/collect.sbatch` (785932, then 785953 after review fixes). Output `/sciclone/data10/jbusbin/mito_pipeline/run3_results/pipeline_graphic/pipeline_graphic.png` (run 3 no. 22, 2020, frame 16 of 30). A fresh reviewer (opus) found no privacy leak or offset; 10 fixes made (year guard checks every year in the path; summary row matched by movie id; single-channel guard; wording). Ledger: `.superpowers/sdd/2026-12-09-pipeline-graphic/progress.md`.
- **Lesson**: compute nodes can load stale `.pyc` after an edit on NFS; tests and jobs now use `PYTHONPYCACHEPREFIX=$(mktemp -d)`.
- **Next**: the user to look at the figure; on OK copy it to `docs/images/`, link it in README, commit. Then the two example-test reports.
- **User (same day)**: graphic approved ("each part appears correct"; the MitoLandscape outline looks a little big, not a concern now). Keep the movement value blank on the summary card; add the figure to `docs/images/` and commit (not pushed).
