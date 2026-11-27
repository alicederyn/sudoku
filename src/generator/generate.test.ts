import { expect, test } from "vitest";

import { determineSolverTypes } from "../solver/determine-solver-types";
import { hardest, IntersectionRemoval, SimpleVisual } from "../solver/solvers";
import { dig, fillGrid, generate, generateOne, puzzleRows, seededRandom } from ".";

function isValidSolution(grid: readonly (number | null)[]): boolean {
  const houses: number[][] = [];
  for (let i = 0; i < 9; i++) {
    houses.push([...Array(9).keys()].map((j) => i * 9 + j));
    houses.push([...Array(9).keys()].map((j) => j * 9 + i));
    const top = Math.floor(i / 3) * 27 + (i % 3) * 3;
    houses.push([0, 1, 2, 9, 10, 11, 18, 19, 20].map((offset) => top + offset));
  }
  return houses.every((house) => new Set(house.map((idx) => grid[idx])).size === 9);
}

test("fillGrid makes a complete valid grid", () => {
  const grid = fillGrid(seededRandom(1));

  expect(grid.grid).not.toContain(null);
  expect(isValidSolution(grid.grid)).toBe(true);
});

test("the same seed generates the same puzzle", () => {
  const a = generateOne(seededRandom(7), { symmetric: false });
  const b = generateOne(seededRandom(7), { symmetric: false });

  expect(puzzleRows(a.puzzle)).toEqual(puzzleRows(b.puzzle));
});

test("dig keeps only clues from the solution, and the solver can finish it", () => {
  const random = seededRandom(2);
  const solution = fillGrid(random);
  const puzzle = dig(solution, random, { symmetric: false });

  puzzle.grid.forEach((digit, idx) => {
    if (digit !== null) {
      expect(digit).toBe(solution.grid[idx]);
    }
  });
  expect(puzzle.grid).toContain(null);
  expect(() => determineSolverTypes(puzzle)).not.toThrow();
});

test("dig removes every clue the solver can spare", () => {
  const random = seededRandom(3);
  const puzzle = dig(fillGrid(random), random, { symmetric: false });

  puzzle.grid.forEach((digit, idx) => {
    if (digit === null) {
      return;
    }
    const fewer = puzzle.copy();
    fewer.grid[idx] = null;
    expect(() => determineSolverTypes(fewer), `clue at ${String(idx)}`).toThrow();
  });
});

test("symmetric dig mirrors clues through the centre", () => {
  const random = seededRandom(4);
  const puzzle = dig(fillGrid(random), random, { symmetric: true });

  for (let idx = 0; idx < 81; idx++) {
    expect(puzzle.grid[idx] === null, `cell ${String(idx)}`).toBe(puzzle.grid[80 - idx] === null);
  }
});

test("generate returns a puzzle whose hardest technique is the target", () => {
  const generated = generate(IntersectionRemoval, seededRandom(5), {
    symmetric: true,
    maxAttempts: 1000,
  });

  expect(generated.hardest).toBe(IntersectionRemoval);
  expect(hardest(determineSolverTypes(generated.puzzle))).toBe(IntersectionRemoval);
});

test("generate fails loudly when it runs out of attempts", () => {
  expect(() =>
    generate(SimpleVisual, seededRandom(6), { symmetric: false, maxAttempts: 0 }),
  ).toThrow(/no puzzle needing SimpleVisual in 0 attempts/);
});
