# Lab PC Guide: Selecting and Sending SlideBook Files to SciClone

This guide covers the Windows lab PC side of the pipeline. You find the mitochondria movies on a backup drive by file name, remove duplicate copies, and send them to SciClone with Globus. Then you send the records that explain them. Extraction to OME-TIFF and all analysis run on SciClone (`manuals/full_run_playbook.md`).

It follows the route used for the 2026 archive transfer. The commands are the ones that ran then, with lab-specific values replaced by placeholders. Extracting on the lab PC is still possible and is described in Appendix A.

**Ground rules**
- Nothing is ever written to the backup drive. All outputs go to a results folder on the lab PC's own disk, and Globus gets read-only access to the drive.
- No administrator rights are needed. The tools install into your user folder (`%LOCALAPPDATA%\mito_pipeline_tools`) and change no system settings.
- Run every step in **one** PowerShell window, from the repository's top folder (the one that contains `scripts` and `config`). If you open a new window, repeat Step 2.

---

## What you need

| Item | Why | Where it comes from |
|---|---|---|
| This repository | the file-name filter and the setup script | GitHub (clone, or download the ZIP) |
| `scripts\construct_classifier.py` and `config\construct_lexicon.json` | the filter and its word lists; the lexicon must stay in `config\` next to `scripts\` | inside the repository |
| Python 3.9 or newer | runs the filter (standard library only) | the environment from `setup_lab_windows.ps1`, or any installed Python |
| The lab's plasmid table (CSV) | the filter looks plasmid IDs up in it | the lab's copy |
| A W&M account with SciClone access, and write access to the lab's storage | destination of the transfer | W&M Research Computing |
| Globus Connect Personal | makes the lab PC a Globus collection | globus.org |

---

## Step 1: Set up the PC (once, 5–15 min)

**1a. Open PowerShell** normally (not "Run as administrator") and allow scripts for this window only (resets when the window closes):
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

**1b. Get the code.** Go to your copy of the repository and update it:
```powershell
cd "$env:USERPROFILE\path\to\Mitocondria_Timelapse_Anaylsis"
git pull
```
No git on the PC: download the repository as a ZIP from GitHub, unzip it and `cd` into that folder. Then check that both lines print `True`:
```powershell
Test-Path .\scripts\construct_classifier.py
Test-Path .\config\construct_lexicon.json
```

**1c. Install the tools.** A dry run shows what will be installed without downloading anything; the second command installs:
```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\setup_lab_windows.ps1 -DryRun
powershell -ExecutionPolicy Bypass -File .\scripts\setup_lab_windows.ps1
```
The script reuses an existing Java (pass `-FijiDir "C:\Fiji.app"` to use Fiji's) or downloads a portable Java 17. It installs Bio-Formats `bftools` 8.5.0, 3i's `SlideBook6Reader.jar` (needed: Bio-Formats' built-in SlideBook reader crashes on SlideBook 6 files) and a Python 3.12 environment. It ends with a `[SUCCESS]` banner listing Python, Java, Bio-Formats and the 3i reader.

**1d. Activate the environment** in every new window. Keep the leading **dot and space**; without them PowerShell only prints the path:
```powershell
. "$env:LOCALAPPDATA\mito_pipeline_tools\activate_mito4d.ps1"
python --version
```
Expected: `Python 3.12.7` (any 3.9+ works for the filter). The activation changes `PATH` and Java settings for this window only.

---

## Step 2: Set the paths (every new window)

Edit the drive letter and the plasmid table path, then run the block. Use the backup drive's letter, or the top folder that holds the movies (e.g. `"F:\SlideBook_data\"`).
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
. "$env:LOCALAPPDATA\mito_pipeline_tools\activate_mito4d.ps1"

$Drive   = "F:\"
$Plasmid = "$env:USERPROFILE\Desktop\Plasmid_Primer_List_Bestman_Lab.csv"
$Out     = "$env:USERPROFILE\Desktop\mito_filter_results"

New-Item -ItemType Directory -Force -Path $Out | Out-Null
"Drive=[$Drive]  Plasmid=[$Plasmid]  Out=[$Out]"
Test-Path $Drive
Test-Path $Plasmid
```
All three brackets must show a path and both `Test-Path` lines must print `True`. If a later command complains about a missing argument, print the bracket line again: an empty bracket means this step was not run in this window.

---

## Step 3: Classify every file on the drive by name (seconds to minutes)

The filter reads file and folder **names** only; it never opens the movies. Details: `manuals/construct_filter_guide.md`.
```powershell
python scripts\construct_classifier.py --plasmid-csv $Plasmid --scan-dir $Drive --out $Out
```
Count the labels and the raw SlideBook files, then look the results over in Excel:
```powershell
$all = Import-Csv "$Out\mito_classification.csv"
$all | Group-Object label | Select-Object Count, Name
($all | Where-Object { $_.rel_path -match '\.sldy?$' }).Count
Invoke-Item "$Out\mito_classification.csv"
Invoke-Item "$Out\mito_review.csv"
```
`MITO` and `REVIEW` files are sent. `MITO_PHOTOACTIVATABLE` files are left out on purpose (see the filter guide), and `NOT_MITO` files are skipped. A file with `red_mito_flag = TRUE` is sent normally; the flag only matters for channel order later.

---

## Step 4: Find duplicate copies (1–5 min)

The same movie is often stored in several folders. Paste all four lines together:
```powershell
Get-ChildItem $Drive -Recurse -File -Include *.sld -ErrorAction SilentlyContinue |
  Group-Object Name, Length | Where-Object Count -gt 1 |
  ForEach-Object { $_.Group.FullName; "" } |
  Set-Content "$Out\duplicates.txt"
(Get-Content "$Out\duplicates.txt" | Where-Object { $_ }).Count
```
Each block in `duplicates.txt` is one movie stored in several places. Do not delete anything; Step 5 sends one copy of each.

---

## Step 5: Build the transfer lists (1–5 min)

**5a. Total size and companion folders.** SlideBook movies recorded in "streamed" mode keep their pixel data in a folder next to the `.sld` (`<name>_data`, `<name>.sld_Files`, `<name>_Files` or `<name>.dir`). This block adds up the size and reports how many such folders the kept files have:
```powershell
$keep = Import-Csv "$Out\mito_classification.csv" |
        Where-Object { $_.label -in 'MITO','REVIEW' -and $_.rel_path -match '\.sldy?$' }
$bytes = 0
$nComp = 0
$lines = foreach ($r in $keep) {
  $p = Join-Path $Drive $r.rel_path
  $rel = $r.rel_path -replace '\\','/'
  if (Test-Path $p -PathType Container) {
    "--recursive `"$rel`" `"$rel`""
    $bytes += (Get-ChildItem $p -Recurse -File | Measure-Object Length -Sum).Sum
  } else {
    "`"$rel`" `"$rel`""
    $bytes += (Get-Item $p).Length
  }
  $stem = [IO.Path]::GetFileNameWithoutExtension($p)
  $dir = Split-Path $p
  foreach ($c in "${stem}_data", "$stem.sld_Files", "${stem}_Files", "$stem.dir") {
    $cp = Join-Path $dir $c
    if (Test-Path $cp -PathType Container) {
      $crel = $cp.Substring($Drive.Length) -replace '\\','/'
      "--recursive `"$crel`" `"$crel`""
      $bytes += (Get-ChildItem $cp -Recurse -File | Measure-Object Length -Sum).Sum
      $nComp++
    }
  }
}
$lines | Set-Content -Encoding ascii "$Out\globus_batch.txt"
"{0} movies (+{1} companion folders), {2:N1} GB to transfer" -f $keep.Count, $nComp, ($bytes / 1GB)
```
If it reports **0 companion folders** (as on the lab's drive in 2026), use the lists from 5b. If it reports some, the lists from 5b do not include them: send `globus_batch.txt` (which does) instead, after removing duplicates from it by hand.

**5b. Remove duplicates and split the list into MITO, REVIEW and a small PILOT.** Paste the whole block at once:
```powershell
$keep = Import-Csv "$Out\mito_classification.csv" |
        Where-Object { $_.label -in 'MITO','REVIEW' -and $_.rel_path -match '\.sldy?$' }
$rows = foreach ($r in $keep) {
  $p = Join-Path $Drive $r.rel_path
  $isDir = Test-Path $p -PathType Container
  if ($isDir) { $size = (Get-ChildItem $p -Recurse -File | Measure-Object Length -Sum).Sum }
  else { $size = (Get-Item $p).Length }
  [pscustomobject]@{ label = $r.label; rel = ($r.rel_path -replace '\\','/'); name = (Split-Path $p -Leaf); size = $size; isDir = $isDir }
}
# keep ONE copy of each (same file name + same size): the shortest path wins
$unique = $rows | Group-Object name, size | ForEach-Object { $_.Group | Sort-Object { $_.rel.Length }, rel | Select-Object -First 1 }
$dupes = $rows.Count - @($unique).Count
function Write-Batch($items, $file) {
  $items | ForEach-Object {
    if ($_.isDir) { "--recursive `"$($_.rel)`" `"$($_.rel)`"" } else { "`"$($_.rel)`" `"$($_.rel)`"" }
  } | Set-Content -Encoding ascii $file
}
$mito   = @($unique | Where-Object label -eq 'MITO')
$review = @($unique | Where-Object label -eq 'REVIEW')
$pilot  = @($mito | Sort-Object size | Select-Object -First 8)
Write-Batch $mito   "$Out\batch_MITO.txt"
Write-Batch $review "$Out\batch_REVIEW.txt"
Write-Batch $pilot  "$Out\batch_PILOT.txt"
"duplicates removed: $dupes"
"MITO   : {0} movies, {1:N1} GB" -f $mito.Count,   (($mito   | Measure-Object size -Sum).Sum / 1GB)
"REVIEW : {0} movies, {1:N1} GB" -f $review.Count, (($review | Measure-Object size -Sum).Sum / 1GB)
"PILOT  : {0} movies, {1:N2} GB" -f $pilot.Count,  (($pilot  | Measure-Object size -Sum).Sum / 1GB)
```
Note the four printed lines. The pilot is the 8 smallest MITO files, sent first to test the whole route.

---

## Step 6: Set up Globus (once, about 10 min)

**6a. Install the Globus command-line tool** into the lab environment with `uv` (installed by the setup script), then check it:
```powershell
$uv = (Get-Command uv.exe -ErrorAction SilentlyContinue).Source
if (-not $uv) { $uv = "$env:LOCALAPPDATA\mito_pipeline_tools\uv\uv.exe" }
& $uv pip install --python "$env:LOCALAPPDATA\mito_pipeline_tools\envs\mito4d_env\Scripts\python.exe" globus-cli
globus version
```

**6b. Globus Connect Personal (the lab PC side).** Install it from globus.org, log in with your W&M account and give the PC collection a name. Then, under **Options > Access**:
- add the backup drive;
- **untick "Writable"**, so Globus can read the drive but never change it;
- leave "Shareable" unticked.

Keep Globus Connect Personal running and stop the PC from sleeping while transfers run (**Settings > System > Power > Screen and sleep > Never**).

**6c. Log in and find both collections.** `globus login` opens a browser; use your W&M account. Another short login may be asked for the first time you list SciClone.
```powershell
globus login
$SRC = (globus endpoint local-id).Trim()                 # the lab PC collection
globus endpoint search "William & Mary"                  # find the SciClone collection
$DST = "12fac654-ff13-46fd-b31e-52d2efbcbdd3"            # "W&M RC/HPC/IO Collection" (check it in the search output)
```

**6d. Set the roots and check both ends.** Globus names Windows drives `/C/`, `/F/` and so on; use the same drive as `$Drive`. Send the movies to the **lab group's** storage, not to a personal folder, so the whole lab can use them:
```powershell
$SRCROOT = "/F/"
$DSTROOT = "/sciclone/scr10/<lab_group>/bestman_lab_data/archive/"
"SRC=[$SRC] DST=[$DST] SRCROOT=[$SRCROOT] DSTROOT=[$DSTROOT]"
globus ls "$($SRC):$SRCROOT"
globus ls "$($DST):/sciclone/scr10/<lab_group>/bestman_lab_data/"
```
The first command lists the drive's top folders; the second must list `archive/`. If it says permission denied, stop: your account is not yet in the lab group.

---

## Step 7: Pilot transfer (minutes)

Every transfer is encrypted, verified by checksum and safe to restart:
```powershell
globus transfer "$($SRC):$SRCROOT" "$($DST):$DSTROOT" --batch "$Out\batch_PILOT.txt" --sync-level checksum --verify-checksum --encrypt --label "mito_pilot"
```
It prints a Task ID. Wait for it (Ctrl+C stops the waiting, not the transfer), then check the result:
```powershell
globus task wait <TASK-ID> --timeout 3600 --polling-interval 60
globus task show <TASK-ID>
```
When it says `SUCCEEDED`, scan the 8 files on SciClone (the `scan` phase in `manuals/full_run_playbook.md`): are they readable, do they hold 4D series, are the year folders right? Send the bulk lists only after that check.

> If a transfer to the wrong destination is already running, cancel it before starting the right one: `globus task list --limit 5`, then `globus task cancel <TASK-ID>`.

---

## Step 8: Bulk transfers (hours)

**MITO list first:**
```powershell
globus transfer "$($SRC):$SRCROOT" "$($DST):$DSTROOT" --batch "$Out\batch_MITO.txt" --sync-level checksum --verify-checksum --encrypt --label "mito_bulk_MITO"
```
**Then the REVIEW list.** Check it has the expected number of lines first:
```powershell
(Get-Content "$Out\batch_REVIEW.txt" | Measure-Object -Line).Lines
globus transfer "$($SRC):$SRCROOT" "$($DST):$DSTROOT" --batch "$Out\batch_REVIEW.txt" --sync-level checksum --verify-checksum --encrypt --label "mito_bulk_REVIEW"
```
Sending REVIEW files and deciding about them on SciClone afterwards (with `mito_review.csv` and an overrides file) is simpler than deciding on the lab PC.

Check progress with `globus task show <TASK-ID>`, `globus task list --limit 5` or at app.globus.org > Activity. A transfer is finished when the status is `SUCCEEDED` and `Faults` and `Subtasks Failed` are 0.

While transfers run:
- keep Globus Connect Personal running, the PC awake and the drive connected under the same letter;
- if a transfer is interrupted, run the same command again: with `--sync-level checksum`, files that already arrived intact are skipped.

---

## Step 9: Send the records (a few minutes)

**9a. The filter results and the plasmid table.** These record exactly what was selected and why. Look at the size first (a few MB), then copy the folder and the table into a dated folder on SciClone:
```powershell
$Stamp = Get-Date -Format "yyyy-MM-dd"
$Dest  = "<username>@dev.sciclone.wm.edu:/sciclone/scr10/<lab_group>/bestman_lab_data/manifests"
Get-ChildItem $Out -Recurse | Measure-Object -Property Length -Sum | Select-Object Count, Sum
scp -r "$Out" "$Dest/lab_pc_filter_results_$Stamp"
scp $Plasmid "$Dest/lab_pc_filter_results_$Stamp/"
```

**9b. The drive's small text records** (notes, logs, spreadsheets under 20 MB), which can explain the movies later. Look at what exists:
```powershell
$Ext = "*.txt","*.log","*.csv","*.xls","*.xlsx","*.doc","*.docx","*.rtf","*.md","*.ini","*.xml","*.json"
Get-ChildItem $Drive -Recurse -File -Include $Ext -ErrorAction SilentlyContinue |
  Where-Object { $_.Length -lt 20MB -and $_.FullName -notmatch '\$RECYCLE|System Volume Information' } |
  Group-Object Extension | Select-Object Count, Name
```
Copy them to the PC (read-only on the drive), keeping the folder structure:
```powershell
$Notes = "$env:USERPROFILE\Desktop\lab_records_$Stamp"
robocopy $Drive $Notes *.txt *.log *.csv *.xls *.xlsx *.doc *.docx *.rtf *.md *.ini *.xml *.json /S /MAX:20000000 /XD '$RECYCLE.BIN' 'System Volume Information' /R:0 /W:0 /NP /LOG:"$Notes.robocopy.log"
Get-ChildItem $Notes -Recurse -File | Measure-Object -Property Length -Sum | Select-Object Count, Sum
```
(`/S` = subfolders, skipping empty ones; `/MAX:20000000` = skip files over 20 MB; `/R:0 /W:0` = do not retry locked files; `/LOG` = a list of every file copied.)

Send them, by Globus (preferred for thousands of files: it reports every failure and can be re-run) or by `scp`:
```powershell
scp -r "$Notes" "$Dest/lab_records_$Stamp"
scp "$Notes.robocopy.log" "$Dest/lab_records_$Stamp/"
```

> **Check the count after any `scp -r`.** Windows cannot send files whose full path is longer than 260 characters; `scp` then reports only `failed to upload directory ...`, even after the progress lines reached 100%. In 2026 this left out 102 of 3,674 record files (2023 analysis notes in deeply nested folders). Compare the number of files on SciClone (`find <folder> -type f | wc -l`) with the count printed above; the robocopy log lists every file, so the missing ones can be found. Re-send them another way if they matter.

---

## Step 10: Clean up the lab PC

After everything has arrived and been checked on SciClone:
1. `globus logout`.
2. Globus Connect Personal > Options > Access: remove the backup drive.
3. Delete the results folder (`$Out`), the copied records (`$Notes`) and any notes with commands from the Desktop; they are now on SciClone.
4. Close the PowerShell window; the environment changes end with it.

---

## For scale: the 2026 transfer

| What | Result |
|---|---|
| Backup drive | 10.9 TB, 8.66 TB used |
| Files classified | 29,969 (`MITO` 4,739, `REVIEW` 4,445, `MITO_PHOTOACTIVATABLE` 2,044, `NOT_MITO` 18,741); 1,366 of them `.sld` |
| Duplicate `.sld` paths on the drive | 189; 13 duplicates removed from the kept list |
| Companion folders | 0 (every movie was a single `.sld` file) |
| Sent | MITO 223 movies, 1,450.9 GB, about 73 MB/s, about 6 h; REVIEW 322 movies, 1.73 TB, about 34 MB/s, 14 h overnight; 0 faults |
| Records | about 3,600 small files, 0.3 GB; 102 of them did not arrive through `scp` (see Step 9) |

Things seen on the drive:
- `.sld` files of about 197 KB hold only SlideBook's settings header, with no images and no hidden data folder (checked). On SciClone they get the status `EMPTY_SLIDE_HEADER_ONLY` and are ignored.
- Names ending in `.sld.TMP` are unfinished saves and are not selected (the filter keeps only `.sld` and `.sldy`). Names containing `corrupt` are not filtered out by name; if they are labelled `MITO` or `REVIEW` they are sent, and the health audit on SciClone decides whether they can be read.

---

## Appendix A: Extracting on the lab PC (optional)

The pipeline normally extracts on SciClone. On the lab PC, the same script (`collect_4d_sld_timelapses.py`) converts the qualifying 4D series to compressed 16-bit OME-TIFF, with checksums for the transfer. Activate the environment first (Step 1d).

**A1. Dry run** (finds the 4D series, writes the inventory, extracts nothing):
```powershell
python scripts\collect_4d_sld_timelapses.py "data\practice" "data\test_output" --mode extract-ometiff --dry-run
```
It prints a summary: files scanned, series inspected, qualifying 4D series (default criteria `SizeZ >= 15, SizeT >= 10, SizeC >= 2`), the estimated size, and the files it wrote (`sld_4d_inventory.csv`, `sld_health_audit.csv`, `movie_list.txt`, `extraction_provenance.json`).

**A2. Extraction with checksums:**
```powershell
python scripts\collect_4d_sld_timelapses.py "data\practice" "data\test_output" --mode extract-ometiff --checksum
```
Besides the `.ome.tif` files it writes `extracted_checksums.sha256`. After sending the files to SciClone, run `sha256sum -c extracted_checksums.sha256` there to confirm nothing changed in transit.

`movie_list.txt` holds paths **relative** to the raw OME-TIFF root, so the same list works wherever the data lands; the SciClone jobs resolve them against `$MITO_RAW_ROOT`. Pass `--hpc-raw-root <path>` (or set `MITO_RAW_ROOT`) to write absolute paths instead.

**A3. Check one file:**
```powershell
showinf.bat -nopix "data\test_output\<file>.ome.tif"
Get-FileHash -Algorithm SHA256 "data\test_output\<file>.ome.tif" | Format-List Hash
Get-Content "data\test_output\extracted_checksums.sha256"
```
`showinf` should report `OME-TIFF`, the expected `SizeZ`, `SizeT`, `SizeC`, `uint16` pixels and `Metadata complete = true`. The hash must match the line in the checksum file (PowerShell prints it in upper case).

> **Why two extractions of the same series have different checksums:** Bio-Formats writes a new random UUID into each OME-TIFF header. The pixels are identical; the checksum file is for checking the transfer, not for comparing extractions.

**A4. Tests.** `python scripts\test_pipeline_suite.py -v` checks the extraction code. Tests that need the SciClone analysis packages are skipped on the lab PC.

### Options

| Scenario | Flag | Use |
|---|---|---|
| Short time-lapses | `--min-t 5` | Extract series with fewer than 10 frames. |
| One channel only | `--min-c 1` | Extract movies with a single fluorophore. |
| Thinner Z-stacks | `--min-z 10` | Accept fewer Z-planes. |
| Other compression | `--compression Deflate` | Deflate instead of LZW. |
| Re-extract | `--overwrite` | Existing files are otherwise skipped in seconds. |
| Copy raw files | `--mode copy-sld` | Stage the `.sld` and its companion folders instead of converting. |
| Mito movies only | `--plasmid-csv <table.csv>` | Classify by file name before opening; only `MITO` files are inspected (others get `SKIPPED_NOT_MITO`). See `manuals/construct_filter_guide.md`. |
| Classify but keep everything | `--plasmid-csv ... --mito-filter report` | Adds the label columns to the inventory without skipping anything. |
| Apply review decisions | `--mito-overrides <overrides.csv>` | CSV `pattern,label,note`; the first matching pattern wins on every later scan. |

---

## Appendix B: Unreadable files and their status codes

On a real archive (on the lab PC or on SciClone), some files cannot be read, for example:
```text
[WARN] [SLIDEBOOK_IMAGE_RECORDS_ERR] Skipping aborted_experiment.sld (0.1 MB): Corrupted Image Records / aborted acquisition
```
This is the script's guard working: one bad file is recorded and skipped, so it does not stop a multi-hour batch. 3i's reader reports it when a file has a header but its **Image Records** table (the index of acquisitions, channels and planes) cannot be read. Usual causes:
1. **Aborted acquisitions** (most common): the capture was cancelled, SlideBook crashed or the disk filled, so the table was never written.
2. **Missing companion folders**: a streamed recording was copied without its `_data` / `.sld_Files` folder.
3. **Stubs and lock files**: 0-byte files and temporary names (`~$name.sld`, `.~name.sld`). Files under 64 KB and temporary names are skipped without being opened.
4. **SlideBook has the file open**, which locks it.

Every `.sld`/`.sldy` file found, readable or not, gets one row in `sld_health_audit.csv`: location (`cohort_year`, `rel_path`, `sld_filename`), `file_size_mb`, `modified_utc`, `has_companion_dirs`, the first bytes of the file (`magic_hex`, `is_null_header`), `status`, series counts and the first 300 characters of any error.

| `status` | Meaning | What to do |
| :--- | :--- | :--- |
| `OK_4D` | Read; contains qualifying 4D series | Nothing |
| `OK_NON_4D` | Read; no series meets the Z/T/C criteria | Nothing (or relax `--min-*`) |
| `EMPTY_NO_IMAGES` | Readable container with zero images | Usually an empty session file |
| `SKIPPED_STUB` | Smaller than 64 KB | Aborted or placeholder file |
| `SKIPPED_TEMP_OR_LOCK` | Name starts with `~`, `.~`, `._`, `.#` or `temp` (never opened) | Ignore; close SlideBook if it is running |
| `UNREADABLE_FILE` | Access denied | Check permissions or locks |
| `EMPTY_OR_NULL_FILE` | First 4 KB are all zeros | Crashed acquisition; nothing to recover |
| `EMPTY_SLIDE_HEADER_ONLY` | Unreadable `.sld` under 1 MB (typically about 197 KB): settings header only | Slide created but no images saved; ignore |
| `SLIDEBOOK_IMAGE_RECORDS_ERR` | 3i reader could not read the Image Records table | See causes 1, 2 and 4 |
| `MISSING_SB6_READER` | Bio-Formats fell back to its built-in reader and crashed | `SlideBook6Reader.jar` not found: re-run setup, then activate |
| `JNI_OR_JAVA_ERR` | Native library, class-path or out-of-memory failure | Re-run setup; try `--workers 1` |
| `SLIDEBOOK_SESSION_CONCURRENCY_ERR` | 3i reader reported an open/close conflict | Re-run with `--workers 1` |
| `OME_XML_PARSE_ERR` | showinf output could not be parsed | Report it, with the file name |
| `OTHER_ERR` | Anything else | Read `error_summary` |

The counts per cohort year are printed at the end of the run and stored under `health_audit_by_year` in `extraction_provenance.json`. To check a suspect file by hand, look at its size (`Get-Item <file> | Select-Object Name, Length`), try opening it in SlideBook on the lab PC, and look for a companion folder on other drives.
