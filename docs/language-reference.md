# Language Reference

This document describes the editorial markers supported by **SANL** (Scribus Auto Numbering Language) 1.1.0. The primary publication workflow parses markers embedded in Scribus `.sla` StoryText. The CLI also provides a text-rendering command for standalone SANL source files.

All SANL markers use the same general syntax:

```text
[[TAG attribute="value"]]
```

Attributes are case-sensitive and values must be enclosed in double quotes.

---

# FIGURE

Creates a numbered figure.

## Syntax

```text
[[FIGURE label="transformer" caption="Transformer architecture"]]
```

## Attributes

| Attribute | Required | Description       |
|-----------|----------|-------------------|
| `label`   | Yes      | Unique identifier |
| `caption` | Yes      | Figure caption    |

## Output

```text
Figure 1 — Transformer architecture
```

---

# TABLE

Creates a numbered table.

## Syntax

```text
[[TABLE label="models" caption="Model comparison"]]
```

## Output

```text
Table 1 — Model comparison
```

---

# EQUATION

Creates a numbered equation.

## Syntax

```text
[[EQUATION label="attention" caption="Scaled Dot-Product Attention"]]
```

## Output

```text
Equation 1 — Scaled Dot-Product Attention
```

---

# BOX

Creates a numbered editorial box.

## Syntax

```text
[[BOX label="history" caption="Historical note"]]
```

## Output

```text
Box 1 — Historical note
```

---

# REF

References another numbered element.

## Syntax

```text
[[REF label="transformer"]]
```

The referenced element may be a figure, table, equation or box.

## Output

```text
Figure 1
```

References are automatically updated after renumbering.

---

# LIST_OF_FIGURES

Generates the complete list of figures.

## Syntax

```text
[[LIST_OF_FIGURES]]
```

## Output

```text
List of Figures

1. Transformer architecture ........ 12
2. Attention overview .............. 27
```

---

# LIST_OF_TABLES

Generates the complete list of tables.

```text
[[LIST_OF_TABLES]]
```

---

# LIST_OF_EQUATIONS

Generates the complete list of equations.

```text
[[LIST_OF_EQUATIONS]]
```

---

# CHAPTER

Defines a chapter boundary.

## Syntax

```text
[[CHAPTER title="Large Language Models"]]
```

This marker is primarily used when the numbering strategy is set to `chapter`.

---

# Escaping characters

Double quotes inside attribute values must be escaped.

Example:

```text
[[FIGURE
    label="quote"
    caption="The model said \"Hello\""
]]
```

Backslashes are escaped with `\\`.

---

# Numbering

SANL supports two numbering strategies.

## Global numbering

```toml
[sanl]
numbering_strategy = "global"
```

Output:

```text
Figure 1
Figure 2
Figure 3
```

## Chapter numbering

```toml
[sanl]
numbering_strategy = "chapter"
```

Output:

```text
Figure 1.1
Figure 1.2
Figure 2.1
```

---

# Complete example

## SANL source

```text
[[CHAPTER title="Transformers"]]

[[FIGURE
    label="transformer"
    caption="Transformer architecture"
]]

See [[REF label="transformer"]].

[[LIST_OF_FIGURES]]
```

## Rendered document

```text
Transformers

Figure 1 — Transformer architecture

See Figure 1.

List of Figures

1. Transformer architecture
```

---

# Validation rules

A valid SANL document should respect the following rules:

- Every `label` must be unique.
- Every `REF` must target an existing label.
- Figure, table, equation and box labels share the same namespace.
- Unknown SANL markers in Scribus StoryText are reported as semantic errors (diagnostic SANL309); publication is stopped so that the author can correct the marker.
- Invalid markers produce semantic diagnostics during analysis.