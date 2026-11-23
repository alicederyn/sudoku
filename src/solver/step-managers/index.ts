import type { Penciled } from "../penciled";
import type { Solver } from "../solvers";

export interface StepManager {
  draw(sudoku: Penciled, solver: Solver | null): void;
  onUnsolvable(sudoku: Penciled): void;
  onSolved(sudoku: Penciled): void;
}

export { CaptureData } from "./capture-data";
