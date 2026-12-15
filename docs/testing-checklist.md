# Testing Checklist

Use this checklist before considering code changes complete. For documentation-only changes, do not run the app and do not execute Siril.

## Documentation-only changes

- [ ] Do not run the PyQt app.
- [ ] Do not execute Siril or `siril-cli`.
- [ ] Confirm Python code was not changed.
- [ ] Review `git diff`.
- [ ] Confirm `README.md` was not overwritten or replaced.

## Python checks for code changes

`tests/test_review_safety.py` checks session cleanup boundaries (including a native Windows junction and confirmation-time changes), NUL-terminated console snapshots in both app and exported workers, atomic project save failures during writing/flushing/replacement, and CLI abort with stale-timer protection and a real verbose child that ignores stop requests. These checks use temporary data and do not run Siril image processing.

- [ ] Run Python syntax checks, for example `python -m py_compile osc-multi-night-with-mosiac-extract-HaOIII-stacking-v3.0.3.py`.
- [ ] Confirm `Rolandet-OSC-Stacking.py` remains source-equivalent to the active v3.0.3 script with `tests/test_script_sync.py`.
- [ ] Run `python -B -m unittest discover -s tests -p "test_*.py" -v`.
- [ ] Confirm no hard-coded local-only paths were introduced.
- [ ] Confirm Windows path handling still works.
- [ ] Confirm destructive file operations are still scoped to intended working directories.

## Siril script generation checks

- [ ] Generate `.ssf` output from representative non-mosaic project structures.
- [ ] Generate `.ssf` output from representative mosaic project structures when mosaic behavior is touched.
- [ ] Generate enabled and disabled distortion-correction variants for single-session, multi-session, and mosaic projects when registration behavior is touched.
- [ ] Inspect generated Siril commands manually.
- [ ] Confirm generated scripts contain no shell-only commands such as `echo`.
- [ ] Confirm generated script comments use Siril-compatible comment syntax.
- [ ] Confirm generated filenames are valid on Windows.
- [ ] Confirm working-directory changes are correct.
- [ ] Confirm final output is still saved as `<project_slug>_final.fit` unless intentionally changed.
- [ ] Confirm final output still runs `mirrorx -bottomup` before save unless intentionally changed.

## Siril command assumptions to check

- [ ] `requires 1.4.0`.
- [ ] `setfindstar reset` and `setfindstar`.
- [ ] `setcompress`.
- [ ] `setext fit`.
- [ ] `convert` with `-out`, `-fitseq`, and `-ser`.
- [ ] `calibrate` flags: `-dark=`, `-bias=`, `-flat=`, `-cfa`, `-cc=dark`, `-equalize_cfa`, `-debayer`.
- [ ] Siril Master Library variables: `$defbias`, `$defdark`, `$defflat`.
- [ ] `register` flags: `-layer=0`, `-2pass`, `-drizzle`, `-scale`, `-pixfrac`, `-kernel`, `-disto=file`.
- [ ] `seqapplyreg`, including drizzle args and `-framing=max`.
- [ ] `seqsubsky pp_light 1` when background extraction is enabled.
- [ ] `merge`.
- [ ] `stack` methods and flags: `rej`, `sigma`, `generalized 0.3 0.05`, `mean none`, `med`, `-norm=addscale`, `-nonorm`, `-output_norm`, `-rgb_equal`, `-32b`, `-maximize`, `-feather`, `-overlap_norm`, `-out=`.
- [ ] Mosaic commands: `seqsubsky`, `parse`, `platesolve -force -disto=...`, `setref <sequence> <one-based-image-number>` for a managed fallback reference, `seqplatesolve -force -nocache`, `resample`.
- [ ] `load`, `save`, and `mirrorx -bottomup`.

## Workflow checks

- [ ] Calibration frames are discovered and prioritized correctly.
- [ ] Light frames are grouped correctly.
- [ ] Multi-night behavior is preserved.
- [ ] Non-mosaic registration behavior is unchanged unless intentionally modified.
- [ ] Mosaic registration behavior is unchanged unless intentionally modified.
- [ ] New single-session projects default distortion correction off; new multi-session and mosaic projects default it on; explicit and legacy saved values are preserved.
- [ ] Enabled distortion correction emits `load`, `parse`, `platesolve -force -disto=platesolve_data.wcs`, and matching `register ... -disto=file platesolve_data.wcs` commands in that order.
- [ ] Disabled distortion correction omits `platesolve -disto` and `register -disto=file` while retaining ordinary registration and mosaic Phase 2 WCS stitching.
- [ ] Sequence packing is forced off for Mosaic Mode and while distortion correction is enabled.
- [ ] Mosaic mode still disables pack sequences.
- [ ] New mosaic projects default to automatic feathering from overlap percentage; existing saved manual/automatic choices are preserved.
- [ ] Automatic feathering updates immediately when overlap or representative light frames change, without requiring preparation, and the pixel field is read-only while automatic mode is enabled.
- [ ] Automatic feathering uses half of the overlap band on the frame's short edge, returns `0 px` for `0%`, and keeps non-zero results within 20 to 2,000 px. Verify that manual values up to 2,000 px survive saving and reopening the project.
- [ ] Script generation recalculates automatic feathering and stops with a clear warning if no readable FITS light geometry is available.
- [ ] Automatic feathering reads standard FITS and FPACK tile-compressed FITS geometry, and falls through to later lights when an earlier header is unreadable.
- [ ] Mixed mosaic frame sizes are reported and use the smallest short edge conservatively.
- [ ] Drizzle per panel still forces two-pass behavior.
- [ ] Phase 2 mosaic drizzle remains skipped unless the workflow changes from RGB panel finals to mono/CFA sequences.
- [ ] Non-mosaic background extraction, when enabled, runs after calibration and before registration.
- [ ] Background-extracted non-mosaic workflows use `bkg_pp_light` downstream.
- [ ] Compression behavior is intentional, including `.fit` versus `.fit.fz` loads.
- [ ] Normalization behavior is intentional.
- [ ] Stacking output names are predictable.

## Manual review questions

- [ ] Did this change alter image-processing behavior?
- [ ] Did this change alter file naming?
- [ ] Did this change alter output locations?
- [ ] Did this change add a new Siril command assumption?
- [ ] Does `docs/siril-1.4-command-notes.md` need to be updated?
- [ ] Does `docs/current-features.md` need to be updated?
- [ ] Does `CHANGELOG.md` need to be updated?

## Managed storage validation

`tests/test_compression_budget.py` checks real GZIP2 RGB32 size measurements, conservative sample selection and growth margins, the 2:1 estimate limit, refreshed measurements, fallback for missing/corrupt/incompatible inputs, unchanged uncompressed/copy/geometry budgets, reserve enforcement, per-night source metadata and exported-worker parity. It includes a stage that passes with measured compression but would fail the previous uncompressed free-space guard.

`tests/test_low_disk_discard.py` covers explicit selection/confirmation, failed/cancelled cleanup, active project locks, status changes while confirming, malformed/foreign metadata, outside paths, OSC/NB input and retained-output protection, directory/metadata links, source file aliases, and retry after a locked scratch file. The storage UI test checks that discard is disabled during a managed run. No native Siril processing is needed for these cleanup checks.

It also creates a real Windows child-process current-directory lock, verifies that removing the empty directory fails with WinError 32, then verifies that leaving the bundle permits discard. Tests cover release under the run lock before deletion, preservation of unrelated Siril state, refusal to delete when release fails, and API failure cleanup before completion-manifest loading.

Run `python -B -m unittest discover -s tests -p "test_*.py" -v` using an environment with PyQt6, NumPy and Astropy (the Siril Python environment is suitable). Storage tests cover migration, scheduling, command options, flat-key identity, corrupted caches, changed inputs/settings, partial FITS, membership checks, unowned/replaced paths, symlinks, locked files, concurrent-run rejection, cancellation, recovery and UI state.

For opt-in native comparisons use `tests/integration_storage.py --project <project.json> --output <new-test-directory> --siril <siril-cli.exe> --config <config.1.4.ini>`. It uses two nights, two panels, four lights and eight flats per unit by default, writes separate baseline/managed outputs and private config copies, and records image differences and sampled physical storage. `--background on --compression gzip2 --repeat-baseline` measures background-extraction repeatability as well. `--baseline-script` can point to an unchanged source snapshot. The output directory must be new. These are real processing runs, not part of ordinary unit tests.

Verify decoded pixel arrays, nonfinite masks, FITS precision, scientific headers, selection/reference records and transforms. Treat compression container metadata and byte order separately from scientific differences. Do not change tolerances merely to pass a storage optimization. See `storage-validation-results.md` for recorded native results and limits.

Also run exported SSF failure/receipt tests and the `_StorageThread` API path against isolated data. Confirm successful completion, Stop/Abort, retained prerequisites and recovery. Repeatedly updating `state.json` must remain atomic under temporary Windows sharing violations. No cleanup may occur on a failed checkpoint.


`--controlled-no-dither` is a test-only comparison switch: with `--background on`, it appends `-nodither` to both baseline and managed `seqsubsky` commands. It is never enabled by the application. Use this to investigate random background dithering, not to change production image settings.

For the native API/Abort/recovery check, launch `pyscript "<repo>/tests/integration_storage_api.py" "<small-project.json>" "<new-output-directory>"` inside Siril. Read the resulting `report.json` and require `passed: true`, because Siril 1.4.4 ignores Python exit status. Supply absolute paths when launching CLI scripts; Siril starts in its configured working directory.

## Calibration and Canvas Scale regression checks

`tests/test_review_fixes.py` covers raw-master fallback and explicit-master priority, paths with spaces in OSC/mosaic/NB/broadband commands, dependency import order and installer failure, final scaled-image selection, and live working-directory lookup without launching the CLI. Storage tests exercise alternate plate-solving through the generated worker's own imports and verify scaled-output ownership/promotion for one and two panels.

For an opt-in native smoke test, run `python -B tests/integration_review_fixes.py --config <config.1.4.ini> --report <new-report.json>` with Siril's Python environment. It creates synthetic FITS in a checked temporary directory, uses private config copies, and checks five calibration cases plus scales 0.5, 1.0, and 2.0. Flat fixtures have spatial variation because Siril normalization cannot operate on zero-MAD constant flats. No user image data is read. This smoke test stops before star registration and does not replace native multi-night mosaic validation.
