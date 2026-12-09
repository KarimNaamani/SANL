# Getting started

This guide describes the two supported ways to use SANL 1.1.0: the Windows installation with Scribus, and the command line.

## 1. Install SANL on Windows

1. Download `SANL-Setup-1.1.0.exe` from the project's GitHub Releases page.
2. Run the installer with administrator privileges.
3. Select the SANL installation directory.
4. Select the Scribus `share\\scripts` directory when prompted. The installer proposes a detected location when possible.
5. Complete installation.
6. If Scribus was open, close and restart it.

The installer places `sanl.exe` in the SANL installation directory and `sanl_publish.py` in the selected Scribus scripts directory.

## 2. Publish from Scribus

1. Open the source `.sla` document in Scribus.
2. Save the document.
3. Open the Scribus Scripts menu.
4. Select the SANL publication script.
5. Choose the publication options in the SANL window and start publication.
6. SANL creates a published `.sla` output. The source document is not overwritten.

## 3. Publish from PowerShell

```powershell
& "C:\\Program Files\\SANL\\sanl.exe" publish "C:\\Documents\\book.sla" -o "$env:TEMP\\book_published.sla"
```

To use a specific configuration:

```powershell
& "C:\\Program Files\\SANL\\sanl.exe" publish "C:\\Documents\\book.sla" --config "$env:APPDATA\\SANL\\sanl.toml" -o "$env:TEMP\\book_published.sla"
```

## 4. Configure SANL

The global per-user configuration file is:

```text
%APPDATA%\\SANL\\sanl.toml
```

Example:

```toml
[sanl]
language = "fr"
numbering_strategy = "chapter"
```

If the file does not exist, SANL uses its built-in defaults. See [configuration.md](configuration.md).

## 5. Use the command line without the installer

From a source checkout with Python 3.11 or later:

```powershell
python -m sanl.cli --version
python -m sanl.cli publish "examples\\SANL_Official_Example.sla" -o "$env:TEMP\\SANL_example_published.sla"
```

## 6. Run the tests

```powershell
python -m pytest -q
```

The project test suite is expected to complete with all tests passing.
