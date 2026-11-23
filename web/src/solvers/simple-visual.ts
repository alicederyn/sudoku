import type { Digit } from "../digits";
import { BOXES, COLS, ROWS } from "../houses";
import type { Penciled } from "../penciled";
import { cellName } from "../util";
import type { Solver, SolverType } from "./solver";

/** Hidden singles for one digit: the only place left for it in a house. */
export class SimpleVisual implements Solver {
  static readonly techniqueName = "SimpleVisual";
  static readonly needsPencil = false;

  readonly digit: Digit;

  constructor(digit: Digit) {
    this.digit = digit;
  }

  get type(): SolverType {
    return SimpleVisual;
  }

  toString(): string {
    return `SimpleVisual(${String(this.digit)})`;
  }

  solve(sudoku: Penciled): boolean {
    const mask = sudoku.pencil[this.digit].grid;
    let updated = false;
    let progress = true;
    while (progress) {
      progress = false;
      for (const house of [...ROWS, ...BOXES, ...COLS]) {
        const houseIdxs = house.map(([i, j]) => i * 9 + j);
        const idxs = houseIdxs.filter((idx) => mask[idx]);
        if (idxs.length === 0) {
          throw new Error(
            `contradiction: no cell left for ${String(this.digit)} in the house ${houseIdxs.map(cellName).join(",")}`,
          );
        }
        if (idxs.length === 1 && sudoku.place(idxs[0], this.digit)) {
          progress = updated = true;
        }
      }
    }
    return updated;
  }
}
