# ThermoXRD

Temperature-dependent powder X-ray diffraction visualization and publication-quality scientific figures for Windows and Linux/WSL2.

**Author:** Dr. Volodymyr Levytskyi, Institute of Experimental Physics, TU Bergakademie Freiberg, Germany ([ORCID](https://orcid.org/0000-0003-0874-8833)).

## Stable version 1.8.3 — 26 December 2026

Download the full source distribution from [Releases](https://github.com/Levytskyi2026/ThermoXRD/releases). An identical Windows source ZIP is also retained in this repository. Extract it before running or editing the program. For Linux/WSL2, use the [TAR.GZ source distribution](ThermoXRD_v1.8.3_Stable_Linux_WSL2_Source.tar.gz). Both include the application source, synthetic examples, tests, icons, Batch Renamer, installation and executable build scripts, and detailed documentation. No precompiled native executables are supplied.

- [Source distribution (ZIP)](ThermoXRD_v1.8.3_Stable_Windows_Source.zip)
- [Release notes](RELEASE_NOTES.md) · [Scientific manual](SCIENTIFIC_MANUAL.md) · [Linux/WSL2 instructions](README_WSL2.md)
- [Software note](ThermoXRD_v1.8.3_Software_Note.pdf) · [SHA-256 checksums](ThermoXRD_v1.8.3_Stable_SHA256.txt)
- [Test results](TEST_RESULTS_v1.8.3.txt) · [Changelog](CHANGELOG.md)

Interactive heatmaps, linked diffraction patterns with uncertainties, Bragg-law axis conversions, mixed-instrument datasets, normalization, interpolation, grids and custom palettes, ROI magnification, cascade/waterfall views, scientific annotations, publication-quality export, and a companion file renamer.

The author confirmed Windows and WSL2 Ubuntu operation for the stable release on 26 December 2026. 100 automated tests passed. The previous v1.7.0 source directory and release remain available. Only synthetic examples are included; experimental data remain private.

## Citation and acknowledgments

Levytskyi, V. (2026). *ThermoXRD* (version 1.8.3) [Computer software]. [Citation metadata](CITATION.cff).

Related technical report: *ThermoXRD: An open-source tool for visualization of temperature-dependent powder X-ray diffraction data*, December 2026. [DOI: 10.13140/RG.2.2.31245.17120](https://doi.org/10.13140/RG.2.2.31245.17120). This DOI identifies the technical report, not a software DOI.

[MIT license](LICENSE) · [AI-assisted development](DEVELOPMENT.md) · [Acknowledgments](ACKNOWLEDGMENTS.md) · [Data notice](DATA_NOTICE.md).

For pressure-dependent and categorical diffraction series, see the independent [VarXRD](https://github.com/Levytskyi2026/VarXRD) project.

## Latest improvements

**Stable release 1.8.3 (26 December 2026).** The author confirmed successful hands-on operation on Windows and Ubuntu/WSL2. Resizable lower panels and automatic intensity scaling for individual patterns; adjustable manual intensity bounds and reset camera. Mouse-resizable ROI selection automatically highlights eligible files while manually selected subsets control lower cascade/waterfall curves independently. Direct tracking lines attach to projected 3D geometry with text clearance. Curve labels can use temperature, filename or custom text and mathematical notation. Independent X-axis title spacing and improved rotated tick/title positioning. 100 automated tests passed; see [test results](TEST_RESULTS_v1.8.3.txt), [updated workflow](LOWER_PANEL_UPDATE.md) and [validation](ROI_VALIDATION.md). Historical candidate validation is retained in EXTENDED_VALIDATION.md.
