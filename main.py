"""Entry point for the Flashcard Quizzer CLI.

Usage:
    python main.py --mode sequential --file data/glossary.json
    python main.py -m adaptive -f data/python_basics.json
"""

import sys

from utils.cli import run

if __name__ == "__main__":
    sys.exit(run())
