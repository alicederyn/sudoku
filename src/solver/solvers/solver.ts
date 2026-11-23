import type { Penciled } from "../penciled";

/** A kind of solver: one technique, implemented by one class. */
export interface SolverType {
  /** The class's name, kept as data so minified builds still report it. */
  readonly techniqueName: string;
  readonly needsPencil: boolean;
}

export interface Solver {
  readonly type: SolverType;
  /** Make every deduction this solver can, and return whether anything changed. */
  solve(sudoku: Penciled): boolean;
  toString(): string;
}
