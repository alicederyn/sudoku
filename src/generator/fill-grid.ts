import { type Digit, DIGITS, Digits } from "../solver/digits";
import { type Random, shuffled } from "./random";

const box = (idx: number): number => Math.floor(idx / 27) * 3 + Math.floor((idx % 9) / 3);

/** A random complete, valid grid, found by backtracking with digits tried in random order. */
export function fillGrid(random: Random): Digits {
  const grid: (Digit | null)[] = new Array<Digit | null>(81).fill(null);
  // Bit d of rows[r] is set when digit d is in row r; likewise columns and boxes.
  const rows = new Array<number>(9).fill(0);
  const cols = new Array<number>(9).fill(0);
  const boxes = new Array<number>(9).fill(0);

  const fill = (idx: number): boolean => {
    if (idx === 81) {
      return true;
    }
    const r = Math.floor(idx / 9);
    const c = idx % 9;
    const b = box(idx);
    for (const digit of shuffled(DIGITS, random)) {
      const bit = 1 << digit;
      if ((rows[r] | cols[c] | boxes[b]) & bit) {
        continue;
      }
      grid[idx] = digit;
      rows[r] |= bit;
      cols[c] |= bit;
      boxes[b] |= bit;
      if (fill(idx + 1)) {
        return true;
      }
      grid[idx] = null;
      rows[r] &= ~bit;
      cols[c] &= ~bit;
      boxes[b] &= ~bit;
    }
    return false;
  };

  if (!fill(0)) {
    throw new Error("backtracking found no complete grid, which every empty grid has");
  }
  const result = new Digits();
  result.grid = grid;
  return result;
}
