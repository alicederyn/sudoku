import { expect, test } from "vitest";

import { fromPuzzleRows } from "../generator";
import { Digits } from "../solver/digits";
import { Game } from "./game";

const SOLUTION = [
  "534678912",
  "672195348",
  "198342567",
  "859761423",
  "426853791",
  "713924856",
  "961537284",
  "287419635",
  "345286179",
];

function puzzleMissing(cells: number[]): Digits {
  const puzzle = fromPuzzleRows(SOLUTION);
  for (const idx of cells) {
    puzzle.grid[idx] = null;
  }
  return puzzle;
}

test("tapping writes a digit, and tapping the same digit clears it", () => {
  const game = new Game(puzzleMissing([0]));
  expect(game.tap(0, 5, false)).toBe(true);
  expect(game.digitAt(0)).toBe(5);
  game.tap(0, 3, false);
  expect(game.digitAt(0)).toBe(3);
  game.tap(0, 3, false);
  expect(game.digitAt(0)).toBeNull();
});

test("givens never change", () => {
  const game = new Game(puzzleMissing([0]));
  expect(game.tap(1, 1, false)).toBe(false);
  expect(game.tap(1, 1, true)).toBe(false);
  expect(game.digitAt(1)).toBe(3);
});

test("pencil mode toggles marks on empty cells only", () => {
  const game = new Game(puzzleMissing([0, 1]));
  game.tap(0, 4, true);
  game.tap(0, 7, true);
  expect(game.hasMark(0, 4)).toBe(true);
  expect(game.hasMark(0, 7)).toBe(true);
  game.tap(0, 4, true);
  expect(game.hasMark(0, 4)).toBe(false);
  game.tap(1, 3, false);
  expect(game.tap(1, 2, true)).toBe(false);
  expect(game.hasMark(1, 2)).toBe(false);
});

test("solved only when every house holds each digit once", () => {
  const game = new Game(puzzleMissing([0, 1]));
  expect(game.solved).toBe(false);
  game.tap(0, 3, false);
  game.tap(1, 5, false);
  expect(game.solved).toBe(false);
  game.tap(0, 5, false);
  game.tap(1, 3, false);
  expect(game.solved).toBe(true);
});

test("a lone correct pencil mark counts as solved, but not several marks or a wrong one", () => {
  const game = new Game(puzzleMissing([0, 1]));
  game.tap(0, 5, false);
  game.tap(1, 3, true);
  game.tap(1, 4, true);
  expect(game.solved).toBe(false);
  game.tap(1, 3, true);
  expect(game.solved).toBe(false);
  game.tap(1, 4, true);
  game.tap(1, 3, true);
  expect(game.solved).toBe(true);
});

test("round-trips through JSON", () => {
  const game = new Game(puzzleMissing([0, 1, 2]));
  game.tap(0, 5, false);
  game.tap(1, 2, true);
  game.tap(1, 9, true);
  const restored = Game.fromJSON(JSON.parse(JSON.stringify(game)) as ReturnType<Game["toJSON"]>);
  expect(restored.toJSON()).toEqual(game.toJSON());
  expect(restored.digitAt(0)).toBe(5);
  expect(restored.hasMark(1, 9)).toBe(true);
});

test("rejects a saved value on a given", () => {
  const saved = new Game(puzzleMissing([0])).toJSON();
  saved.values = "·1" + "·".repeat(79);
  expect(() => Game.fromJSON(saved)).toThrow("cell 1, which is a given");
});
