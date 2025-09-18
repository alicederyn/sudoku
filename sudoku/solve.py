from .digits import Digits
from .penciled import Penciled
from .solvers import SOLVERS, SimpleVisual, Solver
from .step_managers import StepManager


def erase_conflicting_marks(sudoku: Penciled) -> None:
    """Activated after each move once pencil marks have been made.

    Eliminates any contradictory pencil marks every time a new cell
    is determined for sure. This avoids bugs in the more complex
    solvers.
    """
    for i in range(9):
        for j in range(9):
            possible: set[int] = {
                digit for digit in range(1, 10) if sudoku.pencil[digit].grid[i * 9 + j]
            }
            if len(possible) == 1:
                (digit,) = possible
                sudoku.pencil[digit].clear_around(i, j)


def solve_with(
    sudoku: Penciled, solvers: list[Solver], visualizer: StepManager
) -> None:
    using_pencil = any(solver.needs_pencil for solver in solvers)
    modified = True
    while modified:
        modified = False
        for solver in solvers:
            if modified and not isinstance(solver, SimpleVisual):
                continue
            if solver.solve(sudoku):
                if using_pencil:
                    erase_conflicting_marks(sudoku)
                visualizer.draw(sudoku, solver)
                modified = True


def try_more_solvers(
    sudoku: Penciled, solvers: list[list[Solver]], visualizer: StepManager
) -> list[Solver]:
    for idx, more_solvers in enumerate(solvers):
        for solver in more_solvers:
            if solver.needs_pencil:
                erase_conflicting_marks(sudoku)  # Activating pencil marks!
            if solver.solve(sudoku):
                if solver.needs_pencil:
                    erase_conflicting_marks(sudoku)
                visualizer.draw(sudoku, solver)
                solvers.pop(idx)
                return more_solvers
    return []


def solve(
    original_sudoku: Digits,
    initially_active: set[type[Solver]],
    visualizer: StepManager,
    *,
    allow_extras: bool = True,
) -> None:
    sudoku = Penciled(original_sudoku)

    visualizer.draw(sudoku, None)

    active_solvers = [solver for type_ in initially_active for solver in SOLVERS[type_]]
    solvers = [
        solvers for type_, solvers in SOLVERS.items() if type_ not in initially_active
    ]

    while True:
        solve_with(sudoku, active_solvers, visualizer)

        if sum(sum(mask.grid) for mask in sudoku.pencil.values()) == 81:
            visualizer.on_solved(sudoku)
            break

        if allow_extras and (
            next_active_solvers := try_more_solvers(sudoku, solvers, visualizer)
        ):
            active_solvers.extend(next_active_solvers)
        else:
            visualizer.on_unsolvable(sudoku)
            break
