from sudoku.penciled import Penciled
from sudoku.solvers import SimpleVisual


def test_simple_visual_places_digit_when_single_location_in_row() -> None:
    p = Penciled()
    digit = 5

    # In row 0, allow digit 5 only at column 4
    for j in range(9):
        p.pencil[digit].grid[0 * 9 + j] = 1 if j == 4 else 0

    # Before solve, other digits at that cell are still allowed (default 1)
    idx = 0 * 9 + 4
    assert all(
        (d == digit and p.pencil[d].grid[idx] == 1)
        or (d != digit and p.pencil[d].grid[idx] == 1)
        for d in range(1, 10)
    )

    solver = SimpleVisual(digit)
    modified = solver.solve(p)

    assert modified is True

    # After solve, the cell should only allow 'digit'; others cleared at that index
    for d in range(1, 10):
        if d == digit:
            assert p.pencil[d].grid[idx] == 1
        else:
            assert p.pencil[d].grid[idx] == 0
