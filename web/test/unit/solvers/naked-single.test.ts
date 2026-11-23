import { expect, test } from "vitest";

import { type Digit, DIGITS } from "../../../src/digits";
import { Penciled } from "../../../src/penciled";
import { PencilNakedSingle, VisualNakedSingle } from "../../../src/solvers";
import { setMarks } from "./set-marks";

test("naked single fills unique cell and clears conflicts", () => {
  const p = new Penciled();
  const row = 4;
  const col = 4;
  const idx = row * 9 + col;

  // Place digits 1..8 in the other eight cells of the row.
  let assigned = 1;
  for (let j = 0; j < 9; j++) {
    if (j !== col) {
      p.place(row * 9 + j, assigned as Digit);
      assigned++;
    }
  }

  // Placing erased 1..8 from the target, leaving only 9 in its marks.
  expect(p.placed[idx]).toBeNull();

  expect(new VisualNakedSingle().solve(p)).toBe(true);

  // The target cell is set to 9, the only digit left for the row.
  for (const d of DIGITS) {
    expect(p.pencil[d].grid[idx]).toBe(d === 9 ? 1 : 0);
  }

  // 9 is cleared from the cell's row, column and box.
  for (let j = 0; j < 9; j++) {
    if (j !== col) {
      expect(p.pencil[9].grid[row * 9 + j]).toBe(0);
    }
  }
  for (let i = 0; i < 9; i++) {
    if (i !== row) {
      expect(p.pencil[9].grid[i * 9 + col]).toBe(0);
    }
  }
  for (let i = 3; i < 6; i++) {
    for (let j = 3; j < 6; j++) {
      if (i !== row || j !== col) {
        expect(p.pencil[9].grid[i * 9 + j]).toBe(0);
      }
    }
  }
});

test("naked single ignores cells not yet placed", () => {
  // Peers whose marks are down to one digit are not placed: seeing that
  // needs pencil marks, so VisualNakedSingle must not use them.
  const p = new Penciled();
  const row = 4;
  DIGITS.slice(0, 8).forEach((digit, j) => {
    setMarks(p, row * 9 + j, [digit]);
  });

  expect(new VisualNakedSingle().solve(p)).toBe(false);
  expect(p.placed[row * 9 + 8]).toBeNull();
});

test("pencil naked single places cell down to one candidate", () => {
  const p = new Penciled();
  const idx = 4 * 9 + 4;
  setMarks(p, idx, [7]);

  expect(new PencilNakedSingle().solve(p)).toBe(true);

  expect(p.placed[idx]).toBe(7);
  for (const peer of [4 * 9 + 0, 0 * 9 + 4, 3 * 9 + 3]) {
    // row, column, box
    expect(p.pencil[7].grid[peer]).toBe(0);
  }
});

test("pencil naked single needs pencil marks", () => {
  expect(PencilNakedSingle.needsPencil).toBe(true);
  expect(VisualNakedSingle.needsPencil).toBe(false);
});
