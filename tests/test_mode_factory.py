"""Tests for utils.mode_factory."""

import random
from typing import Type

import pytest

from utils.data_loader import Flashcard
from utils.mode_factory import MODES, available_modes, create_mode
from utils.quiz_modes import AdaptiveMode, QuizMode, RandomMode, SequentialMode

CARDS = [Flashcard(f"q{i}", f"a{i}") for i in range(5)]


@pytest.mark.parametrize(
    "name, expected",
    [
        ("sequential", SequentialMode),
        ("random", RandomMode),
        ("adaptive", AdaptiveMode),
    ],
)
def test_creates_expected_mode(name: str, expected: Type[QuizMode]) -> None:
    assert type(create_mode(name, CARDS)) is expected


@pytest.mark.parametrize("name", ["RANDOM", "Adaptive", "  sequential "])
def test_name_is_case_and_whitespace_insensitive(name: str) -> None:
    assert isinstance(create_mode(name, CARDS), QuizMode)


def test_unknown_mode_lists_choices() -> None:
    with pytest.raises(ValueError, match="Unknown mode 'bogus'") as info:
        create_mode("bogus", CARDS)
    for name in available_modes():
        assert name in str(info.value)


def test_empty_name_rejected() -> None:
    with pytest.raises(ValueError, match="Unknown mode"):
        create_mode("", CARDS)


def test_available_modes_matches_registry() -> None:
    assert available_modes() == list(MODES)
    assert set(available_modes()) == {"sequential", "random", "adaptive"}


def test_empty_deck_rejected() -> None:
    with pytest.raises(ValueError, match="at least one card"):
        create_mode("sequential", [])


def test_rng_is_passed_through() -> None:
    first = create_mode("random", CARDS, random.Random(42))
    second = create_mode("random", CARDS, random.Random(42))
    order_a = [first.next_card() for _ in CARDS]
    order_b = [second.next_card() for _ in CARDS]
    assert order_a == order_b
