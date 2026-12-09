# Configuration

SANL accepts an optional TOML configuration file named `sanl.toml`. Configuration is used by both the text-rendering command and the Scribus publication command.

## Configuration lookup

Unless `--config` is supplied, SANL searches in this order:

1. `sanl.toml` beside the input file;
2. `sanl.toml` in the current working directory;
3. built-in defaults.

An explicitly supplied file takes precedence:

```powershell
sanl.exe publish "book.sla" --config "C:\\Users\\<user>\\AppData\\Roaming\\SANL\\sanl.toml"
```

For the Windows Scribus integration, the global per-user file is:

```text
%APPDATA%\\SANL\\sanl.toml
```

The Scribus script creates or updates this global file when the user saves manual settings. A separately selected configuration file is used for that publication only and is not modified.

## Example

```toml
[sanl]
language = "fr"
numbering_strategy = "chapter"
```

## Options

| Option | Supported values | Default |
|---|---|---|
| `language` | `fr`, `en`, `de`, `es`, `it` | `fr` |
| `numbering_strategy` | `global`, `chapter` | `global` |
List formatting is selected separately in the Scribus interface or with the `publish` command options `--list-style` (`user` or `sanl`) and `--list-leader` (`dot`, `space`, `underscore` or `none`). The list leader option is applicable with `--list-style sanl`.

## Language

The language controls generated editorial labels, list titles and diagnostics. The supported codes are:

| Code | Language |
|---|---|
| `fr` | French |
| `en` | English |
| `de` | German |
| `es` | Spanish |
| `it` | Italian |

## Numbering strategy

### Global

```toml
[sanl]
numbering_strategy = "global"
```

Numbering continues throughout the document.

### Chapter

```toml
[sanl]
numbering_strategy = "chapter"
```

Numbering restarts at each `CHAPTER` boundary.

## Validation

Unsupported values or malformed TOML configuration produce an error. SANL does not silently substitute an unsupported language or numbering strategy.
