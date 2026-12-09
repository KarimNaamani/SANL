"""Tests for Scribus list publication options."""

from pathlib import Path
from xml.etree import ElementTree as ET

import pytest

from sanl.publish import publish_sla
from tests.test_sla_publisher_lists import create_test_sla





def _list_story(path: Path) -> str:
    tree = ET.parse(path)
    root = tree.getroot()
    parts = []
    for story in root.iter("StoryText"):
        for element in story:
            if element.tag == "ITEXT":
                parts.append(element.get("CH", ""))
            elif element.tag == "tab":
                parts.append("\\t")
            elif element.tag == "para":
                parts.append("\\n")
    return "".join(parts)


def _publish(tmp_path: Path, *, list_style="user", list_leader=None):
    source = tmp_path / "source.sla"
    destination = tmp_path / "published.sla"
    create_test_sla(
        source,
        '[[FIGURE label="fig1" caption="Architecture"]]\n[[LIST_OF_FIGURES]]',
    )
    return publish_sla(
        source,
        destination,
        list_style=list_style,
        list_leader=list_leader,
    )


def _sanl_styles(path: Path):
    tree = ET.parse(path)
    root = tree.getroot()
    return [
        style
        for style in root.iter("STYLE")
        if style.get("NAME", "").startswith("SANL_Automatic_List_")
    ]


def test_default_publication_uses_user_style_without_leader(tmp_path):
    destination = _publish(tmp_path)
    assert not _sanl_styles(destination)


def test_default_user_style_separates_caption_and_page_with_one_space(tmp_path):
    destination = _publish(tmp_path)
    assert "1. Architecture 1" in _list_story(destination)


def test_user_style_with_leader_is_rejected(tmp_path):
    with pytest.raises(ValueError, match="list-leader"):
        _publish(tmp_path, list_style="user", list_leader="dot")


@pytest.mark.parametrize(
    ("leader", "fill"),
    [
        ("dot", "."),
        ("space", " "),
        ("underscore", "_"),
    ],
)
def test_sanl_leader_creates_expected_tab(tmp_path, leader, fill):
    destination = _publish(
        tmp_path,
        list_style="sanl",
        list_leader=leader,
    )
    styles = _sanl_styles(destination)
    assert styles
    tabs = styles[0].findall("Tabs")
    assert len(tabs) == 1
    assert tabs[0].get("Type") == "1"
    assert tabs[0].get("Fill") == fill


def test_sanl_style_defaults_to_dot(tmp_path):
    destination = _publish(
        tmp_path,
        list_style="sanl",
    )
    styles = _sanl_styles(destination)
    assert styles[0].find("Tabs").get("Fill") == "."


def test_sanl_none_has_no_tab_fill(tmp_path):
    destination = _publish(
        tmp_path,
        list_style="sanl",
        list_leader="none",
    )
    styles = _sanl_styles(destination)
    assert styles
    assert styles[0].findall("Tabs") == []
    assert "1. Architecture 1" in _list_story(destination)
