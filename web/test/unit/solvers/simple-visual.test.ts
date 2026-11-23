import { expect, test } from "vitest";

import { DIGITS } from "../../../src/digits";
import { Penciled } from "../../../src/penciled";
import { SimpleVisual } from "../../../src/solvers";

test("simple visual places digit when single location in row", () => {
  const p = new Penciled();
  const digit = 5;

  // In row 0, allow digit 5 only at column 4.
  for (let j = 0; j < 9; j++) {
    p.pencil[digit].grid[j] = j === 4 ? 1 : 0;
  }

  // Before solving, every digit is still a candidate in that cell.
  const idx = 4;
  expect(p.candidates(idx)).toEqual(DIGITS);

  expect(new SimpleVisual(digit).solve(p)).toBe(true);

  // After solving, the cell only allows the digit.
  expect(p.candidates(idx)).toEqual([digit]);
});

test("simple visual mask clean progress", () => {
  const p = new Penciled();
  const digit = 4;

  // In the top-left box, only (0,0) can hold the digit.
  for (let i = 0; i < 3; i++) {
    for (let j = 0; j < 3; j++) {
      p.pencil[digit].grid[i * 9 + j] = i === 0 && j === 0 ? 1 : 0;
    }
  }

  expect(new SimpleVisual(digit).solve(p)).toBe(true);

  // The unique position forces the other digits off that cell.
  expect(p.candidates(0)).toEqual([digit]);
});
