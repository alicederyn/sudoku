import { fromPuzzleRows, puzzleRows } from "../generator";
import type { Digits } from "../solver/digits";
import { SOLVERS, type SolverType } from "../solver/solvers";

/**
 * Puzzles keyed by the name of the hardest technique each needs.
 * Each puzzle is nine rows, with "·" for an empty cell.
 */
export type PuzzleFile = Record<string, string[][]>;

/** Read a puzzle file, by the solver type each puzzle needs at its hardest. */
export function readPuzzleFile(file: PuzzleFile, source: string): Map<SolverType, Digits[]> {
  const byName = new Map([...SOLVERS.keys()].map((type) => [type.techniqueName, type]));
  const result = new Map<SolverType, Digits[]>();
  for (const [name, puzzles] of Object.entries(file)) {
    const type = byName.get(name);
    if (type === undefined) {
      throw new Error(`${source} lists unknown technique ${JSON.stringify(name)}`);
    }
    result.set(type, puzzles.map(fromPuzzleRows));
  }
  return result;
}

/** Write puzzles, by the solver type each needs at its hardest, as a puzzle file. */
export function writePuzzleFile(puzzles: ReadonlyMap<SolverType, readonly Digits[]>): PuzzleFile {
  const file: PuzzleFile = {};
  for (const [type, list] of puzzles) {
    file[type.techniqueName] = list.map(puzzleRows);
  }
  return file;
}
