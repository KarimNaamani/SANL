"""
Tests for BOX publication in Scribus SLA files.

BOX markers must be rendered correctly by the SLA publisher.
The tests use a real Scribus SLA file as a source and replace the
StoryText content with the SANL markers required by each test.
"""

from pathlib import Path
from xml.etree import ElementTree as ET

import pytest

from sanl.lexer import Lexer
from sanl.model import Configuration
from sanl.parser import Parser
from sanl.renderer.sla_publisher import SLAPublisher
from sanl.semantic.analyzer import SemanticAnalyzer


TEST_DATA_DIR = Path(__file__).parent / "data"

SOURCE = TEST_DATA_DIR / "Test SANL.sla"


def analyze(
    text: str,
    language: str = "fr",
    numbering_strategy: str = "global",
):
    """Analyze SANL text and return the resulting document."""

    document = Parser().parse(
        Lexer().tokenize(text)
    )

    document.configuration = Configuration(
        language=language,
        numbering_strategy=numbering_strategy,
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
    language: str = "fr",
    numbering_strategy: str = "global",
):
    """
    Create and publish a real temporary SLA test file.
    """

    source = tmp_path / "box_source.sla"
    destination = tmp_path / "box_published.sla"

    create_test_sla(
        source,
        text,
    )

    document = analyze(
        text,
        language=language,
        numbering_strategy=numbering_strategy,
    )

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


def test_valid_box_is_published(tmp_path):
    """A valid BOX marker is replaced during publication."""

    text = """
    [[BOX
    label="box1"
    caption="Informations importantes"
    ]]
    """

    document, destination = publish(
        tmp_path,
        text,
    )

    assert document.diagnostics == []

    published_text = read_story_text(destination)

    assert "[[BOX" not in published_text
    assert "Encadré 1 — Informations importantes" in published_text


def test_box_marker_is_removed_from_published_sla(tmp_path):
    """
    A BOX marker must not remain in the published SLA.
    """

    text = """
    Avant l'encadré.

    [[BOX
    label="box1"
    caption="Informations importantes"
    ]]

    Après l'encadré.
    """

    document, destination = publish(
        tmp_path,
        text,
    )

    assert document.diagnostics == []

    published_text = read_story_text(destination)

    assert "[[BOX" not in published_text
    assert 'label="box1"' not in published_text
    assert 'caption="Informations importantes"' not in published_text

    assert "Avant l'encadré." in published_text
    assert "Après l'encadré." in published_text


def test_multiple_boxes_are_published_sequentially(tmp_path):
    """
    Multiple BOX markers receive sequential publication numbers.
    """

    text = """
    [[BOX
    label="box1"
    caption="Informations importantes"
    ]]

    [[BOX
    label="box2"
    caption="Point d'attention"
    ]]
    """

    document, destination = publish(
        tmp_path,
        text,
    )

    assert document.diagnostics == []

    published_text = read_story_text(destination)

    assert "Encadré 1 — Informations importantes" in published_text
    assert "Encadré 2 — Point d'attention" in published_text

    assert "[[BOX" not in published_text


def test_box_can_be_published_between_text(tmp_path):
    """
    Text surrounding a BOX marker is preserved after publication.
    """

    text = """
    Avant l'encadré.

    [[BOX
    label="box1"
    caption="Résultat important"
    ]]

    Après l'encadré.
    """

    document, destination = publish(
        tmp_path,
        text,
    )

    assert document.diagnostics == []

    published_text = read_story_text(destination)

    assert "Avant l'encadré." in published_text
    assert "Encadré 1 — Résultat important" in published_text
    assert "Après l'encadré." in published_text


def test_explicit_box_number_is_preserved_during_publication(
    tmp_path,
):
    """
    An explicitly supplied BOX number is preserved during publication.
    """

    text = """
    [[BOX
    label="box5"
    caption="Encadré explicite"
    number="5"
    ]]
    """

    document, destination = publish(
        tmp_path,
        text,
    )

    assert document.diagnostics == []

    published_text = read_story_text(destination)

    assert "Encadré 5 — Encadré explicite" in published_text
    assert "Encadré 1 — Encadré explicite" not in published_text


def test_explicit_box_number_does_not_change_following_number(
    tmp_path,
):
    """
    An explicit BOX number does not consume an automatic numbering
    slot for following BOX nodes.
    """

    text = """
    [[BOX
    label="box5"
    caption="Encadré explicite"
    number="5"
    ]]

    [[BOX
    label="box2"
    caption="Encadré automatique"
    ]]
    """

    document, destination = publish(
        tmp_path,
        text,
    )

    assert document.diagnostics == []

    published_text = read_story_text(destination)

    assert "Encadré 5 — Encadré explicite" in published_text
    assert "Encadré 1 — Encadré automatique" in published_text
    assert "Encadré 2 — Encadré automatique" not in published_text


def test_box_reference_is_published(tmp_path):
    """
    A REF targeting a BOX is rendered with the BOX number.
    """

    text = """
    [[BOX
    label="box1"
    caption="Informations importantes"
    ]]

    Voir [[REF
    label="box1"
    ]]
    pour plus de détails.
    """

    document, destination = publish(
        tmp_path,
        text,
    )

    assert document.diagnostics == []

    published_text = read_story_text(destination)

    assert "Encadré 1 — Informations importantes" in published_text
    assert "Voir Encadré 1" in published_text

    assert "[[BOX" not in published_text
    assert "[[REF" not in published_text


def test_box_is_published_in_english(tmp_path):
    """
    BOX publication uses the English editorial name.
    """

    text = """
    [[BOX
    label="box1"
    caption="Important information"
    ]]
    """

    document, destination = publish(
        tmp_path,
        text,
        language="en",
    )

    assert document.diagnostics == []

    published_text = read_story_text(destination)

    assert "Box 1 — Important information" in published_text
    assert "[[BOX" not in published_text


def test_multiple_box_types_keep_independent_numbers(tmp_path):
    """
    BOX numbering is independent from FIGURE numbering.
    """

    text = """
    [[FIGURE
    label="fig1"
    caption="Architecture"
    ]]

    [[BOX
    label="box1"
    caption="Informations importantes"
    ]]

    [[BOX
    label="box2"
    caption="Point d'attention"
    ]]

    [[FIGURE
    label="fig2"
    caption="Résultat"
    ]]
    """

    document, destination = publish(
        tmp_path,
        text,
    )

    assert document.diagnostics == []

    published_text = read_story_text(destination)

    assert "Figure 1 — Architecture" in published_text
    assert "Figure 2 — Résultat" in published_text

    assert "Encadré 1 — Informations importantes" in published_text
    assert "Encadré 2 — Point d'attention" in published_text


def test_box_numbering_resets_per_chapter(tmp_path):
    """
    BOX numbering resets when chapter numbering is enabled.
    """

    text = """
    [[CHAPTER
    label="chapter1"
    title="Premier chapitre"
    ]]

    [[BOX
    label="box1"
    caption="Premier encadré"
    ]]

    [[BOX
    label="box2"
    caption="Deuxième encadré"
    ]]

    [[CHAPTER
    label="chapter2"
    title="Deuxième chapitre"
    ]]

    [[BOX
    label="box3"
    caption="Troisième encadré"
    ]]
    """

    document = analyze(
        text,
        numbering_strategy="chapter",
    )

    assert document.diagnostics == []

    boxes = [
        node
        for node in document.nodes
        if node.kind.name == "BOX"
    ]

    assert len(boxes) == 3

    assert boxes[0].number == "1.1"
    assert boxes[1].number == "1.2"
    assert boxes[2].number == "2.1"


def test_invalid_box_prevents_publication(tmp_path):
    """
    A document containing an invalid BOX cannot be published.
    """

    text = """
    [[BOX
    caption="Encadré invalide"
    ]]
    """

    source = tmp_path / "box_source.sla"
    destination = tmp_path / "box_published.sla"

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
        diagnostic.code == "SANL007"
        for diagnostic in document.diagnostics
    )

    assert not destination.exists()

def test_box_chapter_numbering_is_published(tmp_path):
    text = """
    [[CHAPTER
    label="chapter1"
    title="Premier chapitre"
    ]]

    [[BOX
    label="box1"
    caption="Premier encadré"
    ]]

    [[CHAPTER
    label="chapter2"
    title="Deuxième chapitre"
    ]]

    [[BOX
    label="box2"
    caption="Deuxième encadré"
    ]]
    """

    document = analyze(
        text,
        numbering_strategy="chapter",
    )

    source = tmp_path / "box_source.sla"
    destination = tmp_path / "box_published.sla"

    story_text = """
    [[BOX
    label="box1"
    caption="Premier encadré"
    ]]

    [[BOX
    label="box2"
    caption="Deuxième encadré"
    ]]
    """
    create_test_sla(source, story_text)

    SLAPublisher().publish(
        source,
        destination,
        document,
    )

    published_text = read_story_text(destination)

    assert "Encadré 1.1 — Premier encadré" in published_text
    assert "Encadré 2.1 — Deuxième encadré" in published_text
