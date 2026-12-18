"""Tests for utils.cli and main.py."""

import io
import json
import runpy
import subprocess
import sys
from pathlib import Path
from typing import List

import pytest

from tests.helpers import Output, ScriptedInput
from utils.cli import build_parser, run
from utils.data_loader import load_flashcards

ROOT = Path(__file__).resolve().parent.parent
GLOSSARY = ROOT / "data" / "glossary.json"
PYTHON_BASICS = ROOT / "data" / "python_basics.json"


def correct_answers(path: Path) -> List[str]:
    return [card.back for card in load_flashcards(path)]


class TestParser:
    def test_defaults(self) -> None:
        args = build_parser().parse_args(["-f", "deck.json"])
        assert args.mode == "sequential"
        assert args.file == "deck.json"
        assert args.seed is None

    def test_long_flags(self) -> None:
        args = build_parser().parse_args(
            ["--mode", "random", "--file", "d.json", "--seed", "5"]
        )
        assert (args.mode, args.file, args.seed) == ("random", "d.json", 5)

    def test_short_flags(self) -> None:
        args = build_parser().parse_args(["-m", "adaptive", "-f", "d.json"])
        assert (args.mode, args.file) == ("adaptive", "d.json")

    def test_invalid_mode_exits_with_usage_error(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with pytest.raises(SystemExit) as info:
            build_parser().parse_args(["-m", "bogus", "-f", "d.json"])
        assert info.value.code == 2
        assert "invalid choice" in capsys.readouterr().err

    def test_file_is_required(self) -> None:
        with pytest.raises(SystemExit) as info:
            build_parser().parse_args([])
        assert info.value.code == 2

    def test_help_lists_flags_and_commands(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with pytest.raises(SystemExit) as info:
            build_parser().parse_args(["--help"])
        assert info.value.code == 0
        out = capsys.readouterr().out
        for text in ["--mode", "--file", "--seed", ":quit", "sequential"]:
            assert text in out


class TestRun:
    def test_full_sequential_quiz(self) -> None:
        out = Output()
        code = run(
            ["-m", "sequential", "-f", str(GLOSSARY)],
            input_fn=ScriptedInput(*correct_answers(GLOSSARY)),
            output_fn=out,
        )
        assert code == 0
        assert "Loaded 10 cards. Mode: sequential." in out.text
        assert "Accuracy: 100.0%" in out.text

    def test_object_format_deck(self) -> None:
        out = Output()
        code = run(
            ["-f", str(PYTHON_BASICS)],
            input_fn=ScriptedInput(*correct_answers(PYTHON_BASICS)),
            output_fn=out,
        )
        assert code == 0
        assert "Loaded 8 cards." in out.text

    def test_adaptive_mode_runs_until_mastery(self) -> None:
        out = Output()
        answers = correct_answers(PYTHON_BASICS)
        code = run(
            ["-m", "adaptive", "-f", str(PYTHON_BASICS), "--seed", "1"],
            input_fn=lambda prompt: _answer_from_output(out, answers_by_front()),
            output_fn=out,
        )
        assert code == 0
        assert out.text.count("Correct!") == len(answers) * 2

    def test_quit_exits_zero_with_summary(self) -> None:
        out = Output()
        code = run(
            ["-f", str(GLOSSARY)],
            input_fn=ScriptedInput(":quit"),
            output_fn=out,
        )
        assert code == 0
        assert "--- Quiz summary ---" in out.text

    def test_ctrl_c_exits_zero_with_summary(self) -> None:
        out = Output()
        code = run(
            ["-f", str(GLOSSARY)],
            input_fn=ScriptedInput(KeyboardInterrupt),
            output_fn=out,
        )
        assert code == 0
        assert "Quiz interrupted." in out.text

    def test_same_seed_gives_same_random_order(self) -> None:
        def questions(seed: str) -> List[str]:
            out = Output()
            run(
                ["-m", "random", "-f", str(GLOSSARY), "--seed", seed],
                input_fn=ScriptedInput(*[""] * 10),
                output_fn=out,
            )
            return out.lines

        assert questions("3") == questions("3")
        assert questions("3") != questions("4")

    def test_missing_file_returns_one_with_error(self, tmp_path: Path) -> None:
        errors: List[str] = []
        code = run(
            ["-f", str(tmp_path / "nope.json")],
            output_fn=Output(),
            error_fn=errors.append,
        )
        assert code == 1
        assert errors and errors[0].startswith("Error: File not found")

    def test_invalid_json_returns_one(self, tmp_path: Path) -> None:
        bad = tmp_path / "bad.json"
        bad.write_text("[{", encoding="utf-8")
        errors: List[str] = []
        code = run(["-f", str(bad)], output_fn=Output(), error_fn=errors.append)
        assert code == 1
        assert "Invalid JSON" in errors[0]

    def test_missing_field_returns_one(self, tmp_path: Path) -> None:
        bad = tmp_path / "bad.json"
        bad.write_text(json.dumps([{"front": "only"}]), encoding="utf-8")
        errors: List[str] = []
        code = run(["-f", str(bad)], output_fn=Output(), error_fn=errors.append)
        assert code == 1
        assert "Card 1: missing required field 'back'" in errors[0]

    def test_default_io_uses_stdin_stdout_stderr(
        self,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
        tmp_path: Path,
    ) -> None:
        monkeypatch.setattr(sys, "stdin", io.StringIO(":quit\n"))
        assert run(["-f", str(GLOSSARY)]) == 0
        assert "--- Quiz summary ---" in capsys.readouterr().out

        assert run(["-f", str(tmp_path / "missing.json")]) == 1
        assert "Error: File not found" in capsys.readouterr().err


def answers_by_front() -> "dict[str, str]":
    return {c.front: c.back for c in load_flashcards(PYTHON_BASICS)}


def _answer_from_output(out: Output, answers: "dict[str, str]") -> str:
    """Answer correctly by looking up the question printed last."""
    return answers[out.lines[-1]]


class TestMain:
    def test_main_help_via_runpy(
        self,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        monkeypatch.setattr(sys, "argv", ["main.py", "--help"])
        with pytest.raises(SystemExit) as info:
            runpy.run_path(str(ROOT / "main.py"), run_name="__main__")
        assert info.value.code == 0
        assert "--mode" in capsys.readouterr().out

    def test_main_as_subprocess(self) -> None:
        result = subprocess.run(
            [sys.executable, "main.py", "-m", "sequential", "-f", "data/glossary.json"],
            input="API\n:quit\n",
            capture_output=True,
            text=True,
            cwd=ROOT,
            timeout=30,
        )
        assert result.returncode == 0
        assert "--- Quiz summary ---" in result.stdout
        assert result.stderr == ""

    def test_main_subprocess_missing_file(self) -> None:
        result = subprocess.run(
            [sys.executable, "main.py", "-f", "data/does_not_exist.json"],
            capture_output=True,
            text=True,
            cwd=ROOT,
            timeout=30,
        )
        assert result.returncode == 1
        assert "Error: File not found" in result.stderr
        assert "Traceback" not in result.stderr
