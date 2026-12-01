import { fromPuzzleRows, puzzleRows } from "../generator";
import { type Digit, Digits, DIGITS, isDigit } from "../solver/digits";

/** A puzzle being solved by the player: the givens, their digits and their pencil marks. */
export class Game {
  readonly givens: Digits;
  /** The digit the player has written in each cell, or null. Always null on a given. */
  readonly values: (Digit | null)[];
  /** The pencil marks in each cell, as a bitmask with bit d for digit d. */
  readonly marks: number[];

  constructor(givens: Digits, values?: (Digit | null)[], marks?: number[]) {
    this.givens = givens;
    this.values = values ?? new Array<Digit | null>(81).fill(null);
    this.marks = marks ?? new Array<number>(81).fill(0);
  }

  isGiven(idx: number): boolean {
    return this.givens.grid[idx] !== null;
  }

  /** The digit shown in a cell: its given, or what the player wrote. */
  digitAt(idx: number): Digit | null {
    return this.givens.grid[idx] ?? this.values[idx];
  }

  hasMark(idx: number, digit: Digit): boolean {
    return (this.marks[idx] & (1 << digit)) !== 0;
  }

  /**
   * Apply `digit` to a cell. Out of pencil mode it writes the digit, or clears
   * it if the cell already holds it. In pencil mode it toggles that pencil mark,
   * on empty cells only. Givens never change. Returns whether anything changed.
   */
  tap(idx: number, digit: Digit, pencil: boolean): boolean {
    if (this.isGiven(idx)) {
      return false;
    }
    if (pencil) {
      if (this.values[idx] !== null) {
        return false;
      }
      this.marks[idx] ^= 1 << digit;
      return true;
    }
    this.values[idx] = this.values[idx] === digit ? null : digit;
    return true;
  }

  /**
   * The digit a cell is settled on: its given, what the player wrote, or the
   * only pencil mark in an otherwise empty cell. Null if none of those.
   */
  settledDigitAt(idx: number): Digit | null {
    const digit = this.digitAt(idx);
    if (digit !== null) {
      return digit;
    }
    const mask = this.marks[idx];
    if (mask !== 0 && (mask & (mask - 1)) === 0) {
      return Math.log2(mask) as Digit;
    }
    return null;
  }

  /**
   * Whether every cell is settled (see settledDigitAt) and every row, column
   * and box holds each digit once. A lone correct pencil mark counts as
   * written, so the player needn't convert them.
   */
  get solved(): boolean {
    const houses: number[][] = [];
    for (let i = 0; i < 9; i++) {
      const box = [];
      for (let j = 0; j < 9; j++) {
        box.push((Math.floor(i / 3) * 3 + Math.floor(j / 3)) * 9 + (i % 3) * 3 + (j % 3));
      }
      houses.push(
        DIGITS.map((_, j) => i * 9 + j),
        DIGITS.map((_, j) => j * 9 + i),
        box,
      );
    }
    return houses.every(
      (house) =>
        new Set(house.map((idx) => this.settledDigitAt(idx))).size === 9 &&
        house.every((idx) => this.settledDigitAt(idx) !== null),
    );
  }

  toJSON(): SavedGame {
    return {
      givens: puzzleRows(this.givens),
      values: this.values.map((v) => (v === null ? "·" : String(v))).join(""),
      marks: [...this.marks],
    };
  }

  static fromJSON(saved: SavedGame): Game {
    const givens = fromPuzzleRows(saved.givens);
    if (typeof saved.values !== "string" || saved.values.length !== 81) {
      throw new Error(
        `saved game values must be a string of 81 cells, got ${JSON.stringify(saved.values)}`,
      );
    }
    const values = Array.from({ length: 81 }, (_, i) => saved.values.charAt(i)).map((ch, idx) => {
      if (ch === "·") {
        return null;
      }
      const digit = Number(ch);
      if (!isDigit(digit)) {
        throw new Error(
          `saved game value at cell ${String(idx)} is ${JSON.stringify(ch)}, not a digit or "·"`,
        );
      }
      if (givens.grid[idx] !== null) {
        throw new Error(`saved game has a value at cell ${String(idx)}, which is a given`);
      }
      return digit;
    });
    if (!Array.isArray(saved.marks) || saved.marks.length !== 81) {
      throw new Error(`saved game marks must be 81 bitmasks, got ${JSON.stringify(saved.marks)}`);
    }
    const marks = saved.marks.map((mask, idx) => {
      if (!Number.isInteger(mask) || (mask & ~0x3fe) !== 0) {
        throw new Error(
          `saved game marks at cell ${String(idx)} are ${JSON.stringify(mask)}, not a bitmask of digits 1-9`,
        );
      }
      return mask;
    });
    return new Game(givens, values, marks);
  }
}

export interface SavedGame {
  givens: string[];
  /** 81 characters, a digit or "·" for each cell. */
  values: string;
  marks: number[];
}
