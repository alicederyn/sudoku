import { type Digit, DIGITS } from "../../../src/digits";
import type { Penciled } from "../../../src/penciled";

/** Pencil exactly the given digits into a cell. */
export function setMarks(p: Penciled, idx: number, digits: readonly Digit[]): void {
  for (const d of DIGITS) {
    p.pencil[d].grid[idx] = digits.includes(d) ? 1 : 0;
  }
}
