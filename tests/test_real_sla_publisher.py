"""
Real Scribus SLA integration test.

This test works on the actual Scribus-generated SLA file.
The source file must never be modified.

B6.6 — Test bout en bout réel.
"""

from pathlib import Path
from xml.etree import ElementTree as ET

from sanl.enums import NodeType
from sanl.model import Document, Node
from sanl.renderer.sla_publisher import SLAPublisher
from sanl.semantic.analyzer import SemanticAnalyzer

from pathlib import Path

TEST_DATA_DIR = Path(__file__).parent / "data"
SOURCE = TEST_DATA_DIR / "Test SANL.sla"

DESTINATION = TEST_DATA_DIR / "Test SANL_published.sla"


def test_publish_real_scribus_file():

    assert SOURCE.exists(), (
        f"Source SLA not found: {SOURCE}"
    )

    #
    # Save the exact source bytes before publication.
    #

    source_before = SOURCE.read_bytes()

    #
    # ----------------------------------------------------------
    # Build the complete semantic document.
    # ----------------------------------------------------------
    #
    # The real SLA contains:
    #
    #   FIGURE fig1
    #   REF fig1
    #   FIGURE fig2
    #
    # The semantic Document must therefore contain all three
    # corresponding nodes.
    #

    figure1 = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "fig1",
            "caption": "Architecture Transformer",
        },
    )

    figure2 = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "fig2",
            "caption": "Pipeline de traitement",
        },
    )

    reference = Node(
        kind=NodeType.REF,
        attributes={
            "label": "fig1",
        },
    )

    document = Document(
        nodes=[
            figure1,
            reference,
            figure2,
        ]
    )

    #
    # ----------------------------------------------------------
    # Run the real semantic pipeline.
    # ----------------------------------------------------------
    #

    SemanticAnalyzer().analyze(
        document
    )

    #
    # The figures must have been numbered.
    #

    assert figure1.number == 1
    assert figure2.number == 2

    #
    # The reference must have been resolved.
    #

    assert reference.target is figure1

    #
    # ----------------------------------------------------------
    # Publish the real Scribus file.
    # ----------------------------------------------------------
    #

    result = SLAPublisher().publish(
        SOURCE,
        DESTINATION,
        document,
    )

    assert result == DESTINATION
    assert DESTINATION.exists()

    #
    # ----------------------------------------------------------
    # The source must be byte-for-byte unchanged.
    # ----------------------------------------------------------
    #

    source_after = SOURCE.read_bytes()

    assert source_after == source_before

    #
    # ----------------------------------------------------------
    # Parse the published SLA.
    # ----------------------------------------------------------
    #

    tree = ET.parse(
        DESTINATION
    )

    root = tree.getroot()

    #
    # The published document must contain StoryText.
    #

    story_texts = list(
        root.iter("StoryText")
    )

    assert story_texts

    #
    # Search the complete published StoryText content.
    #

    published_text = ""

    for story_text in story_texts:

        for element in story_text:

            if element.tag == "ITEXT":

                published_text += (
                    element.get("CH", "")
                )

    #
    # ----------------------------------------------------------
    # No SANL marker must remain.
    # ----------------------------------------------------------
    #

    assert "[[FIGURE" not in published_text
    assert "[[REF" not in published_text

    #
    # ----------------------------------------------------------
    # Both figures must have been rendered.
    # ----------------------------------------------------------
    #

    assert (
        "Figure 1 — Architecture Transformer"
        in published_text
    )

    assert (
        "Figure 2 — Pipeline de traitement"
        in published_text
    )