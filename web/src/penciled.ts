import { type Digit, DIGITS, Digits } from "./digits";
import { boxOf, colOf, rowOf } from "./houses";
import { Mask } from "./mask";
import { cellName } from "./util";

function freshPencil(): Record<Digit, Mask> {
  return {
    1: new Mask(),
    2: new Mask(),
    3: new Mask(),
    4: new Mask(),
    5: new Mask(),
    6: new Mask(),
    7: new Mask(),
    8: new Mask(),
    9: new Mask(),
  };
}

/**
 * Stores a Sudoku grid of pencil marks, plus the digits placed so far.
 *
 * A cell can have only one candidate left without being placed: seeing that
 * takes combining all nine digits' marks, which is a pencil-mark deduction
 * (see doc/adr/0001-solver-models-human-solving.md). Only `place` places a
 * digit.
 */
export class Penciled {
  pencil: Record<Digit, Mask> = freshPencil();
  placed: (Digit | null)[] = new Array<Digit | null>(81).fill(null);

  constructor(sudoku?: Digits) {
    sudoku?.grid.forEach((digit, idx) => {
      if (digit !== null) {
        this.place(idx, digit);
      }
    });
  }

  copy(): Penciled {
    const result = new Penciled();
    for (const digit of DIGITS) {
      result.pencil[digit] = this.pencil[digit].copy();
    }
    result.placed = [...this.placed];
    return result;
  }

  get solved(): boolean {
    return this.placed.every((digit) => digit !== null);
  }

  /** The digits still pencilled in a cell. */
  candidates(idx: number): Digit[] {
    return DIGITS.filter((d) => this.pencil[d].grid[idx]);
  }

  /**
   * Write a digit in a cell, and erase what it rules out.
   *
   * Erases the cell's other candidates, and the digit from the cell's row,
   * column and box. Returns whether anything changed.
   */
  place(idx: number, digit: Digit): boolean {
    if (!this.pencil[digit].grid[idx]) {
      throw new Error(
        `contradiction: cannot place ${String(digit)} in ${cellName(idx)}, whose candidates are [${this.candidates(idx).join(",")}]`,
      );
    }
    let modified = this.placed[idx] === null;
    this.placed[idx] = digit;
    for (const other of DIGITS) {
      if (other !== digit && this.pencil[other].grid[idx]) {
        this.pencil[other].grid[idx] = 0;
        modified = true;
      }
    }
    const row = Math.floor(idx / 9);
    const col = idx % 9;
    for (const [i, j] of [
      ...rowOf(row, col, false),
      ...colOf(row, col, false),
      ...boxOf(row, col, false),
    ]) {
      if (this.pencil[digit].grid[i * 9 + j]) {
        this.pencil[digit].grid[i * 9 + j] = 0;
        modified = true;
      }
    }
    return modified;
  }

  toString(): string {
    const cell = (i: number, j: number): string => {
      const possibilities = new Set(this.candidates(i * 9 + j));
      if (possibilities.size === 1) {
        return `${String([...possibilities][0])} `;
      }
      let b1 = 0x2800;
      let b2 = 0x2800;
      for (let x = 0; x < 3; x++) {
        for (let y = 0; y < 3; y++) {
          if (possibilities.has((x * 3 + y + 1) as Digit)) {
            if (y === 2) {
              b2 += 2 ** x;
            } else {
              b1 += 2 ** (y * 3 + x);
            }
          }
        }
      }
      return String.fromCodePoint(b1) + String.fromCodePoint(b2);
    };
    const chars = ["┏━━━━━━┯━━━━━━┯━━━━━━┓\n"];
    for (let i = 0; i < 9; i++) {
      if (i === 3 || i === 6) {
        chars.push("┠──────┼──────┼──────┨\n");
      }
      chars.push("┃", cell(i, 0), cell(i, 1), cell(i, 2));
      chars.push("│", cell(i, 3), cell(i, 4), cell(i, 5));
      chars.push("│", cell(i, 6), cell(i, 7), cell(i, 8));
      chars.push("┃\n");
    }
    chars.push("┗━━━━━━┷━━━━━━┷━━━━━━┛");
    return chars.join("");
  }
}

export function placedDigits(sudoku: Penciled): Digits {
  const digits = new Digits();
  digits.grid = [...sudoku.placed];
  return digits;
}
