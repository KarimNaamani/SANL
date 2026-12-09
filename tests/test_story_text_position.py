"""
Tests for converting logical StoryText positions
into source line and column positions.
"""

from sanl.renderer.story_text_marker_parser import (
    MarkerParseError,
    StoryTextMarkerParser,
)
from sanl.renderer.story_text_position import (
    logical_position_to_line_column,
)

from sanl.model import SourceLocation
from sanl.renderer.story_text_position import (
    location_from_logical_position,
)

def test_position_at_start():

    line, column = logical_position_to_line_column(
        "Avant la figure.",
        0,
    )

    assert line == 1
    assert column == 1


def test_position_inside_first_line():

    line, column = logical_position_to_line_column(
        "Avant la figure.",
        6,
    )

    assert line == 1
    assert column == 7


def test_position_after_paragraph_break():

    text = (
        "Avant la figure."
        "\r"
        "Figure 1"
    )

    line, column = logical_position_to_line_column(
        text,
        17,
    )

    assert line == 2
    assert column == 1


def test_position_inside_second_line():

    text = (
        "Avant la figure."
        "\r"
        "Figure 1"
    )

    line, column = logical_position_to_line_column(
        text,
        23,
    )

    assert line == 2
    assert column == 7


def test_position_at_end_of_first_line():

    text = (
        "Avant"
        "\r"
        "Après"
    )

    line, column = logical_position_to_line_column(
        text,
        5,
    )

    assert line == 1
    assert column == 6


def test_position_at_end_of_text():

    text = "Avant"

    line, column = logical_position_to_line_column(
        text,
        5,
    )

    assert line == 1
    assert column == 6


def test_rejects_negative_position():

    try:

        logical_position_to_line_column(
            "Avant",
            -1,
        )

    except ValueError:
        return

    assert False


def test_rejects_position_after_text():

    try:

        logical_position_to_line_column(
            "Avant",
            6,
        )

    except ValueError:
        return

    assert False

def test_marker_error_position_can_be_converted_to_story_text_location():

    prefix = (
        "Avant la figure."
        "\r"
        "Texte avant."
        "\r"
    )

    marker = (
        '[[FIGURE'
        '\rlabel="fig1"'
        '\rcaption="Architecture \\qTransformer"'
        '\r]]'
    )

    text = prefix + marker

    result = StoryTextMarkerParser().parse_with_error(
        marker
    )

    assert isinstance(
        result,
        MarkerParseError,
    )

    marker_position = result.position

    logical_position = (
        len(prefix)
        + marker_position
    )

    line, column = logical_position_to_line_column(
        text,
        logical_position,
    )

    assert line == 5

    expected_column = (
        text.split("\r")[4].index("\\q") + 1
    )

    assert column == expected_column

def test_creates_source_location_from_logical_position():

    text = (
        "Avant."
        "\r"
        "Deuxième ligne."
    )

    location = location_from_logical_position(
        text,
        8,
        frame="TextFrame42",
    )

    assert isinstance(
        location,
        SourceLocation,
    )

    assert location.frame == "TextFrame42"
    assert location.line == 2
    assert location.column == 2

def test_creates_source_location_with_empty_frame():

    text = "Avant."

    location = location_from_logical_position(
        text,
        3,
    )

    assert location.frame == ""
    assert location.line == 1
    assert location.column == 4