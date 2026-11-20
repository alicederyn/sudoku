from sudoku.penciled import Penciled
from sudoku.solvers import PencilNakedSingle, VisualNakedSingle


def test_naked_single_fills_unique_cell_and_clears_conflicts() -> None:
    # Construct a row where peers are already singletons so the target becomes a naked single by deduction.
    p = Penciled()

    row = 4
    col = 4
    idx = row * 9 + col

    # Ensure all cells start as all candidates allowed
    for d in range(1, 10):
        p.pencil[d].grid = [1] * 81

    # Place digits 1..8 in the other eight cells of the row
    assigned = 1
    for j in range(9):
        if j == col:
            continue
        cell_idx = row * 9 + j
        # Assign a distinct digit from 1..8
        digit = assigned
        assigned += 1
        p.place(cell_idx, digit)

    # Placing erased 1..8 from the target, leaving only 9 in its marks
    assert p.placed[idx] is None

    solver = VisualNakedSingle()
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


def test_naked_single_ignores_cells_not_yet_placed() -> None:
    # Peers whose marks are down to one digit are not placed: seeing that
    # needs pencil marks, so VisualNakedSingle must not use them.
    p = Penciled()
    row = 4
    for j, digit in enumerate(range(1, 9)):
        for d in range(1, 10):
            p.pencil[d].grid[row * 9 + j] = 1 if d == digit else 0

    assert VisualNakedSingle().solve(p) is False
    assert p.placed[row * 9 + 8] is None


def test_pencil_naked_single_places_cell_down_to_one_candidate() -> None:
    p = Penciled()
    idx = 4 * 9 + 4
    for d in range(1, 10):
        p.pencil[d].grid[idx] = 1 if d == 7 else 0

    assert PencilNakedSingle().solve(p) is True

    assert p.placed[idx] == 7
    for peer in (4 * 9 + 0, 0 * 9 + 4, 3 * 9 + 3):  # row, column, box
        assert p.pencil[7].grid[peer] == 0


def test_pencil_naked_single_needs_pencil_marks() -> None:
    assert PencilNakedSingle.needs_pencil
    assert not VisualNakedSingle.needs_pencil
