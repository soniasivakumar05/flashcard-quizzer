"""Shared test helpers for scripting interactive sessions."""

from typing import List, Type, Union

ScriptItem = Union[str, Type[BaseException]]


class ScriptedInput:
    """A fake ``input`` that replays a script.

    Strings are returned as answers; exception classes are raised. Once the
    script runs out it raises ``EOFError``, like a closed stdin.
    """

    def __init__(self, *items: ScriptItem) -> None:
        self._items = list(items)
        self.prompts: List[str] = []

    def __call__(self, prompt: str = "") -> str:
        self.prompts.append(prompt)
        if not self._items:
            raise EOFError
        item = self._items.pop(0)
        if isinstance(item, str):
            return item
        raise item


class Output:
    """Collects lines written through an injected ``output_fn``."""

    def __init__(self) -> None:
        self.lines: List[str] = []

    def __call__(self, message: str) -> None:
        self.lines.append(message)

    @property
    def text(self) -> str:
        return "\n".join(self.lines)
