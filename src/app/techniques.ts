import {
  HiddenCandidates,
  IntersectionRemoval,
  NakedCandidates,
  PencilNakedSingle,
  SimpleVisual,
  SOLVERS,
  type SolverType,
  VisualNakedSingle,
  XYWing,
} from "../solver/solvers";

/** The name the player sees for each technique on the landing page. */
const LABELS = new Map<SolverType, string>([
  [SimpleVisual, "Simple visual"],
  [IntersectionRemoval, "Intersection removal"],
  [VisualNakedSingle, "Naked single"],
  // Anyone keeping pencil marks spots cells down to one candidate, so this is the entry point to the tier.
  [PencilNakedSingle, "Pencil marks"],
  [NakedCandidates, "Naked pairs, triples & quads"],
  [HiddenCandidates, "Hidden pairs, triples & quads"],
  [XYWing, "XY-wing"],
]);

export function techniqueLabel(type: SolverType): string {
  const label = LABELS.get(type);
  if (label === undefined) {
    throw new Error(`no label for technique ${type.techniqueName}`);
  }
  return label;
}

export interface Tier {
  readonly heading: string;
  readonly techniques: readonly SolverType[];
}

/** The solver ranking split into its two tiers, each easiest first. */
export function tiers(): Tier[] {
  const ranked = [...SOLVERS.keys()];
  return [
    { heading: "Visual", techniques: ranked.filter((type) => !type.needsPencil) },
    { heading: "Pencil marks", techniques: ranked.filter((type) => type.needsPencil) },
  ];
}

export function techniqueByName(name: string): SolverType {
  const type = [...SOLVERS.keys()].find((t) => t.techniqueName === name);
  if (type === undefined) {
    throw new Error(`unknown technique ${JSON.stringify(name)}`);
  }
  return type;
}
