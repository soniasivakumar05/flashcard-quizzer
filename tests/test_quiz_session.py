"""Tests for utils.quiz_session."""

import random
from typing import List

from tests.helpers import Output, ScriptedInput
from utils.data_loader import Flashcard
from utils.quiz_modes import AdaptiveMode, QuizMode, SequentialMode
from utils.quiz_session import QuizSession
from utils.stats import SessionStats

CARDS: List[Flashcard] = [
    Flashcard("API", "Application Programming Interface"),
    Flashcard("DNS", "Domain Name System"),
    Flashcard("RAM", "Random Access Memory"),
]


def run_session(mode: QuizMode, *script: object) -> "tuple[SessionStats, Output]":
    out = Output()
    session = QuizSession(
        mode,
        input_fn=ScriptedInput(*script),  # type: ignore[arg-type]
        output_fn=out,
    )
    return session.run(), out


def test_all_correct() -> None:
    stats, out = run_session(
        SequentialMode(CARDS),
        "application programming interface",
        "Domain Name System",
        "  random access memory ",
    )
    assert (stats.correct, stats.wrong, stats.skipped) == (3, 0, 0)
    assert out.text.count("Correct!") == 3
    assert "Accuracy: 100.0%" in out.text


def test_wrong_answers_show_the_correct_answer() -> None:
    stats, out = run_session(SequentialMode(CARDS), "x", "y", "z")
    assert (stats.correct, stats.wrong) == (0, 3)
    assert "Incorrect. Answer: Application Programming Interface" in out.text
    assert "Missed cards:" in out.text
    assert "Accuracy: 0.0%" in out.text


def test_questions_are_shown_in_order() -> None:
    _, out = run_session(SequentialMode(CARDS), "", "", "")
    shown = [line for line in out.lines if line in {"API", "DNS", "RAM"}]
    assert shown == ["API", "DNS", "RAM"]


def test_blank_answer_counts_as_wrong() -> None:
    stats, _ = run_session(SequentialMode(CARDS[:1]), "")
    assert stats.wrong == 1


def test_quit_command_ends_early_with_summary() -> None:
    stats, out = run_session(
        SequentialMode(CARDS), "application programming interface", ":quit"
    )
    assert stats.correct == 1
    assert stats.answered == 1
    assert "Quitting early." in out.text
    assert "--- Quiz summary ---" in out.text
    assert "RAM" not in out.lines


def test_short_quit_command_and_case_insensitive() -> None:
    stats, _ = run_session(SequentialMode(CARDS), " :Q ")
    assert stats.answered == 0


def test_skip_is_not_counted_as_wrong() -> None:
    stats, out = run_session(SequentialMode(CARDS[:2]), ":skip", "x")
    assert (stats.skipped, stats.wrong, stats.correct) == (1, 1, 0)
    assert "Skipped. Answer: Application Programming Interface" in out.text
    assert "API" not in stats.missed_cards


def test_card_whose_answer_is_quit_can_still_be_answered() -> None:
    card = Flashcard("Which command stops vim?", "quit")
    stats, _ = run_session(SequentialMode([card]), "quit")
    assert stats.correct == 1


def test_keyboard_interrupt_shows_summary_without_traceback() -> None:
    stats, out = run_session(
        SequentialMode(CARDS), "Domain Name System", KeyboardInterrupt
    )
    assert "Quiz interrupted." in out.text
    assert "--- Quiz summary ---" in out.text
    assert stats.answered == 1


def test_eof_shows_summary() -> None:
    stats, out = run_session(SequentialMode(CARDS), "x")
    assert "Quiz interrupted." in out.text
    assert stats.wrong == 1


def test_interrupt_before_any_answer() -> None:
    stats, out = run_session(SequentialMode(CARDS), KeyboardInterrupt)
    assert stats.answered == 0
    assert "Accuracy: n/a" in out.text


def test_prompt_is_passed_to_input() -> None:
    script = ScriptedInput("x")
    QuizSession(SequentialMode(CARDS[:1]), input_fn=script, output_fn=Output()).run()
    assert script.prompts == ["> "]


def test_adaptive_mode_repeats_missed_card() -> None:
    card = CARDS[0]
    mode = AdaptiveMode([card], random.Random(1))
    stats, out = run_session(mode, "wrong", card.back, card.back)
    assert (stats.correct, stats.wrong) == (2, 1)
    assert out.lines.count(card.front) == 3


def test_adaptive_skip_does_not_report_a_result() -> None:
    card = CARDS[0]
    mode = AdaptiveMode([card], random.Random(1))
    run_session(mode, ":skip", ":quit")
    assert mode.weight_of(card) == AdaptiveMode.BASE_WEIGHT


def test_uses_provided_stats_object() -> None:
    stats = SessionStats()
    session = QuizSession(
        SequentialMode(CARDS[:1]),
        stats=stats,
        input_fn=ScriptedInput("Application Programming Interface"),
        output_fn=Output(),
    )
    assert session.run() is stats
    assert stats.correct == 1
