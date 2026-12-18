"""The interactive quiz loop."""

from typing import Callable, Optional

from utils.answer_checker import check_answer
from utils.quiz_modes import QuizMode
from utils.stats import SessionStats

QUIT_COMMANDS = (":quit", ":q")
SKIP_COMMAND = ":skip"
PROMPT = "> "


class QuizSession:
    """Runs a quiz using a :class:`QuizMode` to choose the cards.

    Input and output functions are injected so the loop can be tested
    without a terminal.
    """

    def __init__(
        self,
        mode: QuizMode,
        stats: Optional[SessionStats] = None,
        input_fn: Callable[[str], str] = input,
        output_fn: Callable[[str], None] = print,
    ) -> None:
        self._mode = mode
        self._stats = stats if stats is not None else SessionStats()
        self._input = input_fn
        self._output = output_fn

    def run(self) -> SessionStats:
        """Run until the mode is finished or the user quits.

        Ctrl+C and end-of-input (Ctrl+D) end the quiz cleanly. The summary
        is printed in every case.
        """
        try:
            self._loop()
        except (KeyboardInterrupt, EOFError):
            self._output("")
            self._output("Quiz interrupted.")
        self._stats.finish()
        self._output("")
        self._output(self._stats.summary())
        return self._stats

    def _loop(self) -> None:
        while (card := self._mode.next_card()) is not None:
            self._output("")
            self._output(card.front)
            answer = self._input(PROMPT)
            command = answer.strip().lower()
            if command in QUIT_COMMANDS:
                self._output("Quitting early.")
                return
            if command == SKIP_COMMAND:
                self._stats.record_skip()
                self._output(f"Skipped. Answer: {card.back}")
                continue
            correct = check_answer(card.back, answer)
            if correct:
                self._stats.record_correct()
                self._output("Correct!")
            else:
                self._stats.record_wrong(card)
                self._output(f"Incorrect. Answer: {card.back}")
            self._mode.record_result(card, correct)
