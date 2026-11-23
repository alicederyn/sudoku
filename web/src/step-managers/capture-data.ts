import type { Digits } from "../digits";
import { type Penciled, placedDigits } from "../penciled";
import type { Solver, SolverType } from "../solvers";
import type { StepManager } from ".";

export class CaptureData implements StepManager {
  solvers = new Set<SolverType>();
  solution: Digits | null = null;
  unsolvable = false;

  draw(_sudoku: Penciled, solver: Solver | null): void {
    if (solver) {
      this.solvers.add(solver.type);
    }
  }

  onUnsolvable(_sudoku: Penciled): void {
    this.unsolvable = true;
  }

  onSolved(sudoku: Penciled): void {
    this.solution = placedDigits(sudoku);
  }
}
