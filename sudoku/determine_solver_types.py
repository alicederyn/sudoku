from .digits import Digits
from .solve import solve
from .solvers import SOLVERS, SimpleVisual, Solver
from .step_managers import CaptureSolvers


def determine_solver_types(sudoku: Digits) -> set[type[Solver]]:
    """Determine a minimum complexity set of solver types for a sudoku."""
    solvers: set[type[Solver]] = {SimpleVisual}
    while True:
        capture = CaptureSolvers()
        try:
            solve(sudoku, solvers, capture)
        except Exception as e:
            solver_names = [s.__name__ for s in solvers]
            e.add_note(f"with initial solvers: {solver_names}")
            raise e
        if capture.unsolvable or capture.solvers == solvers:
            return capture.solvers
        hardest_solver = next(
            solver
            for solver in reversed(SOLVERS)
            if solver in capture.solvers and solver not in solvers
        )
        solvers.add(hardest_solver)
