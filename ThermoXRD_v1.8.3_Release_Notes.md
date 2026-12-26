# ThermoXRD v1.8.3 — stable release

Released 26 December 2026 (author-confirmed on Windows and Ubuntu/WSL2). MIT license.

## What is new

Resizable lower panels and automatic intensity scaling for individual patterns; adjustable manual intensity bounds and reset camera. Mouse-resizable ROI selection automatically highlights eligible files while manually selected subsets control lower cascade/waterfall curves independently. Direct tracking lines attach to projected 3D geometry with text clearance. Curve labels can use temperature, filename or custom text and mathematical notation. Independent X-axis title spacing and improved rotated tick/title positioning.

- ROI Edit box and Move box buttons removed; drawing and mouse resizing retained.
- PNG, TIFF, SVG, PDF, EPS and JPEG; configurable DPI and physical page size. Original data retained in projects; numerical exports unchanged.
- Documentation, synthetic demonstration figures, Batch Renamer, launchers and local build scripts included.

## Validation

100 automated tests passed for the approved candidate; 18 additional actual-data format/resolution tests for the final update (see ROI_VALIDATION.md); historical checks remain documented. The author confirmed both Windows and WSL2 Ubuntu. Independent native executable compilation has not been performed.

## Citation

Levytskyi, V. (2026). ThermoXRD (version 1.8.3) [Computer software]. Related technical report: https://doi.org/10.13140/RG.2.2.31245.17120. The DOI identifies the technical report, not a software DOI. No experimental data are distributed.

## Installation

Extract the Windows ZIP and run Install_and_Run.bat; Linux/WSL2: see README_WSL2.md, then bash install.sh and bash launch.sh.
