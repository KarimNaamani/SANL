"""
SANL - Tokens

Defines the tokens produced by the Lexer.
"""

from dataclasses import dataclass, field
from enum import Enum, auto


class TokenType(Enum):
    """Token types recognized by the Lexer."""

    TEXT = auto()

    CHAPTER = auto()
    FIGURE = auto()
    TABLE = auto()
    EQUATION = auto()
    BOX = auto()

    REF = auto()

    LIST_OF_FIGURES = auto()
    LIST_OF_TABLES = auto()
    LIST_OF_EQUATIONS = auto()

    EOF = auto()


@dataclass(slots=True)
class Token:
    """Token produced by the Lexer."""

    kind: TokenType

    value: str = ""

    attributes: dict[str, str] = field(default_factory=dict)