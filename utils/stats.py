"""Session statistics for the quiz."""

import time
from collections import Counter
from typing import Callable, List, Optional

from utils.data_loader import Flashcard


class SessionStats:
    """Tracks results for one quiz session. Performs no I/O."""

    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        """Start tracking; ``clock`` is injectable for deterministic tests."""
        self._clock = clock
        self._start = clock()
        self._end: Optional[float] = None
        self.correct = 0
        self.wrong = 0
        self.skipped = 0
        self._missed: "Counter[str]" = Counter()

    def record_correct(self) -> None:
        self.correct += 1

    def record_wrong(self, card: Flashcard) -> None:
        self.wrong += 1
        self._missed[card.front] += 1

    def record_skip(self) -> None:
        self.skipped += 1

    def finish(self) -> None:
        """Stop the clock. Calling it again keeps the first end time."""
        if self._end is None:
            self._end = self._clock()

    @property
    def answered(self) -> int:
        """Number of cards answered (right or wrong), not counting skips."""
        return self.correct + self.wrong

    @property
    def accuracy(self) -> Optional[float]:
        """Percentage of answered cards that were correct, or ``None``."""
        if self.answered == 0:
            return None
        return 100.0 * self.correct / self.answered

    @property
    def duration(self) -> float:
        """Elapsed seconds (up to now if the session isn't finished)."""
        end = self._end if self._end is not None else self._clock()
        return end - self._start

    @property
    def missed_cards(self) -> List[str]:
        """Fronts of missed cards, most-missed first."""
        return [front for front, _ in self._missed.most_common()]

    def summary(self) -> str:
        """Return a human-readable summary of the session."""
        accuracy = "n/a" if self.accuracy is None else f"{self.accuracy:.1f}%"
        lines = [
            "--- Quiz summary ---",
            f"Answered: {self.answered} "
            f"(correct: {self.correct}, wrong: {self.wrong})",
            f"Skipped:  {self.skipped}",
            f"Accuracy: {accuracy}",
            f"Time:     {self.duration:.1f}s",
        ]
        if self._missed:
            lines.append("Missed cards:")
            for front, count in self._missed.most_common():
                suffix = f" (x{count})" if count > 1 else ""
                lines.append(f"  - {front}{suffix}")
        return "\n".join(lines)
