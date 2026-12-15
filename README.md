# OSC Multi-Night Stacking — Siril 1.4 Python Application Script

**Version 3.0.3**

### Overview
**OSC Multi-Night Stacking** is a **Python + PyQt6 GUI** Siril application script that automates the creation of Siril 1.4 scripts for multi-night deep-sky stacking projects using Siril-style directory layouts.  
It provides a Sirilic-like interface using the new Siril Python API that is fully portable, written in Python, and designed for users who capture multiple nights of imaging data and want a one-click way to generate correct Siril processing pipelines.

**Note: Siril 1.4 or later is required **

---

## What's New in v3.0.3

- **Exclude sessions from a stack.** In the **Sessions** list, uncheck one or more nights to compare stacks and identify a dataset that may be affecting image quality. This works with OSC, narrowband, and mosaic projects, including low-disk mosaics. Disabled sessions keep their frames and settings, and the checkboxes are saved with the project. Projects saved before v3.0.3 open with every session checked.
- The processing tabs resize to fit their controls, so **Sessions** and **Panels** move up when you select a shorter tab.
- **Mosaic border feathering** supports up to 2,000 px in both automatic and manual modes. Auto-calculate starts from half the estimated overlap on the frame's short edge.

To compare results, save a copy of your baseline FITS file, uncheck the sessions you want to test, then click **Build Siril Script** and **Run in Siril**. Comparison runs use the standard output filename. If you re-enable a session that has never been prepared, run **Prepare Working Directory** before building.

---
## ✨New Feature Release (v3.0)
- Added Ha/SII and OIII Extraction for OSC dual-band narrowband data.
- Added `OSC`, `Ha/OIII`, and `SII/OIII` data tabs for each Session and Mosaic Panel.
- Added mono master outputs for `NB_Ha_mono.fit`, `NB_SII_mono.fit`, and `NB_OIII_mono.fit`.
- Added narrowband RGB palette output options:
    * `SHO with HOO fallback`
    * `SHO`
    * `HSO`
    * `HOO`
- Added `NB Channel Balancing` with `Median/MAD Match`, `Background Match Only`, and `None`.
- Added `Final NB Framing`, defaulting to common-overlap framing to avoid blank channel borders during SHO/HSO/HOO composition.
- Added an advanced `OIII Combine Policy` for keeping the default merge-all OIII stack or blending separately stacked Ha/OIII-derived and SII/OIII-derived OIII masters.
- Added optional OSC broadband companion output and optional LRGB composition from OSC luminance.
- Narrowband extraction disables drizzle in the extraction path, keeps filter groups in separate working folders, and writes aggregate narrowband sequence scratch files under `Session 1/nb_sequences`.
- HOO composition now uses `rgbcomp -nosum` when OIII is reused for both green and blue so FITS exposure and stack-count metadata are not double-counted.
- Pixel Math channel-balancing intermediates are saved as 32-bit FITS with `set32bits`.

<img width="1518" height="992" alt="image" src="https://github.com/user-attachments/assets/34770003-049a-4188-8a6c-c09dad01a7d1" />

---
## ✨ Update Release (v2.2)
- Added the ability to apply background extraction to individual subs using the seqsubsky sequencename command for non-mosaic stacking. The mosaic feature already had this capability.

---
## ✨ Update Release (v2.1)
- This is mostly a bug fix and feature enhancement release. No new features.
  <img width="766" height="338" alt="image" src="https://github.com/user-attachments/assets/6f965e9e-58c8-40c8-bec7-cdfc4825857a" />
    * The script was trying to maximize framing on the individual panels when processing mosaics. This was being ignored by Siril becuase is didn't have any registration data at that point so the maximize framing is now only applied on the final mosaic image registration and stack.
    * The Drizzle Mosaic (advanced, hugh file) feature (final mosaic) has been removed with the Siril workflow didn't really support this. You can now only Drizzle the panels in this release.
    * When Compression was enabled not all the intermediate files where being compressed during the final merge, registration, and stack of the individual panels. That is now fixed.

---
## ✨ New Features (v2.0)
- The main feature that has been added in this version is mosaic pre-processing stacking.
  <img width="757" height="341" alt="image" src="https://github.com/user-attachments/assets/14c11d7f-e20d-4d3b-a594-bb24cb4a8b55" />
    * Allows mosaic pre-processing and stacking of standard rows x columns grid layout panels that applications such as Nina generate.
    * Allows for adjustment of border feathering (px)  or overlap (%).
    * Allows for selection of Global reference frame.
    * Drizzle per panel or the whole mosaic.
    * Allows for adjusting the canvas scale.
    * Automatic panel layout creation.
- Compression of drizzled intermediate fit images in now supported and enabled.
  
**Limitations**
- The mosaic feature is for traditional telescope configurations and **NOT for smart telescope** use. There are others tools and scripts for smart telescope mosaic processing.
- The mosaic functionality in Siril needs RA/DEC coordinates in the fit images in order to do platesolving. For this reason the script will more than likely not work with images that are generated by DSLR cameras.


## ✨ Bug Fixes and other enhancements (v1.2)

- Script now will use the Siril Python API by default to run the ssf script and not use siril-cli.
- Script will now default to the current Siril working directory when the script is started.
- Added Force siril-cli checkout to allow user to use siril-cli if they really want that. This allows the user to abort the ssf script within the OSC Multi-Night Stacking Python script.
- Added Quick start Instructions to the Help Menu
- Added various Tool Tips.
  
## ✨ New Features (v1.1)

New enhancements:
- Now compresses final register and stack fit files instead of just the intermediate session fit files.
    * **Limitation: register and setapplyreg commands will not compress fit files if drizzling is enabled due to a limitation with Siril 1.4 where the drizzling functionality
      does not support compressed fit files.**
- Added pack Sequences feature - this allows you to pack the fit or fz files into a SER or FITSEQ sequence file.  This allows us to overcome the 2048 open file limit on Windows.
    * Off by default
    * Auto, FITSEQ, and SER are the options that can be used.
    * Pack Sequences only will pack LIGHT frames. LIGHT frame pack threshold is configurable and can be lowered and raised as needed.
    * Auto uses the FITSEQ sequence file format (recommended for maximum compatibility) where is puts the fit or fz files into into a single file for stacking. 

## ✨ Features (v1.0)

### Core Capabilities
- **Multi-Night Project Handling**  
  * Supports OSC images.
  * Supports any number of nights of imaging under a single project root.
  * Ability to Create, Save, and Load Project json files.
  * Automatically merges registered and stacked data across nights.  
  * Generates *night-specific* and *global* Siril script for calibration, registration, stacking, and post-processing.
  * Final stack copied, mirrored, and opened in Siril

- **Automatic Directory Detection**
  * Uses Siril style directory structure.  
  * Detects camera name, gain, offset, binning, and exposure length from FITS headers for file naming.  

- **Script Generator for Siril 1.4**  
  * Produces fully commented `.ssf` scripts compatible with Siril 1.4 Beta 3/4.  
  * Handles master bias/dark/flat creation automatically.  
  * Adds **mirrorx -bottomup** at the final stage to correct FITS orientation.
  * Includes optional **setcompress 0** for lossless FITS saving.
  * Drizzle: Scaling, Pixel Fraction, Kernel
  * 2-pass registration toggle
  * Global stacking options (sigma or winorized rejection (sigma high and low), mean)
  * 32-bit output for final stack

- **UI Highlights**
  - Qt-based tabbed interface for **Project**, **Nights**, and **Processing Settings**.  
  - Live detection of unsaved project changes (with save prompt).  
  - Configurable Siril executable path and project output root.
  - Abort Run button (graceful stop)

- **Validation & Logging**
  - Generates project-specific log files.
  - Siril console logging via sirilpy
  - Performs validation on missing calibration frames b=and bad paths.

---

## 🧭 Typical Directory Layout

ProjectRoot/

    ├─ Session 1/
    
    │ ├─ process/
    
    │ ├─ LIGHTS/
    
    │ ├─ DARKS/
    
    │ ├─ FLATS/
    
    │ └─ BIASES/
    
    ├─ Session 2/
    
    │ 

## ⚡ Quick-Start — Running from Siril 1.4

> Use this 7-step guide to run the Multi-Night Stacking Python Application and process the checked sessions in Siril 1.4.

### 🧰 Requirements
- **Siril 1.4** (with Python scripting enabled)  
- **Python 3.10 +** with `PyQt6`, `astropy`, and `sirilpy` installed   

---

### 🪄 Steps

1. **Download [Rolandet-OSC-Stacking.py](Rolandet-OSC-Stacking.py)**
   - Place the script in your Siril Scripts directory.
   - Refer to the [Siril 1.4 doc](https://siril.readthedocs.io/en/latest/preferences/preferences_gui.html#scripts) on how to set a Siril Scripts directoey. 
   
2. **Open Siril 1.4**  
   - Start Siril normally.
   - Ensure that the script is visiable in the UI. (Scripts->Python Scripts)
   - Refer to the [Siril 1.4 Script doc](https://siril.readthedocs.io/en/latest/preferences/preferences_gui.html#scripts) if it is not.
     
3. **Launch the Application Script from the Scripts -> Python Scripts menu in Siril**
   - The OSC Multi-Night Stacking script GUI will open alongside Siril.   

4. **Create or Load a Project**
   - Click **New Project** → choose your target root folder
   - Check or uncheck features and options
   - Add Sessions as needed
   - Add LIGHTS, FLATS, DARKS, BIAS frames to Sessions or Panels as needed
   - The app auto-detects all session folders (Session 1, Session 2, …) if they were previously created.  
   - Check or uncheck features and options as needed

5. **Prepare Working Directory (Symlink?copy Files)**
   - Inside each `Session X` folder.  
   - The application writes its `.ssf` script files into this folder and Siril uses it as the *working directory*.  
   - **Why:** Siril reads and writes intermediate calibrated and registered FITS frames inside this directory.  
   - Each session will therefore have:
     ```
     Session 1/process/
     Session 2/process/
     ...
     ```
6. **Generate Siril Script**  
   - Confirm the processing options and check the sessions you want to include.
   - Click **Build Siril Script**
   - The application writes its `.ssf` script file into the *working directory*   

7. **Run Siril Script**

- Click **Run in Siril** in the main window. For low-disk mosaics, click **Run / Resume in Siril**.
- The application automatically executes the configured **`run_project.ssf`** Siril script via the Siril Python API or uses the **`siril-cli`** as a backup
- Progress and script output appear in the console log panel in Siril and in a log file in the *working directory*
- When finished, your combined stack is saved automatically as **`[ProjectName]_final.fit`** and loaded into Siril. In narrowband extraction mode, the final filename includes the selected palette, for example **`[ProjectName]_HOO_final.fit`**, **`[ProjectName]_SHO_final.fit`**, or **`[ProjectName]_HSO_final.fit`**.

---

## Ha/SII and OIII Extraction (v3.0)

The v3.0 script adds a narrowband extraction workflow for OSC cameras used with dual-band filters. It is intended for datasets such as:

- Ha/OIII dual-band data, for example Optolong L-eXtreme style filters.
- SII/OIII dual-band data.
- Mixed projects where Ha/OIII and SII/OIII were captured on different nights or during the same night.
- Optional broadband/no-filter/UV-IR-cut OSC data that should be processed as a companion RGB or luminance source.

This feature is enabled from the **Ha/SII and OIII Extraction** processing tab. When it is enabled, the normal OSC final is skipped unless the optional OSC broadband feature is also selected. The generated final is the selected narrowband palette output.

### Session and Filter Tabs

Each Session and Mosaic Panel has three data-entry tabs:

- **OSC** - Use for normal OSC broadband/no-filter/UV-IR-cut data, or traditional OSC stacking when narrowband extraction is off. In narrowband mode, this tab is optional and is used only when **Use OSC tab as broadband RGB / luminance source** is enabled.
- **Ha/OIII** - Use for lights captured with a Ha/OIII dual-band filter. The red extraction becomes the Ha channel and the OIII extraction contributes to the merged OIII channel.
- **SII/OIII** - Use for lights captured with a SII/OIII dual-band filter. Siril's red extraction is still named `Ha_...` by `seqextract_HaOIII`, but the v3.0 workflow treats that red-channel output as SII. The OIII extraction contributes to the merged OIII channel.

You may put multiple filter groups in the same session. This is useful when you captured Ha/OIII and SII/OIII on the same night. The script keeps the filter groups in separate working folders, so the data are not mixed before extraction.

Recommended practice:

- Put each real imaging night in one Session.
- Put each filter's frames in the matching tab.
- Use filter-specific flats or master flats whenever possible.
- Biases, darks, and dark-flats may often be shared, but flats should match the filter and optical path.
- Use separate sessions when it helps isolate very different acquisition conditions, exposure lengths, framing, or calibration sets.

### Narrowband Options

The **Ha/SII and OIII Extraction** tab includes these key controls:

- **Enable Ha/SII and OIII Extraction** - Generates the narrowband extraction workflow instead of the normal OSC stack.
- **Output** - Selects the RGB palette:
    * `SHO with HOO fallback`
    * `SHO`
    * `HSO`
    * `HOO`
- **Final NB Framing** - Controls how the final registered Ha/SII/OIII channels are framed before channel balancing and RGB composition:
    * `Common overlap (recommended)` - Default. Emits `seqapplyreg nb_comp -framing=min` so only the shared valid channel area is composed.
    * `Reference frame` - Emits `-framing=current` to keep the reference channel frame.
    * `Maximum extent` - Emits `-framing=max` to preserve the widest registered extent.
    * `Center of gravity` - Emits `-framing=cog`.
- **OIII Combine Policy** - Controls how OIII extracted from the Ha/OIII and SII/OIII filter groups is combined:
    * `Merge all OIII subs before stacking (recommended)` - Default. Merges all OIII extracted subs into one OIII stack.
    * `Stack filter OIII separately, auto weighted blend` - Stacks Ha/OIII-derived OIII and SII/OIII-derived OIII separately, aligns the two OIII masters, applies the selected NB Channel Balancing source-match mode, then blends them using source-group OIII sub counts as weights.
    * `Stack filter OIII separately, manual weighted blend` - Uses the same separate-stack workflow, but the `Manual OIII Blend` slider sets the Ha/OIII vs SII/OIII contribution.
- **Manual OIII Blend** - Enabled only for manual weighted OIII blending. `0%` uses only SII/OIII-derived OIII, `100%` uses only Ha/OIII-derived OIII.
- **OIII Weights** - Shows the estimated Ha/OIII vs SII/OIII blend percentages from the project light lists. The generated script recalculates auto weights from the prepared filter-group light folders at build time.
- **NB Channel Balancing** - Controls optional post-stack channel balancing before RGB composition:
    * `Median/MAD Match` - Default. Matches each non-reference channel's median background and MAD contrast to the reference channel.
    * `Background Match Only` - Matches only the background median. This preserves more of the original channel contrast.
    * `None` - Sends the aligned channel masters directly to `rgbcomp`.
- **Save Ha, SII, and OIII mono stacks** - Saves named mono masters such as `NB_Ha_mono.fit`, `NB_SII_mono.fit`, and `NB_OIII_mono.fit`.
- **Use OSC tab as broadband RGB / luminance source** - Processes the OSC tab as an additional broadband stack.
- **Create LRGB output from OSC luminance** - Uses the OSC broadband stack as luminance for an additional narrowband-plus-broadband output.

### Output Palettes

The final RGB mapping depends on the selected palette:

| Palette | Red | Green | Blue | Notes |
|---------|-----|-------|------|-------|
| HOO | Ha | OIII | OIII | Uses `rgbcomp -nosum` because OIII is reused for both green and blue. |
| SHO | SII | Ha | OIII | Classic Hubble-style mapping. |
| HSO | Ha | SII | OIII | Keeps Ha in red while using SII as the green channel. |
| SHO with HOO fallback | See notes | See notes | OIII | Uses SHO (`SII`, `Ha`, `OIII`) when SII/OIII data are available; otherwise uses HOO (`Ha`, `OIII`, `OIII`). |

The final file is saved as:

```text
<project_slug>_<palette>_final.fit
```

Examples:

```text
NGC_6888_Crescent_Nebula_HOO_final.fit
NGC_6888_Crescent_Nebula_SHO_final.fit
NGC_6888_Crescent_Nebula_HSO_final.fit
```

### What the Script Does Under the Covers

The generated Siril script follows this high-level narrowband path:

1. Convert and calibrate each filter group separately.
2. Calibrate narrowband lights as CFA data and do not debayer them before extraction.
3. Run `seqextract_HaOIII` on each calibrated filter-group light sequence.
4. Optionally run `seqsubsky` on the extracted Ha/SII and OIII sequences when Background Extraction is enabled.
5. Register and stack each mono emission channel.
6. Combine OIII according to the selected OIII Combine Policy.
7. Align the final Ha, SII, and OIII mono masters to each other and apply the selected Final NB Framing mode.
8. Apply the selected NB Channel Balancing mode with Siril Pixel Math, when enabled.
9. Compose the selected RGB palette with `rgbcomp`.
10. Run `mirrorx -bottomup` and save the final palette-named FITS file.

The main extraction command is:

```text
seqextract_HaOIII pp_light -resample=ha
```

For a Ha/OIII filter group:

```text
Ha_pp_light   -> Ha
OIII_pp_light -> OIII
```

For a SII/OIII filter group:

```text
Ha_pp_light   -> SII
OIII_pp_light -> OIII
```

If Background Extraction is enabled, the script runs:

```text
seqsubsky Ha_pp_light 1
seqsubsky OIII_pp_light 1
```

The downstream merge, registration, and stacking steps then use Siril's `bkg_` output sequences, for example:

```text
bkg_Ha_pp_light
bkg_OIII_pp_light
```

### Mono Masters

When **Save Ha, SII, and OIII mono stacks** is enabled, the script saves:

```text
NB_Ha_mono.fit
NB_SII_mono.fit
NB_OIII_mono.fit
```

These are useful for:

- Inspecting the true Ha, SII, and OIII signal separately.
- Building custom HOO, SHO, or HSO compositions outside the script.
- Stretching, denoising, sharpening, or star-removing each channel separately.
- Creating masks for selective SII or OIII enhancement.
- Building synthetic luminance from the strongest channels.

### Channel Alignment Before RGB Composition

Before RGB composition, the script loads the final channel masters into a scratch sequence:

```text
nb_comp_00001.fit
nb_comp_00002.fit
nb_comp_00003.fit
```

It then sets the reference channel and aligns the channels:

```text
setref nb_comp <reference_index>
register nb_comp -layer=0 -2pass
seqapplyreg nb_comp -framing=<mode>
```

The default Final NB Framing mode is `Common overlap (recommended)`, which emits `-framing=min`. This crops the registered channels to their shared valid area before channel balancing and `rgbcomp`, avoiding false-color borders when one filter group has a slightly different nightly framing. Advanced users can choose `current`, `max`, or `cog` from the Ha/SII and OIII Extraction tab when they want to preserve a different frame and crop manually later.

The reference is Ha:

- HOO: Ha is `nb_comp_00001`, so the reference index is `1`.
- HSO: Ha is `nb_comp_00001`, so the reference index is `1`.
- SHO: Ha is `nb_comp_00002`, so the reference index is `2`.

After registration, the aligned images are named:

```text
r_nb_comp_00001.fit
r_nb_comp_00002.fit
r_nb_comp_00003.fit
```

### NB Channel Balancing and Pixel Math

NB Channel Balancing happens after the final mono masters are aligned and before `rgbcomp`.

This is not the same thing as Siril stacking normalization such as `stack ... -norm=addscale`. The mono channels have already been stacked by this point. NB Channel Balancing is a post-stack Pixel Math step applied to the aligned Ha/SII/OIII channel masters.

Let:

```text
R = reference channel, usually Ha
C = channel being balanced
median(X) = median value of image X
mad(X) = median absolute deviation of image X
```

#### Median/MAD Match

`Median/MAD Match` aligns both the background median and the MAD contrast of each non-reference channel to the reference channel.

Mathematically:

```text
scale = mad(R) / mad(C)
C' = C * scale - scale * median(C) + median(R)
```

Equivalent form:

```text
C' = median(R) + (C - median(C)) * mad(R) / mad(C)
```

For SHO, where `r_nb_comp_00002` is Ha/reference and `r_nb_comp_00001` is SII, the generated Pixel Math looks like:

```text
set32bits
pm "$r_nb_comp_00001$*mad($r_nb_comp_00002$)/mad($r_nb_comp_00001$)-mad($r_nb_comp_00002$)/mad($r_nb_comp_00001$)*median($r_nb_comp_00001$)+median($r_nb_comp_00002$)"
save "nb_comp_norm_00001.fit"
```

The same formula is applied to OIII when OIII is not the reference channel:

```text
pm "$r_nb_comp_00003$*mad($r_nb_comp_00002$)/mad($r_nb_comp_00003$)-mad($r_nb_comp_00002$)/mad($r_nb_comp_00003$)*median($r_nb_comp_00003$)+median($r_nb_comp_00002$)"
save "nb_comp_norm_00003.fit"
```

The script emits `set32bits` before these Pixel Math saves so the temporary balanced files remain 32-bit FITS.

#### Background Match Only

`Background Match Only` aligns only the background median. It does not scale the MAD contrast.

Mathematically:

```text
C' = C - median(C) + median(R)
```

Example Pixel Math:

```text
set32bits
pm "$r_nb_comp_00003$-median($r_nb_comp_00003$)+median($r_nb_comp_00002$)"
save "nb_comp_bg_00003.fit"
```

This mode is useful when you want to remove a channel background offset without reducing the relative contrast of OIII or SII.

#### None

`None` skips Pixel Math balancing completely. The aligned channel files are passed directly to `rgbcomp`.

### RGB Composition with rgbcomp

After channel alignment and optional balancing, the script uses `rgbcomp` to build the final RGB image.

Example HOO composition:

```text
rgbcomp r_nb_comp_00001 nb_comp_bg_00002 nb_comp_bg_00003 -out=hoo_composed -nosum
```

Example SHO composition:

```text
rgbcomp nb_comp_norm_00001 r_nb_comp_00002 nb_comp_norm_00003 -out=sho_composed
```

Example HSO composition:

```text
rgbcomp r_nb_comp_00001 nb_comp_norm_00002 nb_comp_norm_00003 -out=hso_composed
```

HOO uses `-nosum` because the same OIII master is intentionally used for both green and blue. Without `-nosum`, FITS exposure and stack-count metadata can double-count the reused OIII channel. The image pixels are the intended HOO mapping either way, but `-nosum` keeps the FITS metadata more accurate.

### Optional OSC Broadband and LRGB Output

When narrowband extraction is enabled, the OSC tab is ignored unless **Use OSC tab as broadband RGB / luminance source** is selected.

When selected, the OSC tab can produce a separate broadband RGB output:

```text
<project_slug>_broadband_rgb.fit
```

If **Create LRGB output from OSC luminance** is also selected, the script:

1. Aligns the broadband OSC stack to the narrowband RGB final.
2. Splits the aligned broadband stack in Lab mode.
3. Uses the Lab L image as luminance.
4. Creates an additional output:

```text
<project_slug>_<palette>_LRGB.fit
```

This does not replace the plain HOO/SHO/HSO narrowband final.

### Important Notes and Limitations

- Narrowband extraction requires CFA input. The script does not debayer the narrowband lights before `seqextract_HaOIII`.
- Drizzle is disabled in the narrowband extraction path.
- SII/OIII extraction relies on Siril's `seqextract_HaOIII` command and treats the red-channel `Ha_...` output as SII.
- By default, the OIII master is merged from all contributing Ha/OIII and SII/OIII filter groups. Advanced OIII Combine Policy modes can stack each filter group's OIII separately and blend the two OIII masters.
- Correct filter placement matters. Ha/OIII data should go in the Ha/OIII tab; SII/OIII data should go in the SII/OIII tab.
- Correct flats matter. Use filter-specific flats or filter-specific master flat overrides when possible.
- Normal color calibration is usually not required for false-color narrowband palettes. HOO, SHO, and HSO are intentional channel mappings, not natural broadband color.

Relevant Siril documentation:

- Commands reference: <https://siril.readthedocs.io/en/stable/Commands.html>
- RGB composition tutorial: <https://siril.org/tutorials/rgb_composition/>
- Pixel Math documentation: <https://siril.readthedocs.io/en/stable/processing/pixelmath.html>

---

### 🕒 Typical Workflow Timeline
| Step | Action | Time |
|------|---------|------|
| ① | Launch Siril & Python app | 1 min |
| ② | Create or Load project & verify sessions | 2 min |
| ② | Configure Settings and Images | 5 min |
| ③ | Generate scripts | < 1 min |
| ④ | Run Siril script | Typicallly 5-??? minutes per session depending on the # of subs |

---

`This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public License as published by the Free Software Foundation, either version 3 of the License, 
or (at your option) any later version. This program is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A
PARTICULAR PURPOSE. See the GNU General Public License for more details.
See <https://www.gnu.org/licenses/>.`
