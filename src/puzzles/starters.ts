import { fromPuzzleRows } from "../generator";
import type { Digits } from "../solver/digits";
import { SOLVERS, type SolverType } from "../solver/solvers";
import starters from "./starters.json";

/**
 * The starter puzzles, keyed by the name of the hardest technique each needs.
 * Each puzzle is nine rows, with "·" for an empty cell.
 */
export type StarterFile = Record<string, string[][]>;

/** Read the starter puzzles, by the solver type each needs at its hardest. */
export function starterPuzzles(): Map<SolverType, Digits[]> {
  const file: StarterFile = starters;
  const byName = new Map([...SOLVERS.keys()].map((type) => [type.techniqueName, type]));
  const result = new Map<SolverType, Digits[]>();
  for (const [name, puzzles] of Object.entries(file)) {
    const type = byName.get(name);
    if (type === undefined) {
      throw new Error(`starters.json lists unknown technique ${JSON.stringify(name)}`);
    }
    result.set(type, puzzles.map(fromPuzzleRows));
  }
  return result;
}
