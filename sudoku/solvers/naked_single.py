from typing import Final

from sudoku.houses import box_of, col_of, row_of
from sudoku.penciled import Penciled


class VisualNakedSingle:
    """A cell where the digits placed in its row, column and box leave one option."""

    needs_pencil: Final[bool] = False

    def __str__(self) -> str:
        return "VisualNakedSingle"

    def solve(self, sudoku: Penciled) -> bool:
        modified = False
        for idx in range(81):
            if sudoku.placed[idx] is not None:
                continue
            row, col = divmod(idx, 9)
            possible = set(range(1, 10)) - {
                sudoku.placed[i * 9 + j]
                for (i, j) in (*row_of(row, col), *col_of(row, col), *box_of(row, col))
            }
            if not possible:
                raise AssertionError("contradiction")
            if len(possible) == 1:
                (only_candidate,) = possible
                if sudoku.place(idx, only_candidate):
                    modified = True
        return modified


class PencilNakedSingle:
    """A cell whose pencil marks are down to one candidate."""

    needs_pencil: Final[bool] = True

    def __str__(self) -> str:
        return "PencilNakedSingle"

    def solve(self, sudoku: Penciled) -> bool:
        modified = False
        for idx in range(81):
            if sudoku.placed[idx] is not None:
                continue
            candidates = [d for d in range(1, 10) if sudoku.pencil[d].grid[idx]]
            if not candidates:
                raise AssertionError("contradiction")
            if len(candidates) == 1 and sudoku.place(idx, candidates[0]):
                modified = True
        return modified
