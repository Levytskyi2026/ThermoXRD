# Candidate 6 — ROI validation (26 December 2026)

- ThermoXRD: 98 automated regression tests passed (88 application tests and 10 Batch Renamer tests).
- Private experimental series: 17 original XY patterns, including eight measured scans in a closely spaced series interval. All eight were automatically marked in the data table; selecting three preserved all 17 upper heatmap measurements. The lower plots contained exactly the three selected measured curves. A simulated mouse drag translated the narrow ROI, preserved its size and refreshed file eligibility. The original source archive and pattern bytes were unchanged.
- 36 real-data export cases for ThermoXRD, all passed. The combined ThermoXRD/VarXRD run covered 108 cases: both overview cascade and overview waterfall, plus VarXRD standalone cascade and waterfall, six formats × three DPI values for each program/mode combination.
- All raster dimensions and DPI metadata, file signatures, vector page dimensions and renderability were checked; PDF selectable text, SVG editable text, TIFF compression and raster-boundary checks were also verified. EPS does not support partial transparency; the renderer may render transparent artists opaque.
- The previous candidate-5 validation matrix is retained separately as historical evidence.

## Maximum measured output sizes, across both applications and all tested plot modes

Fixed 180 × 120 mm, default lossless LZW RGB TIFF and lossless Flate EPS, 1.5 mm export border:

| Format | 150 DPI | 300 DPI | 600 DPI |
|---|---:|---:|---:|
| PNG | 131.6 kB | 317.2 kB | 736.3 kB |
| TIFF | 345.4 kB | 1,231.3 kB | 4,565.6 kB |
| SVG | 94.8 kB | 128.2 kB | 190.9 kB |
| PDF | 39.9 kB | 54.8 kB | 86.7 kB |
| EPS | 108.4 kB | 140.3 kB | 222.1 kB |
| JPG | 80.2 kB | 234.1 kB | 701.4 kB |

Largest output: 4,565,618 bytes (4.57 MB decimal; 4.35 MiB), 600 DPI overview waterfall TIFF. At 300 DPI the largest output was 1,231,292 bytes (1.23 MB), also TIFF. These are observed maxima, not software-imposed limits. File size depends on physical dimensions, DPI, compression, plot complexity and format; vector curves and text have no fixed DPI except embedded raster layers. Uncompressed RGB at 600 DPI and 180 × 120 mm would require approximately 36.1 MB of raw pixel data.

## Test environment and privacy

Linux headless Agg: Python 3.12.16, Matplotlib 3.10.8, NumPy 2.3.5, Pillow 13.0.0. Mouse events were simulated through Matplotlib and the table callbacks exercised with a Treeview model; native interactive Windows/WSL2 testing and native Windows executable compilation remain for the author. All private dataset bytes and private exported figures are excluded from the software archives. Only synthetic example data are distributed.

## TEST6 labels revision validation

99 automated tests passed, including independent X-axis title spacing, two camera angles, annotation placement, and custom labels in projects and SVG. 6 further private-data exports passed: PNG, TIFF, SVG, PDF, EPS and JPEG. The real scans are not distributed. Raster sizes and DPI and vector page dimensions were verified, with separate visual rendering checks; native Windows and interactive WSL2 remain untested.

| View | DPI | File format | Size (bytes) |
|---|---:|---|---:|
| Heatmap + waterfall | 300 | PNG | 397,610 |
| Heatmap + waterfall | 300 | TIFF | 1,467,206 |
| Heatmap + waterfall | 300 | SVG | 188,230 |
| Heatmap + waterfall | 300 | PDF | 78,443 |
| Heatmap + waterfall | 300 | EPS | 195,601 |
| Heatmap + waterfall | 300 | JPG | 283,889 |

## TEST6 direct-connectors revision validation

100 automated tests passed, including direct projected connector endpoints at multiple camera angles, grid-off mode, resize/DPI changes and text clearance, independent X-axis title spacing and custom curve labels. 18 further private-data exports passed: PNG, TIFF, SVG, PDF, EPS and JPEG. The real scans are not distributed. Raster sizes and DPI and vector page dimensions were verified, with separate visual rendering checks; native Windows and interactive WSL2 remain untested.

| View | DPI | File format | Size (bytes) |
|---|---:|---|---:|
| Heatmap + waterfall | 150 | PNG | 164,166 |
| Heatmap + waterfall | 150 | TIFF | 416,692 |
| Heatmap + waterfall | 150 | SVG | 156,685 |
| Heatmap + waterfall | 150 | PDF | 63,912 |
| Heatmap + waterfall | 150 | EPS | 162,724 |
| Heatmap + waterfall | 150 | JPG | 93,435 |
| Heatmap + waterfall | 300 | PNG | 391,363 |
| Heatmap + waterfall | 300 | TIFF | 1,461,712 |
| Heatmap + waterfall | 300 | SVG | 188,148 |
| Heatmap + waterfall | 300 | PDF | 78,402 |
| Heatmap + waterfall | 300 | EPS | 195,412 |
| Heatmap + waterfall | 300 | JPG | 283,211 |
| Heatmap + waterfall | 600 | PNG | 740,151 |
| Heatmap + waterfall | 600 | TIFF | 5,243,662 |
| Heatmap + waterfall | 600 | SVG | 224,135 |
| Heatmap + waterfall | 600 | PDF | 101,372 |
| Heatmap + waterfall | 600 | EPS | 262,500 |
| Heatmap + waterfall | 600 | JPG | 780,444 |
