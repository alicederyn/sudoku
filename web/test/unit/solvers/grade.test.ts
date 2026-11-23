import { expect, test } from "vitest";

import {
  grade,
  IntersectionRemoval,
  NakedCandidates,
  PencilNakedSingle,
  SimpleVisual,
  VisualNakedSingle,
} from "../../../src/solvers";

test("visual grade has no pencil marks", () => {
  expect(grade(new Set([SimpleVisual, VisualNakedSingle]))).toEqual([
    "SimpleVisual",
    "NakedSingle",
  ]);
});

test("pencil naked single grades as naked single and pencil marks", () => {
  expect(grade(new Set([SimpleVisual, IntersectionRemoval, PencilNakedSingle]))).toEqual([
    "SimpleVisual",
    "IntersectionRemoval",
    "NakedSingle",
    "PencilMarks",
  ]);
});

test("both naked singles show once", () => {
  expect(grade(new Set([VisualNakedSingle, PencilNakedSingle, NakedCandidates]))).toEqual([
    "NakedSingle",
    "NakedCandidates",
    "PencilMarks",
  ]);
});
