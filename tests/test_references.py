from sanl.enums import NodeType, Severity
from sanl.lexer import Lexer
from sanl.parser import Parser
from sanl.semantic.analyzer import SemanticAnalyzer
from sanl.renderer.text_renderer import TextRenderer


def test_reference_resolves_to_figure():
    text = """
    [[FIGURE
    label="transformer"
    caption="Architecture Transformer"
    ]]

    [[REF
    label="transformer"
    ]]
    """

    document = Parser().parse(
        Lexer().tokenize(text)
    )

    SemanticAnalyzer().analyze(document)

    ref = next(
        node
        for node in document.nodes
        if node.kind == NodeType.REF
    )

    assert ref.target is not None
    assert ref.target.number == 1
    assert ref.target.attributes["caption"] == "Architecture Transformer"


def test_reference_resolves_to_table():
    text = """
    [[TABLE
    label="tab1"
    caption="Premier tableau"
    ]]

    [[REF
    label="tab1"
    ]]
    """

    document = Parser().parse(
        Lexer().tokenize(text)
    )

    SemanticAnalyzer().analyze(document)

    ref = next(
        node
        for node in document.nodes
        if node.kind == NodeType.REF
    )

    assert ref.target is not None
    assert ref.target.kind == NodeType.TABLE
    assert ref.target.number == 1
    assert ref.target.attributes["caption"] == "Premier tableau"


def test_reference_resolves_to_equation():
    text = """
    [[EQUATION
    label="eq1"
    caption="Équation de référence"
    ]]

    [[REF
    label="eq1"
    ]]
    """

    document = Parser().parse(
        Lexer().tokenize(text)
    )

    SemanticAnalyzer().analyze(document)

    ref = next(
        node
        for node in document.nodes
        if node.kind == NodeType.REF
    )

    assert ref.target is not None
    assert ref.target.kind == NodeType.EQUATION
    assert ref.target.number == 1
    assert ref.target.attributes["caption"] == "Équation de référence"


def test_reference_resolves_to_box():
    text = """
    [[BOX
    label="box1"
    caption="Encadré de référence"
    ]]

    [[REF
    label="box1"
    ]]
    """

    document = Parser().parse(
        Lexer().tokenize(text)
    )

    SemanticAnalyzer().analyze(document)

    ref = next(
        node
        for node in document.nodes
        if node.kind == NodeType.REF
    )

    assert ref.target is not None
    assert ref.target.kind == NodeType.BOX
    assert ref.target.number == 1
    assert ref.target.attributes["caption"] == "Encadré de référence"


def test_forward_reference_resolves():
    text = """
    [[REF
    label="fig1"
    ]]

    [[FIGURE
    label="fig1"
    caption="Première figure"
    ]]
    """

    document = Parser().parse(
        Lexer().tokenize(text)
    )

    SemanticAnalyzer().analyze(document)

    ref = next(
        node
        for node in document.nodes
        if node.kind == NodeType.REF
    )

    assert ref.target is not None
    assert ref.target.kind == NodeType.FIGURE
    assert ref.target.number == 1
    assert ref.target.attributes["caption"] == "Première figure"


def test_reference_renders_box():
    text = """
    [[BOX
    label="box1"
    caption="Encadré de référence"
    ]]

    [[REF
    label="box1"
    ]]
    """

    document = Parser().parse(
        Lexer().tokenize(text)
    )

    SemanticAnalyzer().analyze(document)

    output = TextRenderer().render(document)

    assert "Encadré 1" in output


def test_reference_renders_box_with_chapter_numbering():
    text = """
    [[CHAPTER
    label="ch1"
    title="Premier chapitre"
    ]]

    [[BOX
    label="box1"
    caption="Premier encadré"
    ]]

    [[CHAPTER
    label="ch2"
    title="Deuxième chapitre"
    ]]

    [[BOX
    label="box2"
    caption="Deuxième encadré"
    ]]

    [[REF
    label="box1"
    ]]

    [[REF
    label="box2"
    ]]
    """

    document = Parser().parse(
        Lexer().tokenize(text)
    )

    document.configuration.numbering_strategy = "chapter"

    SemanticAnalyzer().analyze(document)

    output = TextRenderer().render(document)

    assert "Encadré 1.1" in output
    assert "Encadré 2.1" in output


def test_references_render_all_numbered_elements_with_chapter_numbering():
    text = """
    [[CHAPTER
    label="ch1"
    title="Premier chapitre"
    ]]

    [[FIGURE
    label="fig1"
    caption="Première figure"
    ]]

    [[TABLE
    label="tab1"
    caption="Premier tableau"
    ]]

    [[EQUATION
    label="eq1"
    caption="Première équation"
    ]]

    [[BOX
    label="box1"
    caption="Premier encadré"
    ]]

    [[REF
    label="fig1"
    ]]

    [[REF
    label="tab1"
    ]]

    [[REF
    label="eq1"
    ]]

    [[REF
    label="box1"
    ]]
    """

    document = Parser().parse(
        Lexer().tokenize(text)
    )

    document.configuration.numbering_strategy = "chapter"

    SemanticAnalyzer().analyze(document)

    output = TextRenderer().render(document)

    assert "Figure 1.1" in output
    assert "Tableau 1.1" in output
    assert "Équation 1.1" in output
    assert "Encadré 1.1" in output


def test_renderer_renders_automatic_lists():
    text = """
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

    [[LIST_OF_FIGURES]]

    [[LIST_OF_TABLES]]

    [[LIST_OF_EQUATIONS]]
    """

    document = Parser().parse(
        Lexer().tokenize(text)
    )

    SemanticAnalyzer().analyze(document)

    output = TextRenderer().render(document)

    assert "Liste des figures" in output
    assert "Figure 1 — Première figure" in output
    assert "Figure 2 — Deuxième figure" in output

    assert "Liste des tableaux" in output
    assert "Tableau 1 — Premier tableau" in output

    assert "Liste des équations" in output
    assert "Équation 1 — Première équation" in output


def test_renderer_uses_shortcaption_in_list():
    text = """
    [[FIGURE
    label="fig1"
    caption="Architecture complète du Transformer"
    shortcaption="Architecture Transformer"
    ]]

    [[LIST_OF_FIGURES]]
    """

    document = Parser().parse(
        Lexer().tokenize(text)
    )

    SemanticAnalyzer().analyze(document)

    output = TextRenderer().render(document)

    print("=== SORTIE SHORTCAPTION ===")
    print(output)

    assert "1. Architecture Transformer" in output


def test_unknown_reference_diagnostic():
    text = """
    [[REF
    label="figure_inconnue"
    ]]
    """

    document = Parser().parse(
        Lexer().tokenize(text)
    )

    SemanticAnalyzer().analyze(document)

    assert any(
        diagnostic.code == "SANL101"
        for diagnostic in document.diagnostics
    )


def test_duplicate_label_diagnostic():
    text = """
    [[FIGURE
    label="fig1"
    caption="Première figure"
    ]]

    [[FIGURE
    label="fig1"
    caption="Deuxième figure"
    ]]
    """

    document = Parser().parse(
        Lexer().tokenize(text)
    )

    SemanticAnalyzer().analyze(document)

    assert any(
        diagnostic.code == "SANL102"
        for diagnostic in document.diagnostics
    )


def test_list_uses_caption_when_shortcaption_absent():
    text = """
    [[FIGURE
    label="fig1"
    caption="Architecture complète du Transformer"
    ]]

    [[LIST_OF_FIGURES]]
    """

    document = Parser().parse(
        Lexer().tokenize(text)
    )

    SemanticAnalyzer().analyze(document)

    output = TextRenderer().render(document)

    assert (
        "Figure 1 — Architecture complète du Transformer"
        in output
    )


def test_editorial_element_does_not_require_reference():
    text = """
    [[FIGURE
    label="fig1"
    caption="Première figure"
    ]]
    """

    document = Parser().parse(
        Lexer().tokenize(text)
    )

    SemanticAnalyzer().analyze(document)

    assert not any(
        diagnostic.severity == Severity.ERROR
        for diagnostic in document.diagnostics
    )