import type { Digits } from "../solver/digits";
import type { SolverType } from "../solver/solvers";
import { type PuzzleFile, readPuzzleFile } from "./puzzle-file";
import starters from "./starters.json";

/** Read the starter puzzles, by the solver type each needs at its hardest. */
export function starterPuzzles(): Map<SolverType, Digits[]> {
  const file: PuzzleFile = starters;
  return readPuzzleFile(file, "starters.json");
}
