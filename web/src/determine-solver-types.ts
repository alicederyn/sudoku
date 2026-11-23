import type { Digits } from "./digits";
import { solve } from "./solve";
import { SimpleVisual, SOLVERS, type SolverType } from "./solvers";
import { CaptureData } from "./step-managers";
import { setsEqual } from "./util";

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
    if (capture.unsolvable || setsEqual(capture.solvers, solvers)) {
      return capture.solvers;
    }
    const hardestSolver = [...SOLVERS.keys()]
      .reverse()
      .find((solver) => capture.solvers.has(solver) && !solvers.has(solver));
    if (hardestSolver === undefined) {
      throw new Error(
        `solvers used [${[...capture.solvers].map((s) => s.techniqueName).join(", ")}] add none to the initial [${[...solvers].map((s) => s.techniqueName).join(", ")}], yet the sets differ`,
      );
    }
    solvers.add(hardestSolver);
  }
}
