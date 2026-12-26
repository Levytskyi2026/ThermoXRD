# ThermoXRD 1.8.3 — lower-panel test update

**Stable release 1.8.3 (26 December 2026).** Author-approved on Windows and WSL2 Ubuntu. Earlier test-candidate headings are retained as development history.

## How to use
1. Open a series and select any two-panel view. The upper and lower 2D panels continue to share the same horizontal scale where applicable; ROI views retain their selected range.
2. Roll the mouse wheel over the lower panel. It expands or contracts in 5-percentage-point increments (25–75%). Use **Reset panel size** to restore the default for that mode. The fitted 3D waterfall also adapts to window and export dimensions.
3. In **Axes → Panel layout**, leave **Fit 3D lower plot** checked (default). The projected 3D box adapts its physical proportions and scale to the available space, retaining camera angles and data values. Uncheck to use the previous square projection. A very short panel or steep camera angle can still require a larger share to keep labels legible.
4. In **Axes → Pattern / lower intensity**, leave both fields blank for automatic intensity bounds. For a selected pattern the program fits the intensity and, when enabled, its uncertainty envelope inside the *visible* diffraction interval, including line intersections at the edges. Changing the selected pattern, ROI, or linked horizontal zoom triggers a refit. If no data overlap the range, a neutral 0–1 scale is displayed.
5. For comparison, click **Lock current limits**, or enter the minimum and maximum manually (either or both). **Auto-scale** clears both. Pattern/cascade use Y; waterfall uses Z. Cascade bounds include the plotted offsets. Re-check the locked intensity limits when changing normalization or plot mode.
6. Use **Visible axis range** or mouse ROI selection for diffraction and series/temperature bounds. In linked views the shared X remains linked. In the magnified heatmap the lower panel uses the selected ROI and shares the upper heatmap colour normalization; the intensity-axis lock does not change heatmap colours.
7. Save a project/preset to retain the layout, fit choice and manual intensity limits. Old projects retain their data and receive automatic defaults for the new settings. Figure exports use the same fitting rules; use sufficient height to keep all scientific labels readable.

## Reset the 3D waterfall camera (test candidate 2)

Click **Reset 3D view** beside the usual plot-navigation toolbar below the plot, or in the **Cascade / 3-axis waterfall** settings next to the camera angles. This restores elevation 24°, azimuth −65°, and roll 0°. It preserves the current diffraction/series/intensity axis bounds, region of interest, colour settings, selected pattern, projection type and panel height. Camera fields are synchronized, so the restored orientation is used for project saves and figure exports. In a non-waterfall view, the default camera is stored for the next waterfall. VarXRD also supports resetting its standalone waterfall.

## Standalone Pattern mode (test candidate 3)

Select **Pattern** in the View selector. With both fields blank in **Axes → Pattern / lower intensity**, the Y axis automatically fits the currently visible measured intensities, including the uncertainty band when enabled. Selecting another scan, editing the X range, or navigating with the Matplotlib toolbar recalculates the intensity bounds. Full-range views follow the selected scan's native X coverage; explicitly limited or zoomed X ranges remain fixed. Use **Lock current limits**, enter either or both intensity bounds manually, or click **Auto-scale** to clear these bounds. The same rules apply to saved projects and exports. The intensity setting does not affect heatmap colours.

## Waterfall axis titles and compact layout (test candidate 4)

The X, series/property and intensity (Z) titles are automatically rotated parallel to their projected axis edges, including elevation, azimuth and roll changes. The intensity title stays on the actual intensity-axis side instead of being forced toward the right-hand margin. Automatic physical spacing is measured from the displayed tick labels; adjust **3D title gap (pt)** in the **Cascade / 3-axis waterfall** settings if additional clearance is wanted (default 3.5 pt). Numeric tick density is reduced on shortened projected axes, while categorical sample labels remain unchanged. The same renderer-aware layout is applied to previews and PNG/TIFF/SVG/PDF/EPS/JPEG export. Long titles are wrapped at word boundaries according to the projected axis length without changing the saved editable text; complete mathtext expressions are kept intact. Use **Series axis title** and **Intensity axis title** in the waterfall controls to customize them independently of the heatmap. The X title uses the existing **X-axis title** setting. Blank fields retain the automatic defaults. Numerical X and series tick labels use the selected decimal setting; the four intensity formats remain available. Extremely edge-on views, long titles, many categorical labels or a very small figure can still need a larger plot or a different camera angle.

## Edit an existing ROI rectangle

1. Choose any **Overview + ROI** view (detail, pattern, cascade or waterfall), click **Draw box**, and drag the first selection on the upper heatmap. The rectangle stays in edit mode after release.
2. Drag a corner to resize both coordinates or an edge handle to resize one coordinate. Moving the whole rectangle is not reliably supported.
3. Release the mouse to update the numerical ROI fields, lower plot, selected pattern and connecting lines. Repeat as often as needed. Handles are preview-only and are not exported.
4. Click **Done (Esc)** or press Esc to finish editing and resume normal heatmap clicks for selecting measured patterns. **Draw box** starts a fresh selection, and **Clear range** removes it. Turn off toolbar pan/zoom before editing. The Edit box and Move box buttons are not available in this revision.

In ordinary Heatmap or Heatmap + pattern views, mouse selection sets the visible range rather than leaving an overview rectangle; use an Overview + ROI view for interactive rectangle editing.

## Automatically mark ROI files and select individual curves (test candidate 6)

1. Choose an **Overview + ROI** view and draw a rectangle (or set its numeric limits). Every included measured file within the ROI series bounds that contains valid intensity in the selected X range is automatically highlighted. Interpolated rows are not files and are never added to this selection.
2. In **Data**, the pale-blue background marks ROI membership; the normal selection highlight identifies curves you have chosen. The counter shows the number of eligible files and the number of selected eligible files.
3. Choose **Overview + ROI cascade** or **Overview + ROI waterfall** and check **Plot selected curves**. Ctrl-click to deselect unwanted files (or select a new subset); Shift-click selects a contiguous range. Only the chosen measurements intersecting the ROI appear in the cascade/waterfall, and all included scans remain in the full overview heatmap. The manual selection overrides **Every Nth scan**. The series order follows plotted coordinates, not click order.
4. Click **Select ROI files** to restore the full eligible selection. Drawing, moving or resizing the ROI to new bounds automatically selects its eligible files again. Sorting, changing plot style or switching views preserves the manual subset when ROI membership and bounds are unchanged.
5. Uncheck **Plot selected curves** to use all eligible scans subject to stride. **Toggle use** is separate and excludes a scan globally; do not use it to thin only the lower curves. A manual selection with no eligible files produces an empty-plot message.
6. Clearing the range removes the ROI membership marks. Clicking the heatmap while an ROI is active focuses the corresponding measured file without replacing the selected subset.

The project saves the manual selection and checkbox. Figure exports use the same curves. Original imported files remain unchanged.

## Projected tick label clearance (test candidate 5)

Tick labels use their visible projected tick marks as anchors. Crowded labels are moved outward to retain legibility; numeric labels that cannot fit without excessive displacement may be omitted while their tick marks remain. Categorical sample labels are retained and staggered where necessary. The placement is recalculated when rotating, resizing, changing DPI or exporting. If many long chemical formulas occupy a foreshortened series axis, increase the lower panel share or rotate the view for a larger projected edge. See [EXTENDED_VALIDATION.md](EXTENDED_VALIDATION.md) for the expanded validation matrix.

## Testing and installation
Windows: extract to a new directory and use Install_and_Run.bat or the existing Windows launcher/build scripts. Ubuntu/WSL2: see README_WSL2.md. Use a separate directory from the stable release. The included program and batch renamer remain offline.

Run the included automated tests using Run_Tests.bat or bash run_tests.sh. These packages contain synthetic example data only; no experimental datasets are included. Previous software-note PDFs are retained as historical references for 1.8.2; their scientific figures and publication metadata have not been revised for this test release. The author confirmed interactive operation on both platforms. Independent native executable compilation remains unverified.

Preceding labels revision verification: **99 tests passed**, including additional ROI membership, restoration/reordering and narrow-box mouse-movement regression tests. Full results: [TEST_RESULTS_v1.8.3.txt](TEST_RESULTS_v1.8.3.txt). See [ROI_VALIDATION.md](ROI_VALIDATION.md) for candidate-6 real-data export results.

## Independent X-axis title spacing and curve labels (TEST6 labels revision)

- In the **Marks** tab's cascade / 3-axis waterfall section, set **3D X title gap (pt)** (default 5 pt, range 0–40). This is separate from **3D title gap (pt)** for the series and intensity titles. The X title uses the actual projected tick-label extent, including after camera rotation and on exports.
- Select an imported file in **Data → Edit selected** and enter its **Curve label**. Example: `$\mathrm{LaNiC_2}$` or `Sample A (100 K)`. Clear this field for one file to remove its custom label. Editing multiple selected rows applies a nonempty label to all selected rows; blank means unchanged.
- Enable **Label waterfall curves** (off by default) or **Label cascade curves** (on by default). Choose **Curve label source**: Automatic uses custom text first, otherwise the series value or sample label; Custom only shows explicitly named curves; Filename uses the filename stem. The label is independent of the sample/series coordinate and does not change it.
- **Label curve end** chooses high or low X; **Label size (pt)** and **Curve label gap (pt)** set the text size and clearance. **Every Nth label (0 auto)** controls density: 0 automatically thins a dense series to about 12 labels, except Custom only which retains all explicitly named curves; 1 labels each eligible curve.
- Labels are colored to match their curves. On the 3D view they follow projected curve endpoints and avoid tick/title/label collisions where possible. Dense overlapping traces or unusual camera angles may require greater label stride, a larger figure, smaller labels or changing the view.
- Changes are saved in project files, never in the raw diffraction files. Labels are exported with the figure.
- The TEST6 ROI selection and mouse resizing are unchanged; the non-working Edit box and Move box controls have been removed.

## Direct connectors and closer X-axis title (TEST6 DIRECT)

- **Marks → ROI outline and tracking lines**: Show connectors toggles the two lines; ROI border / lines, Line width (pt) and Connector style retain their previous formatting behavior.
- For an overview + 3-axis waterfall, the two connector ends attach to actual rendered axis/grid vertices nearest the projected upper corners of the selected X boundaries, not the invisible subplot rectangle. Endpoints recalculate on rotation, resizing and export. Small breaks protect tick labels, axis titles and curve annotations when a direct line would cross them. Under an extreme camera angle, connectors can cross each other or be partly interrupted; hide them or rotate the view if desired. When no curves are present, no direct lines are drawn. Two-dimensional ROI views keep the previous connectors.
- **Marks → Cascade / 3-axis waterfall → 3D X title gap (pt)** now defaults to 5 pt instead of 9 pt. Change it manually if needed; a saved project or preset with an explicit value retains that value.
- All scientific computations, selection/resizing controls, fixed-size exports and format choices are unchanged.
