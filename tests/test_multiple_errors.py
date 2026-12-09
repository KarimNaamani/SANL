"""
Tests B6.4 — Plusieurs erreurs dans un même document.

Le StoryTextMarkerParser doit pouvoir traiter plusieurs marqueurs
invalides présents dans un même StoryText, sans que la première
erreur empêche l'identification des suivantes.
"""

from sanl.renderer.story_text_marker_parser import (
    MarkerParseError,
    ParsedMarker,
    StoryTextMarkerParser,
)


def test_multiple_invalid_markers_are_detected_independently():
    """
    Deux marqueurs invalides doivent produire deux erreurs
    lorsqu'ils sont analysés successivement.
    """

    parser = StoryTextMarkerParser()

    text = (
        '[[FIGURE 123label="fig1" caption="Première figure"]]'
        "\r"
        '[[FIGURE 456label="fig2" caption="Deuxième figure"]]'
    )

    first = parser.find_first_with_error(text)

    assert first is not None

    first_marker, first_result = first

    assert (
        first_marker
        == '[[FIGURE 123label="fig1" caption="Première figure"]]'
    )

    assert isinstance(first_result, MarkerParseError)

    assert first_result.code == "SANL301"

    #
    # Simule le comportement du Publisher :
    # le premier marqueur est supprimé, puis le traitement continue.
    #

    remaining = text.replace(
        first_marker,
        "",
        1,
    )

    second = parser.find_first_with_error(remaining)

    assert second is not None

    second_marker, second_result = second

    assert (
        second_marker
        == '[[FIGURE 456label="fig2" caption="Deuxième figure"]]'
    )

    assert isinstance(second_result, MarkerParseError)

    assert second_result.code == "SANL301"


def test_invalid_marker_does_not_hide_following_valid_marker():
    """
    Une erreur syntaxique ne doit pas empêcher la détection
    du marqueur valide qui la suit.
    """

    parser = StoryTextMarkerParser()

    text = (
        '[[FIGURE 123label="fig1" caption="Figure invalide"]]'
        "\r"
        '[[FIGURE label="fig2" caption="Figure valide"]]'
    )

    first = parser.find_first_with_error(text)

    assert first is not None

    first_marker, first_result = first

    assert isinstance(first_result, MarkerParseError)

    assert first_result.code == "SANL301"

    #
    # Suppression du marqueur invalide.
    #

    remaining = text.replace(
        first_marker,
        "",
        1,
    )

    second = parser.find_first_with_error(remaining)

    assert second is not None

    second_marker, second_result = second

    assert (
        second_marker
        == '[[FIGURE label="fig2" caption="Figure valide"]]'
    )

    assert isinstance(second_result, ParsedMarker)

    assert second_result.tag == "FIGURE"

    assert second_result.attributes == {
        "label": "fig2",
        "caption": "Figure valide",
    }


def test_valid_markers_between_multiple_invalid_markers_are_preserved():
    """
    Plusieurs erreurs séparées par des marqueurs valides doivent
    toutes être détectées, tandis que les marqueurs valides restent
    correctement interprétables.
    """

    parser = StoryTextMarkerParser()

    text = (
        '[[FIGURE 123label="fig1" caption="Erreur 1"]]'
        "\r"
        '[[FIGURE label="fig2" caption="Figure valide"]]'
        "\r"
        '[[FIGURE 456label="fig3" caption="Erreur 2"]]'
    )

    #
    # Première erreur.
    #

    first = parser.find_first_with_error(text)

    assert first is not None

    first_marker, first_result = first

    assert isinstance(first_result, MarkerParseError)

    assert first_result.code == "SANL301"

    remaining = text.replace(
        first_marker,
        "",
        1,
    )

    #
    # Marqueur valide.
    #

    second = parser.find_first_with_error(remaining)

    assert second is not None

    second_marker, second_result = second

    assert isinstance(second_result, ParsedMarker)

    assert second_result.tag == "FIGURE"

    assert second_result.attributes == {
        "label": "fig2",
        "caption": "Figure valide",
    }

    remaining = remaining.replace(
        second_marker,
        "",
        1,
    )

    #
    # Deuxième erreur.
    #

    third = parser.find_first_with_error(remaining)

    assert third is not None

    third_marker, third_result = third

    assert (
        third_marker
        == '[[FIGURE 456label="fig3" caption="Erreur 2"]]'
    )

    assert isinstance(third_result, MarkerParseError)

    assert third_result.code == "SANL301"