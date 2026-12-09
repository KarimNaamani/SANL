# Scribus Integration

This document explains how **SANL** integrates with **Scribus** and how editorial markers are published inside StoryText objects while preserving document formatting.

## Overview

SANL was designed specifically for Scribus.

Instead of manually typing figure numbers, references or lists, the author inserts **semantic markers** inside Scribus text frames. During publication, SANL replaces these markers with the final rendered editorial text.

The Scribus layout, typography and formatting remain unchanged.

## Installation

On Windows, the SANL installer copies `sanl_publish.py` into the selected Scribus `share\\scripts` directory and installs `sanl.exe`. It records the installation directory and Scribus scripts directory in the Windows registry so the script can locate the matching executable. The per-user configuration remains in `%APPDATA%\\SANL\\sanl.toml`.

After installing, restart Scribus if it was already running.

## Workflow

The typical publication workflow is:

1. Create the page layout in Scribus.
2. Insert SANL markers inside StoryText.
3. Run the SANL publication process.
4. Export the final PDF from Scribus.

```text
Author
   │
   ▼
Scribus StoryText
   │
   ▼
SANL markers
   │
   ▼
Semantic analysis
   │
   ▼
Rendered editorial text
   │
   ▼
Final Scribus document
```

## StoryText markers

Markers are written directly inside a Scribus text frame.

Example:

```text
[[FIGURE label="transformer" caption="Transformer architecture"]]
```

After publication:

```text
Figure 1 — Transformer architecture
```

The marker disappears and is replaced by its rendered text.

## Preserved formatting

SANL preserves the surrounding Scribus formatting.

For example, if the text frame uses:

* Inter 11 pt
* Blue paragraph style
* Custom alignment

the replacement keeps the same formatting because SANL modifies only the textual content of the StoryText.

Formatting is never regenerated.

## Supported editorial elements

| Marker              | Rendered output         |
| ------------------- | ----------------------- |
| `FIGURE`            | Numbered figure         |
| `TABLE`             | Numbered table          |
| `EQUATION`          | Numbered equation       |
| `BOX`               | Numbered editorial box  |
| `REF`               | Cross-reference         |
| `LIST_OF_FIGURES`   | Generated figure list   |
| `LIST_OF_TABLES`    | Generated table list    |
| `LIST_OF_EQUATIONS` | Generated equation list |

## References

References are resolved automatically.

SANL source:

```text
See [[REF label="transformer"]].
```

Rendered text:

```text
See Figure 1.
```

If the figure number changes, every reference is updated automatically.

## Automatic lists

Lists are generated from the semantic document.

Marker:

```text
[[LIST_OF_FIGURES]]
```

Rendered output:

```text
List of Figures

1. Transformer architecture ........ 12
2. Attention overview .............. 27
```

The author never edits these lists manually.

## Diagnostics

If SANL detects an editorial error, publication continues whenever possible and diagnostics identify the problem.

Example:

```text
[[REF label="unknown"]]
```

Diagnostic:

```text
ERROR SANL101: Unknown reference: 'unknown'
```

Unknown markers are treated as errors (diagnostic `SANL309`) and stop publication. Diagnostics include:

* unique error code
* severity
* location
* human-readable message

## Numbering strategies

The rendered numbering depends on `sanl.toml`.

Global numbering:

```text
Figure 1
Figure 2
Figure 3
```

Chapter numbering:

```text
Figure 1.1
Figure 1.2
Figure 2.1
```

The Scribus document itself requires no manual renumbering.

## Best practices

* Use meaningful labels (`transformer`, `attention`, `dataset`).
* Keep labels unique across the document.
* Never type figure numbers manually.
* Generate lists automatically.
* Validate the document before final publication.

## Summary

SANL separates **content semantics** from **page layout**.

Scribus remains responsible for typography and visual design, while SANL guarantees consistent numbering, references and editorial structure throughout the publication process.
