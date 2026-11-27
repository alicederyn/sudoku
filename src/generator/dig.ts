import type { Digits } from "../solver/digits";
import { solve } from "../solver/solve";
import { SOLVERS } from "../solver/solvers";
import { CaptureData } from "../solver/step-managers";
import { type Random, shuffled } from "./random";

export interface DigOptions {
  /** Remove clues in pairs mirrored through the centre cell (180° rotational symmetry). */
  readonly symmetric: boolean;
}

/** Whether the solver, with every technique available, finishes the sudoku. */
function solvable(sudoku: Digits): boolean {
  const capture = new CaptureData();
  solve(sudoku, new Set(SOLVERS.keys()), capture);
  return !capture.unsolvable;
}

/**
 * Remove clues from a complete grid, in random order, keeping each removal
 * only if the solver can still finish the puzzle.
 *
 * A solve that only makes sound deductions and fills the grid proves the
 * solution is unique, so the result always has exactly one solution.
 */
export function dig(solution: Digits, random: Random, { symmetric }: DigOptions): Digits {
  if (solution.grid.includes(null)) {
    throw new Error(`dig needs a complete grid:\n${String(solution)}`);
  }
  const puzzle = solution.copy();
  // With symmetry, each cell in the first half stands for itself and its mirror, 80 - idx.
  const starts = [...Array(symmetric ? 41 : 81).keys()];
  for (const idx of shuffled(starts, random)) {
    const group = symmetric && idx !== 40 ? [idx, 80 - idx] : [idx];
    for (const cell of group) {
      puzzle.grid[cell] = null;
    }
    if (!solvable(puzzle)) {
      for (const cell of group) {
        puzzle.grid[cell] = solution.grid[cell];
      }
    }
  }
  return puzzle;
}
