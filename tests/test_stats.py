"""Tests for utils.stats."""

from typing import Iterator, List

from utils.data_loader import Flashcard
from utils.stats import SessionStats

CARD_A = Flashcard("A", "a")
CARD_B = Flashcard("B", "b")


def fake_clock(times: List[float]) -> "Iterator[float]":
    return iter(times)


def test_initial_state() -> None:
    stats = SessionStats()
    assert (stats.correct, stats.wrong, stats.skipped) == (0, 0, 0)
    assert stats.answered == 0
    assert stats.missed_cards == []


def test_accuracy_is_none_without_answers() -> None:
    stats = SessionStats()
    stats.record_skip()
    assert stats.accuracy is None
    assert "Accuracy: n/a" in stats.summary()


def test_counts_and_accuracy() -> None:
    stats = SessionStats()
    stats.record_correct()
    stats.record_correct()
    stats.record_wrong(CARD_A)
    stats.record_skip()
    assert stats.answered == 3
    assert stats.skipped == 1
    assert stats.accuracy is not None
    assert abs(stats.accuracy - 66.666) < 0.01
    assert "Accuracy: 66.7%" in stats.summary()


def test_skips_do_not_affect_accuracy() -> None:
    stats = SessionStats()
    stats.record_correct()
    stats.record_skip()
    stats.record_skip()
    assert stats.accuracy == 100.0


def test_missed_cards_ordered_by_count() -> None:
    stats = SessionStats()
    stats.record_wrong(CARD_A)
    stats.record_wrong(CARD_B)
    stats.record_wrong(CARD_B)
    assert stats.missed_cards == ["B", "A"]
    summary = stats.summary()
    assert "Missed cards:" in summary
    assert "  - B (x2)" in summary
    assert "  - A\n" in summary + "\n"


def test_no_missed_section_when_all_correct() -> None:
    stats = SessionStats()
    stats.record_correct()
    assert "Missed cards" not in stats.summary()


def test_duration_uses_injected_clock() -> None:
    ticks = fake_clock([10.0, 12.5])
    stats = SessionStats(clock=lambda: next(ticks))
    stats.finish()
    assert stats.duration == 2.5


def test_finish_keeps_first_end_time() -> None:
    ticks = fake_clock([0.0, 5.0, 99.0])
    stats = SessionStats(clock=lambda: next(ticks))
    stats.finish()
    stats.finish()
    assert stats.duration == 5.0


def test_duration_before_finish_uses_current_time() -> None:
    ticks = fake_clock([1.0, 4.0])
    stats = SessionStats(clock=lambda: next(ticks))
    assert stats.duration == 3.0
