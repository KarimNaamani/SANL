<p align="center">
  <img src="./assets/sanl-logo.png" alt="SANL Logo" width="600">
</p>

<h1 align="center">SANL — Scribus Auto Numbering Language</h1>

<p align="center">
  Editorial numbering and reference engine for Scribus documents.
</p>

---

SANL is a Python-based editorial numbering and reference engine for Scribus documents. It analyses semantic markers embedded in Scribus StoryText and publishes a new `.sla` document with numbered figures, tables, equations and boxes, resolved cross-references, and generated lists.

## Main features

- Automatic numbering of figures, tables, equations and editorial boxes.
- Cross-reference resolution.
- Generated lists of figures, tables and equations.
- Global or chapter-based numbering.
- Five publication languages: French, English, German, Spanish and Italian.
- Scribus `.sla` publication through the command line or the integrated Scribus script.
- Optional TOML configuration.
- Diagnostics with severity, code and source location.

## Windows installation

For end users, use the Windows installer provided in the project's GitHub Releases page.

The installer:
- installs `sanl.exe`;
- installs the SANL publication script into the selected Scribus `share\\scripts` directory;
- records the installation paths for the Scribus integration;
- leaves the per-user configuration in `%APPDATA%\\SANL\\sanl.toml` untouched when uninstalling.

After installation, restart Scribus if it was open during setup. The SANL command is then available from the Scribus Scripts menu.

## Command line

The Windows executable supports two commands.

Publish a Scribus document:

```powershell
sanl.exe publish "C:\\path\\document.sla" -o "C:\\path\\document_published.sla"
```

Render a standalone SANL text source:

```powershell
sanl.exe render "C:\\path\\document.sanl" -o "C:\\path\\document.txt"
```

Display the available options:

```powershell
sanl.exe --help
sanl.exe publish --help
```

The `publish` command also supports `--config`, `--list-style` (`user` or `sanl`) and `--list-leader` (`dot`, `space`, `underscore` or `none`). The list leader option is applicable with `--list-style sanl`.

## Configuration

SANL reads an optional `sanl.toml` file. For a publication, the lookup order is:

1. the file explicitly supplied with `--config`;
2. `sanl.toml` beside the input document;
3. `sanl.toml` in the current working directory;
4. built-in defaults.

Example:

```toml
[sanl]
language = "fr"
numbering_strategy = "chapter"
```

Supported language codes: `fr`, `en`, `de`, `es`, `it`.

See [Configuration](docs/configuration.md) for all details.

## Development and tests

SANL requires Python 3.11 or later. From the repository root:

```powershell
python -m sanl.cli --version
python -m sanl.cli --help
python -m pytest -q
```

No `pip install .` step is required by the current source tree. The command-line entry point can be run directly from the repository with `python -m sanl.cli`.

To rebuild the Windows executable, run `build_windows.bat` from the repository root on a Windows machine with Python installed. The build uses PyInstaller.

## Repository layout

```text
sanl/                       SANL engine and CLI
tests/                      Automated test suite
docs/                       User and technical documentation
examples/                   Sample Scribus document
Scribus/share/scripts/      Scribus integration script
dist/sanl.exe               Windows executable used by the installer
installer/windows/          Inno Setup installer definition
```

## License

MIT. See [LICENSE](LICENSE).
