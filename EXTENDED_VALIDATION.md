# ThermoXRD 1.8.3 / VarXRD 1.0.3 — extended validation, test candidate 5

**26 December 2026 — private pre-release verification**

## Result

| Test group | ThermoXRD | VarXRD | Shared | Total passed |
|---|---:|---:|---:|---:|
| Included regression tests (including renamer) | 95 | 103 | — | 198 |
| Actual figure export and independent rendering | 188 | 248 | — | 436 |
| 3D camera, layout, and collision checks | 39 | 102 | — | 141 |
| Scientific data and format acceptance checks | 30 | 31 | 1 | 62 |
| **Executed checks / cases** | **352** | **484** | **1** | **837** |

All 837 checks/cases passed on the final candidate. Counts refer to test executions or configured export/layout cases, not mutually independent proofs of software correctness. The earlier candidate 4 was tested as well, but its results are not double-counted above.

## Finding and correction

Initial independent rendering revealed a visual problem that the original title-clearance regression did not detect: numerical tick labels could crowd one another at the shared corner of two projected axes, and long categorical chemical formula ticks could overlap in shallow projections. Candidate 5 anchors tick labels to the actual projected tick marks, measures text in display coordinates, and moves conflicting labels outwards. Numerical tick labels may be omitted where displaying them would require excessive displacement; the actual ticks and diffraction curves are retained. Fixed sample-category labels are retained and staggered where necessary. The title-clearance algorithm then accounts for the corrected tick positions. Added a tick-to-tick overlap regression in each program.

Candidate 4 was preserved; candidate 5 is a separate source build. All export, camera, numerical and included regression checks were rerun against candidate 5 and passed. Synthetic Ni formula demonstration uses LaNiC₂, CeNiC₂, PrNiC₂, NdNiC₂ and SmNiC₂.

## Figure export matrix

Every generated file was decoded or independently rendered, checked for nonblank plotted content, and (where applicable) checked against the requested physical page dimensions, pixel dimensions, DPI metadata, file format, alpha channel, TIFF compression tag, and editable PDF/SVG text. A rendered-ink boundary check flagged potential clipping when nontransparent figure ink reached the page edge; detailed camera checks separately measured actual axis/title/tick geometry. This is supplementary to visual inspection of representative rendered examples, not a proof of legibility of every imaginable figure.

| Format | Successful cases | Verification |
|---|---:|---|
| PNG | 66 | Pillow decoding; DPI/pixels/alpha |
| TIFF | 108 | Pillow decoding; DPI/pixels, compression, RGB/RGBA/grayscale |
| JPEG | 64 | Pillow decoding; DPI/pixels |
| PDF | 66 | PyMuPDF rendering, page dimensions, selectable text |
| SVG | 66 | XML structure, editable text, Inkscape-rendered PNG |
| EPS | 66 | PostScript header/bounds, Ghostscript rendering |

**DPI values** (raster resolution and, for vector formats, rasterized layers): 72, 150, 300, 600, 1200, 2400.

| DPI | Successful cases |
|---:|---:|
| 72 | 12 |
| 150 | 96 |
| 300 | 208 |
| 600 | 96 |
| 1200 | 12 |
| 2400 | 12 |

**Exported dimensions:** 45 × 35, 85 × 65, 180 × 130, 240 × 160 mm, including fixed-size and explicit-trim variants. The 45 × 35 mm cases use reduced text sizes and a single pattern. The camera/layout tests additionally exercise 120 × 90 mm. Default 300 DPI is unchanged.

**Plot modes:** all seven ThermoXRD modes and all nine VarXRD modes, including heatmap, linked pattern, pattern-only, ROI detail/pattern/cascade/waterfall, and VarXRD standalone cascade/waterfall. Formats × 150/300/600 DPI were crossed for every view. Additional representative cases cover other sizes and DPI, mixed GDF and synchrotron data, pressure, manual chemical formulas, transparent PNG/PDF/SVG/TIFF, both EPS compression modes, and valid RGB/RGBA/grayscale TIFF combinations of LZW, Deflate, uncompressed and lossy JPEG. EPS opacity is limited by the PostScript format; JPEG does not support alpha.

## 3D camera and layout

141 cases passed with orthographic and perspective views; elevation, azimuth and roll variations including edge-on and reversed views; fitted and previous square projection; 25%, 50%, 65%, 75% lower-panel shares; ordinary long titles and chemical formula ticks; compact and full publication page sizes. Checks verify axis-title alignment with the actual projected axis, centre alignment, label clearances, absence of tick–tick overlaps, and measured page bounds. Existing regression tests exercise ROI rectangular editing, manual table selection, lower autoscaling, uncertainty bands, panel resize and camera reset. Extremely dense sample lists or more restrictive dimensions/fonts can still need a different camera or more panel space.

## Scientific acceptance checks

The seven uploaded experimental XY files were read only locally. Tests independently checked Bragg-law Q/d/reference-2θ transformations, raw/maximum/integrated-area normalization and uncertainty scaling, Kelvin/Celsius conversion, 256/1000/5000/20000/100000-point horizontal grids, multiple temperature interpolation grids and gap masking, XY/XYY/XYE/DAT/CSV parser cases, synthetic GDF/PRO equivalence, mixed wavelengths, pressure/custom/categorical series, exact project raw-byte round-trip, numerical CSV accuracy, invalid export settings and formatted grids/fonts. Original uploaded file SHA-256 digests matched before and after the checks. No experimental data, derived experimental images or hashes are included in these deliverables.

## Scope and limitations

- Linux headless execution: Python 3.12.16; NumPy 2.3.5; Matplotlib 3.10.8; Pillow 13.0.0; PyMuPDF 1.26.6; Ghostscript 10.05.1; Inkscape 1.4. The installed Pillow is 13.0.0, outside the current declared Pillow <13 range; the supported dependency range has not been exhaustively tested here.
- No native Windows executable compilation, Windows GUI session, Ubuntu/WSL2 GUI session or exact Arial installation is claimed. Arial fallback and mathtext Å tested using available Linux fonts. The user's hands-on cross-platform check remains important.
- Simulated mouse events and offscreen rendering do not reproduce all interactive desktop or driver behavior. Native filename dialogs, system-specific installers and launchers have not been independently executed on their target OS.
- Not every combination of settings or available file extension alias has been enumerated; very small pages may correctly reject oversized labels, and exports exceeding the configured 100 megapixel limit are intentionally rejected. Negative cases are checked.
- Public GitHub releases and ResearchGate reports are unchanged pending author approval.

## Detailed results

The source archives contain EXTENDED_CASE_RESULTS.csv (individual export, camera and scientific checks), this report, and complete built-in unittest logs. Re-run the built-in checks with Run_Tests.bat (Windows) or bash run_tests.sh (Linux/WSL2).
