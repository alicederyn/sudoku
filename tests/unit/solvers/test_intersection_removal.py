from sudoku.penciled import Penciled
from sudoku.solvers import IntersectionRemoval


def test_intersection_removal_eliminates_in_row_outside_box() -> None:
    p = Penciled()
    digit = 3

    # Consider box (0,0) and row 0. For the pair (box_only, line_only),
    # box_only are indices in rows 1..2, cols 0..2 (6 cells),
    # line_only are row 0, cols 3..8 (6 cells).

    # Make box_only all 0 (no candidates for the digit)
    for i in (1, 2):
        for j in (0, 1, 2):
            p.pencil[digit].grid[i * 9 + j] = 0

    # Ensure line_only have the digit as candidate (will be eliminated)
    for j in range(3, 9):
        p.pencil[digit].grid[0 * 9 + j] = 1

    solver = IntersectionRemoval(digit)
    modified = solver.solve(p)

    assert modified is True

    # Candidates for 'digit' in row 0, cols 3..8 should be removed
    for j in range(3, 9):
        assert p.pencil[digit].grid[0 * 9 + j] == 0

    # A non-overlapping cell should remain a candidate (e.g., row 3, col 3)
    assert p.pencil[digit].grid[3 * 9 + 3] == 1
