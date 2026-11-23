# ADR-003: The solver is written in TypeScript

2026-11-23

**Status:** Proposed

## Decision

The solver and grader are written in TypeScript.

## Context

ADR-002 makes the app a web page, so the solver can run in the browser alongside it. There it answers without a network round trip, works offline, and needs nothing hosted beyond static files. Browsers run JavaScript, so a solver that runs there is JavaScript or compiles to it.

TypeScript compiles to JavaScript, so prototype code calls the solver as an ordinary module, with no bridge between languages. Its type checker catches mistakes in the solver's bookkeeping before they show up as wrong grades.

## Alternatives considered

- **Python in the browser with Pyodide.** Runs Python in WebAssembly, so the solver keeps Python's tooling and libraries. Rejected: the app downloads several megabytes of runtime on first use and starts the Python interpreter on every launch before it can solve, and values are converted between JavaScript and Python on every call.
- **Python on a server.** The solver keeps Python's tooling and runs on faster hardware than a phone. Rejected: it needs a running server, not just static hosting, and the app stops working without a network connection.
- **Plain JavaScript.** Browsers run the files as written, with no build step and no types to write. Rejected: without type checking, mistakes in the solver's bookkeeping show up only as wrong grades.
- **JavaScript with type annotations in JSDoc comments.** Checked by the TypeScript compiler, still with no build step. Rejected: generics, type imports and casts are clumsy to write in JSDoc comments.

## Consequences

- The app has a build step that compiles TypeScript to JavaScript.

## Confidence and when to revisit

Confident: solving a puzzle is light work, even for a phone. Revisit if solving proves too slow in the browser on a phone.
