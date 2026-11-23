import { DIGITS } from "../digits";
import { BOXES, COLS, ROWS } from "../houses";
import type { Penciled } from "../penciled";
import { assert, cellName, combinations } from "../util";
import type { Solver, SolverType } from "./solver";

export class HiddenCandidates implements Solver {
  static readonly techniqueName = "HiddenCandidates";
  static readonly needsPencil = true;

  readonly count: number;

  constructor(count: number) {
    assert(count >= 2 && count <= 4, `HiddenCandidates count must be 2-4, got ${String(count)}`);
    this.count = count;
  }

  get type(): SolverType {
    return HiddenCandidates;
  }

  toString(): string {
    if (this.count === 2) {
      return "HiddenPair";
    } else if (this.count === 3) {
      return "HiddenTriple";
    } else {
      return "HiddenQuad";
    }
  }

  solve(sudoku: Penciled): boolean {
    let modified = false;
    for (const group of [...ROWS, ...BOXES, ...COLS]) {
      const groupIdxs = group.map(([i, j]) => i * 9 + j);
      const pencilCells = groupIdxs.filter((idx) => sudoku.candidates(idx).length !== 1);
      if (pencilCells.length > this.count * 2) {
        for (const cells of combinations(pencilCells, pencilCells.length - this.count)) {
          const marks = new Set(
            DIGITS.filter((d) => cells.some((idx) => sudoku.pencil[d].grid[idx])),
          );
          if (marks.size < cells.length) {
            throw new Error(
              `contradiction: the ${String(cells.length)} cells ${cells.map(cellName).join(",")} share only the candidates [${[...marks].join(",")}]`,
            );
          }
          if (marks.size === cells.length) {
            for (const idx of groupIdxs) {
              if (!cells.includes(idx)) {
                for (const mark of marks) {
                  if (sudoku.pencil[mark].grid[idx]) {
                    modified = true;
                    sudoku.pencil[mark].grid[idx] = 0;
                  }
                }
              }
            }
          }
        }
      }
    }
    return modified;
  }
}
