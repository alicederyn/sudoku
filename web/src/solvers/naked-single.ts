import { DIGITS } from "../digits";
import { boxOf, colOf, rowOf } from "../houses";
import type { Penciled } from "../penciled";
import { cellName } from "../util";
import type { Solver, SolverType } from "./solver";

/** A cell where the digits placed in its row, column and box leave one option. */
export class VisualNakedSingle implements Solver {
  static readonly techniqueName = "VisualNakedSingle";
  static readonly needsPencil = false;

  get type(): SolverType {
    return VisualNakedSingle;
  }

  toString(): string {
    return "VisualNakedSingle";
  }

  solve(sudoku: Penciled): boolean {
    let modified = false;
    for (let idx = 0; idx < 81; idx++) {
      if (sudoku.placed[idx] !== null) {
        continue;
      }
      const row = Math.floor(idx / 9);
      const col = idx % 9;
      const seen = new Set(
        [...rowOf(row, col), ...colOf(row, col), ...boxOf(row, col)].map(
          ([i, j]) => sudoku.placed[i * 9 + j],
        ),
      );
      const possible = DIGITS.filter((d) => !seen.has(d));
      if (possible.length === 0) {
        throw new Error(
          `contradiction: every digit is already placed in the row, column or box of ${cellName(idx)}`,
        );
      }
      if (possible.length === 1 && sudoku.place(idx, possible[0])) {
        modified = true;
      }
    }
    return modified;
  }
}

/** A cell whose pencil marks are down to one candidate. */
export class PencilNakedSingle implements Solver {
  static readonly techniqueName = "PencilNakedSingle";
  static readonly needsPencil = true;

  get type(): SolverType {
    return PencilNakedSingle;
  }

  toString(): string {
    return "PencilNakedSingle";
  }

  solve(sudoku: Penciled): boolean {
    let modified = false;
    for (let idx = 0; idx < 81; idx++) {
      if (sudoku.placed[idx] !== null) {
        continue;
      }
      const candidates = sudoku.candidates(idx);
      if (candidates.length === 0) {
        throw new Error(`contradiction: ${cellName(idx)} has no candidates left`);
      }
      if (candidates.length === 1 && sudoku.place(idx, candidates[0])) {
        modified = true;
      }
    }
    return modified;
  }
}
