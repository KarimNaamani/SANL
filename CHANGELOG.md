# Changelog

All notable changes to SANL are documented in this file.

The format follows the principles of **Keep a Changelog** and semantic versioning.

---

## [1.1.0] - 2026-12-04

### Added

- TOML configuration through `sanl.toml`, including per-user configuration under `%APPDATA%\\SANL\\sanl.toml`.
- Command-line interface for publishing Scribus `.sla` documents.
- Windows standalone executable (`sanl.exe`) built with PyInstaller.
- Windows installer built with Inno Setup, including Scribus script integration.
- Scribus publication script with a progress window and no extra console window.
- Support for five publication languages: French, English, German, Spanish and Italian.
- User-configurable list leader modes: `dot`, `space`, `underscore` and `none`.
- Automated CLI and non-regression editorial rendering tests.

### Changed

- Centralized semantic validation pipeline.
- Unified numbering and reference resolution.
- Improved multilingual rendering and diagnostics.
- Simplified publication workflow across the CLI and Scribus integration.
- Installer registers the SANL installation directory and Scribus scripts directory, enabling the Scribus script to locate the installed executable.
- Uninstallation removes the installed executable, integration script and registry entries while preserving the user's APPDATA configuration.

### Validated

- Automated test suite: **379 passed**.
- Python compilation and CLI version/help checks.
- Publication of the official example `.sla` document using the Windows executable.
- Explicit TOML configuration and all five language selections.
- All four list leader modes.
- Installation, publication from Scribus 1.6.5, and uninstallation on the maintainer's Windows environment.

### Removed

- Legacy `unused_checker` module.

---

## [1.0.0] - 2026

### Added

- First stable public release of SANL.
- Lexer and parser.
- Semantic analyzer.
- Automatic numbering.
- References.
- Lists of figures, tables and equations.
- Scribus StoryText renderer.

---

## [0.1.0] - 2026

### Added

- Initial prototype.
- Core SANL syntax.
- Experimental Scribus integration.
