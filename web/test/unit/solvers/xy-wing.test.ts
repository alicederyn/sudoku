import { expect, test } from "vitest";

import { Penciled } from "../../../src/penciled";
import { XYWing } from "../../../src/solvers";
import { setMarks } from "./set-marks";

test("xy wing eliminates candidate in overlap", () => {
  const p = new Penciled();

  // Pivot at (0,0) with {1,2}.
  setMarks(p, 0 * 9 + 0, [1, 2]);
  // Wing in the same box at (1,1) with {2,3}.
  const boxWing = 1 * 9 + 1;
  setMarks(p, boxWing, [2, 3]);
  // Other wing in the same row, outside the box, at (0,4) with {1,3}.
  const rowWing = 0 * 9 + 4;
  setMarks(p, rowWing, [1, 3]);

  // For the row layout, 3 should be removed from (0,1), (0,2) and (1,3), (1,4), (1,5).
  const overlapCells = [
    [0, 1],
    [0, 2],
    [1, 3],
    [1, 4],
    [1, 5],
  ] as const;
  for (const [i, j] of overlapCells) {
    p.pencil[3].grid[i * 9 + j] = 1;
  }

  expect(new XYWing().solve(p)).toBe(true);

  for (const [i, j] of overlapCells) {
    expect(p.pencil[3].grid[i * 9 + j]).toBe(0);
  }

  // The wings keep their marks.
  expect(p.pencil[3].grid[boxWing]).toBe(1);
  expect(p.pencil[3].grid[rowWing]).toBe(1);
});
