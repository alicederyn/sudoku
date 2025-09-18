from itertools import combinations
from typing import Final

from sudoku.houses import BOXES, COLS, ROWS
from sudoku.penciled import Penciled


class HiddenCandidates:
    needs_pencil: Final[bool] = True

    def __init__(self, count: int) -> None:
        assert 2 <= count <= 4
        self.count = count

    def __str__(self) -> None:
        if self.count == 2:
            return "HiddenPair"
        elif self.count == 3:
            return "HiddenTriple"
        else:
            return "HiddenQuad"

    def solve(self, sudoku: Penciled) -> bool:
        modified = False
        for group in [*ROWS, *BOXES, *COLS]:
            pencil_cells = [
                (i, j)
                for (i, j) in group
                if sum(sudoku.pencil[digit].grid[i * 9 + j] for digit in range(1, 10))
                != 1
            ]
            if len(pencil_cells) > self.count * 2:
                for cells in combinations(pencil_cells, len(pencil_cells) - self.count):
                    marks = set(
                        digit
                        for digit in range(1, 10)
                        for (i, j) in cells
                        if sudoku.pencil[digit].grid[i * 9 + j]
                    )
                    if len(marks) < len(cells):
                        raise AssertionError("contradiction")
                    if len(marks) == len(cells):
                        for i, j in group:
                            if (i, j) not in cells:
                                for mark in marks:
                                    if sudoku.pencil[mark].grid[i * 9 + j]:
                                        modified = True
                                        sudoku.pencil[mark].grid[i * 9 + j] = 0
        return modified
