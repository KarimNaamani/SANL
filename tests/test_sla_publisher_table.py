"""
Tests for TABLE publication in Scribus SLA files.

TABLE markers must be rendered correctly by the SLA publisher.
The tests use a real Scribus SLA file as a source and replace the
StoryText content with the SANL markers required by each test.
"""

from pathlib import Path
from xml.etree import ElementTree as ET

import pytest

from sanl.lexer import Lexer
from sanl.parser import Parser
from sanl.renderer.sla_publisher import SLAPublisher
from sanl.semantic.analyzer import SemanticAnalyzer


TEST_DATA_DIR = Path(__file__).parent / "data"

SOURCE = TEST_DATA_DIR / "Test SANL.sla"


def analyze(text: str):
    """Analyze SANL text and return the resulting document."""

    document = Parser().parse(
        Lexer().tokenize(text)
    )

    SemanticAnalyzer().analyze(document)

    return document


def create_test_sla(
    destination: Path,
    story_text: str,
):
    """
    Create a temporary SLA file containing the supplied StoryText.

    The real Scribus source file is used as the XML base so that the
    publisher is tested against an actual SLA structure.
    """

    tree = ET.parse(SOURCE)
    root = tree.getroot()

    story_text_element = next(
        root.iter("StoryText"),
        None,
    )

    if story_text_element is None:
        raise ValueError(
            "The test SLA does not contain a StoryText element"
        )

    for child in list(story_text_element):
        story_text_element.remove(child)

    ET.SubElement(
        story_text_element,
        "DefaultStyle",
    )

    for line in story_text.splitlines():

        value = line.strip()

        if not value:
            continue

        ET.SubElement(
            story_text_element,
            "ITEXT",
            CH=value,
        )

        ET.SubElement(
            story_text_element,
            "para",
        )

    ET.SubElement(
        story_text_element,
        "trail",
    )

    tree.write(
        destination,
        encoding="UTF-8",
        xml_declaration=True,
    )


def publish(
    tmp_path: Path,
    text: str,
):
    """
    Create and publish a real temporary SLA test file.
    """

    source = tmp_path / "table_source.sla"
    destination = tmp_path / "table_published.sla"

    create_test_sla(
        source,
        text,
    )

    document = analyze(text)

    publisher = SLAPublisher()

    result = publisher.publish(
        source,
        destination,
        document,
    )

    return document, result


def read_story_text(path: Path) -> str:
    """Read all ITEXT content from every StoryText in an SLA file."""

    tree = ET.parse(path)
    root = tree.getroot()

    parts = []

    for story_text in root.iter("StoryText"):

        for element in story_text.iter("ITEXT"):

            parts.append(
                element.get("CH", "")
            )

    return "".join(parts)


def test_valid_table_is_published(tmp_path):
    """A valid TABLE marker is replaced during publication."""

    text = """
    [[TABLE
    label="tab1"
    caption="Performances"
    ]]
    """

    document, destination = publish(
        tmp_path,
        text,
    )

    assert document.diagnostics == []

    published_text = read_story_text(destination)

    assert "[[TABLE" not in published_text
    assert "Tableau 1 — Performances" in published_text


def test_table_marker_is_removed_from_published_sla(tmp_path):
    """
    A TABLE marker must not remain in the published SLA.
    """

    text = """
    Avant le tableau.

    [[TABLE
    label="tab1"
    caption="Performances"
    ]]

    Après le tableau.
    """

    document, destination = publish(
        tmp_path,
        text,
    )

    assert document.diagnostics == []

    published_text = read_story_text(destination)

    assert "[[TABLE" not in published_text
    assert 'label="tab1"' not in published_text
    assert 'caption="Performances"' not in published_text

    assert "Avant le tableau." in published_text
    assert "Après le tableau." in published_text


def test_multiple_tables_are_published_sequentially(tmp_path):
    """
    Multiple TABLE markers receive sequential publication numbers.
    """

    text = """
    [[TABLE
    label="tab1"
    caption="Performances"
    ]]

    [[TABLE
    label="tab2"
    caption="Coûts"
    ]]
    """

    document, destination = publish(
        tmp_path,
        text,
    )

    assert document.diagnostics == []

    published_text = read_story_text(destination)

    assert "Tableau 1 — Performances" in published_text
    assert "Tableau 2 — Coûts" in published_text

    assert "[[TABLE" not in published_text


def test_table_can_be_published_between_text(tmp_path):
    """
    Text surrounding a TABLE marker is preserved after publication.
    """

    text = """
    Avant le tableau.

    [[TABLE
    label="tab1"
    caption="Résultats"
    ]]

    Après le tableau.
    """

    document, destination = publish(
        tmp_path,
        text,
    )

    assert document.diagnostics == []

    published_text = read_story_text(destination)

    assert "Avant le tableau." in published_text
    assert "Tableau 1 — Résultats" in published_text
    assert "Après le tableau." in published_text


def test_invalid_table_prevents_publication(tmp_path):
    """
    A document containing an invalid TABLE cannot be published.
    """

    text = """
    [[TABLE
    caption="Tableau invalide"
    ]]
    """

    source = tmp_path / "table_source.sla"
    destination = tmp_path / "table_published.sla"

    create_test_sla(
        source,
        text,
    )

    document = analyze(text)

    publisher = SLAPublisher()

    with pytest.raises(
        ValueError,
        match="Cannot publish document containing 1 error diagnostic",
    ):
        publisher.publish(
            source,
            destination,
            document,
        )

    assert not destination.exists()


def test_invalid_table_prevents_following_table_publication(tmp_path):
    """
    An invalid TABLE prevents publication of the complete document,
    including following valid TABLE nodes.
    """

    text = """
    [[TABLE
    caption="Tableau invalide"
    ]]

    [[TABLE
    label="tab2"
    caption="Tableau valide"
    ]]
    """

    source = tmp_path / "table_source.sla"
    destination = tmp_path / "table_published.sla"

    create_test_sla(
        source,
        text,
    )

    document = analyze(text)

    publisher = SLAPublisher()

    with pytest.raises(
        ValueError,
        match="Cannot publish document containing 1 error diagnostic",
    ):
        publisher.publish(
            source,
            destination,
            document,
        )

    assert any(
        diagnostic.code == "SANL003"
        for diagnostic in document.diagnostics
    )

    assert not destination.exists()


def test_explicit_table_number_is_preserved_during_publication(
    tmp_path,
):
    """
    An explicitly supplied TABLE number is preserved during publication.
    """

    text = """
    [[TABLE
    label="tab5"
    caption="Tableau explicite"
    number="5"
    ]]
    """

    document, destination = publish(
        tmp_path,
        text,
    )

    assert document.diagnostics == []

    published_text = read_story_text(destination)

    assert "Tableau 5 — Tableau explicite" in published_text
    assert "Tableau 1 — Tableau explicite" not in published_text


def test_explicit_table_number_does_not_change_following_number(
    tmp_path,
):
    """
    An explicit TABLE number does not consume an automatic numbering
    slot for following TABLE nodes.
    """

    text = """
    [[TABLE
    label="tab5"
    caption="Tableau explicite"
    number="5"
    ]]

    [[TABLE
    label="tab2"
    caption="Tableau automatique"
    ]]
    """

    document, destination = publish(
        tmp_path,
        text,
    )

    assert document.diagnostics == []

    published_text = read_story_text(destination)

    assert "Tableau 5 — Tableau explicite" in published_text
    assert "Tableau 1 — Tableau automatique" in published_text
    assert "Tableau 2 — Tableau automatique" not in published_text

def test_table_chapter_numbering_is_published(tmp_path):
    text = """
    [[CHAPTER
    label="chapter1"
    title="Premier chapitre"
    ]]

    [[TABLE
    label="tab1"
    caption="Premier tableau"
    ]]

    [[CHAPTER
    label="chapter2"
    title="Deuxième chapitre"
    ]]

    [[TABLE
    label="tab2"
    caption="Deuxième tableau"
    ]]
    """

    document = analyze(text)
    document.configuration.numbering_strategy = "chapter"
    from sanl.semantic.numbering import Numbering
    Numbering().process(document)

    source = tmp_path / "table_source.sla"
    destination = tmp_path / "table_published.sla"

    story_text = """
    [[TABLE
    label="tab1"
    caption="Premier tableau"
    ]]

    [[TABLE
    label="tab2"
    caption="Deuxième tableau"
    ]]
    """
    create_test_sla(source, story_text)

    SLAPublisher().publish(
        source,
        destination,
        document,
    )

    published_text = read_story_text(destination)

    assert "Tableau 1.1 — Premier tableau" in published_text
    assert "Tableau 2.1 — Deuxième tableau" in published_text
