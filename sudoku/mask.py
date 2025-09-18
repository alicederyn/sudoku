from collections.abc import Iterable

from .digits import Digits
from .houses import BOXES, COLS, ROWS, box_of, col_of, row_of


class Mask:
    """Stores pencil marks for a single digit."""

    def __init__(self) -> None:
        self.grid = [1] * 81

    def copy(self) -> "Mask":
        result = Mask()
        result.grid = self.grid.copy()
        return result

    def nonempty(self, idxs: Iterable[tuple[int, int]]) -> list[tuple[int, int]]:
        return [(i, j) for (i, j) in idxs if self.grid[i * 9 + j]]

    def clear_around(self, row: int, col: int) -> bool:
        modified = False
        assert self.grid[row * 9 + col]
        for i, j in row_of(row, col, False):
            if self.grid[i * 9 + j]:
                modified = True
                self.grid[i * 9 + j] = 0
        for i, j in box_of(row, col, False):
            if self.grid[i * 9 + j]:
                modified = True
                self.grid[i * 9 + j] = 0
        for i, j in col_of(row, col, False):
            if self.grid[i * 9 + j]:
                modified = True
                self.grid[i * 9 + j] = 0
        return modified

    def clean_by(self, groups: Iterable[Iterable[tuple[int, int]]]) -> bool:
        modified = False
        for group in groups:
            idxs = self.nonempty(group)
            if len(idxs) == 1:
                i, j = idxs[0]
                if self.clear_around(i, j):
                    modified = True
        return modified

    def clean(self) -> bool:
        modified = [self.clean_by(ROWS), self.clean_by(BOXES), self.clean_by(COLS)]
        return any(modified)

    def __str__(self) -> str:
        chars: list[str] = []
        for i in range(9):
            if i > 0:
                chars += "\n"
            if sum(self.grid[i * 9 + j] for j in range(9)) == 1:
                char = "◈"
            else:
                char = "?"
            if i in (3, 6):
                chars += ["───┼───┼───\n"]
            for j in range(9):
                if j in (3, 6):
                    chars += "│"
                chars += char if self.grid[i * 9 + j] else " "
        return "".join(chars)


def mask_from_sudoku(sudoku: Digits, digit: int) -> Mask:
    mask = Mask()
    for i in range(81):
        if sudoku.grid[i] == digit:
            for j in range((i // 9) * 9, (i // 9) * 9 + 9):
                if mask.grid[j]:
                    mask.grid[j] = 0
            mask.grid[i] = 1
        elif sudoku.grid[i] is not None:
            if mask.grid[i]:
                mask.grid[i] = 0
    return mask
