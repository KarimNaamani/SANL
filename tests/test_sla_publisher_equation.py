"""
Tests for EQUATION publication in Scribus SLA files.

EQUATION markers must be rendered correctly by the SLA publisher.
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
    """Create and publish a real temporary SLA test file."""

    source = tmp_path / "equation_source.sla"
    destination = tmp_path / "equation_published.sla"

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


def test_valid_equation_is_published(tmp_path):
    """A valid EQUATION marker is replaced during publication."""

    text = """
    [[EQUATION
    label="eq1"
    caption="Équation principale"
    ]]
    """

    document, destination = publish(
        tmp_path,
        text,
    )

    assert document.diagnostics == []

    published_text = read_story_text(destination)

    assert "[[EQUATION" not in published_text
    assert "Équation 1" in published_text


def test_equation_marker_is_removed_from_published_sla(tmp_path):
    """An EQUATION marker must not remain in the published SLA."""

    text = """
    Avant l'équation.

    [[EQUATION
    label="eq1"
    caption="Équation principale"
    ]]

    Après l'équation.
    """

    document, destination = publish(
        tmp_path,
        text,
    )

    assert document.diagnostics == []

    published_text = read_story_text(destination)

    assert "[[EQUATION" not in published_text
    assert 'label="eq1"' not in published_text
    assert 'caption="Équation principale"' not in published_text
    assert "Avant l'équation." in published_text
    assert "Après l'équation." in published_text


def test_multiple_equations_are_published_sequentially(tmp_path):
    """Multiple EQUATION markers receive sequential publication numbers."""

    text = """
    [[EQUATION
    label="eq1"
    caption="Première équation"
    ]]

    [[EQUATION
    label="eq2"
    caption="Deuxième équation"
    ]]
    """

    document, destination = publish(
        tmp_path,
        text,
    )

    assert document.diagnostics == []

    published_text = read_story_text(destination)

    assert published_text.count("Équation 1") == 1
    assert published_text.count("Équation 2") == 1
    assert "[[EQUATION" not in published_text


def test_equation_can_be_published_between_text(tmp_path):
    """Text surrounding an EQUATION marker is preserved after publication."""

    text = """
    Avant l'équation.

    [[EQUATION
    label="eq1"
    caption="Résultat important"
    ]]

    Après l'équation.
    """

    document, destination = publish(
        tmp_path,
        text,
    )

    assert document.diagnostics == []

    published_text = read_story_text(destination)

    assert "Avant l'équation." in published_text
    assert "Équation 1" in published_text
    assert "Après l'équation." in published_text


def test_explicit_equation_number_is_preserved_during_publication(
    tmp_path,
):
    """An explicitly supplied EQUATION number is preserved during publication."""

    text = """
    [[EQUATION
    label="eq5"
    caption="Équation explicite"
    number="5"
    ]]
    """

    document, destination = publish(
        tmp_path,
        text,
    )

    assert document.diagnostics == []

    published_text = read_story_text(destination)

    assert "Équation 5" in published_text
    assert "Équation 1" not in published_text


def test_explicit_equation_number_does_not_change_following_number(
    tmp_path,
):
    """An explicit EQUATION number does not consume an automatic slot."""

    text = """
    [[EQUATION
    label="eq5"
    caption="Équation explicite"
    number="5"
    ]]

    [[EQUATION
    label="eq2"
    caption="Équation automatique"
    ]]
    """

    document, destination = publish(
        tmp_path,
        text,
    )

    assert document.diagnostics == []

    published_text = read_story_text(destination)

    assert "Équation 5" in published_text
    assert "Équation 1" in published_text
    assert "Équation 2" not in published_text


def test_equation_reference_is_published(tmp_path):
    """A REF targeting an EQUATION is rendered with the EQUATION number."""

    text = """
    [[EQUATION
    label="eq1"
    caption="Équation principale"
    ]]

    Voir [[REF
    label="eq1"
    ]]
    pour plus de détails.
    """

    document, destination = publish(
        tmp_path,
        text,
    )

    assert document.diagnostics == []

    published_text = read_story_text(destination)

    assert "Équation 1" in published_text
    assert "Voir Équation 1" in published_text
    assert "[[EQUATION" not in published_text
    assert "[[REF" not in published_text


def test_equation_is_published_in_english(tmp_path):
    """EQUATION publication uses the English editorial name."""

    text = """
    [[EQUATION
    label="eq1"
    caption="Main equation"
    ]]
    """

    document, destination = publish(
        tmp_path,
        text,
        language="en",
    )

    assert document.diagnostics == []

    published_text = read_story_text(destination)

    assert "Equation 1" in published_text
    assert "[[EQUATION" not in published_text


def test_multiple_element_types_keep_independent_numbers(tmp_path):
    """EQUATION numbering is independent from other editorial elements."""

    text = """
    [[FIGURE
    label="fig1"
    caption="Architecture"
    ]]

    [[TABLE
    label="table1"
    caption="Données"
    ]]

    [[EQUATION
    label="eq1"
    caption="Formule"
    ]]

    [[BOX
    label="box1"
    caption="Informations importantes"
    ]]

    [[EQUATION
    label="eq2"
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
    assert "Tableau 1 — Données" in published_text
    assert "Équation 1" in published_text
    assert "Encadré 1 — Informations importantes" in published_text
    assert "Équation 2" in published_text


def test_equation_numbering_resets_per_chapter(tmp_path):
    """EQUATION numbering resets when chapter numbering is enabled."""

    text = """
    [[CHAPTER
    label="chapter1"
    title="Premier chapitre"
    ]]

    [[EQUATION
    label="eq1"
    caption="Première équation"
    ]]

    [[EQUATION
    label="eq2"
    caption="Deuxième équation"
    ]]

    [[CHAPTER
    label="chapter2"
    title="Deuxième chapitre"
    ]]

    [[EQUATION
    label="eq3"
    caption="Troisième équation"
    ]]
    """

    document = analyze(
        text,
        numbering_strategy="chapter",
    )

    assert document.diagnostics == []

    equations = [
        node
        for node in document.nodes
        if node.kind.name == "EQUATION"
    ]

    assert len(equations) == 3
    assert equations[0].number == "1.1"
    assert equations[1].number == "1.2"
    assert equations[2].number == "2.1"


def test_invalid_equation_prevents_publication(tmp_path):
    """A document containing an invalid EQUATION cannot be published."""

    text = """
    [[EQUATION
    caption="Équation invalide"
    ]]
    """

    source = tmp_path / "equation_source.sla"
    destination = tmp_path / "equation_published.sla"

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
        diagnostic.code == "SANL005"
        for diagnostic in document.diagnostics
    )

    assert not destination.exists()

def test_equation_chapter_numbering_is_published(tmp_path):
    text = """
    [[CHAPTER
    label="chapter1"
    title="Premier chapitre"
    ]]

    [[EQUATION
    label="eq1"
    caption="Première équation"
    ]]

    [[CHAPTER
    label="chapter2"
    title="Deuxième chapitre"
    ]]

    [[EQUATION
    label="eq2"
    caption="Deuxième équation"
    ]]
    """

    document = analyze(
        text,
        numbering_strategy="chapter",
    )

    source = tmp_path / "equation_source.sla"
    destination = tmp_path / "equation_published.sla"

    story_text = """
    [[EQUATION
    label="eq1"
    caption="Première équation"
    ]]

    [[EQUATION
    label="eq2"
    caption="Deuxième équation"
    ]]
    """
    create_test_sla(source, story_text)

    SLAPublisher().publish(
        source,
        destination,
        document,
    )

    published_text = read_story_text(destination)

    assert "Équation 1.1 — Première équation" in published_text
    assert "Équation 2.1 — Deuxième équation" in published_text
