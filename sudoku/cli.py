from .determine_solver_types import determine_solver_types
from .digits import Digits
from .solve import solve
from .step_managers import Display


def main() -> None:
    sudoku = Digits(
        """
            5··8·1···
            ··8·3··7·
            ·1··4··3·
            ····9····
            49·······
            6····3··1
            ··24····3
            ·······26
            8··7···9·
        """
    )
    solvers = determine_solver_types(sudoku)

    try:
        display = Display()
        solve(sudoku, solvers, display, allow_extras=False)
        assert solvers == display.solvers
    except KeyboardInterrupt:
        pass
