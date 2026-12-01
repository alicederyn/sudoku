import { expect, test } from "vitest";
import { Digits } from "../solver/digits";
import { puzzleRows, seededRandom } from "../generator";
import { determineSolverTypes } from "../solver/determine-solver-types";
import { hardest, SimpleVisual, SOLVERS } from "../solver/solvers";
import { Backlog } from "./backlog";
import { starterPuzzles } from "./starters";

test("a new backlog has a queue for every technique, holding its starters", () => {
  const backlog = Backlog.withStarters(5);
  for (const type of SOLVERS.keys()) {
    expect(backlog.size(type), type.techniqueName).toBe(3);
  }
});

test("take returns puzzles oldest first, and fails loudly when empty", () => {
  const backlog = Backlog.withStarters(5);
  const starters = starterPuzzles().get(SimpleVisual) ?? [];
  for (const starter of starters) {
    expect(puzzleRows(backlog.take(SimpleVisual))).toEqual(puzzleRows(starter));
  }
  expect(() => backlog.take(SimpleVisual)).toThrow(/no puzzle needing SimpleVisual/);
});

test("refillStep files each puzzle under its hardest technique, up to capacity", () => {
  const backlog = new Backlog(1);
  const random = seededRandom(8);
  let discarded = 0;
  for (let i = 0; i < 30; i++) {
    const type = backlog.refillStep(random, { symmetric: false });
    if (type === null) {
      discarded++;
    } else {
      expect(backlog.size(type)).toBe(1);
    }
  }
  // Most puzzles are SimpleVisual, so with room for one per technique some are discarded.
  expect(discarded).toBeGreaterThan(0);
  for (const type of SOLVERS.keys()) {
    for (let n = backlog.size(type); n > 0; n--) {
      expect(hardest(determineSolverTypes(backlog.take(type)))).toBe(type);
    }
  }
});

test("needsRefill is false only when every queue is full", () => {
  const backlog = Backlog.withStarters(3);
  expect(backlog.needsRefill()).toBe(false);
  backlog.take(SimpleVisual);
  expect(backlog.needsRefill()).toBe(true);
});

test("a backlog survives a round trip through JSON", () => {
  const backlog = Backlog.withStarters(5);
  backlog.take(SimpleVisual);
  const restored = Backlog.fromJSON(
    JSON.parse(JSON.stringify(backlog)) as ReturnType<Backlog["toJSON"]>,
    5,
  );
  expect(restored.toJSON()).toEqual(backlog.toJSON());
});

test("restoring a backlog naming an unknown technique fails loudly", () => {
  expect(() => Backlog.fromJSON({ Bogus: [] }, 5)).toThrow(
    /saved backlog lists unknown technique "Bogus"/,
  );
});

test("offer files a puzzle under its technique, up to capacity", () => {
  const backlog = new Backlog(1);
  const puzzle = new Digits("1");
  expect(backlog.offer(SimpleVisual, puzzle)).toBe(true);
  expect(backlog.offer(SimpleVisual, puzzle)).toBe(false);
  expect(backlog.size(SimpleVisual)).toBe(1);
});
