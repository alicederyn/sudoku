from sudoku.penciled import Penciled
from sudoku.solvers import NakedCandidates


def test_naked_pair_eliminates_marks_from_other_cells_in_row() -> None:
    p = Penciled()

    # Create a Naked Pair {1,2} at row 0, columns 0 and 1
    pair_cells = [(0, 0), (0, 1)]
    for i, j in pair_cells:
        idx = i * 9 + j
        for d in range(1, 10):
            p.pencil[d].grid[idx] = 1 if d in (1, 2) else 0

    # Ensure other cells in the row 0 have 1 and 2 as candidates (so they get eliminated)
    for j in range(2, 9):
        idx = 0 * 9 + j
        p.pencil[1].grid[idx] = 1
        p.pencil[2].grid[idx] = 1

    solver = NakedCandidates(2)
    modified = solver.solve(p)

    assert modified is True

    # 1 and 2 should be removed from all other cells in the row
    for j in range(2, 9):
        idx = 0 * 9 + j
        assert p.pencil[1].grid[idx] == 0
        assert p.pencil[2].grid[idx] == 0

    # Naked pair cells remain with {1,2}
    for i, j in pair_cells:
        idx = i * 9 + j
        assert p.pencil[1].grid[idx] == 1
        assert p.pencil[2].grid[idx] == 1
