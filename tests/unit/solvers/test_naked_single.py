from sudoku.penciled import Penciled
from sudoku.solvers import NakedSingle


def test_naked_single_fills_unique_cell_and_clears_conflicts() -> None:
    # Construct a row where peers are already singletons so the target becomes a naked single by deduction.
    p = Penciled()

    row = 4
    col = 4
    idx = row * 9 + col

    # Ensure all cells start as all candidates allowed
    for d in range(1, 10):
        p.pencil[d].grid = [1] * 81

    # Make eight cells in the same row singletons with digits 1..8 (excluding 9)
    assigned = 1
    for j in range(9):
        if j == col:
            continue
        cell_idx = row * 9 + j
        # Assign a distinct digit from 1..8
        digit = assigned
        assigned += 1
        for d in range(1, 10):
            p.pencil[d].grid[cell_idx] = 1 if d == digit else 0

    # Target cell should still have multiple candidates in pencils (not a singleton yet)
    assert sum(p.pencil[d].grid[idx] for d in range(1, 10)) == 9

    solver = NakedSingle()
    modified = solver.solve(p)

    assert modified is True

    # After solve, target cell should be set to 9 (the only remaining digit in the row)
    for d in range(1, 10):
        if d == 9:
            assert p.pencil[d].grid[idx] == 1
        else:
            assert p.pencil[d].grid[idx] == 0

    # And conflicts cleared for digit 9 in its row/col/box
    # Row cleared
    for j in range(9):
        if j == col:
            continue
        assert p.pencil[9].grid[row * 9 + j] == 0

    # Column cleared
    for i in range(9):
        if i == row:
            continue
        assert p.pencil[9].grid[i * 9 + col] == 0

    # Box cleared
    box_row = (row // 3) * 3
    box_col = (col // 3) * 3
    for i in range(box_row, box_row + 3):
        for j in range(box_col, box_col + 3):
            if i == row and j == col:
                continue
            assert p.pencil[9].grid[i * 9 + j] == 0
