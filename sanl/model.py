"""
SANL - Data Model

Defines the objects manipulated by the SANL engine.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
import tomllib

from .enums import NodeType, Severity


# ----------------------------------------------------------------------
# Source location
# ----------------------------------------------------------------------

@dataclass(slots=True)
class SourceLocation:
    """
    Position of an element in the source document.
    """

    frame: str = ""
    page: int = 0
    line: int = 0
    column: int = 0
    context: str = ""


# ----------------------------------------------------------------------
# SANL node
# ----------------------------------------------------------------------

@dataclass(slots=True)
class Node:
    """
    Represents a SANL element.

    ``number`` contains the current number assigned to the node.

    ``number_explicit`` indicates whether the number was explicitly
    supplied when the node was created.

    This distinction is important:

    - a node created with ``number=5`` keeps that number;
    - a node created without a number can receive an automatic number.
    """

    kind: NodeType

    attributes: dict[str, str] = field(default_factory=dict)

    number: Optional[str] = None

    target: "Node | None" = None

    location: SourceLocation = field(
        default_factory=SourceLocation
    )

    number_explicit: bool = field(
        init=False,
        default=False,
    )

    def __post_init__(self) -> None:
        """
        Remember whether the number was explicitly supplied.

        When the parser stores an explicit number in the generic
        attribute dictionary, mirror that value into ``number`` while
        keeping the original attribute intact.

        Keeping the attribute is important because marker matching
        compares the complete parsed attribute dictionary with the
        node attributes.
        """

        if self.number is None:
            self.number = self.attributes.get("number")

        self.number_explicit = self.number is not None


# ----------------------------------------------------------------------
# Reference
# ----------------------------------------------------------------------

@dataclass(slots=True)
class Reference:
    """
    Represents a cross-reference.
    """

    label: str

    node: Node | None = None

    location: SourceLocation = field(
        default_factory=SourceLocation
    )


# ----------------------------------------------------------------------
# Diagnostic
# ----------------------------------------------------------------------

@dataclass(slots=True)
class Diagnostic:
    """
    Message produced by the SANL engine.
    """

    severity: Severity

    code: str

    message: str

    location: SourceLocation = field(
        default_factory=SourceLocation
    )


# ----------------------------------------------------------------------
# Configuration
# ----------------------------------------------------------------------

@dataclass(slots=True)
class Configuration:
    """
    SANL document configuration.

    Configuration can be loaded from a TOML file using the ``sanl``
    table.

    Example:

        [sanl]
        language = "fr"
        numbering_strategy = "chapter"
    """

    language: str = "fr"

    numbering_strategy: str = "global"

    @classmethod
    def from_toml(
        cls,
        path: str | Path,
    ) -> "Configuration":
        """
        Load SANL configuration from a TOML file.
        """

        configuration_path = Path(path)

        with configuration_path.open(
            "rb"
        ) as file:
            data = tomllib.load(file)

        sanl_data = data.get(
            "sanl",
            {},
        )

        if not isinstance(
            sanl_data,
            dict,
        ):
            raise ValueError(
                "The 'sanl' TOML section must be a table."
            )

        language = sanl_data.get(
            "language",
            "fr",
        )

        numbering_strategy = sanl_data.get(
            "numbering_strategy",
            "global",
        )

        if not isinstance(language, str):
            raise ValueError(
                "SANL configuration 'language' "
                "must be a string."
            )

        if not isinstance(
            numbering_strategy,
            str,
        ):
            raise ValueError(
                "SANL configuration "
                "'numbering_strategy' must be a string."
            )

        if numbering_strategy not in {
            "global",
            "chapter",
        }:
            raise ValueError(
                "SANL configuration "
                "'numbering_strategy' must be "
                "'global' or 'chapter'."
            )

        return cls(
            language=language,
            numbering_strategy=numbering_strategy,
        )


# ----------------------------------------------------------------------
# Document
# ----------------------------------------------------------------------

@dataclass(slots=True)
class Document:
    """
    Complete SANL document.
    """

    nodes: list[Node] = field(default_factory=list)

    references: list[Reference] = field(
        default_factory=list
    )

    diagnostics: list[Diagnostic] = field(
        default_factory=list
    )

    configuration: Configuration = field(
        default_factory=Configuration
    )


# ----------------------------------------------------------------------
# List entry
# ----------------------------------------------------------------------

@dataclass(slots=True)
class ListEntry:
    """
    Entry in an automatically generated list.
    """

    element_type: NodeType

    number: int | str

    label: str

    caption: str

    target: Node

    page: Optional[str] = None