"""Load and validate flashcard decks from JSON files.

Two JSON layouts are supported:

* an array of cards: ``[{"front": "...", "back": "..."}, ...]``
* an object wrapping the array: ``{"cards": [{"front": ..., "back": ...}]}``

Any problem with the file or its contents is reported as a
:class:`FlashcardLoadError` with a single human-readable message.
"""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, List, Union

REQUIRED_FIELDS = ("front", "back")


class FlashcardLoadError(Exception):
    """Raised when a flashcard deck cannot be read or is invalid."""


@dataclass(frozen=True)
class Flashcard:
    """A single flashcard with a prompt (front) and an answer (back)."""

    front: str
    back: str


def load_flashcards(path: Union[str, Path]) -> List[Flashcard]:
    """Load a deck of flashcards from a JSON file.

    Args:
        path: Location of the JSON deck.

    Returns:
        A non-empty list of validated flashcards, in file order.

    Raises:
        FlashcardLoadError: If the file is missing or unreadable, the JSON
            is malformed, the structure is unsupported, the deck is empty,
            or any card is invalid.
    """
    file_path = Path(path)
    data = _read_json(file_path)
    raw_cards = _extract_card_list(data)
    if not raw_cards:
        raise FlashcardLoadError(f"Deck is empty: {file_path} has no cards")
    return [_parse_card(raw, i) for i, raw in enumerate(raw_cards, start=1)]


def _read_json(file_path: Path) -> Any:
    """Read ``file_path`` and parse it as JSON."""
    try:
        text = file_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise FlashcardLoadError(f"File not found: {file_path}") from None
    except IsADirectoryError:
        raise FlashcardLoadError(
            f"Expected a file but found a directory: {file_path}"
        ) from None
    except UnicodeDecodeError:
        raise FlashcardLoadError(f"File is not valid UTF-8 text: {file_path}") from None
    except OSError as exc:
        raise FlashcardLoadError(
            f"Could not read {file_path}: {exc.strerror or exc}"
        ) from exc

    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise FlashcardLoadError(
            f"Invalid JSON in {file_path} at line {exc.lineno}, "
            f"column {exc.colno}: {exc.msg}"
        ) from exc


def _extract_card_list(data: Any) -> List[Any]:
    """Return the raw card list from either supported layout."""
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        if "cards" not in data:
            raise FlashcardLoadError(
                "Unsupported deck format: JSON object must have a " "'cards' key"
            )
        cards = data["cards"]
        if not isinstance(cards, list):
            raise FlashcardLoadError(
                "Unsupported deck format: 'cards' must be a list, "
                f"got {type(cards).__name__}"
            )
        return cards
    raise FlashcardLoadError(
        "Unsupported deck format: expected a JSON array of cards or an "
        f"object with a 'cards' list, got {type(data).__name__}"
    )


def _parse_card(raw: Any, index: int) -> Flashcard:
    """Validate one raw card; ``index`` is its 1-based position."""
    if not isinstance(raw, dict):
        raise FlashcardLoadError(
            f"Card {index}: expected an object with 'front' and 'back', "
            f"got {type(raw).__name__}"
        )
    values = {}
    for field in REQUIRED_FIELDS:
        if field not in raw:
            raise FlashcardLoadError(f"Card {index}: missing required field '{field}'")
        value = raw[field]
        if not isinstance(value, str):
            raise FlashcardLoadError(
                f"Card {index}: field '{field}' must be a string, "
                f"got {type(value).__name__}"
            )
        value = value.strip()
        if not value:
            raise FlashcardLoadError(f"Card {index}: field '{field}' must not be empty")
        values[field] = value
    return Flashcard(front=values["front"], back=values["back"])
