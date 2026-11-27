import { DIGITS } from "../digits";
import { HiddenCandidates } from "./hidden-candidates";
import { IntersectionRemoval } from "./intersection-removal";
import { NakedCandidates } from "./naked-candidates";
import { PencilNakedSingle, VisualNakedSingle } from "./naked-single";
import { SimpleVisual } from "./simple-visual";
import type { Solver, SolverType } from "./solver";
import { XYWing } from "./xy-wing";

export type { Solver, SolverType } from "./solver";
export {
  HiddenCandidates,
  IntersectionRemoval,
  NakedCandidates,
  PencilNakedSingle,
  SimpleVisual,
  VisualNakedSingle,
  XYWing,
};

/** Every solver type, easiest first, with the solvers that implement it. */
export const SOLVERS: ReadonlyMap<SolverType, readonly Solver[]> = new Map<
  SolverType,
  readonly Solver[]
>([
  [SimpleVisual, DIGITS.map((d) => new SimpleVisual(d))],
  [IntersectionRemoval, DIGITS.map((d) => new IntersectionRemoval(d))],
  [VisualNakedSingle, [new VisualNakedSingle()]],
  [PencilNakedSingle, [new PencilNakedSingle()]],
  [NakedCandidates, [2, 3, 4].map((count) => new NakedCandidates(count))],
  [HiddenCandidates, [2, 3, 4].map((count) => new HiddenCandidates(count))],
  [XYWing, [new XYWing()]],
]);

/**
 * Name the techniques a set of solver types represents, easiest first.
 *
 * The two naked singles differ only in tier, so both show as NakedSingle,
 * and PencilMarks is added if any solver needs pencil marks. This is for
 * people to read: it can't be turned back into solver types.
 */
export function grade(types: ReadonlySet<SolverType>): string[] {
  const names: string[] = [];
  for (const type of SOLVERS.keys()) {
    if (!types.has(type)) {
      continue;
    }
    const name =
      type === VisualNakedSingle || type === PencilNakedSingle ? "NakedSingle" : type.techniqueName;
    if (!names.includes(name)) {
      names.push(name);
    }
  }
  if ([...types].some((type) => type.needsPencil)) {
    names.push("PencilMarks");
  }
  return names;
}

/** The hardest of a set of solver types, by their place in SOLVERS. */
export function hardest(types: ReadonlySet<SolverType>): SolverType {
  const result = [...SOLVERS.keys()].reverse().find((type) => types.has(type));
  if (result === undefined) {
    const names = [...types].map((type) => type.techniqueName);
    throw new Error(`no ranked solver type among [${names.join(", ")}]`);
  }
  return result;
}
