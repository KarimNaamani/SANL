from sanl.lexer import Lexer
from sanl.parser import Parser
from sanl.semantic.analyzer import SemanticAnalyzer
from sanl.enums import NodeType


def analyze(text, numbering_strategy="global"):
    lexer = Lexer()
    parser = Parser()
    analyzer = SemanticAnalyzer()

    document = parser.parse(lexer.tokenize(text))

    document.configuration.numbering_strategy = numbering_strategy

    analyzer.analyze(document)

    return document


def get_numbers(document, node_type):
    return [
        node.number
        for node in document.nodes
        if node.kind == node_type
    ]


# ============================================================
# Global numbering
# ============================================================

def test_global_numbering():
    text = """
    [[FIGURE
    label="fig1"
    caption="Première figure"
    ]]

    [[FIGURE
    label="fig2"
    caption="Deuxième figure"
    ]]
    """

    document = analyze(text, "global")

    assert get_numbers(document, NodeType.FIGURE) == [1, 2]


def test_global_numbering_with_chapters():
    text = """
    [[CHAPTER
    label="ch1"
    title="Premier chapitre"
    ]]

    [[FIGURE
    label="fig1"
    caption="Première figure"
    ]]

    [[CHAPTER
    label="ch2"
    title="Deuxième chapitre"
    ]]

    [[FIGURE
    label="fig2"
    caption="Deuxième figure"
    ]]
    """

    document = analyze(text, "global")

    assert get_numbers(document, NodeType.FIGURE) == [1, 2]


# ============================================================
# Chapter numbering
# ============================================================

def test_chapter_numbering():
    text = """
    [[CHAPTER
    label="ch1"
    title="Premier chapitre"
    ]]

    [[FIGURE
    label="fig1"
    caption="Première figure"
    ]]

    [[FIGURE
    label="fig2"
    caption="Deuxième figure"
    ]]

    [[CHAPTER
    label="ch2"
    title="Deuxième chapitre"
    ]]

    [[FIGURE
    label="fig3"
    caption="Troisième figure"
    ]]
    """

    document = analyze(text, "chapter")

    assert get_numbers(document, NodeType.FIGURE) == [
        "1.1",
        "1.2",
        "2.1",
    ]


def test_chapter_numbering_without_chapter():
    text = """
    [[FIGURE
    label="fig1"
    caption="Première figure"
    ]]

    [[FIGURE
    label="fig2"
    caption="Deuxième figure"
    ]]

    [[FIGURE
    label="fig3"
    caption="Troisième figure"
    ]]
    """

    document = analyze(text, "chapter")

    assert get_numbers(document, NodeType.FIGURE) == [
        "1.1",
        "1.2",
        "1.3",
    ]

def test_chapter_numbering_independent_counters():
    text = """
    [[CHAPTER
    label="ch1"
    title="Premier chapitre"
    ]]

    [[FIGURE
    label="fig1"
    caption="Première figure"
    ]]

    [[FIGURE
    label="fig2"
    caption="Deuxième figure"
    ]]

    [[TABLE
    label="tab1"
    caption="Premier tableau"
    ]]

    [[EQUATION
    label="eq1"
    caption="Première équation"
    ]]

    [[CHAPTER
    label="ch2"
    title="Deuxième chapitre"
    ]]

    [[FIGURE
    label="fig3"
    caption="Troisième figure"
    ]]

    [[TABLE
    label="tab2"
    caption="Deuxième tableau"
    ]]

    [[EQUATION
    label="eq2"
    caption="Deuxième équation"
    ]]
    """

    document = analyze(text, "chapter")

    assert get_numbers(document, NodeType.FIGURE) == [
        "1.1",
        "1.2",
        "2.1",
    ]

    assert get_numbers(document, NodeType.TABLE) == [
        "1.1",
        "2.1",
    ]

    assert get_numbers(document, NodeType.EQUATION) == [
        "1.1",
        "2.1",
    ]

def test_box_numbering():
    text = """
    [[BOX
    label="box1"
    caption="Première boîte"
    ]]

    [[BOX
    label="box2"
    caption="Deuxième boîte"
    ]]
    """

    document = analyze(text, "global")

    assert get_numbers(document, NodeType.BOX) == [
        1,
        2,
    ]

def test_invalid_numbering_strategy():
    text = """
    [[FIGURE
    label="fig1"
    caption="Première figure"
    ]]
    """

    document = analyze(text, "invalid")

    assert any(
        diagnostic.code == "SANL012"
        for diagnostic in document.diagnostics
    )

def test_chapter_numbering_is_homogeneous_for_all_editorial_types():
    text = """
    [[CHAPTER
    label="ch1"
    title="Premier chapitre"
    ]]

    [[FIGURE
    label="fig1"
    caption="Figure"
    ]]

    [[TABLE
    label="tab1"
    caption="Tableau"
    ]]

    [[EQUATION
    label="eq1"
    caption="Équation"
    ]]

    [[BOX
    label="box1"
    caption="Encadré"
    ]]

    [[CHAPTER
    label="ch2"
    title="Deuxième chapitre"
    ]]

    [[FIGURE
    label="fig2"
    caption="Figure 2"
    ]]

    [[TABLE
    label="tab2"
    caption="Tableau 2"
    ]]

    [[EQUATION
    label="eq2"
    caption="Équation 2"
    ]]

    [[BOX
    label="box2"
    caption="Encadré 2"
    ]]
    """

    document = analyze(text, "chapter")

    assert get_numbers(document, NodeType.FIGURE) == ["1.1", "2.1"]
    assert get_numbers(document, NodeType.TABLE) == ["1.1", "2.1"]
    assert get_numbers(document, NodeType.EQUATION) == ["1.1", "2.1"]
    assert get_numbers(document, NodeType.BOX) == ["1.1", "2.1"]
