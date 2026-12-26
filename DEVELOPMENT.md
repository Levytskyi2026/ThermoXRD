# Development and AI-assisted development statement

ThermoXRD was initiated and scientifically directed by Dr. Volodymyr Levytskyi (Institute of Experimental Physics, TU Bergakademie Freiberg). He defined the research requirements and functionality, supplied experimental test data, evaluated the software, performed hands-on human testing on Windows and Linux/WSL2 Ubuntu, and provided feedback throughout development. He reported no remaining critical Windows remarks and successful WSL2 operation for v1.7.

OpenAI ChatGPT was used as an AI-assisted development tool to generate and iteratively modify Python source code, tests, documentation and supporting assets. ChatGPT is acknowledged here as a tool, not listed as a human author. The human author retains responsibility for reviewing the software, its use, outputs and scientific interpretation.

The private v1.7 regression suite passed 56 automated tests including experimental-input cases. v1.7.0 retains the scientific engine and changes public-facing examples to independently synthetic inputs. The distributed test suite is reproducible with these inputs alone; see TEST_RESULTS_v1.7.0.txt. Manual tests were reported by the author for v1.7 and v1.8.1, not specifically for compiled binaries. Automated testing and user verification do not constitute independent scientific certification.

See ACKNOWLEDGMENTS.md for assistance and facilities. The original experimental data remain private.

The focused ThermoXRD v1.8.1 build retains the publicly released temperature visualization engine with new sorting and renamer functionality. VarXRD is derived from the same project but has independent release identity and broader series modes. On 25 December 2026, Dr. Volodymyr Levytskyi confirmed successful hands-on operation of ThermoXRD v1.8.1 on both Windows and WSL2 Ubuntu. All 67 automated tests passed. Only documentation and packaging were finalized after this confirmation; application code was not modified.

After the above author test, a WSL export issue was reported for VarXRD v1.0.1; Windows worked correctly. ThermoXRD v1.8.2 uses an explicit export-format selector before the save dialog instead of a fixed PNG default. The patch has automated regression coverage; the author approved the corrective release on 25 December 2026.


On 26 December 2026 the author confirmed successful hands-on operation of ThermoXRD 1.8.3 on Windows and WSL2 Ubuntu. All 100 automated tests passed for the approved candidate. Current release changes are limited to release identifiers, documentation, synthetic illustrations and packaging; the approved core is unchanged. No independent native executable compilation was performed.
