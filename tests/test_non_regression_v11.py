"""
V1.1 non-regression tests.

These tests protect deterministic and idempotent semantic processing.
"""

from sanl.enums import NodeType
from sanl.lexer import Lexer
from sanl.parser import Parser
from sanl.model import Configuration
from sanl.renderer.text_renderer import TextRenderer
from sanl.semantic.analyzer import SemanticAnalyzer


SOURCE = """
[[CHAPTER label="chapter1" title="Chapter One"]]
[[FIGURE label="figure1" caption="Architecture"]]
[[TABLE label="table1" caption="Results"]]
[[EQUATION label="equation1" caption="Formula"]]
[[BOX label="box1" caption="Warning"]]
[[REF label="figure1"]]
[[LIST_OF_FIGURES]]
[[LIST_OF_TABLES]]
[[LIST_OF_EQUATIONS]]
[[CHAPTER label="chapter2" title="Chapter Two"]]
[[FIGURE label="figure2" caption="Second architecture"]]
[[TABLE label="table2" caption="Second results"]]
[[EQUATION label="equation2" caption="Second formula"]]
[[BOX label="box2" caption="Second warning"]]
[[REF label="equation2"]]
[[LIST_OF_FIGURES]]
[[LIST_OF_TABLES]]
[[LIST_OF_EQUATIONS]]
"""


def build_document():
    """
    Parse and analyze the common V1.1 regression document.
    """

    document = Parser().parse(
        Lexer().tokenize(SOURCE)
    )
    document.configuration = Configuration(
        numbering_strategy="chapter",
    )
    SemanticAnalyzer().analyze(document)
    return document


def document_state(document):
    """
    Extract the semantic state relevant to V1.1 output stability.
    """

    nodes = []

    for node in document.nodes:
        entries = node.attributes.get("entries")

        if entries is not None:
            entries = [
                (
                    entry.element_type,
                    entry.number,
                    entry.label,
                    entry.caption,
                    entry.page,
                )
                for entry in entries
            ]

        nodes.append(
            (
                node.kind,
                node.attributes.get("label"),
                node.attributes.get("caption"),
                node.number,
                node.number_explicit,
                entries,
            )
        )

    diagnostics = [
        (
            diagnostic.severity,
            diagnostic.code,
            diagnostic.message,
        )
        for diagnostic in document.diagnostics
    ]

    return nodes, diagnostics, TextRenderer().render(document)


def test_semantic_processing_is_deterministic():
    """
    Two independent executions on identical source produce identical state.
    """

    first = build_document()
    second = build_document()

    assert document_state(first) == document_state(second)


def test_semantic_processing_is_idempotent():
    """
    Running semantic analysis twice does not change a valid document.
    """

    document = build_document()
    first_state = document_state(document)

    SemanticAnalyzer().analyze(document)
    second_state = document_state(document)

    assert first_state == second_state

    assert [
        node.number
        for node in document.nodes
        if node.kind == NodeType.FIGURE
    ] == ["1.1", "2.1"]
