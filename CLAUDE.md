# Sudoku

A sudoku solver and grader, becoming an Android app. Read `doc/adr/` before changing direction; reversals need a new ADR.

The code is TypeScript (ADR-003); the solver and grader are in `src/solver/`, with tests beside the code as `*.test.ts`. Check it with `npm run typecheck`, `npm run lint`, `npm run format:check` and `npm test`.

Ask the user about every user-visible decision (what a setting applies to, defaults, wording, layout); never guess, even when the answer seems obvious. Error message text is the exception: write it to be precise and useful for diagnosing problems, without asking.

## Failures

Never answer unexpected behaviour with a fallback. When something fails or data is missing, retry or report it, with the failure captured in full (type, message, stack trace, causes). No guessed values, no silent skips, no "best effort" substitutes.

## Commits

- Work goes straight onto `main` unless the user says otherwise.
- Commit finished, verified work (tests and linters pass) without asking.
- When working on `main`, push to GitHub after committing.
