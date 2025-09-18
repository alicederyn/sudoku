from sudoku.penciled import Penciled
from sudoku.solvers import HiddenCandidates


def test_hidden_pair_restricts_two_cells_in_row() -> None:
    p = Penciled()

    # We'll work on row 0. We'll craft 6 pencil cells (> 2*count) to satisfy the algorithm's precondition.
    # Target hidden pair digits: 7 and 8 should remain only in columns 0 and 1 after elimination.

    # Initialize target cells (0,0) and (0,1) with marks including 7,8 and also 1..4 (to be removed)
    for j in (0, 1):
        idx = 0 * 9 + j
        for d in range(1, 10):
            p.pencil[d].grid[idx] = 1 if d in (1, 2, 3, 4, 7, 8) else 0

    # Create four more pencil cells (0,2..5) whose union of marks is exactly {1,2,3,4}
    patterns = {
        2: (1, 2),
        3: (2, 3),
        4: (3, 4),
        5: (4, 1),
    }
    for j, duo in patterns.items():
        idx = 0 * 9 + j
        for d in range(1, 10):
            p.pencil[d].grid[idx] = 1 if d in duo else 0

    # Ensure remaining row cells (0,6..8) are singletons so they are excluded from pencil_cells
    for j in (6, 7, 8):
        idx = 0 * 9 + j
        for d in range(1, 10):
            p.pencil[d].grid[idx] = 1 if d == 9 else 0

    solver = HiddenCandidates(2)
    modified = solver.solve(p)

    assert modified is True

    # Digits {1,2,3,4} should be removed from the two target cells, leaving only {7,8}
    for j in (0, 1):
        idx = 0 * 9 + j
        for d in (1, 2, 3, 4):
            assert p.pencil[d].grid[idx] == 0
        assert p.pencil[7].grid[idx] == 1
        assert p.pencil[8].grid[idx] == 1
