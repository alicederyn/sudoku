import { type Digit, DIGITS } from "../digits";
import { boxOf, type Cell, colOf, rowOf } from "../houses";
import type { Penciled } from "../penciled";
import { assert, cellName, setsEqual } from "../util";
import type { Solver, SolverType } from "./solver";

type Layout = "row" | "col";

function intersection<T>(a: ReadonlySet<T>, b: ReadonlySet<T>): Set<T> {
  return new Set([...a].filter((x) => b.has(x)));
}

function difference<T>(a: ReadonlySet<T>, b: ReadonlySet<T>): Set<T> {
  return new Set([...a].filter((x) => !b.has(x)));
}

function symmetricDifference<T>(a: ReadonlySet<T>, b: ReadonlySet<T>): Set<T> {
  return new Set([...difference(a, b), ...difference(b, a)]);
}

function onlyDigit(digits: ReadonlySet<Digit>, what: string): Digit {
  const [digit] = [...digits];
  assert(digits.size === 1, `${what} should be one digit, got [${[...digits].join(",")}]`);
  return digit;
}

export class XYWing implements Solver {
  static readonly techniqueName = "XYWing";
  static readonly needsPencil = true;

  // Can remove c from all the dotted cells
  //    [ca]      .  [ab]  .
  //  .  .   .       [bc]
  //

  get type(): SolverType {
    return XYWing;
  }

  toString(): string {
    return "XYWing";
  }

  *xyWings(marks: readonly ReadonlySet<Digit>[]): Generator<[Layout, Cell, Cell, Cell]> {
    for (let i1 = 0; i1 < 9; i1++) {
      for (let j1 = 0; j1 < 9; j1++) {
        const v1 = marks[i1 * 9 + j1];
        if (v1.size !== 2) {
          continue;
        }
        const box = boxOf(i1, j1, false);
        const inBox = new Set(box.map(([i, j]) => i * 9 + j));
        for (const [i2, j2] of box) {
          const v2 = marks[i2 * 9 + j2];
          const v3 = symmetricDifference(v1, v2);
          if (v2.size === 2 && v3.size === 2) {
            if (i1 !== i2) {
              // Different row
              for (const [i3, j3] of rowOf(i1, j1, false)) {
                if (!inBox.has(i3 * 9 + j3) && setsEqual(marks[i3 * 9 + j3], v3)) {
                  yield ["row", [i1, j1], [i2, j2], [i3, j3]];
                }
              }
            }
            if (j1 !== j2) {
              // Different column
              for (const [i3, j3] of colOf(i1, j1, false)) {
                if (!inBox.has(i3 * 9 + j3) && setsEqual(marks[i3 * 9 + j3], v3)) {
                  yield ["col", [i1, j1], [i2, j2], [i3, j3]];
                }
              }
            }
          }
        }
      }
    }
  }

  *overlapRow(
    i1: number,
    j1: number,
    i2: number,
    j2: number,
    i3: number,
    j3: number,
  ): Generator<Cell> {
    assert(i1 === i3, `pivot row ${String(i1)} should equal row wing's row ${String(i3)}`);
    assert(i2 !== i3, `box wing row ${String(i2)} should differ from row wing's row ${String(i3)}`);

    const idx2BoxCol = Math.floor(j2 / 3) * 3;
    const idx3BoxCol = Math.floor(j3 / 3) * 3;
    assert(
      idx2BoxCol !== idx3BoxCol,
      `box wing and row wing should be in different boxes (columns ${String(j2)}, ${String(j3)})`,
    );

    for (let j = idx2BoxCol; j < idx2BoxCol + 3; j++) {
      if (j !== j1) {
        yield [i1, j];
      }
    }
    for (let j = idx3BoxCol; j < idx3BoxCol + 3; j++) {
      yield [i2, j];
    }
  }

  *overlap(layout: Layout, [i1, j1]: Cell, [i2, j2]: Cell, [i3, j3]: Cell): Generator<Cell> {
    if (layout === "row") {
      yield* this.overlapRow(i1, j1, i2, j2, i3, j3);
    } else {
      for (const [j, i] of this.overlapRow(j1, i1, j2, i2, j3, i3)) {
        yield [i, j];
      }
    }
  }

  /**
   * Find wings in the pivot's row and column, neither in its box.
   *
   * Yields the one cell that sees both wings, and the digit to remove.
   */
  *rowColumnWings(marks: readonly ReadonlySet<Digit>[]): Generator<[Cell, Digit]> {
    for (let i1 = 0; i1 < 9; i1++) {
      for (let j1 = 0; j1 < 9; j1++) {
        const pivot = marks[i1 * 9 + j1];
        if (pivot.size !== 2) {
          continue;
        }
        for (let j2 = 0; j2 < 9; j2++) {
          const rowWing = marks[i1 * 9 + j2];
          if (Math.floor(j2 / 3) === Math.floor(j1 / 3) || rowWing.size !== 2) {
            continue;
          }
          const pivotAndRow = intersection(pivot, rowWing);
          if (pivotAndRow.size !== 1) {
            continue;
          }
          for (let i3 = 0; i3 < 9; i3++) {
            const colWing = marks[i3 * 9 + j1];
            if (Math.floor(i3 / 3) === Math.floor(i1 / 3) || colWing.size !== 2) {
              continue;
            }
            const pivotAndCol = intersection(pivot, colWing);
            const rowOnly = difference(rowWing, pivot);
            if (
              pivotAndCol.size === 1 &&
              !setsEqual(pivotAndCol, pivotAndRow) &&
              setsEqual(rowOnly, difference(colWing, pivot))
            ) {
              yield [[i3, j2], onlyDigit(rowOnly, `row wing ${cellName(i1 * 9 + j2)} minus pivot`)];
            }
          }
        }
      }
    }
  }

  solve(sudoku: Penciled): boolean {
    const marks = Array.from(
      { length: 81 },
      (_, idx) => new Set(DIGITS.filter((d) => sudoku.pencil[d].grid[idx])),
    );

    let modified = false;
    for (const [layout, pivot, boxWing, lineWing] of this.xyWings(marks)) {
      const cDigit = onlyDigit(
        intersection(marks[boxWing[0] * 9 + boxWing[1]], marks[lineWing[0] * 9 + lineWing[1]]),
        `shared candidates of wings ${cellName(boxWing[0] * 9 + boxWing[1])} and ${cellName(lineWing[0] * 9 + lineWing[1])}`,
      );
      for (const [i, j] of this.overlap(layout, pivot, boxWing, lineWing)) {
        if (marks[i * 9 + j]?.has(cDigit)) {
          modified = true;
          sudoku.pencil[cDigit].grid[i * 9 + j] = 0;
        }
      }
    }
    for (const [[i, j], cDigit] of this.rowColumnWings(marks)) {
      if (marks[i * 9 + j]?.has(cDigit)) {
        modified = true;
        sudoku.pencil[cDigit].grid[i * 9 + j] = 0;
      }
    }
    return modified;
  }
}
