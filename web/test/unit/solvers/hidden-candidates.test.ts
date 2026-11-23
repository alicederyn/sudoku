import { expect, test } from "vitest";

import { Penciled } from "../../../src/penciled";
import { HiddenCandidates } from "../../../src/solvers";
import { setMarks } from "./set-marks";

test("hidden pair restricts two cells in row", () => {
  const p = new Penciled();

  // Work on row 0, with 6 pencil cells (> 2 * count) to meet the solver's precondition.
  // Target hidden pair digits: 7 and 8 should remain only in columns 0 and 1 after elimination.

  // Target cells (0,0) and (0,1) have marks 7,8, plus 1..4 to be removed.
  for (const j of [0, 1]) {
    setMarks(p, j, [1, 2, 3, 4, 7, 8]);
  }

  // Four more pencil cells (0,2..5) whose union of marks is exactly {1,2,3,4}.
  setMarks(p, 2, [1, 2]);
  setMarks(p, 3, [2, 3]);
  setMarks(p, 4, [3, 4]);
  setMarks(p, 5, [4, 1]);

  // The remaining row cells (0,6..8) are singletons, so they are not pencil cells.
  for (const j of [6, 7, 8]) {
    setMarks(p, j, [9]);
  }

  expect(new HiddenCandidates(2).solve(p)).toBe(true);

  // Digits {1,2,3,4} are removed from the two target cells, leaving only {7,8}.
  for (const j of [0, 1]) {
    for (const d of [1, 2, 3, 4] as const) {
      expect(p.pencil[d].grid[j]).toBe(0);
    }
    expect(p.pencil[7].grid[j]).toBe(1);
    expect(p.pencil[8].grid[j]).toBe(1);
  }
});
