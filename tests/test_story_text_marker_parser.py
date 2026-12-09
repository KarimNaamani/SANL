"""
Tests for StoryTextMarkerParser.
"""

from sanl.renderer.story_text_marker_parser import (
    ParsedMarker,
    StoryTextMarkerParser,
)

from sanl.renderer.story_text_marker_parser import (
    MarkerParseError,
    StoryTextMarkerParser,
)


def test_parses_figure_marker():

    marker = (
        '[[FIGURE'
        '\rlabel="fig1"'
        '\rcaption="Architecture Transformer"'
        '\r]]'
    )

    result = StoryTextMarkerParser().parse(marker)

    assert result is not None
    assert isinstance(result, ParsedMarker)

    assert result.tag == "FIGURE"

    assert result.attributes == {
        "label": "fig1",
        "caption": "Architecture Transformer",
    }


def test_parses_figure_marker_with_reordered_attributes():

    marker = (
        '[[FIGURE'
        '\rcaption="Architecture Transformer"'
        '\rlabel="fig1"'
        '\r]]'
    )

    result = StoryTextMarkerParser().parse(marker)

    assert result is not None

    assert result.tag == "FIGURE"

    assert result.attributes == {
        "caption": "Architecture Transformer",
        "label": "fig1",
    }


def test_parses_marker_with_multiple_attributes():

    marker = (
        '[[FIGURE'
        '\rlabel="fig1"'
        '\rcaption="Architecture Transformer"'
        '\rtitle="Transformer"'
        '\r]]'
    )

    result = StoryTextMarkerParser().parse(marker)

    assert result is not None

    assert result.tag == "FIGURE"

    assert result.attributes == {
        "label": "fig1",
        "caption": "Architecture Transformer",
        "title": "Transformer",
    }


def test_parses_marker_with_newline_separators():

    marker = (
        "[[FIGURE\n"
        'label="fig1"\n'
        'caption="Architecture Transformer"\n'
        "]]"
    )

    result = StoryTextMarkerParser().parse(marker)

    assert result is not None

    assert result.tag == "FIGURE"

    assert result.attributes == {
        "label": "fig1",
        "caption": "Architecture Transformer",
    }


def test_parses_reference_marker():

    marker = (
        '[[REF'
        '\rlabel="fig1"'
        '\r]]'
    )

    result = StoryTextMarkerParser().parse(marker)

    assert result is not None

    assert result.tag == "REF"

    assert result.attributes == {
        "label": "fig1",
    }


def test_parses_table_marker():

    marker = (
        '[[TABLE'
        '\rlabel="tab1"'
        '\rcaption="Comparaison des modèles"'
        '\r]]'
    )

    result = StoryTextMarkerParser().parse(marker)

    assert result is not None

    assert result.tag == "TABLE"

    assert result.attributes == {
        "label": "tab1",
        "caption": "Comparaison des modèles",
    }


def test_parses_equation_marker():

    marker = (
        '[[EQUATION'
        '\rlabel="eq1"'
        '\rformula="E = mc²"'
        '\r]]'
    )

    result = StoryTextMarkerParser().parse(marker)

    assert result is not None

    assert result.tag == "EQUATION"

    assert result.attributes == {
        "label": "eq1",
        "formula": "E = mc²",
    }


def test_rejects_empty_marker():

    result = StoryTextMarkerParser().parse("")

    assert result is None


def test_rejects_invalid_marker():

    result = StoryTextMarkerParser().parse(
        "This is not a SANL marker"
    )

    assert result is None


def test_rejects_incomplete_marker():

    marker = (
        '[[FIGURE'
        '\rlabel="fig1"'
        '\rcaption="Architecture Transformer"'
    )

    result = StoryTextMarkerParser().parse(marker)

    assert result is None


def test_finds_first_marker():

    text = (
        "Avant "
        '[[FIGURE'
        '\rlabel="fig1"'
        '\rcaption="Architecture Transformer"'
        '\r]]'
        " après."
    )

    result = StoryTextMarkerParser().find_first(text)

    assert result is not None

    marker, parsed = result

    assert marker == (
        '[[FIGURE'
        '\rlabel="fig1"'
        '\rcaption="Architecture Transformer"'
        '\r]]'
    )

    assert parsed.tag == "FIGURE"

    assert parsed.attributes == {
        "label": "fig1",
        "caption": "Architecture Transformer",
    }


def test_finds_reordered_marker():

    text = (
        "Avant "
        '[[FIGURE'
        '\rcaption="Architecture Transformer"'
        '\rlabel="fig1"'
        '\r]]'
        " après."
    )

    result = StoryTextMarkerParser().find_first(text)

    assert result is not None

    marker, parsed = result

    assert marker == (
        '[[FIGURE'
        '\rcaption="Architecture Transformer"'
        '\rlabel="fig1"'
        '\r]]'
    )

    assert parsed.tag == "FIGURE"

    assert parsed.attributes == {
        "caption": "Architecture Transformer",
        "label": "fig1",
    }


def test_finds_first_marker_when_multiple_markers_exist():

    text = (
        '[[FIGURE'
        '\rlabel="fig1"'
        '\rcaption="Première figure"'
        '\r]]'
        " "
        '[[FIGURE'
        '\rlabel="fig2"'
        '\rcaption="Deuxième figure"'
        '\r]]'
    )

    result = StoryTextMarkerParser().find_first(text)

    assert result is not None

    marker, parsed = result

    assert marker.startswith("[[FIGURE")
    assert parsed.tag == "FIGURE"

    assert parsed.attributes == {
        "label": "fig1",
        "caption": "Première figure",
    }


def test_handles_empty_attribute_value():

    marker = (
        '[[FIGURE'
        '\rlabel="fig1"'
        '\rcaption=""'
        '\r]]'
    )

    result = StoryTextMarkerParser().parse(marker)

    assert result is not None

    assert result.attributes == {
        "label": "fig1",
        "caption": "",
    }


def test_handles_attribute_value_containing_spaces():

    marker = (
        '[[FIGURE'
        '\rlabel="fig1"'
        '\rcaption="Architecture très détaillée du Transformer"'
        '\r]]'
    )

    result = StoryTextMarkerParser().parse(marker)

    assert result is not None

    assert result.attributes["caption"] == (
        "Architecture très détaillée du Transformer"
    )


def test_parses_unicode_characters():

    marker = (
        '[[FIGURE'
        '\rlabel="fig-évolution"'
        '\rcaption="Architecture Transformer — évolution"'
        '\r]]'
    )

    result = StoryTextMarkerParser().parse(marker)

    assert result is not None

    assert result.attributes == {
        "label": "fig-évolution",
        "caption": (
            "Architecture Transformer — évolution"
        ),
    }

def test_parses_escaped_quotes():

    marker = (
        '[[FIGURE'
        '\rlabel="fig1"'
        '\rcaption="Architecture \\"Transformer\\""'
        '\r]]'
    )

    result = StoryTextMarkerParser().parse(marker)

    assert result is not None

    assert result.attributes == {
        "label": "fig1",
        "caption": 'Architecture "Transformer"',
    }


def test_parses_escaped_backslash():

    marker = (
        '[[FIGURE'
        '\rlabel="fig1"'
        '\rcaption="Architecture \\\\ Transformer"'
        '\r]]'
    )

    result = StoryTextMarkerParser().parse(marker)

    assert result is not None

    assert result.attributes == {
        "label": "fig1",
        "caption": r"Architecture \ Transformer",
    }

def test_rejects_unterminated_attribute_value():

    marker = (
        '[[FIGURE'
        '\rlabel="fig1"'
        '\rcaption="Architecture Transformer'
        '\r]]'
    )

    result = StoryTextMarkerParser().parse(marker)

    assert result is None


def test_rejects_unescaped_quote_inside_attribute_value():

    marker = (
        '[[FIGURE'
        '\rlabel="fig1"'
        '\rcaption="Architecture "Transformer""'
        '\r]]'
    )

    result = StoryTextMarkerParser().parse(marker)

    assert result is None


def test_rejects_trailing_backslash_in_attribute_value():

    marker = (
        '[[FIGURE'
        '\rlabel="fig1"'
        '\rcaption="Architecture Transformer\\"'
        '\r]]'
    )

    result = StoryTextMarkerParser().parse(marker)

    assert result is None


def test_rejects_missing_equals_sign():

    marker = (
        '[[FIGURE'
        '\rlabel "fig1"'
        '\rcaption="Architecture Transformer"'
        '\r]]'
    )

    result = StoryTextMarkerParser().parse(marker)

    assert result is None


def test_rejects_unquoted_attribute_value():

    marker = (
        '[[FIGURE'
        '\rlabel=fig1'
        '\rcaption="Architecture Transformer"'
        '\r]]'
    )

    result = StoryTextMarkerParser().parse(marker)

    assert result is None


def test_rejects_invalid_attribute_name():

    marker = (
        '[[FIGURE'
        '\r123label="fig1"'
        '\rcaption="Architecture Transformer"'
        '\r]]'
    )

    result = StoryTextMarkerParser().parse(marker)

    assert result is None


def test_rejects_missing_attribute_name():

    marker = (
        '[[FIGURE'
        '\r="fig1"'
        '\rcaption="Architecture Transformer"'
        '\r]]'
    )

    result = StoryTextMarkerParser().parse(marker)

    assert result is None


def test_accepts_empty_attribute_value():

    marker = (
        '[[FIGURE'
        '\rlabel="fig1"'
        '\rcaption=""'
        '\r]]'
    )

    result = StoryTextMarkerParser().parse(marker)

    assert result is not None

    assert result.attributes == {
        "label": "fig1",
        "caption": "",
    }


def test_accepts_escaped_quote():

    marker = (
        '[[FIGURE'
        '\rlabel="fig1"'
        '\rcaption="Architecture \\"Transformer\\""'
        '\r]]'
    )

    result = StoryTextMarkerParser().parse(marker)

    assert result is not None

    assert result.attributes == {
        "label": "fig1",
        "caption": 'Architecture "Transformer"',
    }


def test_accepts_escaped_backslash():

    marker = (
        '[[FIGURE'
        '\rlabel="fig1"'
        '\rcaption="C:\\\\SANL"'
        '\r]]'
    )

    result = StoryTextMarkerParser().parse(marker)

    assert result is not None

    assert result.attributes == {
        "label": "fig1",
        "caption": r"C:\SANL",
    }

def test_reports_invalid_attribute_name():

    marker = (
        '[[FIGURE'
        '\r123label="fig1"'
        '\rcaption="Architecture Transformer"'
        '\r]]'
    )

    result = StoryTextMarkerParser().parse_with_error(marker)

    assert isinstance(result, MarkerParseError)

    assert result.code == "SANL301"

    assert result.position >= 0


def test_reports_missing_equals_sign():

    marker = (
        '[[FIGURE'
        '\rlabel "fig1"'
        '\rcaption="Architecture Transformer"'
        '\r]]'
    )

    result = StoryTextMarkerParser().parse_with_error(marker)

    assert isinstance(result, MarkerParseError)

    assert result.code == "SANL302"


def test_reports_unquoted_attribute_value():

    marker = (
        '[[FIGURE'
        '\rlabel=fig1'
        '\rcaption="Architecture Transformer"'
        '\r]]'
    )

    result = StoryTextMarkerParser().parse_with_error(marker)

    assert isinstance(result, MarkerParseError)

    assert result.code == "SANL303"


def test_reports_unterminated_attribute_value():

    marker = (
        '[[FIGURE'
        '\rlabel="fig1"'
        '\rcaption="Architecture Transformer'
        '\r]]'
    )

    result = StoryTextMarkerParser().parse_with_error(marker)

    assert isinstance(result, MarkerParseError)

    assert result.code == "SANL304"


def test_reports_invalid_escape_sequence():

    marker = (
        '[[FIGURE'
        '\rlabel="fig1"'
        '\rcaption="Architecture \\q"'
        '\r]]'
    )

    result = StoryTextMarkerParser().parse_with_error(marker)

    assert isinstance(result, MarkerParseError)

    assert result.code == "SANL305"


def test_reports_missing_attribute_name():

    marker = (
        '[[FIGURE'
        '\r="fig1"'
        '\rcaption="Architecture Transformer"'
        '\r]]'
    )

    result = StoryTextMarkerParser().parse_with_error(marker)

    assert isinstance(result, MarkerParseError)

    assert result.code == "SANL306"

def test_find_first_with_error_reports_invalid_marker():

    text = (
        "Avant."
        "\r"
        '[[FIGURE\r123label="fig1"\r'
        'caption="Architecture Transformer"\r]]'
        "\r"
        "Après."
    )

    result = StoryTextMarkerParser().find_first_with_error(
        text
    )

    assert result is not None

    marker, error = result

    assert marker.startswith("[[FIGURE")
    assert isinstance(
        error,
        MarkerParseError,
    )

    assert error.code == "SANL301"

def test_find_first_with_error_returns_parsed_marker():

    text = (
        "Avant."
        "\r"
        '[[FIGURE\rlabel="fig1"\r'
        'caption="Architecture Transformer"\r]]'
        "\r"
        "Après."
    )

    result = StoryTextMarkerParser().find_first_with_error(
        text
    )

    assert result is not None

    marker, parsed = result

    assert isinstance(
        parsed,
        ParsedMarker,
    )

    assert parsed.tag == "FIGURE"

    assert parsed.attributes == {
        "label": "fig1",
        "caption": "Architecture Transformer",
    }

def test_list_marker_with_underscore_tag_is_parsed():
    marker = "[[LIST_OF_FIGURES]]"

    result = StoryTextMarkerParser().parse(marker)

    assert result is not None
    assert result.tag == "LIST_OF_FIGURES"
    assert result.attributes == {}


def test_find_first_with_error_recognizes_list_marker():
    result = StoryTextMarkerParser().find_first_with_error(
        "Avant [[LIST_OF_TABLES]] après"
    )

    assert result is not None

    marker, parsed = result

    assert marker == "[[LIST_OF_TABLES]]"
    assert parsed.tag == "LIST_OF_TABLES"
    assert parsed.attributes == {}
