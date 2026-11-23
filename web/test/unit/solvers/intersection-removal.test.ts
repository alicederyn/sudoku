import { expect, test } from "vitest";

import { Penciled } from "../../../src/penciled";
import { IntersectionRemoval } from "../../../src/solvers";

test("intersection removal eliminates in row outside box", () => {
  const p = new Penciled();
  const digit = 3;

  // Box (0,0) and row 0: box-only cells are rows 1..2, cols 0..2;
  // line-only cells are row 0, cols 3..8.

  // No box-only cell has the digit as a candidate.
  for (const i of [1, 2]) {
    for (const j of [0, 1, 2]) {
      p.pencil[digit].grid[i * 9 + j] = 0;
    }
  }

  // The line-only cells have the digit as a candidate, to be eliminated.
  for (let j = 3; j < 9; j++) {
    p.pencil[digit].grid[j] = 1;
  }

  expect(new IntersectionRemoval(digit).solve(p)).toBe(true);

  for (let j = 3; j < 9; j++) {
    expect(p.pencil[digit].grid[j]).toBe(0);
  }

  // A cell outside the overlap keeps the candidate.
  expect(p.pencil[digit].grid[3 * 9 + 3]).toBe(1);
});
