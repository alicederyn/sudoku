/** A cell's [row, column], each 0-8. */
export type Cell = readonly [number, number];

/** Return the cells of the row containing (row, col). */
export function rowOf(row: number, col: number, inclusive = true): Cell[] {
  const cells: Cell[] = [];
  for (let j = 0; j < 9; j++) {
    if (inclusive || j !== col) {
      cells.push([row, j]);
    }
  }
  return cells;
}

/** Return the cells of the box containing (row, col). */
export function boxOf(row: number, col: number, inclusive = true): Cell[] {
  const cells: Cell[] = [];
  const top = Math.floor(row / 3) * 3;
  const left = Math.floor(col / 3) * 3;
  for (let i = top; i < top + 3; i++) {
    for (let j = left; j < left + 3; j++) {
      if (inclusive || i !== row || j !== col) {
        cells.push([i, j]);
      }
    }
  }
  return cells;
}

/** Return the cells of the column containing (row, col). */
export function colOf(row: number, col: number, inclusive = true): Cell[] {
  const cells: Cell[] = [];
  for (let i = 0; i < 9; i++) {
    if (inclusive || i !== row) {
      cells.push([i, col]);
    }
  }
  return cells;
}

const NINE = [0, 1, 2, 3, 4, 5, 6, 7, 8];

export const ROWS: readonly (readonly Cell[])[] = NINE.map((i) => rowOf(i, 1));
export const BOXES: readonly (readonly Cell[])[] = NINE.map((b) =>
  boxOf(Math.floor(b / 3) * 3, (b % 3) * 3),
);
export const COLS: readonly (readonly Cell[])[] = NINE.map((j) => colOf(1, j));
