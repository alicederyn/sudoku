import { Digits } from "../solver/digits";

/** Write a puzzle as nine rows, with "·" for an empty cell. */
export function puzzleRows(sudoku: Digits): string[] {
  return Array.from({ length: 9 }, (_, r) =>
    sudoku.grid
      .slice(r * 9, r * 9 + 9)
      .map((digit) => (digit === null ? "·" : String(digit)))
      .join(""),
  );
}

/** Read a puzzle written by puzzleRows. */
export function fromPuzzleRows(rows: readonly string[]): Digits {
  if (rows.length !== 9) {
    throw new Error(`puzzle has ${String(rows.length)} rows, expected 9: ${JSON.stringify(rows)}`);
  }
  return new Digits(rows.join("\n"));
}
