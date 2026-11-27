import { expect, test } from "vitest";

import { determineSolverTypes } from "../solver/determine-solver-types";
import { hardest, SOLVERS } from "../solver/solvers";
import { starterPuzzles } from "./starters";

// Fails when a solver change regrades a starter puzzle: rerun
// scripts/generate-starters.ts to regenerate them.
test("every technique has three starter puzzles that still grade as listed", () => {
  const starters = starterPuzzles();

  expect([...starters.keys()]).toEqual([...SOLVERS.keys()]);
  for (const [type, puzzles] of starters) {
    expect(puzzles, type.techniqueName).toHaveLength(3);
    for (const puzzle of puzzles) {
      expect(hardest(determineSolverTypes(puzzle)).techniqueName, String(puzzle)).toBe(
        type.techniqueName,
      );
    }
  }
});
