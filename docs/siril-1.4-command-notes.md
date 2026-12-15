# Siril 1.4 Command Notes

## General rule

Siril `.ssf` scripts are not shell scripts. Do not include shell-only commands.

Unsupported inside Siril scripts:

```text
echo
```

Before adding or changing generated Siril commands, verify the command exists in Siril 1.4.x and that all flags are supported.

## Current generated command families

`osc-multi-night-with-mosiac-extract-HaOIII-stacking-v3.0.py` currently emits or may emit these important commands:

- Script setup: `requires 1.4.0`, `cd`, `setfindstar reset`, `setfindstar`, `setcompress`, `setext fit`, `set32bits`.
- Conversion: `convert <sequence> -out=...`, optionally with `-fitseq` or `-ser` in non-mosaic mode.
- Calibration: `calibrate flat`, `calibrate light`, `-dark=`, `-bias=`, `-flat=`, `$defbias`, `$defdark`, `$defflat`, `-cfa`, `-cc=dark`, `-equalize_cfa`, `-debayer`.
- Registration: `register`, `-layer=0`, `-2pass`, `-disto=file`, drizzle args.
- Sequence application: `seqapplyreg`, drizzle args, `-framing=min`, `-framing=current`, `-framing=max`, `-framing=cog`.
- Stacking: `stack`, `rej`, `rej sigma`, `rej generalized`, `mean none`, `med`, `-norm=addscale`, `-nonorm`, `-output_norm`, `-rgb_equal`, `-32b`, `-maximize`, `-feather`, `-overlap_norm`, `-out=`.
- GESDT is a special case within the generic `stack ... rej <type> <value1> <value2>` syntax: `rej generalized` expects an outlier fraction and significance, each strictly between 0 and 1, rather than sigma low/high values. Siril's defaults are `0.3` and `0.05`, producing `stack ... rej generalized 0.3 0.05`.
- Sequence and image operations: `merge`, `load`, `save`, `mirrorx -bottomup`, `resample`, `split ... -lab`.
- Background and mosaic WCS commands: `seqsubsky pp_light 1`, `parse $RA:ra$_$DEC:dec$`, `platesolve -force -disto=platesolve_data.wcs`, `seqplatesolve mosaic -force -nocache`.
- v3.0 narrowband operations: `seqextract_HaOIII pp_light -resample=ha`, `setref <sequence> <image_number>`, `pm "expression"`, `rgbcomp red green blue -out=<name>`, and `rgbcomp -lum=image rgb_image -out=<name>`.

## Known historical errors

### `echo`

Error seen:

```text
Unknown command: 'echo' or not implemented yet
Error in line ... ('echo'): unknown command name.
```

Resolution: do not emit `echo` commands into Siril scripts.

### Unsupported parameters

Previously encountered examples:

```text
Unknown parameter -noout
Unknown parameter -framing=max
```

Resolution: do not rely on guessed command parameters. Validate against Siril 1.4 command syntax before adding or changing flags. The current script intentionally emits `seqapplyreg mosaic -framing=max` for mosaic maximize framing; revalidate before changing this behavior.

## Current gotchas

- Siril 1.4.4 caps the `stack -feather=` distance at 2,000 px. The automatic calculation and manual field use this ceiling. [Siril 1.4.4 command source](https://gitlab.com/free-astro/siril/-/blob/1.4.4/src/core/command.c#L8211-8226)

- Mosaic mode intentionally disables pack sequences because Siril 1.4 cannot plate-solve packed FITSEQ/SER sequences in this workflow.
- Enabling distortion correction also disables pack sequences. Generated scripts initially load `<sequence>_00001` for `platesolve -force -disto=platesolve_data.wcs`, then apply the saved SIP model with `register <sequence> ... -disto=file platesolve_data.wcs`. Managed low-disk runs can replace that initial reference as described below.
- Normal multi-session distortion correction runs after `merge ... all_sessions`; the solve/register sequence is `load all_sessions_00001`, `parse $RA:ra$_$DEC:dec$`, `platesolve -force -disto=platesolve_data.wcs`, then `register all_sessions ... -disto=file platesolve_data.wcs`.
- Mosaic Phase 2 `seqplatesolve mosaic -force -nocache` is required for panel stitching and is independent of the user-controllable per-panel distortion-correction setting.
- Drizzle per panel intentionally forces two-pass registration and uses `seqapplyreg` for drizzle output.
- Phase 2 mosaic drizzle is intentionally skipped because panel finals are RGB, not mono/CFA.
- Non-mosaic background extraction uses `seqsubsky pp_light 1` after calibration and before alignment, then registers the resulting `bkg_pp_light` sequence.
- When drizzle is enabled, OSC light calibration skips `-debayer`.
- When drizzle is off, OSC light calibration includes `-debayer`.
- Narrowband extraction requires calibrated CFA input, so v3.0 narrowband scripts do not emit `-debayer` before `seqextract_HaOIII`.
- v3.0 narrowband scripts intentionally ignore drizzle settings and do not emit drizzle commands in the extraction path.
- Siril's `seqextract_HaOIII` creates `Ha_` and `OIII_` output sequences. The v3.0 SII/OIII workflow uses the same command and treats the red-channel `Ha_` output as SII.
- v3.0 narrowband calibration can use filter-specific master overrides and raw bias, dark, flat, and dark-flat frames from the Ha/OIII or SII/OIII tabs; shared session/panel master overrides and Master Library variables remain fallbacks.
- `setref` takes the sequence name and a one-based image number, not a filename.
- v3.0 `OIII Combine Policy` defaults to merging all extracted OIII subs before stacking. The advanced weighted modes stack Ha/OIII-derived OIII and SII/OIII-derived OIII separately, align them as `nb_oiii_blend` with `seqapplyreg nb_oiii_blend -framing=min`, match the SII/OIII-derived OIII master to the Ha/OIII-derived OIII master according to `NB Channel Balancing` (`Median/MAD Match`, `Background Match Only`, or no source matching for `None`), then `pm` blend the two sources using either generated sub-count weights or the manual slider weight.
- v3.0 applies the selected `Final NB Framing` mode during final Ha/SII/OIII channel registration before balancing and RGB composition. The default `Common overlap (recommended)` emits `seqapplyreg nb_comp -framing=min`; advanced options emit `-framing=current`, `-framing=max`, or `-framing=cog`.
- v3.0 balances final aligned NB channel levels before RGB composition according to the `NB Channel Balancing` mode. The default `Median/MAD Match` uses Siril Pixel Math with the median/MAD normalization form documented in Siril's RGB composition guidance, emitting `set32bits` and `pm "..."` commands against the aligned `r_nb_comp_...` files and saving 32-bit `nb_comp_norm_...` files for `rgbcomp`.
- The `Background Match Only` NB channel-balancing mode uses Siril Pixel Math to subtract each non-reference channel median and add the reference channel median, saving 32-bit `nb_comp_bg_...` files for `rgbcomp`. The `None` mode skips these `pm` balancing commands and sends the aligned `r_nb_comp_...` files directly to `rgbcomp`.
- v3.0 HOO composition reuses OIII as both green and blue, so the generated `rgbcomp` command includes `-nosum` to avoid double-counting OIII in FITS exposure and stack-count metadata.
- Siril 1.4.3 documents `rgbcomp -lum=image { rgb_image | red green blue } [-out=result_filename]`; v3.0 uses this form for optional OSC-broadband luminance composition.
- Siril 1.4.3 documents `split file1 file2 file3 [-hsl | -hsv | -lab]`; v3.0 uses `split ... -lab` to derive a luminance image from the aligned broadband RGB stack for LRGB output.
- Flat calibration does not use CFA/equalize flags.
- Raw flat calibration prefers dark-flat via `-dark=`, then bias via `-bias=`, then `$defbias` when the Master Library is enabled.
- Final output is intentionally mirrored with `mirrorx -bottomup` before save.
- Compression changes can alter whether generated scripts need to load `.fit` or `.fit.fz`.

## Practical guidance for future changes

When modifying generated Siril scripts:

1. Identify the exact Siril version being targeted.
2. Confirm each command exists.
3. Confirm each command flag exists.
4. Prefer existing known-good command patterns from the current script.
5. Generate `.ssf` output for a representative project.
6. Inspect the generated `.ssf` manually.
7. Add a note here when a new command assumption is validated.

## Open validation items

The following areas should be revalidated before major changes:

- Registration command behavior.
- `seqapplyreg` behavior.
- `seqapplyreg -framing=max`.
- Drizzle command behavior.
- Mosaic WCS solve commands.
- Compression toggling.
- Normalization options such as `addscale`.
- Stacking flags and output naming.

## Managed low-disk OSC mosaics (Siril 1.4.4)

- Explicit lossless tile compression is `setcompress 1 -type=gzip2 0`. Zero disables floating-point quantization. File extension remains `.fit.fz`. `setcompress 0` precedes final uncompressed stacks. The legacy `setcompress 1` behavior remains preference-driven.
- Quote an entire option containing a path: `calibrate flat "-bias=C:/Calibration Files/bias.fit"`. Quoting only the portion after `=` does not work for general Siril arguments. Managed input folders retain `convert ... -out=../process`.
- `close` releases Siril's open image and sequence before cleanup. Siril has no general file-deletion command; the Python runtime deletes only explicitly recorded, validated run artifacts.
- On Windows, `close` alone does not release the process's current-directory lock. Failed-run discard checks `get_siril_wd()` and, when Siril is inside the selected bundle, issues `close` followed by `cd "<project folder>"` before deleting it. API failure handling performs the same release even when the failure precedes completion-manifest loading. See [Windows current-directory locking](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-setcurrentdirectory).
- A `pyscript` call waits, but Siril 1.4.4 does not propagate Python failure as an SSF failure. Therefore a single Python controller owns all image commands and checks synchronous `SirilInterface.cmd` responses. The exported launcher requires a FITS receipt in a unique directory for that invocation before displaying the final. API/CLI app execution also checks fresh completion state. A missing receipt makes the launcher fail.
- Verbose child Python stdout/stderr can fill the pipes while Siril waits for `pyscript`. Runtime diagnostics and third-party Python warnings go to run files; native Siril command logging remains available.
- Library `%s` expansion trims leading/trailing spaces and replaces internal spaces with underscores. Common numeric/header substitutions and documented aliases are fingerprinted. Unsupported expressions are never guessed for reuse or recovery.
- Mosaic canvas budgeting uses the solved RGB images' **two-dimensional** celestial WCS (`WCS(..., naxis=2)`), with allowance for uncertainty. It does not modify registration geometry.
- When a managed distortion solve fails on frame 1, the runtime may load a bounded set of alternate sequence members and repeat `parse` plus `platesolve`. After a successful alternate solve it emits `setref <sequence> <one-based-image-number>` before `register`, so star matching and the distortion model use the same viable reference frame.

Sources: [commands and argument quoting](https://siril.readthedocs.io/en/stable/Commands.html), [FITS compression](https://siril.readthedocs.io/en/stable/file-formats/FITS.html#compression), [path parsing](https://siril.readthedocs.io/en/stable/Pathparsing.html), [Python API](https://siril.readthedocs.io/en/stable/Python-API.html). Failure propagation and buffered-pipe behavior were verified with the installed Windows Siril 1.4.4.


The exported launcher first enters an empty failure directory. Only a successful controller changes to its new receipt directory; the following `load completed.fit` is relative. Old receipts cannot satisfy a failed launch. Native checks covered failure before connecting and after image commands.

Siril/CFITSIO on Windows rejected a staged FITS path at the long-path boundary during validation. Managed run/session names are short; building rejects staged input paths of 260 or more characters and asks for a shorter working directory.

`seqsubsky` adds dithering by default. The validation harness can add the documented `-nodither` option to **both test paths** to isolate storage/compression behavior; production commands keep the existing dithering behavior.

## October 2026 review fixes

- All explicit OSC, mosaic, narrowband, and broadband calibration paths quote the whole option token, for example `calibrate light "-dark=C:/Calibration Masters/dark master.fit" "-flat=C:/Calibration Masters/flat master.fit" -cfa`. Automatic library variables and simple local generated-master names retain their existing syntax.
- Standard non-mosaic OSC processing now uses its freshly generated `dark_stacked` for light calibration and `df_stacked` or `bias_stacked` for flat calibration before automatic library fallbacks. Dark-flats use `-dark=df_stacked`; biases use `-bias=bias_stacked`. Resolved explicit masters retain priority.
- Canvas Scale keeps the existing `resample <factor>` command, then promotes `mosaic_final_scaled.fit` through the final `mirrorx -bottomup` and project save. A scale of 1.0 continues to promote `mosaic_final.fit`.
- `SirilInterface.cmd()` executes commands but does not return printed console text. Use `get_siril_wd()` to request the live working directory.
- Call `sirilpy.ensure_installed` before importing external dependencies in Siril. The application requests PyQt6 and Astropy; the standalone exported worker only needs Astropy. Worker installer output is suppressed before runtime initialization so it cannot fill Siril's buffered Python pipes; failures still propagate and prevent completion.

Validated against installed Windows Siril 1.4.4 and its `sirilpy` implementation. Synthetic native checks confirmed bias/dark-flat subtraction, dark subtraction and flat division, compressed generated masters, quoted master paths, and final dimensions/orientation at scales 0.5, 1.0, and 2.0. See `validation/opus-review-native.json` and `tests/integration_review_fixes.py`.

Sources: [calibration and resampling commands](https://siril.readthedocs.io/en/stable/Commands.html), [working-directory and dependency APIs](https://siril.readthedocs.io/en/stable/Python-API.html).
