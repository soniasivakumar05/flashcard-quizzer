"""Tests for utils.quiz_modes."""

import random
from collections import Counter
from typing import List, Optional, Type

import pytest

from utils.data_loader import Flashcard
from utils.quiz_modes import AdaptiveMode, QuizMode, RandomMode, SequentialMode

ALL_MODES: List[Type[QuizMode]] = [SequentialMode, RandomMode, AdaptiveMode]


def make_cards(n: int) -> List[Flashcard]:
    return [Flashcard(f"q{i}", f"a{i}") for i in range(n)]


def drain(mode: QuizMode, limit: int = 1000) -> List[Flashcard]:
    """Run a mode to completion, answering everything correctly."""
    shown: List[Flashcard] = []
    for _ in range(limit):
        card = mode.next_card()
        if card is None:
            return shown
        shown.append(card)
        mode.record_result(card, True)
    raise AssertionError("quiz did not finish")


class TestAllModes:
    @pytest.mark.parametrize("mode_class", ALL_MODES)
    def test_empty_deck_rejected(self, mode_class: Type[QuizMode]) -> None:
        with pytest.raises(ValueError, match="at least one card"):
            mode_class([])

    @pytest.mark.parametrize("mode_class", ALL_MODES)
    def test_every_card_is_shown(self, mode_class: Type[QuizMode]) -> None:
        cards = make_cards(6)
        shown = drain(mode_class(cards, random.Random(1)))
        assert set(shown) == set(cards)

    @pytest.mark.parametrize("mode_class", ALL_MODES)
    def test_does_not_mutate_input(self, mode_class: Type[QuizMode]) -> None:
        cards = make_cards(6)
        snapshot = list(cards)
        drain(mode_class(cards, random.Random(1)))
        assert cards == snapshot

    @pytest.mark.parametrize("mode_class", ALL_MODES)
    def test_finished_mode_keeps_returning_none(
        self, mode_class: Type[QuizMode]
    ) -> None:
        mode = mode_class(make_cards(2), random.Random(1))
        drain(mode)
        assert mode.next_card() is None
        assert mode.next_card() is None

    @pytest.mark.parametrize("mode_class", ALL_MODES)
    def test_works_without_explicit_rng(self, mode_class: Type[QuizMode]) -> None:
        assert len(drain(mode_class(make_cards(3)))) >= 3

    def test_base_record_result_is_a_noop(self) -> None:
        mode = SequentialMode(make_cards(2))
        mode.record_result(Flashcard("zzz", "zzz"), False)
        assert mode.next_card() == Flashcard("q0", "a0")


class TestSequentialMode:
    def test_deck_order_preserved(self) -> None:
        cards = make_cards(5)
        assert drain(SequentialMode(cards)) == cards

    def test_wrong_answers_do_not_repeat_cards(self) -> None:
        cards = make_cards(3)
        mode = SequentialMode(cards)
        shown = []
        while (card := mode.next_card()) is not None:
            shown.append(card)
            mode.record_result(card, False)
        assert shown == cards

    def test_duplicates_are_kept(self) -> None:
        card = Flashcard("a", "b")
        assert drain(SequentialMode([card, card])) == [card, card]


class TestRandomMode:
    def test_is_a_permutation(self) -> None:
        cards = make_cards(10)
        shown = drain(RandomMode(cards, random.Random(3)))
        assert sorted(shown, key=lambda c: c.front) == sorted(
            cards, key=lambda c: c.front
        )
        assert len(shown) == len(cards)

    def test_same_seed_same_order(self) -> None:
        cards = make_cards(10)
        first = drain(RandomMode(cards, random.Random(42)))
        second = drain(RandomMode(cards, random.Random(42)))
        assert first == second

    def test_order_differs_from_deck_order(self) -> None:
        cards = make_cards(20)
        orders = {
            tuple(drain(RandomMode(cards, random.Random(seed)))) for seed in range(5)
        }
        assert len(orders) > 1
        assert tuple(cards) not in orders


class TestAdaptiveMode:
    def test_all_correct_ends_after_mastery_streak(self) -> None:
        cards = make_cards(4)
        shown = drain(AdaptiveMode(cards, random.Random(1)))
        assert len(shown) == len(cards) * AdaptiveMode.MASTERY_STREAK
        assert Counter(shown) == {c: AdaptiveMode.MASTERY_STREAK for c in cards}

    def test_wrong_answer_raises_weight_above_baseline(self) -> None:
        cards = make_cards(3)
        mode = AdaptiveMode(cards, random.Random(1))
        mode.record_result(cards[0], False)
        assert mode.weight_of(cards[0]) > AdaptiveMode.BASE_WEIGHT
        assert mode.weight_of(cards[1]) == AdaptiveMode.BASE_WEIGHT

    def test_missed_card_outweighs_even_a_previously_correct_card(self) -> None:
        cards = make_cards(2)
        mode = AdaptiveMode(cards, random.Random(1))
        mode.record_result(cards[0], True)  # weight drops below baseline
        mode.record_result(cards[0], False)  # then a miss
        assert mode.weight_of(cards[0]) > AdaptiveMode.BASE_WEIGHT

    def test_correct_answer_lowers_weight(self) -> None:
        cards = make_cards(2)
        mode = AdaptiveMode(cards, random.Random(1))
        mode.record_result(cards[0], True)
        assert mode.weight_of(cards[0]) < AdaptiveMode.BASE_WEIGHT

    def test_weights_stay_within_bounds(self) -> None:
        cards = make_cards(2)
        mode = AdaptiveMode(cards, random.Random(1))
        for _ in range(20):
            mode.record_result(cards[0], False)
        assert mode.weight_of(cards[0]) == AdaptiveMode.MAX_WEIGHT
        for _ in range(20):
            mode.record_result(cards[1], True)
        assert mode.weight_of(cards[1]) == AdaptiveMode.MIN_WEIGHT

    def test_missed_card_is_drawn_more_often(self) -> None:
        cards = make_cards(4)
        mode = AdaptiveMode(cards, random.Random(7))
        mode.record_result(cards[0], False)
        mode._last = None  # remove the no-immediate-repeat effect
        counts: Counter[Flashcard] = Counter()
        for _ in range(2000):
            card = mode.next_card()
            assert card is not None
            counts[card] += 1
            mode._last = None
        assert counts[cards[0]] > 2 * max(counts[c] for c in cards[1:])

    def test_wrong_answer_resets_streak(self) -> None:
        cards = make_cards(2)
        mode = AdaptiveMode(cards, random.Random(1))
        mode.record_result(cards[0], True)
        mode.record_result(cards[0], False)
        mode.record_result(cards[0], True)
        assert not mode.is_mastered(cards[0])
        mode.record_result(cards[0], True)
        assert mode.is_mastered(cards[0])

    def test_quiz_continues_until_missed_card_is_mastered(self) -> None:
        cards = make_cards(3)
        mode = AdaptiveMode(cards, random.Random(5))
        missed_once = False
        shown = 0
        while (card := mode.next_card()) is not None:
            shown += 1
            assert shown < 200
            if card == cards[0] and not missed_once:
                missed_once = True
                mode.record_result(card, False)
            else:
                mode.record_result(card, True)
        assert all(mode.is_mastered(c) for c in cards)
        assert shown > len(cards) * AdaptiveMode.MASTERY_STREAK

    def test_mastered_cards_are_not_shown_again(self) -> None:
        cards = make_cards(2)
        mode = AdaptiveMode(cards, random.Random(2))
        for _ in range(AdaptiveMode.MASTERY_STREAK):
            mode.record_result(cards[0], True)
        for _ in range(20):
            assert mode.next_card() == cards[1]

    def test_no_immediate_repeat_when_alternatives_exist(self) -> None:
        cards = make_cards(3)
        mode = AdaptiveMode(cards, random.Random(9))
        previous: Optional[Flashcard] = None
        for _ in range(200):
            card = mode.next_card()
            assert card is not None
            assert card != previous
            previous = card
            mode.record_result(card, False)

    def test_single_card_deck_repeats_until_mastered(self) -> None:
        card = Flashcard("only", "one")
        mode = AdaptiveMode([card], random.Random(1))
        mode.record_result(mode.next_card() or card, False)
        assert mode.next_card() == card
        assert drain(mode) == [card, card]

    def test_unknown_card_rejected(self) -> None:
        mode = AdaptiveMode(make_cards(2))
        with pytest.raises(ValueError, match="not part of this quiz"):
            mode.record_result(Flashcard("x", "y"), True)
        with pytest.raises(ValueError, match="not part of this quiz"):
            mode.weight_of(Flashcard("x", "y"))

    def test_duplicate_cards_treated_as_one(self) -> None:
        card = Flashcard("a", "b")
        shown = drain(AdaptiveMode([card, card], random.Random(1)))
        assert shown == [card] * AdaptiveMode.MASTERY_STREAK

    def test_same_seed_same_sequence(self) -> None:
        cards = make_cards(5)

        def run() -> List[Flashcard]:
            mode = AdaptiveMode(cards, random.Random(11))
            return drain(mode)

        assert run() == run()

    def test_mastery_possible_after_skip_in_quiz_session(self) -> None:
        """Regression: skipped cards don't prevent mastery when eventually answered."""
        cards = make_cards(2)
        mode = AdaptiveMode(cards, random.Random(42))

        shown = []
        for _ in range(100):
            card = mode.next_card()
            if card is None:
                break
            shown.append(card)

            # Skip card 0 first time, then answer both correctly
            if card == cards[0] and len([c for c in shown if c == cards[0]]) == 1:
                mode.record_result(card, False)  # First encounter: wrong
            else:
                mode.record_result(card, True)

        # Both cards should be mastered
        assert all(mode.is_mastered(c) for c in cards)
        assert len(shown) > 2 * len(cards)  # More than minimum due to replay
