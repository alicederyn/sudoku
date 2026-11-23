import type { Digits } from "./digits";
import { solve } from "./solve";
import { SimpleVisual, SOLVERS, type SolverType } from "./solvers";
import { CaptureData } from "./step-managers";

/** Determine a minimum complexity set of solver types for a sudoku. */
export function determineSolverTypes(sudoku: Digits): Set<SolverType> {
  const solvers = new Set<SolverType>([SimpleVisual]);
  while (true) {
    const capture = new CaptureData();
    try {
      solve(sudoku, solvers, capture);
    } catch (e) {
      const solverNames = [...solvers].map((s) => s.techniqueName);
      throw new Error(`solving failed with initial solvers: [${solverNames.join(", ")}]`, {
        cause: e,
      });
    }
    const hardestSolver = [...SOLVERS.keys()]
      .reverse()
      .find((solver) => capture.solvers.has(solver) && !solvers.has(solver));
    // Return once the solve needed nothing new. It may have used fewer
    // solvers than were active: a solver added earlier can stop helping once
    // a harder one is active. Solving again from just the ones used repeats
    // the same steps, since the rest never made progress.
    if (capture.unsolvable || hardestSolver === undefined) {
      return capture.solvers;
    }
    solvers.add(hardestSolver);
  }
}
