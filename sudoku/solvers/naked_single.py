from typing import Final

from sudoku.houses import BOXES, COLS, ROWS
from sudoku.penciled import Penciled, digits_from_pencils


class NakedSingle:
    needs_pencil: Final[bool] = False

    def __str__(self) -> str:
        return "NakedSingle"

    def solve(self, sudoku: Penciled) -> bool:
        modified = False
        digits = digits_from_pencils(sudoku)
        for row in range(9):
            for col in range(9):
                if digits.grid[row * 9 + col] is None:
                    possible: set[int] = set(range(1, 10))
                    for group in [*ROWS, *BOXES, *COLS]:
                        if (row, col) in group:
                            for i, j in group:
                                digit = digits.grid[i * 9 + j]
                                if digit:
                                    possible.discard(digit)
                    if not possible:
                        raise AssertionError("contradiction")
                    if len(possible) == 1:
                        modified = True
                        (only_candidate,) = possible
                        for digit in range(1, 10):
                            if digit != only_candidate:
                                sudoku.pencil[digit].grid[row * 9 + col] = 0
                        sudoku.pencil[only_candidate].clear_around(row, col)
        return modified
