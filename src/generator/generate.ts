import { determineSolverTypes } from "../solver/determine-solver-types";
import type { Digits } from "../solver/digits";
import { hardest, type SolverType } from "../solver/solvers";
import { dig, type DigOptions } from "./dig";
import { fillGrid } from "./fill-grid";
import type { Random } from "./random";

export interface Generated {
  readonly puzzle: Digits;
  readonly solution: Digits;
  /** The hardest technique the puzzle needs. */
  readonly hardest: SolverType;
}

/** Generate one puzzle and grade it by the hardest technique it needs. */
export function generateOne(random: Random, options: DigOptions): Generated {
  const solution = fillGrid(random);
  const puzzle = dig(solution, random, options);
  return { puzzle, solution, hardest: hardest(determineSolverTypes(puzzle)) };
}

/**
 * Generate puzzles until one's hardest technique is `target`.
 *
 * Throws after `maxAttempts` misses, so a technique that never turns up
 * fails loudly instead of looping forever.
 */
export function generate(
  target: SolverType,
  random: Random,
  options: DigOptions & { readonly maxAttempts: number },
): Generated {
  for (let attempt = 0; attempt < options.maxAttempts; attempt++) {
    const generated = generateOne(random, options);
    if (generated.hardest === target) {
      return generated;
    }
  }
  throw new Error(
    `no puzzle needing ${target.techniqueName} in ${String(options.maxAttempts)} attempts`,
  );
}
