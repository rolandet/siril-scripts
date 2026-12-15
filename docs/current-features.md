# Current Features - osc-multi-night-with-mosiac-extract-HaOIII-stacking-v3.0.3.py

Source reviewed: `osc-multi-night-with-mosiac-extract-HaOIII-stacking-v3.0.3.py`

`osc-multi-night-stacking-v2.1.py` and `osc-multi-night-with-mosiac-stacking-v2.2.py` are locked historical versions. Do not edit them unless the user explicitly asks for changes to those locked versions.

## Summary

`osc-multi-night-with-mosiac-extract-HaOIII-stacking-v3.0.3.py` is a single-file PyQt6 desktop application for building and running Siril 1.4 OSC multi-night stacking projects. It supports JSON projects, session-based and panel-based organization, Siril `.ssf` script generation, optional Siril Python API execution, `siril-cli` fallback execution, experimental mosaic processing, and optional Ha/OIII and SII/OIII narrowband extraction. When narrowband extraction is enabled, it generates the narrowband final instead of the normal OSC RGB final.

## Core project model

The project model stores:

- Project name, project JSON path, and working directory.
- Siril CLI path and force-CLI preference.
- Window-size persistence preferences.
- Inferred frame width and height.
- Global drizzle settings.
- Global background extraction setting.
- Global two-pass registration setting.
- Global distortion-correction setting, using a plate-solved SIP model during registration.
- Intermediate FITS compression setting.
- Optional 32-bit final stack output.
- Global stacking method and sigma rejection values.
- Pack-sequence mode and auto-pack threshold.
- Sessions.
- Mosaic settings.
- Narrowband extraction settings in the v3.0 branch: enabled flag, mono-output preference, NB channel-balancing mode, output palette, fixed `ha` resampling, fixed merged-OIII policy, and disabled NB drizzle policy.
- Whether uncalibrated runs are allowed.

## Session and panel models

Each row in the **Sessions** list has a checkbox. Uncheck a session to exclude its lights, calibration frames, panels, and filter groups. Disabled sessions stay editable, and the selection is saved with the project. Older projects open with every session checked.

After changing the selection, click **Build Siril Script** before running. If a newly checked session has never been prepared, run **Prepare Working Directory** first. For comparisons, ordinary scripts use a fresh `.osc_subset_*` working folder for combined sequences, and low-disk mosaics use their usual isolated run bundle. The final image uses the usual project output filename.

Each session stores lights, bias, darks, flats, dark-flats, optional master bias/dark/flat/dark-flat overrides, an optional working subdirectory, and optional mosaic panels.

Each panel stores a panel ID, description, and its own lights, bias, darks, flats, and dark-flats. Panel-level calibration can override session-level calibration where applicable.

In the v3.0 branch, sessions and panels also store filter-specific `Ha/OIII` and `SII/OIII` frame sets. Each narrowband frame set has its own lights, bias, darks, flats, dark-flats, and optional master bias/dark/flat/dark-flat overrides; session/panel master overrides and the Siril Master Library remain available as fallbacks.

## Data preparation

The Prepare Working Directory action:

- Creates the working directory when needed.
- Builds per-session or per-panel folder structures.
- In v3.0 narrowband mode, links filter-specific frames under `ha_oiii` and `sii_oiii` subfolders to avoid sequence-name collisions during extraction.
- Links image files into the working tree.
- Attempts symlink first, then hardlink, then copy.
- Writes a timestamped `prepare_*.log`.
- Reports progress through Siril console integration when available.
- Does not intentionally clear or change the project dirty state.

## Calibration selection and validation

Calibration frame priority is:

1. Panel override, when processing a mosaic panel.
2. Session override.
3. Project/library values when configured.
4. Siril Master Library variables when `Use Siril Master Library` is enabled.
5. No calibration frame.

The validator warns for missing darks, missing flats, and raw flats that lack bias or dark-flat support. The user can explicitly allow uncalibrated processing.

In standard non-mosaic OSC processing, freshly stacked raw darks are used when no explicit dark master is resolved. Raw dark-flats, then raw biases, support flat calibration when no explicit flat-calibration master is resolved. These generated masters precede automatic `$defdark` / `$defbias` fallbacks. The existing preference for a freshly calibrated `pp_flat_stacked` over a supplied flat is preserved. Explicit calibration paths are emitted as quoted whole option tokens so spaces in Windows folders are supported.

## Non-mosaic generated Siril pipeline

For standard multi-session processing, the generated `.ssf` script:

1. Emits `requires 1.4.0` and resets `setfindstar`.
2. Sets FITS compression with `setcompress`.
3. Converts raw bias, dark-flat, dark, flat, and light frames.
4. Builds session masters when raw calibration frames are supplied.
5. Calibrates OSC lights with `calibrate light -cfa`.
6. Uses `-cc=dark` when a dark is available.
7. Uses `-equalize_cfa` when flat calibration is used and drizzle is off.
8. Uses `-debayer` when drizzle is off.
9. Skips `-debayer` during calibration when drizzle is on.
10. Optionally runs `seqsubsky pp_light 1` on each calibrated session sequence before alignment.
11. Uses the `bkg_pp_light` sequence after background extraction.
12. Registers calibrated or background-subtracted light sequences.
13. Supports optional two-pass registration.
14. Supports drizzle through either direct registration or `seqapplyreg`, depending on drizzle and two-pass settings.
15. Merges multiple sessions into `all_sessions`.
16. Optionally plate-solves the selected single-session sequence or merged `all_sessions` sequence and registers with `-disto=file platesolve_data.wcs`.
17. Stacks the registered sequence.
18. Loads the final stack, runs `mirrorx -bottomup`, and saves `<project_slug>_final.fit`.

## Distortion correction behavior

The `Registration and Stacking` tab includes a `Distortion Correction (plate solve + registration)` checkbox. When enabled, the generated script loads the first frame of the sequence that is about to be registered, parses its RA/Dec metadata, saves a SIP distortion model with `platesolve -force -disto=platesolve_data.wcs`, and passes that model to `register -disto=file platesolve_data.wcs`.

Recommended defaults apply only until a project is saved or the user makes an explicit choice:

- New single-session, non-mosaic projects default off.
- New multi-session projects default on.
- New mosaic projects default on.
- Existing project files without the setting preserve the prior workflow: normal projects load off and mosaic projects load on.
- A saved or user-selected on/off value is authoritative even if the session count or Mosaic Mode later changes.

For normal multi-session OSC processing, distortion plate-solving happens after `merge ... all_sessions` and immediately before global registration. Mosaic OSC and narrowband processing applies the option during initial per-session/per-panel registration; later alignment of already-undistorted panel products remains ordinary registration. Narrowband non-mosaic channel and optional OSC broadband registration also honor the global option.

Sequence packing is unavailable while distortion correction is enabled. The Siril 1.4 plate-solving path requires unpacked FITS sequences; generated scripts also defensively suppress FITSEQ/SER light conversion if a project model contains both settings.

## Drizzle behavior

Global drizzle options include:

- Enable/disable drizzle.
- Scaling.
- Pixel fraction.
- Kernel: `square`, `point`, `turbo`, `gaussian`, `lanczos2`, or `lanczos3`.

When drizzle is enabled, light calibration does not debayer. Drizzle is applied during registration or sequence application. Mosaic per-panel drizzle also uses the same drizzle parameters.

## Background extraction behavior

The non-mosaic UI includes a `Background Extraction` checkbox in the `Registration and Stacking` box.

When enabled, generated `.ssf` scripts run:

```text
seqsubsky pp_light 1
```

This runs after light calibration and before registration/alignment. The resulting sequence uses Siril's `bkg_` prefix, so downstream registration uses `bkg_pp_light`.

In v3.0 narrowband mode, the same background extraction controls are reused after `seqextract_HaOIII`: extracted `Ha_...` and `OIII_...` sequences are background-subtracted before registration when the relevant checkbox is enabled.

## Narrowband extraction behavior in v3.0

When `Ha/SII and OIII Extraction` is enabled in `osc-multi-night-with-mosiac-extract-HaOIII-stacking-v3.0.3.py`, generated scripts:

- Calibrate narrowband lights as CFA and do not emit `-debayer`.
- Run `seqextract_HaOIII pp_light -resample=ha` for Ha/OIII and SII/OIII filter groups.
- Map Ha/OIII red extraction to Ha, SII/OIII red extraction to SII, and combine OIII extractions from both filters.
- Allow asymmetric filter coverage across sessions. Sessions with only one narrowband filter group contribute only that group's channels; for example, four SII/OIII sessions and two Ha/OIII sessions produce SII from four sessions, Ha from two sessions, and OIII from all contributing groups.
- Prefer filter-group master overrides over shared session/panel overrides, raw filter-group calibration frames, and Master Library variables.
- Disable drizzle for the narrowband path while preserving the user's drizzle settings for normal OSC processing.
- Register and stack mono Ha, SII, and OIII channels.
- Combine OIII with the selected `OIII Combine Policy`. The default merge-all policy stacks all OIII subs together. Advanced weighted policies stack Ha/OIII-derived OIII and SII/OIII-derived OIII separately, align the two source OIII masters with `seqapplyreg nb_oiii_blend -framing=min`, apply the selected `NB Channel Balancing` source-match mode, and PixelMath blend them with auto sub-count weights or the manual slider weight. The UI displays estimated blend weights from the project light lists; generated scripts recalculate auto weights from the prepared light folders.
- Apply the selected `Final NB Framing` mode during final channel registration. The default `Common overlap (recommended)` emits `seqapplyreg nb_comp -framing=min` so SHO/HSO/HOO composition uses only the shared valid channel area; advanced options expose reference-frame, maximum-extent, and center-of-gravity framing.
- Balance the aligned mono channels before RGB composition with the `NB Channel Balancing` mode. The default `Median/MAD Match` aligns channel medians and MAD contrast, `Background Match Only` aligns channel medians while preserving channel contrast, and `None` preserves raw aligned channel levels. Pixel Math balancing intermediates are saved as 32-bit FITS before `rgbcomp`.
- Compose using the selected palette: `SHO with HOO fallback`, forced `SHO`, forced `HSO`, or forced `HOO`. Explicit `HOO` does not warn when SII/OIII lights are absent; the fallback option reports the missing-SII fallback during script build, while forced `SHO` and `HSO` require SII/OIII data.
- Save the final composed image through the existing `mirrorx -bottomup` final-output step as `<project_slug>_<palette>_final.fit`, for example `<project_slug>_SHO_final.fit`.
- Store aggregate narrowband sequence scratch files under the first session's `nb_sequences` folder instead of the project root.

For mosaic narrowband projects, extraction happens before panel stacking. The script builds per-channel panel stacks, stitches Ha/SII/OIII channel mosaics independently, then composes the final narrowband RGB image.

The `OSC` tab has two roles:

- When narrowband extraction is disabled, it is the normal OSC workflow, including one traditional dual-band or broadband OSC dataset processed without Ha/SII/OIII channel extraction.
- When narrowband extraction is enabled, it can optionally be treated as broadband/no-filter/UV-IR-cut RGB data. This option is off by default; when enabled and OSC lights are present, v3.0 writes `<project_slug>_broadband_rgb.fit` in addition to the palette-named narrowband `<project_slug>_<palette>_final.fit`.

If `Create LRGB output from OSC luminance` is selected, the generated script aligns the broadband stack to the composed SHO/HSO/HOO image, splits the aligned broadband RGB image in Lab mode, uses the Lab L image as luminance, and writes an additional `<project_slug>_<palette>_LRGB.fit`. This does not replace the plain narrowband final.

The `Save Ha, SII, and OIII mono stacks` option controls whether named mono channel outputs such as `NB_Ha_mono.fit` are kept as user-facing products. Internal channel stack files are still created when the option is off because RGB composition needs aligned channel images.

## Stacking options

The UI exposes these stacking methods:

- Winsorized Rejection.
- Sigma Rejection.
- GESDT Rejection (Generalized Extreme Studentized Deviate Test).
- Mean.
- Median.

Generated stack methods map through `map_stack_method()`:

- Winsorized rejection: `stack ... rej <low> <high>`.
- Sigma rejection: `stack ... rej sigma <low> <high>`.
- GESDT rejection: `stack ... rej generalized <outlier_fraction> <significance>`.
- Mean: `stack ... mean none`.
- Median: `stack ... med`.

GESDT performs average stacking after rejecting outliers with Siril's Generalized Extreme Studentized Deviate Test. Unlike Winsorized and Sigma rejection, its two command parameters are not sigma thresholds. The UI exposes dedicated `Outlier Fraction` and `Significance` controls, both constrained between 0 and 1, with Siril's defaults of `0.3` and `0.05`. Siril documents GESDT as particularly effective for large datasets containing more than 50 images.

Final stacks can optionally include `-32b`.

## Pack sequence support

Pack-sequence modes include:

- Off.
- FITSEQ.
- SER.
- Auto when above a threshold.

Auto mode defaults to 2000 frames. Packing applies to light conversion in non-mosaic mode when distortion correction is disabled. Mosaic mode and enabled distortion correction intentionally force packing off because Siril 1.4 cannot plate-solve packed FITSEQ/SER sequences in these workflows.

## Mosaic mode

Mosaic mode is marked experimental. It supports:

- Grid layout rows and columns.
- Overlap percentage.
- Global reference selection.
- Canvas scale.
- One-pass or two-pass mosaic registration.
- Panel background extraction.
- Maximize framing.
- Normalize on overlaps.
- Border feathering in pixels, with manual entry available as an override.
- Automatic feathering from overlap percentage is enabled by default because capture plans such as N.I.N.A. express mosaic overlap as a percentage. The UI shows the derived pixel calculation, refreshes it when lights or overlap change, and validates it again before script generation.
- The automatic value is half of the overlap band on the frame's short edge, with a 20 px minimum for non-zero overlaps and a 2,000 px maximum. Zero overlap gives 0 px. Manual values can range from 0 to 2,000 px.
- Representative lights are checked across populated panels. Standard FITS and FPACK tile-compressed FITS headers are supported, and later lights are tried if an earlier file is missing or unreadable. Mixed frame sizes are reported and the smallest short edge is used conservatively.
- Drizzle per panel.
- Distortion correction during per-panel registration, enabled by default and user-controllable.
- Auto-manage panels by grid.
- Panel name schemes: `A1`, `B2`, etc., or `R1C2`.
- Preview mosaic layout dialog.
- Copy calibration frames from the first panel to other panels.

## Mosaic generated Siril pipeline

Mosaic processing is split into phases:

1. Per-panel conversion, calibration, optional background extraction, optional SIP distortion solving, and registration.
2. Per-panel cross-session merge and stack.
3. Phase 2 stitching from panel final FITS files into a mosaic sequence.
4. WCS plate solving of the mosaic sequence.
5. Optional max-framing sequence application.
6. Mosaic stacking with optional maximize, feathering, and overlap normalization.
7. Final `mirrorx -bottomup` and save to `<project_slug>_final.fit`.

Phase 2 deliberately skips drizzle because it uses RGB panel final images rather than mono/CFA sequences.

Drizzle per panel intentionally forces two-pass behavior because drizzle output is generated through `seqapplyreg`.

## Geometry preflight

When `astropy` is available, the script can:

- Read FITS dimensions from converted light files.
- Detect the modal light-frame geometry.
- Move mismatched converted light frames into `_mismatch_geometry`.
- Warn if master dark or flat geometry does not match the modal light geometry.

If `astropy` is not available, geometry preflight is skipped.

## Running Siril

When `sirilpy` is available, startup calls `ensure_installed("PyQt6", "astropy")` before importing those dependencies. The standalone CLI-fallback application can still run without `sirilpy` using already installed Python dependencies. Live Siril working-directory detection uses `get_siril_wd()`. Exported low-disk workers ensure Astropy is installed separately and include their own `shlex` import for alternate plate-solve references.

The Run action:

- Requires `run_project.ssf` to exist.
- Validates calibration coverage again before running.
- Prefers in-Siril execution through `sirilpy` when available.
- Can force use of `siril-cli`.
- Falls back to `siril-cli` if the Python API run fails.
- Logs CLI output to timestamped `siril_run_*.log`.
- Streams CLI output back to the Siril console when connected.
- Tracks run mode in the GUI.
- Loads the final image into Siril after a successful CLI run when connected.

Abort behavior is intended for CLI runs. On Windows it sends `CTRL_BREAK_EVENT`; on other platforms it sends `SIGINT`. In-Siril API runs should be stopped from Siril itself.

## Known implementation notes to preserve

- Siril `.ssf` output must not include shell commands such as `echo`.
- Non-mosaic background extraction intentionally starts with the basic `seqsubsky pp_light 1` command form.
- Mosaic mode intentionally forces pack sequence mode off.
- Drizzle per panel intentionally forces two-pass behavior.
- Phase 2 mosaic drizzle is intentionally skipped.
- The final image is intentionally mirrored with `mirrorx -bottomup` before saving.
- The script currently uses a single-file application structure.
- Build and run operations intentionally preserve dirty-state behavior where noted in code.
- OSC mosaic canvas scaling saves `mosaic_final_scaled.fit` and promotes that image to the project final when the scale differs from 1.0. This applies to single-panel, multi-panel, and managed low-disk OSC outputs.
- The About dialog text appears to contain a typo: `winorized` instead of `winsorized`.
- There is duplicated initial window sizing/centering code in `MainWindow.__init__`; this is harmless but could be cleaned later.

## Low disk usage for OSC mosaics

Project saves use a flushed sibling temporary file and atomic replacement so interrupted writes do not truncate the previous JSON. Legacy session cleanup validates each target before and after confirmation, refusing the project root, outside paths, low-disk run directories, and directory links/junctions. It retains its existing behavior of deleting all contents of an eligible session folder.

Non-managed CLI abort keeps draining stdout while interrupt, terminate, and kill escalation runs. Each delayed callback targets the original process; the reader's normal completion handler restores controls. Managed low-disk abort continues to request cancellation at a command boundary.

The Mosaic Processing tab offers **Keep intermediates** (the default for existing projects) and **Low disk usage (OSC mosaic)**. Low disk usage requires Siril 1.4.4 and individual FITS inputs. Non-mosaic and narrowband projects must use Keep intermediates.

Low disk usage finishes all nights for one panel before starting the next. It retains calibration, background extraction, both registration stages, distortion correction, drizzle, rejection, normalization and final orientation. Successful consumers release their temporary prerequisites. Raw files, supplied masters, generated master copies, completed panel stacks and final mosaic products are retained.

Choose **Uncompressed** or **Lossless GZIP2 (no quantization)** separately from the legacy compression checkbox. GZIP2 intermediates use `.fit.fz`; panel finals and the final mosaic use `.fit`. No precision-reduction command is added.

For GZIP2 background extraction and registration, runtime disk checks sample up to 24 compressed RGB32 input frames spread across the sequence (across nights for cross-night registration). The least compressible sample determines the output estimate, with a 15% growth allowance, the existing 10% stage margin, and the configured free-space reserve (20 GiB by default). Estimates never assume better than 2:1 compression. Missing, unreadable, uncompressed, mono/CFA or non-float32 samples fall back to uncompressed estimates. Calibration, input/merge copies, uncompressed stacks and solved mosaic canvases keep their existing budgets. The build dialog's conservative uncompressed peak footprint is separate from the additional free space checked before each stage. These are estimates, not a filesystem reservation. Build a new script to include this policy in an exported worker; existing exported bundles retain their captured policy.

`Prepare Working Directory` creates the project folder only in this mode. `Build Siril Script` creates a new `.osc_low_disk/<run-id>` bundle containing a manifest, standalone worker and command review. Input aliases are created when needed. Running the exported SSF requires that bundle and the original input paths.

Use **Run / Resume in Siril** to retry the same bundle. Completed panels are reused only when their hashes and input/settings signatures match. Incomplete panels restart from raw inputs; Build starts a new run. Unknown library expressions disable flat reuse and require a new build for a retry. Keep intermediates remains useful for experimenting with already registered subframes.

Startup verification displays file counts, GiB checked, and elapsed time, updating about once a second while reading inputs and library masters, including within large files. Calibration-library resolution and completed-panel resume checks have their own status messages. Feedback appears in the application status label and Siril's progress display and is retained in `run.log`; it does not write to the exported worker's buffered stdout/stderr. Full-file checksum validation remains unchanged. Restart the application to load updated code and rebuild exported scripts to include it in their captured workers.

Native console capture removes the API response's terminating NUL before comparing snapshots, appending only newly added messages and handling console clearing without repeatedly duplicating the full history.

If the first frame of a night cannot be plate-solved for distortion correction, the managed runner tries up to eight well-spaced frames from that sequence. A successful alternate becomes the Siril registration reference. If none solves, the stage stops without deleting its prerequisites and reports the sequence-level failure.

`state.json`, `run.log`, `python.log` and small sequence/WCS checkpoint records remain in each bundle. **Remove Data (All Sessions)** offers a checked-by-default option to remove completed bundles and reports their total size; unfinished, invalid, and unsafe bundles are retained. Abort requests stop at a command boundary; Siril's Stop button can interrupt an active API command. A failure never triggers an automatic retry through another execution mode.

**Discard Failed/Cancelled Run...**, below the session cleanup controls, lets you select one failed or cancelled low-disk bundle and explicitly discard it. The confirmation warns that scratch files, cached masters, logs and resume checkpoints will be lost. Session folders, project settings, configured source/master files and retained outputs are preserved. The action validates project/run metadata and paths, rejects directory links/reparse points, and holds the same project lock as the processing controller while rechecking status and deleting. Active and invalid bundles cannot be discarded. If a locked scratch file prevents cleanup, run metadata is kept so cleanup can be retried after closing the file. Build a new script after discarding; the old launcher no longer has a run bundle.

Before discard, if connected Siril is still working inside the selected bundle, the app sends `close` and changes Siril's working directory back to the project folder while holding the run lock. This releases Windows directory locks before any recovery data is deleted. A release failure stops deletion; an unrelated Siril working directory is left alone. API failure handling also leaves the failed bundle before showing the error. If another program still holds a file or folder open, discard reports that it must be closed before retrying.
