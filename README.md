# Flashcard Quizzer

A command-line application for self-directed learning through spaced-repetition flashcard quizzes. Load your own JSON decks and quiz in sequential order, random shuffle, or adaptive mode that prioritizes cards you miss.

## Features

- **Three Quiz Modes:**
  - **Sequential:** Answer each card in deck order, one pass through
  - **Random:** Answer each card in shuffled order, one pass through
  - **Adaptive:** Repeat missed cards with weighted selection until all cards are mastered (2 correct in a row)

- **Flexible Input:** Load flashcards from JSON in either format:
  - Array format: `[{"front": "Q1", "back": "A1"}]`
  - Object format: `{"cards": [{"front": "Q1", "back": "A1"}]}`

- **In-Quiz Commands:**
  - `:skip` — Skip the current card (shows the answer, doesn't count as wrong)
  - `:quit` or `:q` — End the quiz early and view your stats
  - `Ctrl+C` or `Ctrl+D` — End the quiz gracefully

- **Quiz Statistics:**
  - Accuracy percentage
  - Correct, wrong, and skipped counts
  - List of missed cards for review

## Installation

```bash
python -m pip install -r requirements.txt
```

## Usage

### Basic Syntax

```bash
python main.py --mode <MODE> --file <PATH> [--seed <SEED>]
```

### Examples

```bash
# Sequential mode: answer cards in order
python main.py --mode sequential --file data/glossary.json

# Random mode with short flags
python main.py -m random -f data/glossary.json

# Adaptive mode: repeat missed cards until mastered
python main.py -m adaptive --file data/python_basics.json

# Reproducible quiz with a seeded random generator
python main.py -m random -f data/glossary.json --seed 42
```

### Help

```bash
python main.py --help
```

## Quiz Modes Explained

### Sequential Mode
Shows each card in deck order, one time. Answer all questions and get a final accuracy score.

```
Loaded 10 cards. Mode: sequential. Type :skip to skip or :quit to stop.

API
> Application Programming Interface
Correct!

CDN
> content delivery network
Correct!

...
--- Quiz summary ---
Correct: 10, Wrong: 0, Skipped: 0
Accuracy: 100.0%
```

### Random Mode
Shuffles the deck and shows each card once in random order. All cards are quizzed exactly once regardless of your answers.

```
Loaded 10 cards. Mode: random. Type :skip to skip or :quit to stop.

TLS
> Transport Layer Security
Correct!

...
```

### Adaptive Mode
Keeps showing cards until every card is mastered. A card is mastered after 2 correct answers in a row. Wrong answers reset the streak and increase the card's selection weight, so you see missed cards more often.

```
Loaded 10 cards. Mode: adaptive. Type :skip to skip or :quit to stop.

API
> x
Incorrect. Answer: Application Programming Interface

CDN
> content delivery network
Correct!

...
API
> Application Programming Interface
Correct!

API
> Application Programming Interface
Correct!

--- Quiz summary ---
Correct: 24, Wrong: 2, Skipped: 0
Accuracy: 92.3%
```

## Project Structure

```
flashcard-quizzer/
├── main.py                 # Entry point
├── utils/
│   ├── data_loader.py      # Load and validate JSON decks
│   ├── quiz_modes.py       # Strategy pattern: Sequential, Random, Adaptive
│   ├── mode_factory.py     # Factory: create mode by name
│   ├── quiz_session.py     # Interactive quiz loop
│   ├── cli.py              # Command-line argument parser
│   ├── answer_checker.py   # Case-insensitive, whitespace-normalized matching
│   └── stats.py            # Quiz statistics and summary
├── data/
│   ├── glossary.json       # 10 technical terms (array format)
│   └── python_basics.json  # 8 Python questions (object format)
├── tests/
│   ├── test_*.py           # Comprehensive test suite
│   └── helpers.py          # Test utilities
├── docs/
│   ├── ai_edit_log.md      # AI collaboration log
│   ├── report_template.md  # Project report template
│   └── design_patterns.md  # Design pattern reference
└── requirements.txt        # Development tools
```

## Code Quality

### Test Coverage
```bash
python -m pytest --cov=utils --cov-report=html
```
- 152 tests
- 100% coverage on all utility modules
- Coverage includes unit tests for all modes, edge cases, and integration scenarios

### Code Formatting and Linting
```bash
python -m black .      # Format code
python -m isort .      # Organize imports
python -m flake8 .     # Check style and errors
python -m mypy .       # Type checking
```

### Run All Checks
```bash
python -m pytest
python -m black --check .
python -m flake8 .
python -m mypy .
```

## JSON Deck Format

### Array Format
Simple flat array of card objects:

```json
[
  {"front": "API", "back": "Application Programming Interface"},
  {"front": "DNS", "back": "Domain Name System"}
]
```

### Object Format
Object with a `"cards"` key containing the array:

```json
{
  "cards": [
    {"front": "Which keyword defines a function?", "back": "def"},
    {"front": "Which keyword starts a loop?", "back": "for"}
  ]
}
```

Both formats are equivalent. Choose whichever you prefer.

### Validation
- Cards must have both `"front"` and `"back"` fields
- Both must be non-empty strings
- Whitespace is automatically stripped
- Extra fields are ignored
- Duplicate cards are allowed

## Design

The application uses two design patterns:

- **Strategy Pattern:** `QuizMode` is an abstract strategy interface. `SequentialMode`, `RandomMode`, and `AdaptiveMode` implement different quiz strategies. The `QuizSession` runs the loop without knowing which mode is active.

- **Factory Pattern:** `mode_factory.py` provides `create_mode(name, cards)` to instantiate the correct strategy by name, decoupling the CLI from mode selection.

## License

[License](../../LICENSE.txt)
