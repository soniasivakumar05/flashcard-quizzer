"""Answer checking for flashcards."""

import unicodedata


def normalize(text: str) -> str:
    """Normalize text for comparison.

    Applies Unicode NFC normalization, case folding, and collapses runs of
    whitespace (including leading and trailing) to single spaces.
    """
    return " ".join(unicodedata.normalize("NFC", text).casefold().split())


def check_answer(expected: str, given: str) -> bool:
    """Return whether ``given`` matches ``expected``.

    The comparison ignores case and extra whitespace. A blank answer is
    never correct. There is no fuzzy matching: a typo is a wrong answer.
    """
    normalized = normalize(given)
    return bool(normalized) and normalized == normalize(expected)
