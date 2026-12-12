from pathlib import Path

import pytest

from bpe_toy.__main__ import main


def test_default_demo_keeps_upstream_merge_order(capsys: pytest.CaptureFixture[str]) -> None:
    assert main([]) == 0
    assert capsys.readouterr().out.splitlines() == [
        "('e', 's')",
        "('es', 't</w>')",
        "('l', 'o')",
        "('n', 'e')",
        "('ne', 'w')",
        "('new', 'est</w>')",
        "('lo', 'w</w>')",
        "('w', 'i')",
        "('wi', 'd')",
        "('wid', 'est</w>')",
        "('lo', 'w')",
        "('low', 'e')",
        "('lowe', 'r</w>')",
    ]


def test_cli_reads_utf8_and_merges_literal_backslash(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    corpus = tmp_path / "corpus with spaces.txt"
    corpus.write_text("猫猫 猫猫\n\\n \\n", encoding="utf-8")

    assert main(["--input", str(corpus), "--merges", "2", "--min-frequency", "2"]) == 0
    assert capsys.readouterr().out.splitlines() == ["('猫', '猫</w>')", "('\\\\', 'n</w>')"]


@pytest.mark.parametrize(
    ("content", "expected_error"),
    [(None, "corpus.txt"), (b"\xff", "utf-8")],
    ids=["missing-file", "invalid-utf8"],
)
def test_cli_reports_input_file_errors(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], content: bytes | None, expected_error: str
) -> None:
    corpus = tmp_path / "corpus.txt"
    if content is not None:
        corpus.write_bytes(content)

    with pytest.raises(SystemExit) as error:
        main(["--input", str(corpus)])
    assert error.value.code == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "error:" in captured.err
    assert expected_error in captured.err
