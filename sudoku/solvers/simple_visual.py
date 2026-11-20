from typing import Final

from sudoku.houses import BOXES, COLS, ROWS
from sudoku.penciled import Penciled


class SimpleVisual:
    """Hidden singles for one digit: the only place left for it in a house."""

    needs_pencil: Final[bool] = False

    def __init__(self, digit: int) -> None:
        self.digit = digit

    def __str__(self) -> str:
        return f"SimpleVisual({self.digit})"

    def solve(self, sudoku: Penciled) -> bool:
        mask = sudoku.pencil[self.digit].grid
        updated = False
        progress = True
        while progress:
            progress = False
            for house in (*ROWS, *BOXES, *COLS):
                idxs = [i * 9 + j for (i, j) in house if mask[i * 9 + j]]
                if not idxs:
                    raise AssertionError("contradiction")
                if len(idxs) == 1 and sudoku.place(idxs[0], self.digit):
                    progress = updated = True
        return updated
