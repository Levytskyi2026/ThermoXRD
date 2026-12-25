# ThermoXRD v1.8.2 — Stable source release

ThermoXRD is an open-source Python desktop program for visualization of temperature-dependent powder X-ray diffraction (PXRD) data and preparation of publication-quality scientific figures.

## Changes since v1.7.0

- Sort diffraction files by clicking table column headings, including numerical temperature sorting in Kelvin.
- Updated Batch Renamer: exact filename matching and numeric-ID/regular-expression matching, presets, contextual help, preview and byte-preserving copies.
- 300 DPI default export resolution, with 150, 300, 600 and 1200 DPI shortcuts and custom DPI.
- TIFF: lossless LZW (default) or Deflate compression; RGB, RGBA and grayscale modes; uncompressed and optional lossy JPEG modes.
- EPS: lossless Flate/ASCII85 compression of embedded raster images by default; vector axes, text and curves retained; standard uncompressed EPS available.
- TIFF raw pixel-size estimate and EPS full-canvas RGB equivalent before export; actual file size after export.
- Original temperature-focused scientific functionality and project compatibility retained. Pressure, arbitrary property and categorical series workflows are reserved for the independent VarXRD project.

## Export format fix

Choose the file format before the native filename dialog. The selected format dictates the extension and encoder; correction of an incorrect extension requires confirmation. This addresses the VarXRD WSL PNG-default issue while preserving Windows compatibility.

## Verification

On 25 December 2026, Dr. Volodymyr Levytskyi confirmed successful hands-on operation on Windows and WSL2 Ubuntu. All 73 automated checks passed for the corrected build. Lossless TIFF pixel preservation and pixel-identical EPS rendering in Ghostscript at 300 DPI were verified on synthetic datasets. The previous author-tested version is retained; the author approved the corrective patch on 25 December 2026.

This release provides Python source, launchers, local executable build scripts, documentation, tests, synthetic examples and the updated Batch Renamer. No precompiled or signed executable is included. Native executable compilation has not been independently validated.

## Installation

- Windows: extract the Windows source ZIP and run `Install_and_Run.bat`. See README.md for requirements and optional local executable compilation.
- Linux/WSL2 Ubuntu: extract the Linux source TAR.GZ and follow README_WSL2.md. Use `bash install.sh` and `bash launch.sh`.

Older projects retain their saved export DPI. Set 300 DPI in the Export tab if desired.

## Attribution and data

Author: Dr. Volodymyr Levytskyi, Institut für Experimentelle Physik, TU Bergakademie Freiberg, Germany. ORCID: https://orcid.org/0000-0003-0874-8833. MIT license. OpenAI ChatGPT was used as an AI-assisted development tool; see DEVELOPMENT.md and ACKNOWLEDGMENTS.md. All distributed examples and illustrations are synthetic, with no private experimental data.

The revised software technical report accompanies this version. The previously published report DOI (10.13140/RG.2.2.31245.17120) identifies the earlier report, not this software release; no new DOI is asserted.
