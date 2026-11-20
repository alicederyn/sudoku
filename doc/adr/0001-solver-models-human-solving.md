# ADR-001: Solver models human solving

2026-11-20

**Status:** Accepted

## Decision

The solver models a person solving by hand. Each technique may only make deductions a person could make with the means that technique assumes, and every deduction is credited to the technique that made it.

Techniques fall into two tiers, set by what a person has to hold in mind:

- **Visual:** one digit at a time, plus the digits already written in the grid.
- **Pencil marks:** candidates written in each cell, so several digits can be weighed together for a cell or a house.

**The boundary:** seeing that a cell has only one candidate left means weighing all nine digits for that cell, so it is a pencil-level deduction.

## Context

The point of the project is to grade a puzzle by the techniques it needs, and later to generate puzzles that need a given technique. Finding the solution is the easy part. A grade means something only if each tier is exactly as strong as a person working that way.

Without a stated rule, nobody can say whether a given deduction is legitimate. A review found the code quietly making pencil-mark deductions while only visual techniques were switched on, which made some puzzles look easier than they are.

## Alternatives considered

- **Solve by search, don't grade.** Simplest and always correct, but says nothing about difficulty. Rejected: grading is the goal.
- **Grade by search effort** (backtracking steps or time). Easy to measure, but doesn't match how people experience difficulty.
- **One tier, assume pencil marks throughout.** Simpler to implement, but loses the distinction that matters most to people who solve without pencil marks.

## Consequences

- Behaviour is a bug if it lets a technique deduce more than a person in its tier could, makes a deduction no technique is credited for, or misses a deduction its technique covers.
- The solver must tell a digit written in the grid apart from a cell that has only one candidate left. A visual solver can see the first but not the second.
- Uncredited bookkeeping is allowed only when it tells a person nothing new for their tier.
- Every new technique declares its tier and its place in the difficulty order.

## Confidence and when to revisit

Confident in the principle; less sure the two-tier boundary is the right granularity. Revisit if:

- grades disagree with how hard people find the puzzles,
- harder techniques (chains, fish) need finer tiers, or
- the puzzle generator needs a different measure of difficulty.
