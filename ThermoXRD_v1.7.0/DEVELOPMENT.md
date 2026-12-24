# Development and AI-assisted development statement

ThermoXRD was initiated and scientifically directed by Dr. Volodymyr Levytskyi (Institute of Experimental Physics, TU Bergakademie Freiberg). He defined the research requirements and functionality, supplied experimental test data, evaluated the software, performed hands-on human testing on Windows and Linux/WSL2 Ubuntu, and provided feedback throughout development. He reported no remaining critical Windows remarks and successful WSL2 operation for v1.7.

OpenAI ChatGPT was used as an AI-assisted development tool to generate and iteratively modify Python source code, tests, documentation and supporting assets. ChatGPT is acknowledged here as a tool, not listed as a human author. The human author retains responsibility for reviewing the software, its use, outputs and scientific interpretation.

The private v1.7 regression suite passed 56 automated tests including experimental-input cases. v1.7.0 retains the scientific engine and changes public-facing examples to independently synthetic inputs. The distributed test suite is reproducible with these inputs alone; see TEST_RESULTS_v1.7.0.txt. Manual tests were reported by the author for the preceding test build, not for compiled binaries. Automated testing and user verification do not constitute independent scientific certification.

See ACKNOWLEDGMENTS.md for assistance and facilities. The original experimental data remain private.
