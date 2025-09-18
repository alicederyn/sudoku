from sudoku.digits import Digits
from sudoku.solve import solve
from sudoku.solvers import SimpleVisual, XYWing
from sudoku.step_managers import CaptureData


def test_xy_wing() -> None:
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
    solution = Digits(
        """
            543871269
            268935174
            719246538
            325194687
            491687352
            687523941
            952468713
            174359826
            836712495
        """
    )
    run_data = CaptureData()

    solve(sudoku, {SimpleVisual}, run_data)

    assert XYWing in run_data.solvers
    assert str(run_data.solution) == str(solution)
