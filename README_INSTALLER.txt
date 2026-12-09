SANL 1.1.0 — Windows installer
==============================

The Inno Setup definition is `installer/windows/SANL.iss`.

Prerequisites
-------------
- Windows build environment.
- Inno Setup 7 (the project installer has been compiled and tested with Inno Setup 7).
- `dist\\sanl.exe`, built from the current source tree.
- `Scribus\\share\\scripts\\sanl_publish.py`.

Build the executable
--------------------
From the repository root, run:

    build_windows.bat

The script builds `dist\\sanl.exe` with PyInstaller and checks its version.

Build the installer
-------------------
Open `installer/windows/SANL.iss` in Inno Setup and compile it. The generated installer is written to:

    installer\\windows\\Output\\SANL-Setup-1.1.0.exe

The installer:
- installs `sanl.exe` in the selected SANL directory;
- asks for the Scribus `share\\scripts` directory and installs `sanl_publish.py` there;
- writes `InstallLocation` and `ScribusScriptsDir` under `HKLM\\Software\\SANL`;
- does not overwrite or remove `%APPDATA%\\SANL\\sanl.toml` during uninstall;
- removes the installed SANL executable, registry values and the SANL Scribus script during uninstall.

The Scribus scripts directory must exist. If the installer cannot detect Scribus automatically, select the correct directory manually.

Release practice
----------------
Do not commit the generated `installer/windows/Output` directory to the source repository. Attach `SANL-Setup-1.1.0.exe` to the corresponding GitHub Release instead.

The executable and installer have been tested on the maintainer's Windows environment with Scribus 1.6.5. A clean-machine installation test remains recommended before public release.
