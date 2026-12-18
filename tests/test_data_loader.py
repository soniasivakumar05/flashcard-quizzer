"""Tests for utils.data_loader."""

import json
from pathlib import Path
from typing import Any

import pytest

from utils.data_loader import Flashcard, FlashcardLoadError, load_flashcards

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def write_json(tmp_path: Path, content: Any) -> Path:
    path = tmp_path / "deck.json"
    path.write_text(json.dumps(content), encoding="utf-8")
    return path


def write_text(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "deck.json"
    path.write_text(text, encoding="utf-8")
    return path


class TestHappyPath:
    def test_load_array_format_sample(self) -> None:
        cards = load_flashcards(DATA_DIR / "glossary.json")
        assert len(cards) == 10
        assert cards[0] == Flashcard("API", "Application Programming Interface")

    def test_load_object_format_sample(self) -> None:
        cards = load_flashcards(DATA_DIR / "python_basics.json")
        assert len(cards) == 8
        assert cards[0] == Flashcard("Which keyword defines a function?", "def")

    def test_accepts_str_path(self, tmp_path: Path) -> None:
        path = write_json(tmp_path, [{"front": "a", "back": "b"}])
        assert load_flashcards(str(path)) == [Flashcard("a", "b")]

    def test_preserves_file_order(self, tmp_path: Path) -> None:
        raw = [{"front": str(i), "back": str(i)} for i in range(5)]
        cards = load_flashcards(write_json(tmp_path, raw))
        assert [c.front for c in cards] == ["0", "1", "2", "3", "4"]

    def test_strips_whitespace(self, tmp_path: Path) -> None:
        path = write_json(tmp_path, [{"front": "  a \n", "back": "\tb "}])
        assert load_flashcards(path) == [Flashcard("a", "b")]

    def test_ignores_extra_fields(self, tmp_path: Path) -> None:
        raw = [{"front": "a", "back": "b", "hint": "h", "id": 7}]
        assert load_flashcards(write_json(tmp_path, raw)) == [Flashcard("a", "b")]

    def test_extra_top_level_keys_in_object_format(self, tmp_path: Path) -> None:
        raw = {"title": "T", "cards": [{"front": "a", "back": "b"}]}
        assert load_flashcards(write_json(tmp_path, raw)) == [Flashcard("a", "b")]

    def test_unicode_content(self, tmp_path: Path) -> None:
        path = tmp_path / "deck.json"
        path.write_text(
            json.dumps([{"front": "日本", "back": "Japan ✓"}], ensure_ascii=False),
            encoding="utf-8",
        )
        assert load_flashcards(path) == [Flashcard("日本", "Japan ✓")]

    def test_duplicates_allowed(self, tmp_path: Path) -> None:
        raw = [{"front": "a", "back": "b"}] * 2
        assert len(load_flashcards(write_json(tmp_path, raw))) == 2

    def test_flashcard_is_immutable(self) -> None:
        card = Flashcard("a", "b")
        with pytest.raises(AttributeError):
            card.front = "x"  # type: ignore[misc]


class TestFileErrors:
    def test_missing_file(self, tmp_path: Path) -> None:
        with pytest.raises(FlashcardLoadError, match="File not found"):
            load_flashcards(tmp_path / "nope.json")

    def test_directory_instead_of_file(self, tmp_path: Path) -> None:
        with pytest.raises(FlashcardLoadError, match="directory"):
            load_flashcards(tmp_path)

    def test_not_utf8(self, tmp_path: Path) -> None:
        path = tmp_path / "deck.json"
        path.write_bytes(b"\xff\xfe\x00bad")
        with pytest.raises(FlashcardLoadError, match="UTF-8"):
            load_flashcards(path)

    def test_os_error_is_wrapped(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        path = write_json(tmp_path, [{"front": "a", "back": "b"}])

        def boom(self: Path, *args: Any, **kwargs: Any) -> str:
            raise PermissionError(13, "Permission denied")

        monkeypatch.setattr(Path, "read_text", boom)
        with pytest.raises(FlashcardLoadError, match="Permission denied"):
            load_flashcards(path)


class TestInvalidJson:
    def test_empty_file(self, tmp_path: Path) -> None:
        with pytest.raises(FlashcardLoadError, match="Invalid JSON"):
            load_flashcards(write_text(tmp_path, ""))

    def test_trailing_comma_reports_position(self, tmp_path: Path) -> None:
        text = '[\n  {"front": "a", "back": "b"},\n]'
        with pytest.raises(FlashcardLoadError, match=r"line 3, column 1"):
            load_flashcards(write_text(tmp_path, text))

    def test_truncated_file(self, tmp_path: Path) -> None:
        with pytest.raises(FlashcardLoadError, match="Invalid JSON"):
            load_flashcards(write_text(tmp_path, '[{"front": "a"'))


class TestBadStructure:
    @pytest.mark.parametrize(
        "content, type_name",
        [("text", "str"), (42, "int"), (None, "NoneType"), (True, "bool")],
    )
    def test_unsupported_top_level(
        self, tmp_path: Path, content: Any, type_name: str
    ) -> None:
        with pytest.raises(FlashcardLoadError, match=type_name):
            load_flashcards(write_json(tmp_path, content))

    def test_object_without_cards_key(self, tmp_path: Path) -> None:
        with pytest.raises(FlashcardLoadError, match="'cards' key"):
            load_flashcards(write_json(tmp_path, {"deck": []}))

    def test_cards_not_a_list(self, tmp_path: Path) -> None:
        with pytest.raises(FlashcardLoadError, match="must be a list"):
            load_flashcards(write_json(tmp_path, {"cards": "nope"}))

    @pytest.mark.parametrize("content", [[], {"cards": []}])
    def test_empty_deck(self, tmp_path: Path, content: Any) -> None:
        with pytest.raises(FlashcardLoadError, match="empty"):
            load_flashcards(write_json(tmp_path, content))


class TestBadCards:
    @pytest.mark.parametrize("missing", ["front", "back"])
    def test_missing_field(self, tmp_path: Path, missing: str) -> None:
        card = {"front": "a", "back": "b"}
        del card[missing]
        with pytest.raises(
            FlashcardLoadError, match=f"missing required field '{missing}'"
        ):
            load_flashcards(write_json(tmp_path, [card]))

    @pytest.mark.parametrize("field", ["front", "back"])
    @pytest.mark.parametrize("value", ["", "   ", "\n\t"])
    def test_blank_field(self, tmp_path: Path, field: str, value: str) -> None:
        card = {"front": "a", "back": "b", field: value}
        with pytest.raises(FlashcardLoadError, match=f"'{field}' must not be empty"):
            load_flashcards(write_json(tmp_path, [card]))

    @pytest.mark.parametrize("value", [42, None, ["x"], {"k": "v"}, True])
    def test_non_string_field(self, tmp_path: Path, value: Any) -> None:
        card = {"front": "a", "back": value}
        with pytest.raises(FlashcardLoadError, match="'back' must be a string"):
            load_flashcards(write_json(tmp_path, [card]))

    @pytest.mark.parametrize("raw", ["just a string", 5, None, ["a", "b"]])
    def test_card_not_an_object(self, tmp_path: Path, raw: Any) -> None:
        with pytest.raises(FlashcardLoadError, match="Card 1: expected an object"):
            load_flashcards(write_json(tmp_path, [raw]))

    def test_error_reports_correct_index(self, tmp_path: Path) -> None:
        cards = [
            {"front": "a", "back": "b"},
            {"front": "c", "back": "d"},
            {"front": "e"},
        ]
        with pytest.raises(FlashcardLoadError, match="Card 3: missing"):
            load_flashcards(write_json(tmp_path, cards))

    def test_object_format_reports_index_too(self, tmp_path: Path) -> None:
        raw = {"cards": [{"front": "a", "back": "b"}, {"back": "x"}]}
        with pytest.raises(FlashcardLoadError, match="Card 2: missing"):
            load_flashcards(write_json(tmp_path, raw))
