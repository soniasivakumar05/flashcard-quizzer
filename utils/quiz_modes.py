"""Quiz modes, implemented with the Strategy pattern.

Each mode decides which flashcard to show next. The quiz loop (the
Strategy's context) only calls :meth:`QuizMode.next_card` and
:meth:`QuizMode.record_result`, so it never needs to know which mode is
running.
"""

import random
from abc import ABC, abstractmethod
from collections import deque
from typing import Deque, Dict, List, Optional, Sequence

from utils.data_loader import Flashcard


class QuizMode(ABC):
    """Strategy interface: chooses the next card to show."""

    def __init__(
        self, cards: Sequence[Flashcard], rng: Optional[random.Random] = None
    ) -> None:
        """Create a mode over ``cards``.

        Args:
            cards: The deck. It is copied, never mutated.
            rng: Random source, injectable so tests are deterministic.

        Raises:
            ValueError: If the deck is empty.
        """
        if not cards:
            raise ValueError("A quiz needs at least one card")
        self._cards: List[Flashcard] = list(cards)
        self._rng = rng if rng is not None else random.Random()

    @abstractmethod
    def next_card(self) -> Optional[Flashcard]:
        """Return the next card, or ``None`` when the quiz is over."""

    def record_result(self, card: Flashcard, correct: bool) -> None:
        """Report whether the user answered ``card`` correctly.

        The default does nothing; modes that adapt override it.
        """


class _SinglePassMode(QuizMode):
    """Shows every card exactly once, in the order from ``_order``."""

    def __init__(
        self, cards: Sequence[Flashcard], rng: Optional[random.Random] = None
    ) -> None:
        super().__init__(cards, rng)
        self._queue: Deque[Flashcard] = deque(self._order())

    @abstractmethod
    def _order(self) -> List[Flashcard]:
        """Return the cards in the order they should be shown."""

    def next_card(self) -> Optional[Flashcard]:
        return self._queue.popleft() if self._queue else None


class SequentialMode(_SinglePassMode):
    """Shows each card once, in deck order."""

    def _order(self) -> List[Flashcard]:
        return list(self._cards)


class RandomMode(_SinglePassMode):
    """Shows each card once, in shuffled order."""

    def _order(self) -> List[Flashcard]:
        shuffled = list(self._cards)
        self._rng.shuffle(shuffled)
        return shuffled


class AdaptiveMode(QuizMode):
    """Repeats cards the user misses until every card is mastered.

    Each card has a selection weight. A wrong answer sets the weight to at
    least twice the baseline, so missed cards are always drawn more often
    than unseen or correctly answered cards. A correct answer lowers the
    weight. A card is mastered after ``MASTERY_STREAK`` correct answers in
    a row; a wrong answer resets that streak. The quiz ends when every
    card is mastered.

    Identical cards (same front and back) are treated as one card.
    """

    BASE_WEIGHT = 1.0
    WRONG_FACTOR = 2.0
    CORRECT_FACTOR = 0.5
    MAX_WEIGHT = 16.0
    MIN_WEIGHT = 0.1
    MASTERY_STREAK = 2

    def __init__(
        self, cards: Sequence[Flashcard], rng: Optional[random.Random] = None
    ) -> None:
        super().__init__(cards, rng)
        self._unique: List[Flashcard] = list(dict.fromkeys(self._cards))
        self._weights: Dict[Flashcard, float] = {
            card: self.BASE_WEIGHT for card in self._unique
        }
        self._streaks: Dict[Flashcard, int] = {card: 0 for card in self._unique}
        self._last: Optional[Flashcard] = None

    def weight_of(self, card: Flashcard) -> float:
        """Return the current selection weight of ``card``."""
        return self._weights[self._known(card)]

    def is_mastered(self, card: Flashcard) -> bool:
        """Return whether ``card`` has reached the mastery streak."""
        return self._streaks[self._known(card)] >= self.MASTERY_STREAK

    def next_card(self) -> Optional[Flashcard]:
        pending = [c for c in self._unique if not self.is_mastered(c)]
        if not pending:
            return None
        if len(pending) > 1 and self._last in pending:
            pending.remove(self._last)  # type: ignore[arg-type]
        weights = [self._weights[c] for c in pending]
        card = self._rng.choices(pending, weights=weights, k=1)[0]
        self._last = card
        return card

    def record_result(self, card: Flashcard, correct: bool) -> None:
        card = self._known(card)
        if correct:
            self._streaks[card] += 1
            self._weights[card] = max(
                self.MIN_WEIGHT, self._weights[card] * self.CORRECT_FACTOR
            )
        else:
            self._streaks[card] = 0
            boosted = max(self._weights[card], self.BASE_WEIGHT)
            self._weights[card] = min(self.MAX_WEIGHT, boosted * self.WRONG_FACTOR)

    def _known(self, card: Flashcard) -> Flashcard:
        if card not in self._weights:
            raise ValueError(f"Card is not part of this quiz: {card.front!r}")
        return card
