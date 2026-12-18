"""Factory that creates a quiz mode from its name (e.g. the ``--mode`` flag)."""

import random
from typing import Dict, List, Optional, Sequence, Type

from utils.data_loader import Flashcard
from utils.quiz_modes import AdaptiveMode, QuizMode, RandomMode, SequentialMode

MODES: Dict[str, Type[QuizMode]] = {
    "sequential": SequentialMode,
    "random": RandomMode,
    "adaptive": AdaptiveMode,
}


def available_modes() -> List[str]:
    """Return the supported mode names, e.g. for CLI ``choices``."""
    return list(MODES)


def create_mode(
    name: str,
    cards: Sequence[Flashcard],
    rng: Optional[random.Random] = None,
) -> QuizMode:
    """Create the quiz mode called ``name`` (case-insensitive).

    Raises:
        ValueError: If ``name`` is unknown or ``cards`` is empty.
    """
    mode_class = MODES.get(name.strip().lower())
    if mode_class is None:
        choices = ", ".join(available_modes())
        raise ValueError(f"Unknown mode '{name}'. Choose from: {choices}")
    return mode_class(cards, rng)
