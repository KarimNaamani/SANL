"""
SANL - StoryText Position

Convert logical StoryText positions into line and column positions.
"""

from __future__ import annotations

from ..model import SourceLocation


def logical_position_to_line_column(
    text: str,
    position: int,
) -> tuple[int, int]:
    """
    Convert a logical text position into a 1-based line and column.

    Carriage returns (\\r) are considered line separators.

    The position is allowed to point immediately after the last
    character of the text.
    """

    if position < 0:
        raise ValueError(
            "Position cannot be negative."
        )

    if position > len(text):
        raise ValueError(
            "Position is outside the text."
        )

    line = 1
    column = 1

    for index in range(position):

        if text[index] == "\r":

            line += 1
            column = 1

        else:

            column += 1

    return line, column


def location_from_logical_position(
    text: str,
    position: int,
    frame: str = "",
) -> SourceLocation:
    """
    Create a SourceLocation from a logical StoryText position.

    The resulting line and column are 1-based.
    """

    line, column = logical_position_to_line_column(
        text,
        position,
    )

    return SourceLocation(
        frame=frame,
        line=line,
        column=column,
    )