from sudoku.determine_solver_types import determine_solver_types
from sudoku.digits import Digits
from sudoku.houses import box_of, col_of, row_of
from sudoku.penciled import Penciled
from sudoku.solve import solve
from sudoku.solvers import (
    HiddenCandidates,
    IntersectionRemoval,
    NakedCandidates,
    PencilNakedSingle,
    SimpleVisual,
    Solver,
    VisualNakedSingle,
    XYWing,
)
from sudoku.step_managers import CaptureData

PENCIL_SINGLES_PUZZLE = Digits(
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


class CheckPlacements(CaptureData):
    """Checks after every step that placed digits are fully erased around."""

    def draw(self, sudoku: Penciled, solver: Solver | None) -> None:
        super().draw(sudoku, solver)
        for idx, digit in enumerate(sudoku.placed):
            if digit is None:
                continue
            assert [d for d in range(1, 10) if sudoku.pencil[d].grid[idx]] == [digit]
            row, col = divmod(idx, 9)
            for i, j in (
                *row_of(row, col, False),
                *col_of(row, col, False),
                *box_of(row, col, False),
            ):
                assert not sudoku.pencil[digit].grid[i * 9 + j], (solver, idx)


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
    run_data = CheckPlacements()

    solve(sudoku, {SimpleVisual}, run_data)

    assert XYWing in run_data.solvers
    assert str(run_data.solution) == str(solution)


def test_visual_solvers_do_not_see_cells_down_to_one_candidate() -> None:
    # r1c9 drops to the single candidate 3 by combining all nine digits'
    # marks, which needs pencil marks. Visual solvers used to treat it as
    # placed, leading to r3c7 = 8 and a full solve.
    sudoku = PENCIL_SINGLES_PUZZLE
    run_data = CaptureData()

    solve(
        sudoku,
        {SimpleVisual, IntersectionRemoval, VisualNakedSingle},
        run_data,
        allow_extras=False,
    )

    assert run_data.unsolvable


def test_pencil_naked_single_bridges_the_gap() -> None:
    run_data = CheckPlacements()

    solve(
        PENCIL_SINGLES_PUZZLE,
        {SimpleVisual, IntersectionRemoval, PencilNakedSingle},
        run_data,
        allow_extras=False,
    )

    assert str(run_data.solution) == str(
        Digits(
            """
                458971263
                192386547
                736452891
                673198452
                581247936
                924563178
                215734689
                369825714
                847619325
            """
        )
    )


def test_pencil_singles_puzzle_needs_no_harder_pencil_solver() -> None:
    solvers = determine_solver_types(PENCIL_SINGLES_PUZZLE)

    assert PencilNakedSingle in solvers
    assert not solvers & {NakedCandidates, HiddenCandidates, XYWing}


def test_xy_wing_row_column() -> None:
    # Stuck until the pivot r6c1 {2,9}, row wing r6c6 {7,9} and column
    # wing r8c1 {2,7} remove 7 from r8c6. No wing is in the pivot's box.
    sudoku = Digits(
        """
            ······326
            52·6·3···
            4······7·
            3·5···8··
            ·7·561··3
            ··1·8····
            ·9·····8·
            ···1··9·5
            ···4····1
        """
    )
    run_data = CheckPlacements()

    solve(sudoku, {SimpleVisual, IntersectionRemoval, XYWing}, run_data)

    assert run_data.solution is not None
    assert XYWing in run_data.solvers
