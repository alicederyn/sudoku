// Generates puzzles forever, posting each with the name of its hardest
// technique. The page terminates the worker once every backlog is full.
import { generateOne, puzzleRows } from "../generator";

export interface GeneratedMessage {
  technique: string;
  rows: string[];
}

export interface WorkerFailure {
  error: string;
}

try {
  for (;;) {
    const generated = generateOne(Math.random, { symmetric: true });
    const message: GeneratedMessage = {
      technique: generated.hardest.techniqueName,
      rows: puzzleRows(generated.puzzle),
    };
    self.postMessage(message);
  }
} catch (error) {
  const failure: WorkerFailure = {
    error:
      error instanceof Error ? (error.stack ?? `${error.name}: ${error.message}`) : String(error),
  };
  self.postMessage(failure);
}
