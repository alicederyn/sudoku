from .digits import Digits
from .penciled import Penciled
from .solvers import SOLVERS, PencilNakedSingle, SimpleVisual, Solver
from .step_managers import StepManager


def with_pencil_singles(types: set[type[Solver]]) -> set[type[Solver]]:
    """Anyone keeping pencil marks also spots cells down to one candidate."""
    if any(type_.needs_pencil for type_ in types):
        return types | {PencilNakedSingle}
    return types


def solve_with(
    sudoku: Penciled, solvers: list[Solver], visualizer: StepManager
) -> None:
    modified = True
    while modified:
        modified = False
        for solver in solvers:
            if modified and not isinstance(solver, SimpleVisual):
                continue
            if solver.solve(sudoku):
                visualizer.draw(sudoku, solver)
                modified = True


def try_more_solvers(
    sudoku: Penciled, inactive: list[type[Solver]], visualizer: StepManager
) -> set[type[Solver]]:
    """Find the easiest inactive solver type that makes progress, if any."""
    for type_ in inactive:
        for solver in SOLVERS[type_]:
            if solver.solve(sudoku):
                visualizer.draw(sudoku, solver)
                return with_pencil_singles({type_})
    return set()


def solve(
    original_sudoku: Digits,
    initially_active: set[type[Solver]],
    visualizer: StepManager,
    *,
    allow_extras: bool = True,
) -> None:
    sudoku = Penciled(original_sudoku)

    visualizer.draw(sudoku, None)

    active = with_pencil_singles(set(initially_active))

    while True:
        solve_with(
            sudoku,
            [
                solver
                for type_ in SOLVERS
                if type_ in active
                for solver in SOLVERS[type_]
            ],
            visualizer,
        )

        if sudoku.solved:
            visualizer.on_solved(sudoku)
            break

        inactive = [type_ for type_ in SOLVERS if type_ not in active]
        if allow_extras and (
            next_active := try_more_solvers(sudoku, inactive, visualizer)
        ):
            active |= next_active
        else:
            visualizer.on_unsolvable(sudoku)
            break
