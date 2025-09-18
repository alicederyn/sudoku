from sudoku.penciled import Penciled
from sudoku.solvers import SimpleVisual


def test_simple_visual_mask_clean_progress() -> None:
    p = Penciled()
    digit = 4

    # Create a box (top-left) where only one cell can contain digit 4
    # Set digit=4 candidates to 0 everywhere in the box except position (0,0)
    for i in range(3):
        for j in range(3):
            p.pencil[digit].grid[i * 9 + j] = 1 if (i, j) == (0, 0) else 0

    solver = SimpleVisual(digit)
    modified = solver.solve(p)

    assert modified is True

    # The unique position (0,0) should force other digits off that cell
    idx = 0
    for d in range(1, 10):
        if d == digit:
            assert p.pencil[d].grid[idx] == 1
        else:
            assert p.pencil[d].grid[idx] == 0
