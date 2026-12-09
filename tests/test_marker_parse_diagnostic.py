"""
Tests for converting marker parsing errors into SANL diagnostics.
"""

from sanl.diagnostics.factory import DiagnosticFactory
from sanl.model import SourceLocation
from sanl.renderer.story_text_marker_parser import MarkerParseError
from sanl.renderer.story_text_position import (
    logical_position_to_line_column,
)


def empty_location():
    return SourceLocation()


def test_invalid_attribute_name_in_french():
    error = MarkerParseError(
        code="SANL301",
        message="Invalid attribute name.",
        position=12,
    )

    diagnostic = DiagnosticFactory.marker_parse_error(
        error,
        empty_location(),
        language="fr",
    )

    assert diagnostic.code == "SANL301"
    assert diagnostic.message == "Nom d'attribut invalide."


def test_invalid_attribute_name_in_english():
    error = MarkerParseError(
        code="SANL301",
        message="Invalid attribute name.",
        position=12,
    )

    diagnostic = DiagnosticFactory.marker_parse_error(
        error,
        empty_location(),
        language="en",
    )

    assert diagnostic.code == "SANL301"
    assert diagnostic.message == "Invalid attribute name."


def test_missing_equals_sign_in_french():
    error = MarkerParseError(
        code="SANL302",
        message='Missing "=" after attribute "label".',
        position=18,
        attribute_name="label",
    )

    diagnostic = DiagnosticFactory.marker_parse_error(
        error,
        empty_location(),
        language="fr",
    )

    assert diagnostic.code == "SANL302"
    assert (
        diagnostic.message
        == 'Il manque "=" après l\'attribut "label".'
    )


def test_missing_equals_sign_in_english():
    error = MarkerParseError(
        code="SANL302",
        message='Missing "=" after attribute "label".',
        position=18,
        attribute_name="label",
    )

    diagnostic = DiagnosticFactory.marker_parse_error(
        error,
        empty_location(),
        language="en",
    )

    assert diagnostic.code == "SANL302"
    assert (
        diagnostic.message
        == 'Missing "=" after attribute "label".'
    )


def test_unquoted_value_in_french():
    error = MarkerParseError(
        code="SANL303",
        message='Attribute "label" must have a quoted value.',
        position=14,
        attribute_name="label",
    )

    diagnostic = DiagnosticFactory.marker_parse_error(
        error,
        empty_location(),
        language="fr",
    )

    assert diagnostic.code == "SANL303"
    assert (
        diagnostic.message
        == 'L\'attribut "label" doit avoir une valeur entre guillemets.'
    )


def test_unquoted_value_in_english():
    error = MarkerParseError(
        code="SANL303",
        message='Attribute "label" must have a quoted value.',
        position=14,
        attribute_name="label",
    )

    diagnostic = DiagnosticFactory.marker_parse_error(
        error,
        empty_location(),
        language="en",
    )

    assert diagnostic.code == "SANL303"
    assert (
        diagnostic.message
        == 'Attribute "label" must have a quoted value.'
    )


def test_unterminated_value_in_french():
    error = MarkerParseError(
        code="SANL304",
        message='Unterminated value for attribute "caption".',
        position=27,
        attribute_name="caption",
    )

    diagnostic = DiagnosticFactory.marker_parse_error(
        error,
        empty_location(),
        language="fr",
    )

    assert diagnostic.code == "SANL304"
    assert (
        diagnostic.message
        == 'Valeur non terminée pour l\'attribut "caption".'
    )


def test_unterminated_value_in_english():
    error = MarkerParseError(
        code="SANL304",
        message='Unterminated value for attribute "caption".',
        position=27,
        attribute_name="caption",
    )

    diagnostic = DiagnosticFactory.marker_parse_error(
        error,
        empty_location(),
        language="en",
    )

    assert diagnostic.code == "SANL304"
    assert (
        diagnostic.message
        == 'Unterminated value for attribute "caption".'
    )


def test_invalid_escape_in_french():
    error = MarkerParseError(
        code="SANL305",
        message='Invalid escape sequence "\\q".',
        position=31,
        attribute_name="caption",
        escape="q",
    )

    diagnostic = DiagnosticFactory.marker_parse_error(
        error,
        empty_location(),
        language="fr",
    )

    assert diagnostic.code == "SANL305"
    assert (
        diagnostic.message
        == 'Séquence d\'échappement invalide "\\q".'
    )


def test_invalid_escape_in_english():
    error = MarkerParseError(
        code="SANL305",
        message='Invalid escape sequence "\\q".',
        position=31,
        attribute_name="caption",
        escape="q",
    )

    diagnostic = DiagnosticFactory.marker_parse_error(
        error,
        empty_location(),
        language="en",
    )

    assert diagnostic.code == "SANL305"
    assert (
        diagnostic.message
        == 'Invalid escape sequence "\\q".'
    )


def test_missing_attribute_name_in_french():
    error = MarkerParseError(
        code="SANL306",
        message="Missing attribute name.",
        position=9,
    )

    diagnostic = DiagnosticFactory.marker_parse_error(
        error,
        empty_location(),
        language="fr",
    )

    assert diagnostic.code == "SANL306"
    assert diagnostic.message == "Nom d'attribut manquant."


def test_missing_attribute_name_in_english():
    error = MarkerParseError(
        code="SANL306",
        message="Missing attribute name.",
        position=9,
    )

    diagnostic = DiagnosticFactory.marker_parse_error(
        error,
        empty_location(),
        language="en",
    )

    assert diagnostic.code == "SANL306"
    assert diagnostic.message == "Missing attribute name."


def test_empty_marker_in_french():
    error = MarkerParseError(
        code="SANL307",
        message="Empty SANL marker.",
        position=0,
    )

    diagnostic = DiagnosticFactory.marker_parse_error(
        error,
        empty_location(),
        language="fr",
    )

    assert diagnostic.code == "SANL307"
    assert diagnostic.message == "Marqueur SANL vide."


def test_empty_marker_in_english():
    error = MarkerParseError(
        code="SANL307",
        message="Empty SANL marker.",
        position=0,
    )

    diagnostic = DiagnosticFactory.marker_parse_error(
        error,
        empty_location(),
        language="en",
    )

    assert diagnostic.code == "SANL307"
    assert diagnostic.message == "Empty SANL marker."


def test_invalid_marker_in_french():
    error = MarkerParseError(
        code="SANL308",
        message="Invalid or unterminated SANL marker.",
        position=0,
    )

    diagnostic = DiagnosticFactory.marker_parse_error(
        error,
        empty_location(),
        language="fr",
    )

    assert diagnostic.code == "SANL308"
    assert diagnostic.message == "Marqueur SANL invalide ou non terminé."


def test_invalid_marker_in_english():
    error = MarkerParseError(
        code="SANL308",
        message="Invalid or unterminated SANL marker.",
        position=0,
    )

    diagnostic = DiagnosticFactory.marker_parse_error(
        error,
        empty_location(),
        language="en",
    )

    assert diagnostic.code == "SANL308"
    assert diagnostic.message == "Invalid or unterminated SANL marker."


def test_creates_marker_diagnostic_with_source_location():
    error = MarkerParseError(
        code="SANL305",
        message='Invalid escape sequence "\\q".',
        position=31,
        escape="q",
    )

    location = SourceLocation(
        frame="TextFrame42",
        line=17,
        column=23,
    )

    diagnostic = DiagnosticFactory.marker_parse_error(
        error,
        location,
        language="en",
    )

    assert diagnostic.code == "SANL305"
    assert diagnostic.message == (
        'Invalid escape sequence "\\q".'
    )
    assert diagnostic.location is location
    assert diagnostic.location.frame == "TextFrame42"
    assert diagnostic.location.line == 17
    assert diagnostic.location.column == 23


def test_creates_marker_diagnostic_from_logical_position():
    text = (
        "Avant la figure."
        "\r"
        "Texte avant le marqueur."
        "\r"
        "[[FIGURE"
    )

    position = text.index("[[FIGURE")

    line, column = logical_position_to_line_column(
        text,
        position,
    )

    location = SourceLocation(
        frame="TextFrame42",
        line=line,
        column=column,
    )

    error = MarkerParseError(
        code="SANL301",
        message="Invalid attribute name.",
        position=position,
    )

    diagnostic = DiagnosticFactory.marker_parse_error(
        error,
        location,
        language="en",
    )

    assert diagnostic.code == "SANL301"
    assert diagnostic.message == "Invalid attribute name."
    assert diagnostic.location.frame == "TextFrame42"
    assert diagnostic.location.line == 3
    assert diagnostic.location.column == 1