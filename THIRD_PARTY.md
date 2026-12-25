# Dependencies and redistribution notes

ThermoXRD uses Python with Tcl/Tk, NumPy, Matplotlib and Pillow; the optional local binary build uses PyInstaller and its transitive dependencies. These components are installed separately by the provided scripts; they are not copied into the source distribution. Each retains its own software license and notices, which are independent of ThermoXRD's MIT license. The Matplotlib renderer may use installed fonts or its distributed fallback fonts. No proprietary font is included in ThermoXRD.

If distributing a prebuilt executable in a future release, review the actual bundled dependency and font licenses and retain the applicable notices and terms. A local build script is provided; this source package does not purport to certify the license compliance of arbitrary future binary builds.
