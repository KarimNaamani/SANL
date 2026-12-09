"""
Integration tests for automatic list publication in Scribus SLA files.
"""

from copy import deepcopy
from pathlib import Path
from xml.etree import ElementTree as ET

from sanl.enums import NodeType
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

    ET.SubElement(
        story_text_element,
        "ITEXT",
        CH=story_text,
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


def create_multi_page_test_sla(
    destination: Path,
):
    """
    Create a temporary SLA with editorial elements on pages 1 and 3
    and the automatic list on page 2.
    """

    tree = ET.parse(SOURCE)
    root = tree.getroot()

    page_objects = [
        page_object
        for page_object in root.iter("PAGEOBJECT")
        if page_object.find("StoryText") is not None
    ]

    if not page_objects:
        raise ValueError(
            "The test SLA does not contain a text frame"
        )

    first = page_objects[0]

    def set_story_text(
        page_object,
        text: str,
        page_number: int,
    ) -> None:
        page_object.set(
            "OwnPage",
            str(page_number),
        )

        story_text_element = page_object.find(
            "StoryText"
        )

        if story_text_element is None:
            raise ValueError(
                "The test page object does not contain StoryText"
            )

        for child in list(story_text_element):
            story_text_element.remove(child)

        ET.SubElement(
            story_text_element,
            "DefaultStyle",
        )

        ET.SubElement(
            story_text_element,
            "ITEXT",
            CH=text,
        )

        ET.SubElement(
            story_text_element,
            "trail",
        )

    set_story_text(
        first,
        '[[FIGURE label="fig1" caption="Architecture"]]',
        0,
    )

    second = deepcopy(first)
    second.set(
        "ItemID",
        "900000001",
    )
    set_story_text(
        second,
        '[[LIST_OF_FIGURES]]',
        1,
    )

    third = deepcopy(first)
    third.set(
        "ItemID",
        "900000002",
    )
    set_story_text(
        third,
        '[[FIGURE label="fig2" caption="Pipeline"]]',
        2,
    )

    parent = root.find("DOCUMENT")
    if parent is None:
        parent = root

    parent.append(second)
    parent.append(third)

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
    """Create and publish a temporary SLA file."""

    source = tmp_path / "list_source.sla"
    destination = tmp_path / "list_published.sla"

    create_test_sla(
        source,
        text,
    )

    document = analyze(
        text,
        language=language,
        numbering_strategy=numbering_strategy,
    )

    result = SLAPublisher(list_style="sanl", list_leader="dot").publish(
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
        for element in story_text:
            if element.tag == "ITEXT":
                parts.append(element.get("CH", ""))
            elif element.tag == "tab":
                parts.append("\t")
            elif element.tag == "para":
                parts.append("\n")

    return "".join(parts)


def test_figure_list_is_published_with_normative_format(tmp_path):
    text = (
        '[[FIGURE label="fig1" caption="Architecture"]]\n'
        '[[FIGURE label="fig2" caption="Pipeline"]]\n'
        '[[LIST_OF_FIGURES]]'
    )

    document, destination = publish(
        tmp_path,
        text,
    )

    assert document.diagnostics == []

    assert read_story_text(destination) == (
        "Figure 1 — Architecture\n"
        "Figure 2 — Pipeline\n"
        "Liste des figures\n"
        "1. Architecture \t1\n"
        "2. Pipeline \t1"
    )


def test_table_list_is_published_with_shortcaption(tmp_path):
    text = (
        '[[TABLE label="tab1" caption="Résultats détaillés" '
        'shortcaption="Résultats"]]\n'
        '[[LIST_OF_TABLES]]'
    )

    document, destination = publish(
        tmp_path,
        text,
    )

    assert document.diagnostics == []

    assert read_story_text(destination) == (
        "Tableau 1 — Résultats détaillés\n"
        "Liste des tableaux\n"
        "1. Résultats \t1"
    )


def test_equation_list_is_published_in_chapter_mode(tmp_path):
    semantic_text = (
        '[[CHAPTER label="ch1" title="Premier chapitre"]]\n'
        '[[EQUATION label="eq1" caption="Calcul"]]\n'
        '[[CHAPTER label="ch2" title="Deuxième chapitre"]]\n'
        '[[EQUATION label="eq2" caption="Résultat"]]\n'
        '[[LIST_OF_EQUATIONS]]'
    )

    story_text = (
        '[[EQUATION label="eq1" caption="Calcul"]]\n'
        '[[EQUATION label="eq2" caption="Résultat"]]\n'
        '[[LIST_OF_EQUATIONS]]'
    )

    source = tmp_path / "list_source.sla"
    destination = tmp_path / "list_published.sla"

    create_test_sla(
        source,
        story_text,
    )

    document = analyze(
        semantic_text,
        numbering_strategy="chapter",
    )

    result = SLAPublisher(list_style="sanl", list_leader="dot").publish(
        source,
        destination,
        document,
    )

    assert result == destination
    assert document.diagnostics == []

    equations = [
        node
        for node in document.nodes
        if node.kind == NodeType.EQUATION
    ]

    assert [node.number for node in equations] == [
        "1.1",
        "2.1",
    ]

    assert read_story_text(destination) == (
        "Équation 1.1 — Calcul\n"
        "Équation 2.1 — Résultat\n"
        "Liste des équations\n"
        "1.1. Calcul \t1\n"
        "2.1. Résultat \t1"
    )


def test_list_entries_use_scribus_page_numbers(tmp_path):
    text = (
        '[[FIGURE label="fig1" caption="Architecture"]]\n'
        '[[FIGURE label="fig2" caption="Pipeline"]]\n'
        '[[LIST_OF_FIGURES]]'
    )

    document, destination = publish(
        tmp_path,
        text,
    )

    entries = next(
        node.attributes["entries"]
        for node in document.nodes
        if node.kind == NodeType.LIST_OF_FIGURES
    )

    assert [entry.page for entry in entries] == [
        "1",
        "1",
    ]

    assert "1. Architecture \t1" in read_story_text(
        destination
    )
    assert "2. Pipeline \t1" in read_story_text(
        destination
    )


def test_list_entries_follow_their_scribus_pages(tmp_path):
    source = tmp_path / "multi_page_source.sla"
    destination = tmp_path / "multi_page_published.sla"

    create_multi_page_test_sla(source)

    semantic_text = (
        '[[FIGURE label="fig1" caption="Architecture"]]\n'
        '[[FIGURE label="fig2" caption="Pipeline"]]\n'
        '[[LIST_OF_FIGURES]]'
    )

    document = analyze(semantic_text)

    SLAPublisher(list_style="sanl", list_leader="dot").publish(
        source,
        destination,
        document,
    )

    figure_list = next(
        node
        for node in document.nodes
        if node.kind == NodeType.LIST_OF_FIGURES
    )

    assert [entry.page for entry in figure_list.attributes["entries"]] == [
        "1",
        "3",
    ]

    published = read_story_text(destination)

    assert "1. Architecture \t1" in published
    assert "2. Pipeline \t3" in published

    tree = ET.parse(destination)
    root = tree.getroot()
    styles = [
        style
        for style in root.iter("STYLE")
        if style.get("NAME", "").startswith("SANL_Automatic_List_")
    ]
    assert len(styles) == 1
    assert styles[0].get("PARENT") == "Default Paragraph Style"
    tabs = styles[0].findall("Tabs")
    assert len(tabs) == 1
    assert tabs[0].get("Type") == "1"
    assert tabs[0].get("Fill") == "."

    list_paragraphs = [
        para
        for para in root.iter("para")
        if para.get("PARENT") == styles[0].get("NAME")
    ]
    assert list_paragraphs


    assert all(
        itext.get("PSTYLE") is None
        for itext in root.iter("ITEXT")
    )

    list_paragraphs = [
        para
        for para in root.iter("para")
        if para.get("PARENT") == styles[0].get("NAME")
    ]
    assert list_paragraphs


def test_list_inherits_the_style_of_its_marker_paragraph(tmp_path):
    source = tmp_path / "styled_list_source.sla"
    destination = tmp_path / "styled_list_published.sla"

    tree = ET.parse(SOURCE)
    root = tree.getroot()
    document_element = root.find("DOCUMENT")
    assert document_element is not None

    ET.SubElement(
        document_element,
        "STYLE",
        {
            "NAME": "List of figures",
            "PARENT": "Default Paragraph Style",
            "CPARENT": "Default Character Style",
        },
    )

    story_text_element = next(root.iter("StoryText"), None)
    assert story_text_element is not None

    for child in list(story_text_element):
        story_text_element.remove(child)

    ET.SubElement(
        story_text_element,
        "DefaultStyle",
        {"PARENT": "Default Paragraph Style"},
    )
    ET.SubElement(
        story_text_element,
        "ITEXT",
        CH="[[LIST_OF_FIGURES]]",
    )
    ET.SubElement(
        story_text_element,
        "trail",
        PARENT="List of figures",
    )

    tree.write(
        source,
        encoding="UTF-8",
        xml_declaration=True,
    )

    document = analyze(
        '[[FIGURE label="fig1" caption="Architecture"]]\n'
        '[[LIST_OF_FIGURES]]',
    )

    SLAPublisher(list_style="sanl", list_leader="dot").publish(
        source,
        destination,
        document,
    )

    tree = ET.parse(destination)
    root = tree.getroot()
    styles = [
        style
        for style in root.iter("STYLE")
        if style.get("NAME", "").startswith("SANL_Automatic_List_")
    ]

    assert len(styles) == 1
    assert styles[0].get("PARENT") == "List of figures"

    generated_terminators = [
        element
        for element in root.iter("trail")
        if element.get("PARENT") == styles[0].get("NAME")
    ]
    assert generated_terminators


def test_list_marker_does_not_consume_editorial_number(tmp_path):
    text = (
        '[[FIGURE label="fig1" caption="Architecture"]]\n'
        '[[LIST_OF_FIGURES]]\n'
        '[[FIGURE label="fig2" caption="Pipeline"]]'
    )

    document, destination = publish(
        tmp_path,
        text,
    )

    assert document.diagnostics == []

    figures = [
        node
        for node in document.nodes
        if node.kind == NodeType.FIGURE
    ]

    assert [node.number for node in figures] == [
        1,
        2,
    ]

    assert read_story_text(destination) == (
        "Figure 1 — Architecture\n"
        "Liste des figures\n"
        "1. Architecture \t1\n"
        "2. Pipeline \t1\n"
        "Figure 2 — Pipeline"
    )
