"""Command-line interface for the Flashcard Quizzer."""

import argparse
import random
import sys
from typing import Callable, List, Optional

from utils.data_loader import FlashcardLoadError, load_flashcards
from utils.mode_factory import available_modes, create_mode
from utils.quiz_session import QuizSession

EXIT_OK = 0
EXIT_LOAD_ERROR = 1

EPILOG = """\
examples:
  python main.py --mode sequential --file data/glossary.json
  python main.py -m adaptive -f data/python_basics.json

during the quiz:
  :skip   skip the current card (shows the answer)
  :quit   end the quiz early and show your stats (also :q)
  Ctrl+C or Ctrl+D also end the quiz and show your stats
"""


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser."""
    parser = argparse.ArgumentParser(
        prog="main.py",
        description="Quiz yourself with flashcards loaded from a JSON file.",
        epilog=EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "-m",
        "--mode",
        choices=available_modes(),
        default="sequential",
        help="quiz mode (default: %(default)s)",
    )
    parser.add_argument(
        "-f",
        "--file",
        required=True,
        help="path to a flashcard deck in JSON format",
    )
    parser.add_argument(
        "--seed",
        type=int,
        help="seed the random number generator for reproducible quizzes",
    )
    return parser


def _print_error(message: str) -> None:
    print(message, file=sys.stderr)


def run(
    argv: Optional[List[str]] = None,
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
    error_fn: Callable[[str], None] = _print_error,
) -> int:
    """Run the application and return the process exit code.

    Argument errors and ``--help`` exit through :class:`SystemExit`, as
    ``argparse`` does (code 2 for errors, 0 for help).

    Returns:
        0 after a quiz (including one ended early), 1 if the deck could
        not be loaded.
    """
    args = build_parser().parse_args(argv)
    try:
        cards = load_flashcards(args.file)
    except FlashcardLoadError as exc:
        error_fn(f"Error: {exc}")
        return EXIT_LOAD_ERROR

    mode = create_mode(args.mode, cards, random.Random(args.seed))
    output_fn(
        f"Loaded {len(cards)} cards. Mode: {args.mode}. "
        "Type :skip to skip or :quit to stop."
    )
    QuizSession(mode, input_fn=input_fn, output_fn=output_fn).run()
    return EXIT_OK
