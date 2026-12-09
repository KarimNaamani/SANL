"""
Tests for SANL configuration loading.
"""

from pathlib import Path

import pytest

from sanl.model import Configuration


def test_configuration_defaults() -> None:
    configuration = Configuration()

    assert configuration.language == "fr"
    assert configuration.numbering_strategy == "global"


def test_configuration_loads_toml(tmp_path: Path) -> None:
    configuration_file = (
        tmp_path / "sanl.toml"
    )

    configuration_file.write_text(
        """
[sanl]
language = "en"
numbering_strategy = "chapter"
""".strip(),
        encoding="utf-8",
    )

    configuration = Configuration.from_toml(
        configuration_file
    )

    assert configuration.language == "en"
    assert configuration.numbering_strategy == "chapter"


def test_configuration_uses_defaults_for_missing_values(
    tmp_path: Path,
) -> None:
    configuration_file = (
        tmp_path / "sanl.toml"
    )

    configuration_file.write_text(
        """
[sanl]
language = "en"
""".strip(),
        encoding="utf-8",
    )

    configuration = Configuration.from_toml(
        configuration_file
    )

    assert configuration.language == "en"
    assert configuration.numbering_strategy == "global"


def test_configuration_accepts_empty_sanl_section(
    tmp_path: Path,
) -> None:
    configuration_file = (
        tmp_path / "sanl.toml"
    )

    configuration_file.write_text(
        """
[sanl]
""".strip(),
        encoding="utf-8",
    )

    configuration = Configuration.from_toml(
        configuration_file
    )

    assert configuration.language == "fr"
    assert configuration.numbering_strategy == "global"


def test_configuration_rejects_invalid_numbering_strategy(
    tmp_path: Path,
) -> None:
    configuration_file = (
        tmp_path / "sanl.toml"
    )

    configuration_file.write_text(
        """
[sanl]
numbering_strategy = "invalid"
""".strip(),
        encoding="utf-8",
    )

    with pytest.raises(
        ValueError,
        match="numbering_strategy",
    ):
        Configuration.from_toml(
            configuration_file
        )


def test_configuration_rejects_invalid_language_type(
    tmp_path: Path,
) -> None:
    configuration_file = (
        tmp_path / "sanl.toml"
    )

    configuration_file.write_text(
        """
[sanl]
language = 42
""".strip(),
        encoding="utf-8",
    )

    with pytest.raises(
        ValueError,
        match="language",
    ):
        Configuration.from_toml(
            configuration_file
        )


def test_configuration_rejects_invalid_numbering_type(
    tmp_path: Path,
) -> None:
    configuration_file = (
        tmp_path / "sanl.toml"
    )

    configuration_file.write_text(
        """
[sanl]
numbering_strategy = true
""".strip(),
        encoding="utf-8",
    )

    with pytest.raises(
        ValueError,
        match="numbering_strategy",
    ):
        Configuration.from_toml(
            configuration_file
        )


def test_configuration_rejects_non_table_sanl_section(
    tmp_path: Path,
) -> None:
    configuration_file = (
        tmp_path / "sanl.toml"
    )

    configuration_file.write_text(
        """
sanl = "invalid"
""".strip(),
        encoding="utf-8",
    )

    with pytest.raises(
        ValueError,
        match="sanl",
    ):
        Configuration.from_toml(
            configuration_file
        )