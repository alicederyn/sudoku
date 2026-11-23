import type { Digit } from "../digits";
import { BOXES, COLS, ROWS } from "../houses";
import type { Penciled } from "../penciled";
import type { Solver, SolverType } from "./solver";

export class IntersectionRemoval implements Solver {
  static readonly techniqueName = "IntersectionRemoval";
  static readonly needsPencil = false;

  readonly digit: Digit;

  /**
   * All the differences between boxes and rows/cols, e.g. this pair:
   *
   *     ···xxxxxx
   *     xxx
   *     xxx
   */
  readonly differences: [readonly number[], readonly number[]][] = [];

  constructor(digit: Digit) {
    this.digit = digit;
    for (const box of BOXES) {
      const boxIdxs = new Set(box.map(([i, j]) => i * 9 + j));
      for (const line of [...ROWS, ...COLS]) {
        const lineIdxs = new Set(line.map(([i, j]) => i * 9 + j));
        const boxOnly = [...boxIdxs].filter((idx) => !lineIdxs.has(idx));
        if (boxOnly.length !== 6) {
          continue; // Not an overlap
        }
        const lineOnly = [...lineIdxs].filter((idx) => !boxIdxs.has(idx));
        this.differences.push([boxOnly, lineOnly]);
        this.differences.push([lineOnly, boxOnly]);
      }
    }
  }

  get type(): SolverType {
    return IntersectionRemoval;
  }

  toString(): string {
    return `IntersectionRemoval(${String(this.digit)})`;
  }

  solve(sudoku: Penciled): boolean {
    const mask = sudoku.pencil[this.digit];
    let updated = false;
    for (const [lhs, rhs] of this.differences) {
      if (!lhs.some((idx) => mask.grid[idx])) {
        for (const idx of rhs) {
          if (mask.grid[idx]) {
            updated = true;
            mask.grid[idx] = 0;
          }
        }
      }
    }
    return updated;
  }
}
