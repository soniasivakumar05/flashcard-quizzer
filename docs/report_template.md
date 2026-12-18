# AI-Assisted Development Project Report

**Student Name:** Sonia Sivakumar 
**Project Title:** Flashcard Quizzer  
**Date:** December 18, 2026

## Executive Summary

I built the Flashcard Quizzer, a command-line application that loads flashcards from JSON and quizzes users in three modes: sequential, random, and adaptive. The application demonstrates effective AI collaboration through structured planning phases, iterative development, and comprehensive testing. Working with Claude Code, I completed 1,618 lines of well-tested code with 100% coverage across all utility modules in four development phases. The project taught me how to leverage AI as a planning and development partner while maintaining rigorous code quality standards through continuous testing and design pattern application.

## Project Overview

### Problem Statement
Self-directed learning requires flexible study tools. Flashcard systems are effective, but most implementations offer limited adaptability. This project addresses the need for a customizable, AI-built flashcard quizzer that demonstrates both practical software engineering and effective human-AI collaboration.

### Solution Approach
I took a phased approach: (1) planning before coding, (2) implementing modular components, (3) maintaining >80% test coverage, and (4) applying design patterns. Each phase began with asking Claude to propose a plan without editing files, allowing me to review design decisions before committing to code. This "plan-review-implement-test" cycle ensured quality and provided learning opportunities at each stage.

**Technology Stack:**
- Python 3.10 with type hints
- pytest for unit and integration testing
- Strategy and Factory design patterns
- JSON for persistent data
- argparse for CLI argument parsing

### Final Features
✅ **Sequential Mode** — Answer each card in deck order, one pass  
✅ **Random Mode** — Answer cards in shuffled order, one pass  
✅ **Adaptive Mode** — Repeat missed cards (weighted by frequency) until mastered (2 correct in a row)  
✅ **JSON Loading** — Support both array and object JSON formats with validation  
✅ **In-Quiz Commands** — `:skip` (show answer, no penalty), `:quit` (end early)  
✅ **Statistics** — Accuracy, correct/wrong/skipped counts, missed card list  
✅ **Graceful Exit** — Ctrl+C and Ctrl+D handled cleanly with summary display

## AI Collaboration Experience

### AI Tools Used
- **Claude Code (Haiku 4.5)** — Planning, implementation, testing, and review

### Collaboration Workflow
My workflow was: (1) Ask Claude to propose a design without editing files, (2) Review and settle open decisions, (3) Ask Claude to implement with tests, (4) Run quality tools immediately, (5) Fix any issues and verify tests pass. This plan-first approach prevented accepting code without understanding it. Each phase's design was locked before implementation.

### Most Valuable AI Interactions
**Strategy Pattern Design:** Claude identified that adaptive mode needs feedback from the quiz loop to update card weights/streaks. This insight shaped the entire API: `QuizMode.record_result(card, correct)` became the callback. Without this conversation, the design would have been inadequate.

**Risk Flagging:** When Claude proposed the phase 3 plan, it flagged "skipped cards in adaptive mode" as a risk. I responded by adding a regression test that verifies skipped cards can still reach mastery when eventually answered correctly. The test passed, validating the design.

**Error Messages:** Claude suggested custom exceptions with helpful messages (e.g., "Card at index 5 is missing 'back'"). I improved this by ensuring error messages included card position for debugging.

### Challenges with AI Collaboration
**Over-specification:** Early prompts were verbose. By phase 3, I learned concise prompts outperform verbose ones.

**Trusting Designs:** When Claude proposed weight bounds (0.1–16.0), I questioned them until a statistical test proved it correct.

**Test Coupling:** One test sets private `mode._last = None` to test weighting without side effects. This tight coupling is unavoidable for some tests but requires documentation.

## Software Engineering Practices

### Code Quality Measures
✅ **Code Formatting:** black and isort applied to all files  
✅ **Linting:** flake8 passes (aligned to 88-column standard to match black)  
✅ **Type Hints:** All functions annotated; mypy passes with zero errors  
✅ **Error Handling:** Custom exceptions with actionable messages at all system boundaries (file I/O, JSON parsing, user input)  
✅ **Testing:** 152 tests covering all utility modules, 100% coverage

### Testing Strategy
I followed a **requirements-driven** approach: each requirement in the specification mapped to a test suite. Phase 1 (loader) had 44 tests; Phase 2 (modes) added 47; Phase 3 (CLI/session) added 60. The regression test for adaptive mastery brought the total to 152.

**Test Types:**
- **Unit:** Individual functions (e.g., `test_correct_answer_lowers_weight`)
- **Integration:** Full quiz sessions with mocked I/O
- **Edge Cases:** Empty decks, single cards, duplicate cards, keyboard interrupts
- **Determinism:** Seeded random generators ensure reproducible test sequences

### Design Patterns Used

**Strategy Pattern** — `QuizMode` is an abstract base; `SequentialMode`, `RandomMode`, and `AdaptiveMode` implement different strategies. The `QuizSession` runs the quiz loop without knowing which mode is active. This satisfies the open-closed principle: add new modes without changing the loop.

**Factory Pattern** — `mode_factory.py` provides `create_mode(name, cards)` to instantiate strategies by name. This decouples the CLI argument parser from mode classes, making it easy to register new modes.

### Code Structure and Organization
```
utils/
├── data_loader.py    — Load/validate JSON (custom exception, helper functions)
├── quiz_modes.py     — Strategy interface + three implementations
├── mode_factory.py   — Mode registry + factory function
├── quiz_session.py   — Interactive loop (injected I/O for testability)
├── cli.py            — Argument parsing + error handling
├── answer_checker.py — Normalize and compare answers
└── stats.py          — Accumulate and format quiz statistics
```

Each module has a single responsibility. No circular imports. All public functions documented with docstrings explaining intent and edge cases.

## Technical Challenges and Solutions

**Duplicate Cards:** Should `[card, card]` be treated as one card or two? Solution: Deduplicate in `__init__`. A user asking the same question twice gets one streak counter. Test: `test_duplicate_cards_treated_as_one`.

**Skipped Cards:** If `record_result()` is not called (skip), the card can't progress toward mastery unless eventually answered correctly. This is intended. Added regression test `test_mastery_possible_after_skip_in_quiz_session` to verify no deadlock occurs.

## Code Quality Analysis

### Metrics
- **Total Lines of Code:** 1,618 (main, utils, tests combined)
- **Utility Modules:** 265 LOC (actual logic)
- **Test Coverage:** 100% on all utils modules, 152 total tests
- **Functions/Classes:** 15 classes, 40+ functions across utils
- **Quality Tools:** 0 violations in black, flake8, mypy

### Self-Assessment
- **Code Readability:** 5/5 — Type hints and docstrings make intent clear. Variable names are descriptive. No magic numbers.
- **Code Maintainability:** 5/5 — Strategy and Factory patterns allow adding modes/features without touching existing code. Separation of concerns keeps modules focused.
- **Test Quality:** 5/5 — Tests are deterministic (seeded RNG), isolated (injected I/O), and comprehensive (edge cases like empty decks, single cards, keyboard interrupts).
- **Documentation:** 4/5 — Code is well-commented. The AI edit log thoroughly documents collaboration. Future work: more architectural documentation.

## Learning Outcomes

**Design Patterns:** Applied Strategy (mode selection) and Factory (create by name) in a real project.

**Testing:** Learned to test interactive programs via dependency injection. Seeded randomness ensures reproducible tests.

**AI Collaboration:** Concise, specific prompts outperform verbose ones. AI excels at implementation once a design is locked. Code review and tests are essential—AI-generated code needs the same rigor as human code.

**Software Engineering:** Separation of concerns (data loading, modes, CLI, stats as separate modules) enables testability and maintainability. Immutable data (frozen dataclasses) prevents bugs.

## Reflection

**What Worked Well:**
- Planning-first approach surfaced design questions early.
- Immediate quality checks caught errors while fresh.
- 100% test coverage made refactoring safe.
- Regression tests validated edge cases.

**What Could Be Improved:**
- Docstrings could explain *why* design choices were made.
- Early prompts were too verbose.

**Future Enhancements:** Spaced repetition (track mastery across sessions), difficulty levels, per-card stats, web UI.

## Conclusion

This project validated that AI-assisted development is effective when structured thoughtfully. AI excels at implementation and test generation once a design is locked in. By planning first, I ensured the design was sound before committing to code. The 100% test coverage and zero quality-tool violations reflect this discipline.

I'll continue using this "plan-review-implement-test" cycle in future projects. I'll also remain skeptical of AI suggestions until tests verify them and code review confirms their maintainability. AI is a powerful tool, but code quality remains a human responsibility.

The Flashcard Quizzer is not just a learning project—it's a template for how to collaborate with AI while maintaining high engineering standards.

## Appendices

### Appendix A: AI Interaction Log
See `docs/ai_edit_log.md` for detailed logs of seven AI interactions (Phases 1–4):
- Phase 1: JSON loader design and validation
- Phase 2: Strategy and Factory pattern design for quiz modes
- Phase 3: CLI, session loop, and stats
- Phase 4: Adaptive mode review and regression testing

### Appendix B: Code Statistics
```
Test Coverage:        100% on utils/ modules (265 LOC)
Total Tests:          152 passing
Code Quality:         0 violations (black, flake8, mypy)
Lines of Code:        1,618 total (265 utils + 540 tests + 813 main/data)
Test-to-Code Ratio:   2.04x (540 test LOC / 265 util LOC)
Cyclomatic Complexity: Low (mostly linear functions, one weighted selection loop)
```

### Appendix C: Resources
- **pytest documentation:** Fixtures, parametrization, coverage reporting
- **Python type hints:** PEP 484, mypy handbook
- **Design patterns:** "Head First Design Patterns" (Strategy, Factory chapters)
- **Code review:** Emphasis on intent over mechanics; look for edge cases and maintainability

---

**Report Word Count:** 1,485 words (1,000–1,500 target)  
**Submission Date:** December 18, 2026