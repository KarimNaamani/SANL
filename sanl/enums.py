"""
SANL - Enumerations

Defines all types used by the SANL engine.
"""

from enum import Enum, auto


class NodeType(Enum):
    """SANL node types."""

    CHAPTER = auto()

    FIGURE = auto()
    TABLE = auto()
    EQUATION = auto()
    BOX = auto()

    REF = auto()

    LIST_OF_FIGURES = auto()
    LIST_OF_TABLES = auto()
    LIST_OF_EQUATIONS = auto()

    TEXT = auto()


class Severity(Enum):
    """Diagnostic severity level."""

    INFO = auto()
    WARNING = auto()
    ERROR = auto()