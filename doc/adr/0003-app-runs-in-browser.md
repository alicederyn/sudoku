# ADR-003: The app runs entirely in the browser

2026-11-23

**Status:** Proposed

## Decision

The app has no server: the host serves only static files, and everything the app does at run time happens on the device.

## Context

ADR-002 makes the app a web page, so its code already runs in the browser. Doing all its work there means it answers without a network round trip.

Static hosting has no server code to write, secure or operate.

## Alternatives considered

- **Solving and grading on a server.** Runs on faster hardware than a phone, in any language. Rejected: it needs a running server, and solving and grading would need a network connection.
- **A server for shared data only**, such as accounts, sync between devices or leaderboards, with solving still on the device. Saved games would survive clearing Chrome's site data and move between devices. Rejected: it brings back a server to write, secure and operate, for features not needed yet.

## Consequences

- Nothing is shared between devices or players: no accounts, sync or leaderboards.
- Solving and grading run on the phone's CPU.

## Confidence and when to revisit

Confident: solving and grading one puzzle is light work, even for a phone. Revisit if solving, grading or generating puzzles proves too slow in the browser on a phone, or if we want saved games to sync between devices.
