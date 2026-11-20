from sudoku.digits import Digits
from sudoku.solve import solve
from sudoku.solvers import IntersectionRemoval, NakedSingle, SimpleVisual, XYWing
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


def test_visual_solvers_do_not_see_cells_down_to_one_candidate() -> None:
    # r1c9 drops to the single candidate 3 by combining all nine digits'
    # marks, which needs pencil marks. Visual solvers used to treat it as
    # placed, leading to r3c7 = 8 and a full solve.
    sudoku = Digits(
        """
            ··8·7····
            ······54·
            7·6··2···
            ·7·1····2
            5·····936
            ····6·1··
            ·1······9
            ····25···
            8··6····5
        """
    )
    run_data = CaptureData()

    solve(
        sudoku,
        {SimpleVisual, IntersectionRemoval, NakedSingle},
        run_data,
        allow_extras=False,
    )

    assert run_data.unsolvable
