# 1.8.3 — stable (2026-12-26)

- Resizable lower panels and automatic intensity scaling for individual patterns; adjustable manual intensity bounds and reset camera. Mouse-resizable ROI selection automatically highlights eligible files while manually selected subsets control lower cascade/waterfall curves independently. Direct tracking lines attach to projected 3D geometry with text clearance. Curve labels can use temperature, filename or custom text and mathematical notation. Independent X-axis title spacing and improved rotated tick/title positioning.
- Author confirmed Windows and WSL2 Ubuntu operation. 100 automated tests passed.

## Development history

# 1.8.3 — test candidate 6 direct-connectors revision

- Direct waterfall connectors track rendered axis/grid vertices and avoid text; the default X-axis title clearance is now 5 pt.

- UI-only cleanup: removed Edit box and Move box buttons and updated ROI guidance. Resizing, selection, data processing and export behavior remain unchanged.

- Independent adjustable 3D X-title clearance from projected tick labels, including on rotation and export.
- Optional direct curve labels (automatic series value, filename or custom text), endpoint, size, spacing and label stride. Custom text is independent of sample/series metadata and stored in projects.

- ROI membership automatically highlights all eligible measured files; persistent pale-blue row marks distinguish ROI membership from the manually highlighted subset. Selection does not change the overview heatmap.
- Three new regression tests per application for selection, reordering/restoration and narrow-box movement.
- Projected tick-label spacing and collision avoidance: retain chemical formulas, stagger crowded labels, and omit only crowded numerical labels when necessary.
- Optional manual curve selection from highlighted file-table rows in ROI cascade/waterfall; overview remains unchanged, selection is included in exported figures and projects.
- Existing ROI rectangles can be resized at their corners/edges or moved with the mouse; edit handles persist across overview redraws and are excluded from exports.
- Waterfall titles follow their projected axes, with measured tick-label clearance shared by preview and export. Optional 3D title gap in points. Long title wrapping; independent series/intensity titles; decimal X/series tick formatting.
- Standalone Pattern mode uses visible-range Y-axis autoscaling and the same manual intensity locks as linked patterns. Toolbar navigation refits Y after changing the visible range.
- One-click Reset 3D view: restore the default camera without altering ROI, axis limits or panel sizing.
- Responsive lower 3D panel fitting; optional previous square projection.
- Visible-range intensity autoscaling for linked/ROI patterns, including uncertainties.
- Manual lower intensity bounds and lock/auto-scale actions for pattern, cascade and waterfall.
- Project/preset persistence and new regression tests.

# Release notes

## 1.8.2 — stable source release

- WSL/Linux file-dialog PNG default workaround: explicit format choice precedes the filename dialog on all platforms.
- Selected format specifies file extension and encoder; mismatch and overwrite confirmation, correct format in status bar.
- Added six automated regression tests, including signature verification for six file types. The author approved the corrected release on 25 December 2026.

## 1.8.1 — stable source release (25 December 2026)

- Default export resolution 300 DPI; quick DPI presets and custom DPI retained.
- TIFF LZW/Deflate/raw/JPEG options, RGB/RGBA/grayscale modes, pre-export raw size estimate and actual output size.
- EPS lossless Flate/ASCII85 compression of embedded raster data; vector elements unchanged. Standard uncompressed EPS remains available.
- Prior project/preset DPI is preserved. New compression regression tests and updated manuals.
- Author confirmed successful hands-on use of v1.8.1 on Windows and WSL2 Ubuntu. All 67 automated tests passed; lossless TIFF and EPS pixel preservation verified on synthetic heatmaps. Native executable builds are not independently validated.
- Source code frozen at the tested v1.8.1 revision; only release documentation was updated afterwards.

## 1.8.0 — focused test build

- Retains all published v1.7 temperature-dependent plotting modes and numerical workflows.
- Sortable file table, selection preservation, improved Batch Renamer with exact names, regex presets and matching help.
- General-purpose non-temperature series features have moved to independent VarXRD v1.0.0; this is not the earlier combined v1.8.0 draft.
- Existing .txrd files remain supported; incompatible advanced projects are redirected to VarXRD.
- Updated manual, citation, documentation and tests. Author GUI testing was pending at the v1.8.0 test-build stage; the subsequent v1.8.1 was successfully tested.

## 1.7.0 — first public source release candidate

- Retains the validated v1.7 scientific engine, wavelength/temperature warnings, heatmap-to-file selection, editable waterfall title, panel resizing, safe-margin exports, scientific MathText, format readers and standalone Batch Renamer.
- Replaces privately tested experimental examples with independently generated, explicitly labelled synthetic profiles and synthetic plot illustrations.
- Includes Windows and Linux/WSL2 source distributions, installation and local executable build scripts, desktop-icon assets, scientific manual, citation, MIT license, acknowledgments and AI-assisted development disclosure.
- Public synthetic-fixture tests cover import, raw-byte preservation, conversions, visualization, exports, metadata warnings and file selection as well as Batch Renamer.
- Author reports successful hands-on Windows and WSL2 testing of v1.7. No precompiled executables are distributed; local executable builds have not been independently verified.
