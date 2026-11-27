// Regenerate src/puzzles/starters.json: a few symmetric puzzles for each
// technique, from a fixed seed so the output is reproducible. Rerun it
// whenever the solver ranking changes: `npm run generate:starters`.
import { writeFileSync } from "node:fs";
import { resolve } from "node:path";

import { generate, puzzleRows, seededRandom } from "../src/generator";
import { SOLVERS } from "../src/solver/solvers";

const SEED = 1;
const PER_TECHNIQUE = 3;
const MAX_ATTEMPTS = 100_000;

const random = seededRandom(SEED);
const file: Record<string, string[][]> = {};
for (const type of SOLVERS.keys()) {
  const start = performance.now();
  file[type.techniqueName] = Array.from({ length: PER_TECHNIQUE }, () =>
    puzzleRows(generate(type, random, { symmetric: true, maxAttempts: MAX_ATTEMPTS }).puzzle),
  );
  const seconds = ((performance.now() - start) / 1000).toFixed(1);
  console.log(`${type.techniqueName}: ${String(PER_TECHNIQUE)} puzzles in ${seconds}s`);
}
const out = resolve(process.argv[2] ?? "src/puzzles/starters.json");
writeFileSync(out, JSON.stringify(file, null, 2) + "\n");
console.log(`wrote ${out}`);
