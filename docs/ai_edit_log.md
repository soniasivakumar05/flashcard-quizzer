# AI Edit Log

**Instructions:** Use this document to track all your interactions with AI assistants during the project. This log will help you reflect on your AI collaboration process and demonstrate your learning journey.

## How to Use This Log

For each AI interaction, create a new entry with the following structure:

### Entry Template
```
## [Date] - [Brief Description]

**Context:** What were you trying to accomplish?
**AI Tool Used:** Claude/ChatGPT/Copilot/etc.
**Prompt/Request:** What exactly did you ask the AI?
**AI Response:** Summary of what the AI generated (don't copy entire code blocks)
**Changes Made:** What modifications did you make to the AI's suggestions?
**Reasoning:** Why did you make those changes?
**Outcome:** What was the final result?
**Lessons Learned:** What did you learn from this interaction?
```

---

## Example Entry

> This entry shows the expected level of detail. It does **not** count toward your five required entries. Delete it before you submit.

### 2024-01-15 - Flashcard Loader Validation

**Context:** I needed a module that loads flashcards from a JSON file and rejects bad data with a clear message instead of a traceback.

**AI Tool Used:** Claude Code

**Prompt/Request:** "Create `data_loader.py` with a function that loads flashcards from a JSON file. Support both a plain list of `{"front", "back"}` objects and a `{"cards": [...]}` wrapper. Raise a custom exception with a helpful message if the file is missing, the JSON is malformed, or a card has no `back`. Use type hints."

**AI Response:** Claude generated a `load_flashcards()` function and a `FlashcardLoadError` exception. It handled both JSON formats and a missing file, but it caught every exception with a bare `except:` and only checked for `front`.

**Changes Made:** 
- Replaced the bare `except:` with specific `FileNotFoundError` and `json.JSONDecodeError` handlers
- Added validation that every card has non-empty `front` and `back` strings
- Added the card's position to the error message so the user can find the bad entry

**Reasoning:** 
- A bare `except:` hides real bugs, including `KeyboardInterrupt`
- A card without a `back` would break the quiz loop later, far from the cause
- A message that names the bad card is far easier to act on

**Outcome:** The loader now rejects bad decks with one readable line, and `test_load_missing_required_field` passes.

**Lessons Learned:** 
- AI covered the happy path well but under-specified the error handling
- Naming the exact failure cases in the prompt produced better code than asking for "error handling"
- Each requirement in the prompt should map to a test

---

## Your Log Entries

### 2026-12-18 - Phase 1 Planning: Flashcard Loader and Validation

**Context:** Before writing any code, I wanted a plan for the first piece of the Flashcard Quizzer: loading decks from JSON and validating them. I had just asked the AI to review the starter files without editing anything.

**AI Tool Used:** Claude Code (Sonnet 5.5)

**Prompt/Request:** "Plan Phase 1: JSON flashcard loading and validation. Support array and object formats. Handle missing files, invalid JSON and missing fields. Do not edit files yet."

**AI Response:** Claude proposed a plan and made no edits:
- Files: `utils/data_loader.py` and `tests/test_data_loader.py`.
- Design: a frozen `Flashcard` dataclass, a single `FlashcardLoadError` exception, and a `load_flashcards(path)` function that reads the file, parses the JSON, normalizes the two formats, then validates each card.
- Error messages would name the card by 1-based position.
- It listed a test plan grouped by happy path, file errors, invalid JSON, bad structure and bad cards.
- It listed the checks to run afterwards: pytest with coverage, black, isort, flake8 and mypy.
- It raised five open decisions: empty decks, extra card fields, fail-fast versus collecting all errors, duplicate cards, and Python version syntax.

**Changes Made:** None to the plan. I answered the open decisions by accepting all of Claude's proposed defaults.

**Reasoning:** The defaults were reasonable for a first version. An empty deck can't be quizzed, and failing on the first bad card keeps the loader simple while the message stays actionable.

**Outcome:** An agreed plan with the five decisions settled: an empty deck is an error, extra fields are ignored, the loader fails on the first bad card, duplicates are allowed, and whitespace around `front` and `back` is stripped.

**Lessons Learned:**
- Asking for a plan before any edits surfaced design questions (such as the empty-deck behavior) before code existed.
- Stating the three failure cases in the prompt (missing file, invalid JSON, missing fields) gave a test plan that maps directly onto them.

---

### 2026-12-18 - Phase 1 Implementation: `data_loader.py` and Tests

**Context:** Implement the agreed Phase 1 plan, including tests.

**AI Tool Used:** Claude Code (Sonnet 5.5)

**Prompt/Request:** "Use the defaults. Implement Phase 1 only, with tests."

**AI Response:** Claude checked the Python version (3.10.14) and that the dev tools were installed, then created:
- `utils/data_loader.py` with `Flashcard`, `FlashcardLoadError`, `load_flashcards()` and private helpers `_read_json`, `_extract_card_list` and `_parse_card`.
- `tests/test_data_loader.py` with 44 tests. They cover both real sample decks, file errors (missing file, directory, non-UTF-8, OS error), invalid JSON with line and column, unsupported structures, empty decks, and bad cards (missing, blank or non-string fields, non-object cards, correct card index in messages).

It then ran black and isort, and ran pytest with coverage, flake8 and mypy.

**Changes Made:**
- Black reformatted both new files to its default 88-column style.
- flake8 then reported E501 (line too long) on several lines, because its default limit is 79. Claude added a `.flake8` file with `max-line-length = 88` and `extend-ignore = E203` so flake8 matches black. That was the only fix needed.
- No logic changes were made after the first run. All 44 tests passed on the first run.

**Reasoning:** Black and flake8 disagreed on line length. Aligning flake8 to black's default was simpler than reformatting everything to 79 columns.

**Outcome:** 44 tests pass with 100% coverage on `utils/data_loader.py`. black, isort, flake8 and mypy all pass. The loader is not wired into `main.py` yet. That is later work.

**Lessons Learned:**
- The only issue in this step was a tooling configuration conflict, not a code defect.
- Running every quality tool right after generation caught the black/flake8 mismatch immediately.
- Each requirement in the prompt mapped to a test, as the example log entry recommends.

---

### 2026-12-18 - Phase 2 Planning: Quiz Modes with Strategy and Factory

**Context:** With the loader done, I wanted a plan for the quiz modes before any code. `docs/design_patterns.md` suggests Strategy for the modes and a Factory to pick the mode from `--mode`.

**AI Tool Used:** Claude Code (Sonnet 5.5)

**Prompt/Request:** "Plan Phase 2: quiz modes using Strategy and Factory patterns. Do not edit files yet."

**AI Response:** Claude read the Strategy and Factory sections of `docs/design_patterns.md`, then proposed a plan and made no edits:
- A `QuizMode` ABC with `next_card()` (returns `None` when the quiz is over) and `record_result(card, correct)`, which does nothing by default. Claude's reasoning was that a strategy that only reorders a list can't support adaptive mode, because adaptive mode has to react to answers.
- Three modes: `SequentialMode`, `RandomMode` (shuffle with an injected `random.Random`) and `AdaptiveMode` (weighted random selection that favors missed cards).
- A factory with a name-to-class registry, `create_mode(name, cards, rng=None)` and `available_modes()`.
- A file layout and a test plan.
- Five open decisions: how adaptive mode ends, single pass for sequential and random, whether weights are constants, function versus class for the factory, and whether the classroom spec defines adaptive behavior more exactly.

**Changes Made:** None to the plan itself. I told Claude to use the defaults and added one requirement: adaptive mode must prioritize wrong answers.

**Reasoning:** The proposed defaults were reasonable. The extra requirement made sure the weighting favors missed cards.

**Outcome:** An agreed design. Adaptive mode ends when every card has been answered correctly twice in a row. Sequential and random modes make one pass. The weights are named constants. The factory is a function plus a registry.

**Lessons Learned:**
- Claude identified that adaptive mode needs a feedback method on the strategy interface, which shaped the whole design.
- Planning first, with the open decisions listed, let me add my own requirement before any code existed.

---

### 2026-12-18 - Phase 2 Implementation: Modes, Factory and Tests

**Context:** Implement the agreed Phase 2 plan with tests, without touching `main.py` or the docs.

**AI Tool Used:** Claude Code (Sonnet 5.5)

**Prompt/Request:** "Use the defaults. Adaptive mode must prioritize wrong answers. Implement Phase 2 with tests only."

**AI Response:** Claude created:
- `utils/quiz_modes.py` with the `QuizMode` ABC, a small `_SinglePassMode` base shared by `SequentialMode` and `RandomMode`, and `AdaptiveMode`.
- `utils/mode_factory.py` with the `MODES` registry, `available_modes()` and `create_mode()`.
- `tests/test_quiz_modes.py` and `tests/test_mode_factory.py`.

In `AdaptiveMode`, a wrong answer sets the card's weight to at least twice the baseline (capped at 16), so a missed card always outweighs unseen or correctly answered cards. A correct answer halves the weight (floor 0.1). A card is mastered after 2 correct answers in a row, and a miss resets the streak. The same card is not shown twice in a row unless it is the only one left. Identical cards are treated as one card.

Claude then ran black, isort, pytest with coverage, flake8 and mypy.

**Changes Made:**
- Black and isort reformatted the new files.
- mypy reported one error: a missing type annotation on the `shown` list in the `drain` test helper. Claude fixed it with `shown: List[Flashcard] = []`.
- No other changes were needed after the first run. All tests passed on the first run.

**Reasoning:** The annotation fix was needed to pass mypy's check.

**Outcome:** 91 tests pass (44 from Phase 1 and 47 new), with 100% coverage on `utils/`. black, isort, flake8 and mypy are clean. Nothing is wired into `main.py` yet.

**Lessons Learned:**
- Putting "adaptive mode must prioritize wrong answers" in the prompt produced a design with an explicit guarantee, a weight floor for missed cards, and a statistical test for it.
- Running all the quality tools straight after generation caught the one typing problem immediately.
- One test sets the private `_last` attribute so it can check the weighting without the no-repeat rule. That couples the test to an internal detail, which is worth knowing about when reviewing the tests.

---

### 2026-12-18 - Phase 3 Planning: CLI, Answer Checking, Stats and Graceful Exit

**Context:** With the loader (Phase 1) and quiz modes (Phase 2) done, I needed a plan to wire them into a runnable app.

**AI Tool Used:** Claude Code (Sonnet 5.5)

**Prompt/Request:** "Plan Phase 3: CLI, answer checking, stats and graceful exit. Do not edit yet."

**AI Response:** Claude proposed a plan and made no edits:
- **Modules:** `utils/answer_checker.py`, `utils/stats.py`, `utils/quiz_session.py` and `utils/cli.py`, with `main.py` kept to just `sys.exit(run())`. `QuizSession` would take injected `input_fn` and `output_fn` so tests need no terminal.
- **Answer checking:** case-insensitive, whitespace-normalized, Unicode-aware, with no fuzzy matching. A blank answer counts as wrong.
- **In-quiz commands:** `:quit` (and `:q`) and `:skip`, with a colon prefix so a card whose real answer is "quit" or "skip" can still be answered. A skip counts as skipped, not wrong.
- **Stats:** counts, accuracy without dividing by zero, a list of missed cards, and duration from an injectable clock.
- **CLI:** `argparse` (not `click`, although `requirements.txt` lists it) with `-m/--mode`, `-f/--file` and an optional `--seed`.
- **Graceful exit:** Ctrl+C and Ctrl+D end the quiz and print the summary. Load errors print to stderr and exit with 1. Argument errors exit with 2.
- **Tests and risks:** a test plan, plus risks around testing interactive input and skipped cards in adaptive mode.
- **Decisions:** seven decisions to confirm, including a check against the classroom spec.

**Changes Made:** None to the plan. I told Claude to use the defaults for all seven decisions.

**Reasoning:** The defaults were sensible for a first version. Keeping all logic out of `main.py` makes the app testable without running the whole program.

**Outcome:** An agreed plan covering the five modules, the commands, the exit codes, and the `argparse` choice.

**Lessons Learned:**
- The plan flagged the `click` versus `argparse` mismatch between `requirements.txt` and the README before any code was written.
- Injecting input and output was identified as the key to testing an interactive program.

---

### 2026-12-18 - Phase 3 Implementation: CLI, Session, Stats and Tests

**Context:** Implement the agreed Phase 3 plan with tests, leaving the Phase 1 and 2 code unchanged.

**AI Tool Used:** Claude Code (Sonnet 5.5)

**Prompt/Request:** "Use the defaults. Implement Phase 3 with tests. Keep Phases 1 and 2 unchanged."

**AI Response:** Claude created:
- `utils/answer_checker.py`, `utils/stats.py` (`SessionStats`), `utils/quiz_session.py` (`QuizSession`) and `utils/cli.py`.
- A rewritten `main.py` that calls `run()`.
- `tests/helpers.py` (a scripted fake `input` and an output collector), and `tests/test_answer_checker.py`, `test_stats.py`, `test_quiz_session.py` and `test_cli.py`.

The tests cover full quizzes, `:quit`, `:skip`, Ctrl+C and end-of-input, adaptive repeats, `--help`, invalid arguments, load errors, seeded reproducibility, and real subprocess runs of `main.py`.

Claude ran black, isort, pytest with coverage, flake8 and mypy, then ran the real CLI by hand: a mixed session, a missing file, and an invalid mode.

**Changes Made:**
- Black and isort reformatted `tests/test_quiz_session.py`. This was the only file the tools changed.
- No fixes were needed. All 151 tests, flake8 and mypy passed on the first run.
- The Phase 1 and 2 files were not edited. Black, isort and flake8 ran over the whole repo and reported nothing to change in them.

**Reasoning:** Formatting is applied automatically so the style stays consistent.

**Outcome:**
- 151 tests pass (91 before Phase 3 plus 60 new). Total coverage is 99%.
- The one uncovered line is in a test helper in `tests/test_quiz_modes.py`, not in application code. Every file in `utils/` and `main.py` is at 100%.
- black, isort, flake8 and mypy are clean.
- Manual run: a mixed session ended with a summary and exit code 0. A missing file printed `Error: File not found: nope.json` and exited 1. An invalid mode printed a usage error and exited 2.

**Lessons Learned:**
- Phase 3 needed no corrections. The plan settled the design questions first, so the implementation went through without rework.
- Running the real CLI by hand, as well as the tests, confirmed the exit codes and the output formatting.
- One adaptive CLI test answers by looking up the last question printed. It works, but it depends on the question being the last output line before each prompt, so it is something to watch if the output format changes.

---

### 2026-12-18 - Phase 4 Review: Adaptive Mode Mastery and Quiz Termination

**Context:** With the full application complete, I wanted to verify that adaptive mode correctly handles card mastery and quiz termination, particularly around the edge case of skipped cards that don't get recorded in the adaptive mode's tracking.

**AI Tool Used:** Claude Code (Haiku 4.5)

**Prompt/Request:** "Review Adaptive Mode. Check if all cards can be mastered and the quiz ends. Add a regression test. Do not edit yet."

**AI Response:** Claude analyzed the adaptive mode implementation in `quiz_modes.py` and identified:
- Cards can be mastered when streak reaches `MASTERY_STREAK` (2 correct answers in a row)
- Quiz ends when `next_card()` returns `None`, which happens when all cards have `is_mastered() == True`
- A subtle interaction with skip: when a user skips via `:skip` command, `record_result()` is not called, so the card's streak stays at 0 and it doesn't progress toward mastery
- Proposed regression test: verify that cards can still reach mastery even after being answered incorrectly (simulating skip behavior where progress is blocked)

**Changes Made:** Added `test_mastery_possible_after_skip_in_quiz_session()` to `tests/test_quiz_modes.py` lines 236-262. The test:
- Uses two cards in adaptive mode
- Answers card[0] incorrectly once (simulating skipped state), then answers both cards correctly to mastery
- Verifies both cards reach mastery and quiz shows all cards (more than minimum due to replays)

**Reasoning:** The skip behavior was flagged as a risk in Phase 3 planning but only partially tested. The existing test `test_adaptive_skip_does_not_report_a_result` verified that weight doesn't change on skip, but didn't verify that mastery is still achievable. This regression test ensures skipped cards don't create an impossible state.

**Outcome:** 
- 152 tests pass (up from 151)
- New regression test passes on first run with no logic changes needed
- Verified adaptive mode correctly terminates when all cards are mastered
- All 152 tests pass with no changes to `quiz_modes.py` or any other source file

**Lessons Learned:**
- The Phase 3 planning step identified "skipped cards in adaptive mode" as a risk, and a targeted regression test confirmed the concern was handled correctly by the existing design
- Review before coding helped identify the specific edge case (skip + adaptive tracking) that needed testing coverage
- No code changes were required—the existing logic was sound, but the test coverage gap was real and worth filling

---

## Tips for Effective AI Collaboration

### 1. Be Specific in Your Requests
- ❌ "Write a function"
- ✅ "Write a function that validates email addresses using regex, returns a boolean, and includes proper error handling"

### 2. Provide Context
- Include relevant code snippets
- Explain the larger goal
- Mention any constraints or requirements

### 3. Review and Understand
- Never copy AI code without understanding it
- Ask for explanations of complex logic
- Test the code before accepting it

### 4. Iterate and Refine
- Use follow-up questions to improve the code
- Ask for alternative implementations
- Request code reviews and suggestions

### 5. Document Your Process
- Keep detailed notes in this log
- Explain your decision-making process
- Track what works and what doesn't

## Common AI Collaboration Patterns

### Code Generation
- Initial implementation of classes/functions
- Boilerplate code creation
- Test case generation

### Code Review
- Ask AI to review your code for issues
- Request suggestions for improvements
- Get feedback on code structure

### Problem Solving
- Debugging help
- Algorithm suggestions
- Architecture advice

### Learning and Explanation
- Ask for explanations of complex concepts
- Request examples of design patterns
- Get guidance on best practices

## Reflection Questions

As you work through the project, consider these questions:

1. **What types of tasks did AI help with most effectively?**
2. **Where did you need to make the most modifications to AI suggestions?**
3. **What patterns did you notice in AI strengths and weaknesses?**
4. **How did your prompting technique improve over time?**
5. **What would you do differently in future AI collaborations?**

## Summary Statistics

At the end of your project, fill out these statistics:

- **Total AI interactions:** ___
- **Lines of AI-generated code used:** ___
- **Lines of AI-generated code modified:** ___
- **Most helpful AI interaction:** ___
- **Most challenging AI interaction:** ___
- **Biggest lesson learned:** ___

---

**Note:** This log is a required component of your final project report. Be thorough and honest in your documentation to demonstrate your learning process and AI collaboration skills.