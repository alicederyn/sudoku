import { fromPuzzleRows } from "../generator";
import { Backlog } from "../puzzles/backlog";
import type { PuzzleFile } from "../puzzles/puzzle-file";
import { type Digit, DIGITS, isDigit } from "../solver/digits";
import type { SolverType } from "../solver/solvers";
import { Game, type SavedGame } from "./game";
import type { GeneratedMessage, WorkerFailure } from "./generator-worker";
import { techniqueByName, techniqueLabel, tiers } from "./techniques";

const BACKLOG_KEY = "sudoku.backlog";
const GAME_KEY = "sudoku.game";
const BACKLOG_CAPACITY = 10;
const LONG_PRESS_MS = 500;

type Screen =
  | { kind: "list" }
  | { kind: "waiting"; technique: SolverType }
  | {
      kind: "playing";
      technique: SolverType;
      game: Game;
      digit: Digit | null;
      pencil: boolean;
      /** Digits the player has marked as fully placed, shown greyed out on the pad. */
      done: Set<Digit>;
    };

const root = requireElement("app");
let screen: Screen = { kind: "list" };
let backlog: Backlog;
let worker: Worker | null = null;

function requireElement(id: string): HTMLElement {
  const element = document.getElementById(id);
  if (element === null) {
    throw new Error(`page has no element with id ${JSON.stringify(id)}`);
  }
  return element;
}

function describeError(error: unknown): string {
  if (!(error instanceof Error)) {
    return String(error);
  }
  let text = error.stack ?? `${error.name}: ${error.message}`;
  if (!text.includes(error.message)) {
    text = `${error.name}: ${error.message}\n${text}`;
  }
  if (error.cause !== undefined) {
    text += `\nCaused by: ${describeError(error.cause)}`;
  }
  return text;
}

function showFailure(text: string): void {
  worker?.terminate();
  worker = null;
  root.replaceChildren(
    el("div", { className: "failure" }, [
      el("h2", { textContent: "Something went wrong" }),
      el("pre", { textContent: text }),
    ]),
  );
}

window.addEventListener("error", (event) => {
  showFailure(describeError(event.error ?? event.message));
});
window.addEventListener("unhandledrejection", (event) => {
  showFailure(describeError(event.reason));
});

// The service worker is built by vite.config.ts, so it exists only in production builds.
if (import.meta.env.PROD) {
  navigator.serviceWorker.register("./sw.js").then(
    (registration) => {
      // Check for a new deploy on every start; the browser's own check doesn't reliably run.
      // Offline, the check is expected to fail and the cached version keeps working.
      registration.update().catch((error: unknown) => {
        if (navigator.onLine) {
          showFailure(
            describeError(new Error("could not check sw.js for an update", { cause: error })),
          );
        }
      });
    },
    (error: unknown) => {
      showFailure(
        describeError(new Error("could not register the service worker sw.js", { cause: error })),
      );
    },
  );
}

function el<K extends keyof HTMLElementTagNameMap>(
  tag: K,
  props: Partial<HTMLElementTagNameMap[K]> = {},
  children: Node[] = [],
): HTMLElementTagNameMap[K] {
  const element = Object.assign(document.createElement(tag), props);
  element.append(...children);
  return element;
}

// Storage

function loadJSON(key: string): unknown {
  const text = localStorage.getItem(key);
  if (text === null) {
    return null;
  }
  try {
    return JSON.parse(text);
  } catch (error) {
    throw new Error(`saved ${key} is not valid JSON: ${text}`, { cause: error });
  }
}

function saveBacklog(): void {
  localStorage.setItem(BACKLOG_KEY, JSON.stringify(backlog));
}

function saveGame(): void {
  if (screen.kind === "playing") {
    const saved: SavedPlay = {
      technique: screen.technique.techniqueName,
      digit: screen.digit,
      pencil: screen.pencil,
      done: [...screen.done].sort(),
      ...screen.game.toJSON(),
    };
    localStorage.setItem(GAME_KEY, JSON.stringify(saved));
  } else {
    localStorage.removeItem(GAME_KEY);
  }
}

interface SavedPlay extends SavedGame {
  technique: string;
  /** Absent in saves made before the selected digit was stored. */
  digit?: Digit | null;
  /** Absent in saves made before pencil mode was stored. */
  pencil?: boolean;
  /** Absent in saves made before finished digits were stored. */
  done?: Digit[];
}

function restoreDigit(value: unknown): Digit | null {
  if (value === undefined || value === null) {
    return null;
  }
  if (typeof value !== "number" || !isDigit(value)) {
    throw new Error(`saved selected digit is not 1-9 or null: ${JSON.stringify(value)}`);
  }
  return value;
}

function restorePencil(value: unknown): boolean {
  if (value === undefined) {
    return false;
  }
  if (typeof value !== "boolean") {
    throw new Error(`saved pencil mode is not a boolean: ${JSON.stringify(value)}`);
  }
  return value;
}

function restoreDone(value: unknown): Set<Digit> {
  if (value === undefined) {
    return new Set();
  }
  if (!Array.isArray(value) || !value.every((d) => typeof d === "number" && isDigit(d))) {
    throw new Error(`saved finished digits are not an array of 1-9: ${JSON.stringify(value)}`);
  }
  return new Set(value);
}

function loadState(): void {
  const savedBacklog = loadJSON(BACKLOG_KEY);
  backlog =
    savedBacklog === null
      ? Backlog.withStarters(BACKLOG_CAPACITY)
      : Backlog.fromJSON(savedBacklog as PuzzleFile, BACKLOG_CAPACITY);
  const savedGame = loadJSON(GAME_KEY) as SavedPlay | null;
  if (savedGame !== null) {
    try {
      screen = {
        kind: "playing",
        technique: techniqueByName(savedGame.technique),
        game: Game.fromJSON(savedGame),
        // Saves from before the digit and pencil mode were stored lack these fields.
        digit: restoreDigit(savedGame.digit),
        pencil: restorePencil(savedGame.pencil),
        done: restoreDone(savedGame.done),
      };
    } catch (error) {
      throw new Error(`could not restore the saved game`, { cause: error });
    }
  }
  saveBacklog();
}

// Background generation (ADR-004)

function ensureGenerating(): void {
  if (worker !== null || !backlog.needsRefill()) {
    return;
  }
  worker = new Worker(new URL("./generator-worker.ts", import.meta.url), { type: "module" });
  worker.addEventListener("message", (event: MessageEvent<GeneratedMessage | WorkerFailure>) => {
    const data = event.data;
    if ("error" in data) {
      showFailure(`Puzzle generator failed:\n${data.error}`);
      return;
    }
    const type = techniqueByName(data.technique);
    if (!backlog.offer(type, fromPuzzleRows(data.rows))) {
      return;
    }
    saveBacklog();
    if (screen.kind === "waiting" && screen.technique === type) {
      startGame(type);
    } else if (screen.kind === "list") {
      render();
    }
    if (!backlog.needsRefill()) {
      worker?.terminate();
      worker = null;
    }
  });
  worker.addEventListener("error", (event) => {
    showFailure(
      `Puzzle generator crashed: ${event.message} (${event.filename}:${String(event.lineno)})`,
    );
  });
}

// Actions

function startGame(technique: SolverType): void {
  if (backlog.size(technique) === 0) {
    screen = { kind: "waiting", technique };
  } else {
    const game = new Game(backlog.take(technique));
    screen = { kind: "playing", technique, game, digit: null, pencil: false, done: new Set() };
    saveBacklog();
  }
  saveGame();
  ensureGenerating();
  render();
}

function backToList(): void {
  screen = { kind: "list" };
  saveGame();
  render();
}

// Rendering

/**
 * Give an element a tap handler and a long-press handler. A press held for
 * LONG_PRESS_MS runs `onLongPress` instead of `onTap`.
 */
function onPress(element: HTMLElement, onTap: () => void, onLongPress: () => void): void {
  let timer: number | undefined;
  let longPressed = false;
  const cancel = () => {
    window.clearTimeout(timer);
    timer = undefined;
  };
  element.addEventListener("pointerdown", () => {
    longPressed = false;
    cancel();
    timer = window.setTimeout(() => {
      timer = undefined;
      longPressed = true;
      onLongPress();
    }, LONG_PRESS_MS);
  });
  element.addEventListener("pointerup", cancel);
  element.addEventListener("pointerleave", cancel);
  element.addEventListener("pointercancel", cancel);
  element.addEventListener("contextmenu", (event) => {
    event.preventDefault();
  });
  element.addEventListener("click", () => {
    if (longPressed) {
      longPressed = false;
      return;
    }
    onTap();
  });
}

function render(): void {
  switch (screen.kind) {
    case "list":
      root.replaceChildren(renderList());
      break;
    case "waiting":
      root.replaceChildren(
        renderHeader(screen.technique),
        el("p", { className: "waiting", textContent: "Generating a puzzle…" }),
      );
      break;
    case "playing":
      root.replaceChildren(renderHeader(screen.technique), ...renderGame(screen));
      break;
  }
}

function renderList(): HTMLElement {
  return el(
    "div",
    { className: "list" },
    tiers().flatMap((tier) => [
      el("h2", { textContent: tier.heading }),
      el(
        "ul",
        {},
        tier.techniques.map((type) =>
          el("li", {}, [
            el("button", {
              textContent: techniqueLabel(type),
              onclick: () => {
                startGame(type);
              },
            }),
          ]),
        ),
      ),
    ]),
  );
}

function renderHeader(technique: SolverType): HTMLElement {
  return el("header", {}, [
    el("button", { className: "back", textContent: "←", ariaLabel: "Back", onclick: backToList }),
    el("h1", { textContent: techniqueLabel(technique) }),
  ]);
}

function renderGame(state: Extract<Screen, { kind: "playing" }>): HTMLElement[] {
  const { game } = state;
  const grid = el("div", { className: "grid" });
  for (let idx = 0; idx < 81; idx++) {
    const cell = el("button", { className: "cell" });
    const digit = game.digitAt(idx);
    if (game.isGiven(idx)) {
      cell.classList.add("given");
    }
    if (digit !== null) {
      cell.textContent = String(digit);
    } else if (game.marks[idx] !== 0) {
      cell.append(
        el(
          "div",
          { className: "marks" },
          DIGITS.map((d) => el("span", { textContent: game.hasMark(idx, d) ? String(d) : "" })),
        ),
      );
    }
    const apply = (pencil: boolean) => {
      if (state.digit !== null && game.tap(idx, state.digit, pencil)) {
        saveGame();
        render();
      }
    };
    onPress(
      cell,
      () => {
        apply(state.pencil);
      },
      () => {
        apply(!state.pencil);
      },
    );
    grid.append(cell);
  }

  if (game.solved) {
    return [
      grid,
      el("div", { className: "solved" }, [
        el("p", { textContent: "Solved!" }),
        el("button", { textContent: "Back to techniques", onclick: backToList }),
      ]),
    ];
  }

  const pencil = el("button", {
    className: state.pencil ? "pencil on" : "pencil",
    textContent: "✎ Pencil",
    onclick: () => {
      state.pencil = !state.pencil;
      saveGame();
      render();
    },
  });
  pencil.setAttribute("aria-pressed", String(state.pencil));
  const pad = el(
    "div",
    { className: "pad" },
    DIGITS.map((d) => {
      const button = el("button", { textContent: String(d) });
      button.classList.toggle("selected", state.digit === d);
      button.classList.toggle("done", state.done.has(d));
      onPress(
        button,
        () => {
          state.digit = d;
          saveGame();
          render();
        },
        () => {
          if (!state.done.delete(d)) {
            state.done.add(d);
          }
          saveGame();
          render();
        },
      );
      return button;
    }),
  );
  return [grid, el("div", { className: "controls" }, [pencil]), pad];
}

try {
  loadState();
  ensureGenerating();
  render();
} catch (error) {
  showFailure(describeError(error));
}
