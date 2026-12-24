# ThermoXRD Batch Renamer

Offline companion utility for matching numbered diffraction files with a separate temperature log. Requires Python 3.10+ with Tcl/Tk. Launch via its Windows icon or Linux `bash launch_renamer.sh`.

1. Choose the folder or diffraction files.
2. Select the temperature log: image filename and temperature in two columns, e.g. `001Demo.cbf 300.25`. Comment lines starting #, ! or ; are ignored.
3. Explicitly confirm the recorded unit (K or Celsius); it is a label, not a conversion.
4. Preview matches and warnings. Choose precision (Preserve keeps original decimal places).
5. Confirm and select an output parent, then confirm copies. Originals remain intact.
6. Import the copied diffraction files, not temperature_mapping.csv.

The default regexes extract leading digits from log names and trailing digits before p in pattern stems, e.g. demo_0001p.dat. Leading zeros are ignored. For numeric-only stems use `^(\d+)$`. For trailing identifiers without p use `_(\d+)$`. First capture group must be the numeric measurement ID.

Matching is by ID, never row position. Missing IDs are reported; duplicate IDs block processing. The utility copies raw bytes unchanged into a new directory, appends the chosen temperature label and creates a mapping CSV. It never renames or overwrites sources. The included examples/ directory is explicitly synthetic and useful for trying the workflow.
