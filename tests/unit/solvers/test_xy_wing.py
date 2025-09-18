from sudoku.penciled import Penciled
from sudoku.solvers import XYWing


def test_xy_wing_eliminates_candidate_in_overlap() -> None:
    p = Penciled()

    # Define pivot at (0,0) with {1,2}
    pivot = (0, 0)
    idx = pivot[0] * 9 + pivot[1]
    for d in range(1, 10):
        p.pencil[d].grid[idx] = 1 if d in (1, 2) else 0

    # Wing in same box at (1,1) with {2,3}
    wing_box = (1, 1)
    idx2 = wing_box[0] * 9 + wing_box[1]
    for d in range(1, 10):
        p.pencil[d].grid[idx2] = 1 if d in (2, 3) else 0

    # Other wing in same row (not in box) at (0,4) with {1,3}
    wing_row = (0, 4)
    idx3 = wing_row[0] * 9 + wing_row[1]
    for d in range(1, 10):
        p.pencil[d].grid[idx3] = 1 if d in (1, 3) else 0

    # According to overlap logic for type='row', c_digit = 3 should be removed from:
    # (0,1), (0,2) and (1,3), (1,4), (1,5) if present.
    overlap_cells = [(0, 1), (0, 2), (1, 3), (1, 4), (1, 5)]
    for i, j in overlap_cells:
        p.pencil[3].grid[i * 9 + j] = 1

    solver = XYWing()
    modified = solver.solve(p)

    assert modified is True

    for i, j in overlap_cells:
        assert p.pencil[3].grid[i * 9 + j] == 0

    # Ensure the wings/pivot keep their marks
    assert p.pencil[3].grid[idx2] == 1
    assert p.pencil[3].grid[idx3] == 1
