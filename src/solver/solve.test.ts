import { expect, test } from "vitest";

import { determineSolverTypes } from "./determine-solver-types";
import { Digits } from "./digits";
import { boxOf, colOf, rowOf } from "./houses";
import type { Penciled } from "./penciled";
import { solve } from "./solve";
import {
  grade,
  HiddenCandidates,
  IntersectionRemoval,
  NakedCandidates,
  PencilNakedSingle,
  SimpleVisual,
  type Solver,
  VisualNakedSingle,
  XYWing,
} from "./solvers";
import { CaptureData } from "./step-managers";

const PENCIL_SINGLES_PUZZLE = new Digits(`
    ··8·7····
    ······54·
    7·6··2···
    ·7·1····2
    5·····936
    ····6·1··
    ·1······9
    ····25···
    8··6····5
`);

/** Checks after every step that placed digits are fully erased around. */
class CheckPlacements extends CaptureData {
  override draw(sudoku: Penciled, solver: Solver | null): void {
    super.draw(sudoku, solver);
    sudoku.placed.forEach((digit, idx) => {
      if (digit === null) {
        return;
      }
      expect(sudoku.candidates(idx)).toEqual([digit]);
      const row = Math.floor(idx / 9);
      const col = idx % 9;
      for (const [i, j] of [
        ...rowOf(row, col, false),
        ...colOf(row, col, false),
        ...boxOf(row, col, false),
      ]) {
        expect(sudoku.pencil[digit].grid[i * 9 + j], `${String(solver)} at ${String(idx)}`).toBe(0);
      }
    });
  }
}

test("xy wing", () => {
  const sudoku = new Digits(`
      5··8·1···
      ··8·3··7·
      ·1··4··3·
      ····9····
      49·······
      6····3··1
      ··24····3
      ·······26
      8··7···9·
  `);
  const solution = new Digits(`
      543871269
      268935174
      719246538
      325194687
      491687352
      687523941
      952468713
      174359826
      836712495
  `);
  const runData = new CheckPlacements();

  solve(sudoku, new Set([SimpleVisual]), runData);

  expect(runData.solvers.has(XYWing)).toBe(true);
  expect(String(runData.solution)).toBe(String(solution));
});

test("visual solvers do not see cells down to one candidate", () => {
  // r1c9 drops to the single candidate 3 by combining all nine digits'
  // marks, which needs pencil marks. Visual solvers used to treat it as
  // placed, leading to r3c7 = 8 and a full solve.
  const runData = new CaptureData();

  solve(
    PENCIL_SINGLES_PUZZLE,
    new Set([SimpleVisual, IntersectionRemoval, VisualNakedSingle]),
    runData,
    {
      allowExtras: false,
    },
  );

  expect(runData.unsolvable).toBe(true);
});

test("pencil naked single bridges the gap", () => {
  const runData = new CheckPlacements();

  solve(
    PENCIL_SINGLES_PUZZLE,
    new Set([SimpleVisual, IntersectionRemoval, PencilNakedSingle]),
    runData,
    {
      allowExtras: false,
    },
  );

  expect(String(runData.solution)).toBe(
    String(
      new Digits(`
          458971263
          192386547
          736452891
          673198452
          581247936
          924563178
          215734689
          369825714
          847619325
      `),
    ),
  );
});

test("pencil singles puzzle needs no harder pencil solver", () => {
  const solvers = determineSolverTypes(PENCIL_SINGLES_PUZZLE);

  expect(solvers.has(PencilNakedSingle)).toBe(true);
  for (const harder of [NakedCandidates, HiddenCandidates, XYWing]) {
    expect(solvers.has(harder)).toBe(false);
  }
});

test("grade drops a solver that stops helping once a harder one is active", () => {
  // Grading adds XYWing, then PencilNakedSingle, then IntersectionRemoval.
  // With IntersectionRemoval active the solve no longer needs
  // PencilNakedSingle, so it uses fewer solvers than were active.
  const sudoku = new Digits(`
      ·3·6·····
      ·····4·9·
      ··53·12··
      64·1·····
      ··9···1··
      ·7······8
      ··8··6···
      2·······3
      7·····546
  `);

  expect(grade(determineSolverTypes(sudoku))).toEqual([
    "SimpleVisual",
    "IntersectionRemoval",
    "XYWing",
    "PencilMarks",
  ]);
});

test("xy wing row column", () => {
  // Stuck until the pivot r6c1 {2,9}, row wing r6c6 {7,9} and column
  // wing r8c1 {2,7} remove 7 from r8c6. No wing is in the pivot's box.
  const sudoku = new Digits(`
      ······326
      52·6·3···
      4······7·
      3·5···8··
      ·7·561··3
      ··1·8····
      ·9·····8·
      ···1··9·5
      ···4····1
  `);
  const runData = new CheckPlacements();

  solve(sudoku, new Set([SimpleVisual, IntersectionRemoval, XYWing]), runData);

  expect(runData.solution).not.toBeNull();
  expect(runData.solvers.has(XYWing)).toBe(true);
});

test("grading a sudoku no solver finishes throws", () => {
  // Two solutions: the 1s and 2s in the top-left corners can swap.
  const sudoku = new Digits(`
      ··3456789
      456789123
      789123456
      ··4365897
      365897214
      897214365
      531642978
      642978531
      978531642
  `);

  expect(() => determineSolverTypes(sudoku)).toThrow(/no solver finishes this sudoku/);
});
