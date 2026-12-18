"""Tests for utils.answer_checker."""

import pytest

from utils.answer_checker import check_answer, normalize


@pytest.mark.parametrize(
    "expected, given",
    [
        ("HTTP", "HTTP"),
        ("HTTP", "http"),
        ("Domain Name System", "domain name system"),
        ("HTTP", "  HTTP \n"),
        ("Domain Name System", "Domain   Name\tSystem"),
        ("def", "DEF"),
        ("  padded  ", "padded"),
    ],
)
def test_matching_answers(expected: str, given: str) -> None:
    assert check_answer(expected, given)


@pytest.mark.parametrize(
    "expected, given",
    [
        ("HTTP", "HTTPS"),
        ("HTTP", "htt"),
        ("Domain Name System", "DomainNameSystem"),
        ("int", "integer"),
    ],
)
def test_wrong_answers(expected: str, given: str) -> None:
    assert not check_answer(expected, given)


@pytest.mark.parametrize("given", ["", "   ", "\n\t"])
def test_blank_answer_is_wrong(given: str) -> None:
    assert not check_answer("HTTP", given)


def test_unicode_composed_and_decomposed_match() -> None:
    assert check_answer("café", "café")


def test_casefold_handles_special_cases() -> None:
    assert check_answer("Straße", "STRASSE")


def test_normalize() -> None:
    assert normalize("  Hello \t WORLD ") == "hello world"
