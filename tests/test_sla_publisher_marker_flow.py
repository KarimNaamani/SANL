"""
Regression test for marker processing within a single StoryText.
"""

from pathlib import Path
from xml.etree import ElementTree as ET

from sanl.enums import NodeType
from sanl.model import Document, Node
from sanl.renderer.sla_publisher import SLAPublisher
from sanl.semantic.analyzer import SemanticAnalyzer


def create_test_sla(path: Path) -> None:
    """
    Create a StoryText containing a chapter followed by references.
    """

    xml = """<?xml version="1.0" encoding="UTF-8"?>
<SCRIBUSUTF8NEW Version="1.6.0">
    <StoryText>
        <ITEXT CH="Before. " />
        <ITEXT CH="[[CHAPTER&#13;label=&quot;intro&quot;&#13;title=&quot;Introduction&quot;&#13;]]" />
        <ITEXT CH="Text [[REF&#13;label=&quot;transformer&quot;&#13;]] and [[REF&#13;label=&quot;models&quot;&#13;]]. " />
        <ITEXT CH="[[EQUATION&#13;label=&quot;attention&quot;&#13;caption=&quot;Scaled Dot-Product Attention&quot;&#13;]]" />
        <ITEXT CH="See [[REF&#13;label=&quot;attention&quot;&#13;]]." />
        <trail />
    </StoryText>
</SCRIBUSUTF8NEW>
"""

    path.write_text(
        xml,
        encoding="utf-8",
    )


def test_publisher_continues_after_chapter_marker(tmp_path):
    """
    Verify that a CHAPTER marker does not stop processing the StoryText.
    """

    source = tmp_path / "Test SANL.sla"
    destination = tmp_path / "Test SANL_published.sla"

    create_test_sla(source)

    chapter = Node(
        kind=NodeType.CHAPTER,
        attributes={
            "label": "intro",
            "title": "Introduction",
        },
    )

    figure_transformer = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "transformer",
            "caption": "Architecture Transformer",
        },
    )

    figure_models = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "models",
            "caption": "Comparison des modèles",
        },
    )

    equation = Node(
        kind=NodeType.EQUATION,
        attributes={
            "label": "attention",
            "caption": "Scaled Dot-Product Attention",
        },
    )

    reference_transformer = Node(
        kind=NodeType.REF,
        attributes={
            "label": "transformer",
        },
    )

    reference_models = Node(
        kind=NodeType.REF,
        attributes={
            "label": "models",
        },
    )

    reference_attention = Node(
        kind=NodeType.REF,
        attributes={
            "label": "attention",
        },
    )

    document = Document(
        nodes=[
            chapter,
            figure_transformer,
            figure_models,
            equation,
            reference_transformer,
            reference_models,
            reference_attention,
        ]
    )

    SemanticAnalyzer().analyze(
        document
    )

    assert not document.diagnostics

    assert (
        reference_transformer.target
        is figure_transformer
    )

    assert (
        reference_models.target
        is figure_models
    )

    assert (
        reference_attention.target
        is equation
    )

    SLAPublisher().publish(
        source,
        destination,
        document,
    )

    tree = ET.parse(destination)
    root = tree.getroot()

    story_text = root.find(
        "StoryText"
    )

    assert story_text is not None

    text = "".join(
        element.get(
            "CH",
            "",
        )
        for element in story_text
        if element.tag == "ITEXT"
    )

    assert "Before." in text
    assert "Figure 1" in text
    assert "Figure 2" in text
    assert (
        "Équation 1 — Scaled Dot-Product Attention"
        in text
    )
    assert "See Équation 1" in text

    assert "[[CHAPTER" not in text
    assert "[[REF" not in text
    assert "[[EQUATION" not in text