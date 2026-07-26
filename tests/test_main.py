import sys

import pytest

from fguess import main


@pytest.fixture
def mock_argv(monkeypatch):
    def _mock_argv(args):
        monkeypatch.setattr(sys, "argv", ["fguess.py"] + args)

    return _mock_argv


@pytest.fixture
def mock_input(monkeypatch):
    """Answer each input() call with the next response, then signal EOF."""

    def _mock_input(*responses):
        replies = iter(responses)

        def fake_input(prompt=""):
            try:
                return next(replies)
            except StopIteration:
                raise EOFError from None

        monkeypatch.setattr("builtins.input", fake_input)

    return _mock_input


def test_main_with_command_line_argument_with_results(mock_argv, capsys):
    mock_argv(["42"])
    main()
    captured = capsys.readouterr()
    assert "Input: '42'" in captured.out
    assert "-" * 40 in captured.out
    assert "→" in captured.out
    assert "variable =" in captured.out


def test_main_with_command_line_argument_no_results(mock_argv, capsys):
    mock_argv(["hello"])
    with pytest.raises(SystemExit) as excinfo:
        main()
    assert excinfo.value.code == 1
    captured = capsys.readouterr()
    assert "Input: 'hello'" in captured.out
    assert "No format specifications found" in captured.out


@pytest.mark.parametrize("flag", ["--help", "-h"])
def test_main_with_help(mock_argv, capsys, flag):
    mock_argv([flag])
    main()
    captured = capsys.readouterr()
    assert "Usage:" in captured.out
    assert "Input:" not in captured.out


def test_main_with_too_many_arguments(mock_argv):
    mock_argv(["42", "99"])
    with pytest.raises(SystemExit) as excinfo:
        main()
    assert "one string" in str(excinfo.value)


def test_main_interactive_mode_with_results(mock_argv, mock_input, capsys):
    mock_argv([])
    mock_input("123.45")
    main()
    captured = capsys.readouterr()
    assert "Paste an example of formatted output" in captured.out
    assert "Input: '123.45'" in captured.out
    assert "-" * 40 in captured.out
    assert "→" in captured.out


def test_main_interactive_mode_analyzes_each_string(mock_argv, mock_input, capsys):
    mock_argv([])
    mock_input("42", "123.45")
    main()
    captured = capsys.readouterr()
    assert "Input: '42'" in captured.out
    assert "Input: '123.45'" in captured.out
    assert "=" * 40 in captured.out


@pytest.mark.parametrize("response", ["quit", "QUIT"])
def test_main_interactive_mode_quit(mock_argv, mock_input, capsys, response):
    mock_argv([])
    mock_input(response, "42")
    main()
    captured = capsys.readouterr()
    assert "Paste an example of formatted output" in captured.out
    # Quitting stops before analyzing anything, including later responses
    assert "Input:" not in captured.out
    assert "→" not in captured.out


def test_main_interactive_mode_no_results(mock_argv, mock_input, capsys):
    mock_argv([])
    mock_input("nonexistent")
    main()
    captured = capsys.readouterr()
    assert "Input: 'nonexistent'" in captured.out
    assert "No format specifications found" in captured.out


def test_main_interactive_empty_input(mock_argv, mock_input, capsys):
    mock_argv([])
    mock_input("")
    main()
    captured = capsys.readouterr()
    assert "Input: ''" in captured.out
    assert "No format specifications found" in captured.out


def test_main_empty_input(mock_argv, capsys):
    mock_argv([""])
    with pytest.raises(SystemExit):
        main()
    captured = capsys.readouterr()
    assert "Input: ''" in captured.out
    assert "No format specifications found" in captured.out


def test_main_duplicate_formats_deduplication(mock_argv, capsys):
    mock_argv(["42"])
    main()
    captured = capsys.readouterr()
    format_lines = [line for line in captured.out.split("\n") if "→" in line]
    assert len(format_lines) == len(set(format_lines))


def test_main_output_formatting(mock_argv, capsys):
    mock_argv(["$123.45"])
    main()
    captured = capsys.readouterr()
    lines = captured.out.split("\n")

    input_line = next((line for line in lines if line.startswith("Input:")), None)
    assert input_line == "Input: '$123.45'"

    separator_line = next((line for line in lines if line == "-" * 40), None)
    assert separator_line is not None

    format_lines = [line for line in lines if "→" in line]
    assert len(format_lines) > 0

    for format_line in format_lines:
        # Check format: "type     → format_spec"
        parts = format_line.split("→")
        assert len(parts) == 2
        type_part = parts[0].strip()
        assert type_part in ["str", "int", "float", "datetime"]


def test_main_test_value_generation(mock_argv, capsys):
    mock_argv(["0x42"])
    main()
    captured = capsys.readouterr()

    example_lines = [
        line for line in captured.out.split("\n") if "e.g., variable =" in line
    ]
    assert len(example_lines) > 0
    assert any("66" in line for line in example_lines)  # 0x42 = 66


def test_main_datetime_format_display(mock_argv, capsys):
    mock_argv(["2030-01-24"])
    main()
    captured = capsys.readouterr()
    assert "datetime" in captured.out
    assert "%Y-%m-%d" in captured.out
    assert "datetime.datetime" in captured.out or "2030" in captured.out


def test_main_multiple_format_types(mock_argv, capsys):
    mock_argv(["  42  "])
    main()
    captured = capsys.readouterr()

    format_lines = [line for line in captured.out.split("\n") if "→" in line]
    format_types = {line.split("→")[0].strip() for line in format_lines}

    assert len(format_types) >= 2
    assert "int" in format_types or "str" in format_types


def test_main_special_characters_in_input(mock_argv, capsys):
    special_input = "Price: $1,234.56€"
    mock_argv([special_input])
    main()
    captured = capsys.readouterr()
    assert f"Input: '{special_input}'" in captured.out
    assert "€" in captured.out
