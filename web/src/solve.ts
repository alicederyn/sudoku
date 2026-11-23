import type { Digits } from "./digits";
import { Penciled } from "./penciled";
import { PencilNakedSingle, SimpleVisual, type Solver, SOLVERS, type SolverType } from "./solvers";
import type { StepManager } from "./step-managers";

/** Anyone keeping pencil marks also spots cells down to one candidate. */
export function withPencilSingles(types: ReadonlySet<SolverType>): Set<SolverType> {
  const result = new Set(types);
  if ([...types].some((type) => type.needsPencil)) {
    result.add(PencilNakedSingle);
  }
  return result;
}

export function solveWith(
  sudoku: Penciled,
  solvers: readonly Solver[],
  visualizer: StepManager,
): void {
  let modified = true;
  while (modified) {
    modified = false;
    for (const solver of solvers) {
      if (modified && solver.type !== SimpleVisual) {
        continue;
      }
      if (solver.solve(sudoku)) {
        visualizer.draw(sudoku, solver);
        modified = true;
      }
    }
  }
}

/** Find the easiest inactive solver type that makes progress, if any. */
export function tryMoreSolvers(
  sudoku: Penciled,
  inactive: readonly SolverType[],
  visualizer: StepManager,
): Set<SolverType> {
  for (const type of inactive) {
    for (const solver of SOLVERS.get(type) ?? []) {
      if (solver.solve(sudoku)) {
        visualizer.draw(sudoku, solver);
        return withPencilSingles(new Set([type]));
      }
    }
  }
  return new Set();
}

export function solve(
  originalSudoku: Digits,
  initiallyActive: ReadonlySet<SolverType>,
  visualizer: StepManager,
  { allowExtras = true }: { allowExtras?: boolean } = {},
): void {
  const sudoku = new Penciled(originalSudoku);

  visualizer.draw(sudoku, null);

  const active = withPencilSingles(initiallyActive);

  while (true) {
    solveWith(
      sudoku,
      [...SOLVERS].filter(([type]) => active.has(type)).flatMap(([, solvers]) => solvers),
      visualizer,
    );

    if (sudoku.solved) {
      visualizer.onSolved(sudoku);
      break;
    }

    const inactive = [...SOLVERS.keys()].filter((type) => !active.has(type));
    const nextActive = allowExtras
      ? tryMoreSolvers(sudoku, inactive, visualizer)
      : new Set<SolverType>();
    if (nextActive.size > 0) {
      for (const type of nextActive) {
        active.add(type);
      }
    } else {
      visualizer.onUnsolvable(sudoku);
      break;
    }
  }
}
