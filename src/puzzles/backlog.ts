import { type DigOptions, generateOne, type Random } from "../generator";
import type { Digits } from "../solver/digits";
import { SOLVERS, type SolverType } from "../solver/solvers";
import { type PuzzleFile, readPuzzleFile, writePuzzleFile } from "./puzzle-file";
import { starterPuzzles } from "./starters";

/**
 * Puzzles waiting to be played, one queue for every technique in the
 * solver's ranking, each holding puzzles whose hardest technique it is.
 *
 * Puzzles come out oldest first. `refillStep` generates one puzzle and
 * files it under its grade if that queue has room, so calling it
 * repeatedly while the player solves refills every queue, each at the
 * rate its technique turns up.
 */
export class Backlog {
  private readonly queues = new Map<SolverType, Digits[]>();
  /** The most puzzles kept for any one technique. */
  readonly capacity: number;

  constructor(capacity: number, initial: ReadonlyMap<SolverType, readonly Digits[]> = new Map()) {
    if (!Number.isInteger(capacity) || capacity < 1) {
      throw new Error(`backlog capacity must be a positive integer, got ${String(capacity)}`);
    }
    this.capacity = capacity;
    for (const type of SOLVERS.keys()) {
      this.queues.set(type, [...(initial.get(type) ?? [])].slice(0, capacity));
    }
  }

  /** A backlog holding the starter puzzles that ship with the app. */
  static withStarters(capacity: number): Backlog {
    return new Backlog(capacity, starterPuzzles());
  }

  /** Restore a backlog saved with `toJSON`. */
  static fromJSON(file: PuzzleFile, capacity: number): Backlog {
    return new Backlog(capacity, readPuzzleFile(file, "saved backlog"));
  }

  toJSON(): PuzzleFile {
    return writePuzzleFile(this.queues);
  }

  /** How many puzzles are waiting whose hardest technique is `type`. */
  size(type: SolverType): number {
    return this.queue(type).length;
  }

  /** Remove and return the oldest puzzle whose hardest technique is `type`. */
  take(type: SolverType): Digits {
    const puzzle = this.queue(type).shift();
    if (puzzle === undefined) {
      throw new Error(`backlog has no puzzle needing ${type.techniqueName}`);
    }
    return puzzle;
  }

  /** Whether any technique's queue has room for another puzzle. */
  needsRefill(): boolean {
    return [...this.queues.values()].some((queue) => queue.length < this.capacity);
  }

  /**
   * Generate one puzzle and keep it if its technique's queue has room.
   * Returns the technique it was filed under, or null if that queue was full.
   */
  refillStep(random: Random, options: DigOptions): SolverType | null {
    const generated = generateOne(random, options);
    return this.offer(generated.hardest, generated.puzzle) ? generated.hardest : null;
  }

  /**
   * File a puzzle generated elsewhere (such as a worker) under its hardest
   * technique, if that queue has room. Returns whether it was kept.
   */
  offer(type: SolverType, puzzle: Digits): boolean {
    const queue = this.queue(type);
    if (queue.length >= this.capacity) {
      return false;
    }
    queue.push(puzzle);
    return true;
  }

  private queue(type: SolverType): Digits[] {
    const queue = this.queues.get(type);
    if (queue === undefined) {
      throw new Error(`${type.techniqueName} is not in the solver ranking`);
    }
    return queue;
  }
}
