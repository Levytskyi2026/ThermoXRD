# ThermoXRD scientific manual

## Import and metadata

Use Import files/folder or the synthetic examples. Files may contain two numeric columns (2θ, intensity) or three (2θ, intensity, reported intensity uncertainty), whitespace/comma/semicolon separators, common leading headers and decimal-point scientific notation. GDF supports the tested G670 text layout: angle start/end/step immediately before the scan-settings line, control lines 3 and 1, one intensity per line; PRO supports start/step first, whitespace-separated intensities, terminal E. Other vendor variants are not verified. Unsupported formats fail rather than guess. GDF/PRO uncertainties are unavailable (NaN). Equivalent same-stem profiles are not duplicated.

Temperature may be read from explicit filename suffixes such as 25K_synthetic.xy or Sample_-20C.dat. Assign missing absolute temperature and K/C in Data. Use Ctrl+A or Select all for bulk metadata changes. Click a heatmap row to select and reveal the corresponding measured file; interpolated rows select the nearest actual pattern. A lone unassigned profile can be viewed in Pattern mode. Never assume room temperature or wavelength. The program prompts for missing or incompatible wavelength/temperature metadata. Different instruments require a common coordinate, not original 2θ.

## Data sorting and workflow

Click a Data column header to sort by filename, recorded temperature (compared in absolute K), unit, wavelength or inclusion. Click again to reverse. Missing numeric metadata stay last. Natural filename sorting places file2 before file10. Selection is preserved by pattern identity. A physical temperature plot still uses increasing temperature; Measurement rows follow displayed table order, with up/down controls for manual order. Measurement rows still require valid temperatures.

The Batch Renamer can match names directly or use a numeric ID when log and diffraction names differ. See [Batch Renamer manual](Batch_Renamer/README.md) for examples, matching presets, unit confirmation and preview. No original diffraction file is changed.

This focused edition does not have pressure/custom-property/sample-label axes or standalone cascades and waterfalls. Use the independent VarXRD companion for those tasks. ThermoXRD's existing .txrd projects remain supported; VarXRD opens them, while non-temperature projects should be opened only in VarXRD.

## Coordinates and numerical policy

K = °C + 273.15; Q = 4π sin(θ)/λ; d = 2π/Q; converted 2θ = 2 asin(Q λref / 4π). Impossible angular conversions are masked; d=∞ is omitted. No Lorentz/polarization, absorption, instrument broadening or flux corrections are performed. Normalization (raw, peak maximum or trapezoidal area in the displayed coordinate) does not make different instruments quantitatively equivalent. Multipliers apply after normalization.

Matching grids are kept exactly at default resolution. Different grids are resampled linearly on a uniform union grid; no extrapolation beyond each measured x range. Internal gaps represented by NaNs remain masked, but large gaps between consecutive finite x points are linearly bridged. Set a custom grid point count for finer/coarser data. Temperature mode sorts by absolute temperature; measured bands have midpoint boundaries, and do not signify extra measurements. True temperature interpolation is off by default. When enabled, it is linear, preserves measured rows, and can blank separations exceeding Max T gap. Repeated temperatures require measurement-index mode, preserving acquisition order and heating/cooling scans. No averaging of repeated scans.

Log scale masks nonpositive values; square root masks negative values. These choices do not change raw data. Raw source bytes are retained in projects; processed exports are separate files. Uncertainty bands scale with the intensity multiplier/normalization denominator; uncertainty in the denominator is not propagated. Matrix export does not interpolate uncertainty.

## Visualization

- Palette: move intensity boundary sliders or enter precise values; choose a visual gradient or custom multiple stops using native color chooser and HEX/RGB, endpoint colors, under/over/missing colors, reversal and discrete colors.
- Grid: independently style horizontal/vertical major/minor lines, spacing, origin, width, opacity and style. Format text, frame and ticks; use scientific intensity styles.
- Marks: reference lines, regions and annotations. Coordinates use current units. Review them after conversion; they are not transformed automatically.
- View modes: heatmap; heatmap + selected pattern with shared X-axis and uncertainty; overview plus ROI detail, ROI pattern, offset cascade or waterfall; pattern alone. Draw box selects X and temperature bounds, Select X range selects horizontal range, Clear range resets. Disable pan/zoom before ROI selection.
- Tracking lines denote the magnified region. Lower panel: scroll wheel over the plot to resize by five percentage points, 25–75%; Reset panel size restores automatic split. Axes > Panel layout permits exact percentage. Waterfall: measured native X coordinates, measured temperature (or measurement index), intensity. Offset cascade uses successive offsets, not a physical temperature axis. No uncertainty bands in cascade/waterfall; use individual patterns. Marks controls width factor, viewing angles, projection, stride and title (blank by default). Camera rotation is saved; ordinary toolbar pan/zoom is not copied into export. Use explicit Axes limits for reproducible figures.

## Mathematical notation (LaTeX-style MathText)

Enter literal text below in the title, axis/colorbar labels or annotations. Dollar signs delimit math. This is Matplotlib MathText, not a full TeX engine; no separate LaTeX installation is required.

| Intended notation | Text to enter |
|---|---|
| LaRhC₂ | `LaRhC$_2$` |
| La₁₋ₓSrₓ | `La$_{1-x}$Sr$_x$` |
| Q (Å⁻¹) | `Q ($\mathrm{\AA}^{-1}$)` |
| d (Å) | `d ($\mathrm{\AA}$)` |
| 10⁵ | `$10^5$` |
| T with subscript c | `T$_c$` |
| Cu Kα₁ | `Cu K$\alpha_1$` |
| 2θ (°) | `$2\theta$ (°)` |
| λ = 0.61996 Å | `$\lambda = 0.61996\,\mathrm{\AA}$` |

For multi-character subscripts and superscripts use `_{}` and `^{}`. Font fallbacks are used when the requested font is missing; MathText glyphs may differ in style from surrounding ordinary text. No proprietary font is included.

## Export and project storage

Configure physical width/height and DPI, then Save image. Choose the desired format in the first dialog and the filename in the second. If a native save dialog supplies an incorrect suffix, confirm the corrected filename and (if necessary) replacement of the actual target. The status bar reports the resulting format, filename and size. New projects default to 300 DPI; the 150/300/600/1200 buttons offer quick presets and any valid custom DPI (72–2400) can be entered. Existing projects and presets retain their saved DPI; click 300 to change it. PNG/TIFF/SVG/PDF/EPS/JPEG supported. The heatmap is rasterized in vector exports; ordinary axes and text remain vector. SVG preserves ordinary editable text, which requires the relevant font on the target system; PDF and EPS embed supported subsets. EPS cannot represent partial opacity; JPEG cannot be transparent. Border is adjustable in millimetres. Trim off preserves dimensions; trim on changes them intentionally. Export checks measured text bounds and reports impossibly small layouts. Compact 3D plots use reduced tick density; for large fonts or extreme camera angles use taller figures. Inspect final exports. Preserve unmodified original bytes in project files or export processed numerical data separately. Presets store reusable visualization preferences, not experimental coordinate limits and annotations.

### Compact TIFF and EPS export

- **TIFF:** LZW (default) and Deflate (ZIP) preserve all pixel values at the chosen color mode and DPI. RGB (default) has three 8-bit channels; RGBA has four and supports transparency; Grayscale uses one channel and intentionally discards color. For transparency, select RGBA and enable Transparent. JPEG (lossy, quality 95) is optional for RGB/grayscale only; it is not appropriate for figures requiring exact pixel preservation. Uncompressed is available for compatibility.
- **EPS:** Lossless (Flate) is the default. It compresses the embedded RGB raster streams using PostScript Level 3 Flate/ASCII85 filters, without changing vector text, lines, fonts or the original image payload. A vector-only EPS has little or no benefit; EPS does not support partial alpha. Standard (uncompressed) mode is available for software that cannot import the compressed EPS or if Matplotlib changes its raster encoding. PNG, PDF, SVG and JPEG export remain available.
- TIFF previews estimate raw pixel payload before encoding. The EPS preview gives a full-canvas RGB equivalent (not an estimate of the actual EPS size); EPS vector paths, fonts, and actual raster coverage vary. Trim margins can alter the final dimensions. A confirmation summarizes the settings before TIFF/EPS output; the status bar reports actual saved size in decimal MB for every image format.
- TIFF compression and EPS raster compression do not alter original diffraction data. Older projects or style presets with no compression fields use the new compression defaults. Review figures and journal requirements before submission. No external Ghostscript installation is required for export; Ghostscript was used only for validation.


## Limitations

This is scientific visualization software, not a certified quantitative diffraction analysis or refinement tool. No automated peak tracking, phase identification, uncertainty propagation through grid interpolation or instrument corrections are implemented. Text styling includes font, size, color, weight, italic, rotation and MathText but not underline, arbitrary background borders, or fully independent tick label axis styles. Annotations use numeric positioning. Very large datasets and high-DPI exports can be slow. Native compiled builds and all OS/font/driver combinations are not independently validated; check output and preserve original data.


## Lower-panel fitting in the test update

See [LOWER_PANEL_UPDATE.md](LOWER_PANEL_UPDATE.md) for scientific interpretation, autoscaling, locking and export instructions.


## Changes in stable 1.8.3

Resizable lower panels and automatic intensity scaling for individual patterns; adjustable manual intensity bounds and reset camera. Mouse-resizable ROI selection automatically highlights eligible files while manually selected subsets control lower cascade/waterfall curves independently. Direct tracking lines attach to projected 3D geometry with text clearance. Curve labels can use temperature, filename or custom text and mathematical notation. Independent X-axis title spacing and improved rotated tick/title positioning.

See [LOWER_PANEL_UPDATE.md](LOWER_PANEL_UPDATE.md) for precise controls, ROI selection, curve labels, connectors, intensity bounds and exact-size export.
