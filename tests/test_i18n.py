"""
Tests for SANL internationalization.
"""

import pytest

from sanl.enums import NodeType
from sanl.i18n.keys import TranslationKey
from sanl.i18n.translator import Translator


def test_default_language_is_french():
    translator = Translator()

    assert translator.get(
        TranslationKey.FIGURE
    ) == "Figure"

    assert translator.get(
        TranslationKey.TABLE
    ) == "Tableau"

    assert translator.get(
        TranslationKey.EQUATION
    ) == "Équation"


def test_french_translations():
    translator = Translator("fr")

    assert translator.get(
        TranslationKey.FIGURE
    ) == "Figure"

    assert translator.get(
        TranslationKey.TABLE
    ) == "Tableau"

    assert translator.get(
        TranslationKey.EQUATION
    ) == "Équation"

    assert translator.get(
        TranslationKey.BOX
    ) == "Encadré"


def test_english_translations():
    translator = Translator("en")

    assert translator.get(
        TranslationKey.FIGURE
    ) == "Figure"

    assert translator.get(
        TranslationKey.TABLE
    ) == "Table"

    assert translator.get(
        TranslationKey.EQUATION
    ) == "Equation"

    assert translator.get(
        TranslationKey.BOX
    ) == "Box"


def test_french_list_translations():
    translator = Translator("fr")

    assert translator.get(
        TranslationKey.LIST_OF_FIGURES
    ) == "Liste des figures"

    assert translator.get(
        TranslationKey.LIST_OF_TABLES
    ) == "Liste des tableaux"

    assert translator.get(
        TranslationKey.LIST_OF_EQUATIONS
    ) == "Liste des équations"


def test_english_list_translations():
    translator = Translator("en")

    assert translator.get(
        TranslationKey.LIST_OF_FIGURES
    ) == "List of Figures"

    assert translator.get(
        TranslationKey.LIST_OF_TABLES
    ) == "List of Tables"

    assert translator.get(
        TranslationKey.LIST_OF_EQUATIONS
    ) == "List of Equations"


def test_french_element_names():
    translator = Translator("fr")

    assert translator.element_name(
        NodeType.FIGURE
    ) == "Figure"

    assert translator.element_name(
        NodeType.TABLE
    ) == "Tableau"

    assert translator.element_name(
        NodeType.EQUATION
    ) == "Équation"

    assert translator.element_name(
        NodeType.BOX
    ) == "Encadré"


def test_english_element_names():
    translator = Translator("en")

    assert translator.element_name(
        NodeType.FIGURE
    ) == "Figure"

    assert translator.element_name(
        NodeType.TABLE
    ) == "Table"

    assert translator.element_name(
        NodeType.EQUATION
    ) == "Equation"

    assert translator.element_name(
        NodeType.BOX
    ) == "Box"


def test_unknown_language_is_rejected():
    with pytest.raises(
        ValueError,
        match="Unsupported language",
    ):
        Translator("xx")

@pytest.mark.parametrize("language", ["fr", "en", "de", "es", "it"])
def test_supported_languages_are_accepted(language):
    assert Translator(language).language == language
