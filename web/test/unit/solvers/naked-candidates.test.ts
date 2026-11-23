import { expect, test } from "vitest";

import { Penciled } from "../../../src/penciled";
import { NakedCandidates } from "../../../src/solvers";
import { setMarks } from "./set-marks";

test("naked pair eliminates marks from other cells in row", () => {
  const p = new Penciled();

  // A naked pair {1,2} at row 0, columns 0 and 1.
  setMarks(p, 0, [1, 2]);
  setMarks(p, 1, [1, 2]);

  // The other cells in row 0 have 1 and 2 as candidates, to be eliminated.
  for (let j = 2; j < 9; j++) {
    p.pencil[1].grid[j] = 1;
    p.pencil[2].grid[j] = 1;
  }

  expect(new NakedCandidates(2).solve(p)).toBe(true);

  for (let j = 2; j < 9; j++) {
    expect(p.pencil[1].grid[j]).toBe(0);
    expect(p.pencil[2].grid[j]).toBe(0);
  }

  // The naked pair cells keep {1,2}.
  for (const j of [0, 1]) {
    expect(p.pencil[1].grid[j]).toBe(1);
    expect(p.pencil[2].grid[j]).toBe(1);
  }
});
