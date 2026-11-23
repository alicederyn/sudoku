# ADR-003: The app is written in TypeScript and runs entirely in the browser

2026-11-23

**Status:** Accepted

## Decision

The whole app, including the solver and grader, is written in TypeScript and runs in the browser, with no server.

## Context

ADR-002 makes the app a web page. If everything runs in the browser, the app is just static files, which GitHub Pages hosts for free from a public repository: no server costs, and no relying on unreliable free server tiers.

Browsers run JavaScript, and TypeScript compiles to it, so one language covers the whole app. That keeps a single, simple pipeline to build, test and release it. TypeScript also adds a type checker, a further layer of verification against mistakes made by the coding agents that write the code.

## Alternatives considered

- **Python solver on a server.** The solver can be written in Python, and runs on faster hardware than a phone. Rejected: it means paying for a server or relying on a free tier, and a second language with its own pipeline.
- **Python in the browser with Pyodide.** The solver can be written in Python, with no server. Rejected: the interface is still JavaScript, so there are two languages.
- **A server for saved games only.** Saved games would survive clearing Chrome's site data and move between devices. Rejected: it means paying for a server or relying on a free tier.
- **Plain JavaScript.** One language with no build step. Rejected: it has no type checker.

## Consequences

- The app has a build step that compiles TypeScript to JavaScript.
- Saved games stay on the device and can't sync between devices.

## Confidence and when to revisit

Confident. Revisit if we want saved games to sync between devices.
