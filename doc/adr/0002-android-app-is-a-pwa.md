# ADR-002: The Android app is a Progressive Web App

2026-11-21

**Status:** Accepted

## Decision

The Android app is a Progressive Web App (PWA): a web page installed from Chrome to the home screen, which opens in its own window like an app.

## Context

Design prototypes from Claude are HTML pages, viewed on the phone as artifacts. A native app means rebuilding each prototype in a different UI framework, and that gulf between prototype and app is the main source of friction. If the app is itself a web page, prototype code can carry straight into the app.

A sudoku game is a grid with taps. It needs nothing that only a native app can do.

A PWA also keeps the other web-based options open: the same code can later be wrapped as an APK without a rewrite.

## Alternatives considered

- **Native Android (Kotlin + Jetpack Compose).** The best native feel, tools and platform access. Rejected: it keeps the gulf between HTML prototypes and the app.
- **Cross-platform app frameworks (Flutter, React Native).** One codebase that could also target iOS. Rejected: neither renders HTML, so prototypes would still need rebuilding.
- **Web app wrapped as an APK with Capacitor.** The same web code packed inside a real APK with a native shell for plugins, so no web host is needed. Rejected: adds Gradle and the Android SDK to the build for features not needed yet.
- **Trusted Web Activity (Bubblewrap).** The hosted PWA in a thin APK, still running in Chrome, so it can be installed as an APK. Rejected: installing from Chrome is just as easy and needs no Android build.

## Consequences

- The app needs an HTTPS host before it can be installed.
- Updates go live when the hosted files change. There is no APK to build, sign or install.
- Saved games live in browser storage, so clearing Chrome's site data loses them.

## Confidence and when to revisit

Confident: the friction argument is strong and sudoku makes few demands on the platform. Revisit if a feature we want needs a native API the web doesn't offer.
