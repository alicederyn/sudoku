from typing import Final

from sudoku.penciled import Penciled


class SimpleVisual:
    needs_pencil: Final[bool] = False

    def __init__(self, digit: int) -> None:
        self.digit = digit

    def __str__(self) -> None:
        return f"SimpleVisual({self.digit})"

    def solve(self, sudoku: Penciled) -> bool:
        updated = False
        mask = sudoku.pencil[self.digit]
        while mask.clean():
            updated = True
            pass

        for i in range(9):
            idxs = [
                idx
                for idx in range(i * 9, i * 9 + 9)
                if sudoku.pencil[self.digit].grid[idx]
            ]
            if len(idxs) == 1:
                (idx,) = idxs
                for v in range(1, 10):
                    if v != self.digit and sudoku.pencil[v].grid[idx]:
                        updated = True
                        sudoku.pencil[v].grid[idx] = 0

        return updated
