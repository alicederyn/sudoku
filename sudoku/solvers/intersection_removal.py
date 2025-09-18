from typing import Final

from sudoku.houses import BOXES, COLS, ROWS
from sudoku.penciled import Penciled


class IntersectionRemoval:
    needs_pencil: Final[bool] = False

    def __init__(self, digit: int) -> None:
        self.digit = digit

        # Stores all the differences between boxes and rows/cols
        # e.g. this pair:
        # ···xxxxxx
        # xxx
        # xxx
        self.differences: list[tuple[frozenset[int], frozenset[int]]] = []
        for box in BOXES:
            box_idxs = frozenset(i * 9 + j for (i, j) in box)
            for line in (*ROWS, *COLS):
                line_idxs = frozenset(i * 9 + j for (i, j) in line)
                box_only = box_idxs - line_idxs
                if len(box_only) != 6:
                    continue  # Not an overlap
                line_only = line_idxs - box_idxs
                self.differences.append((box_only, line_only))
                self.differences.append((line_only, box_only))

    def __str__(self) -> None:
        return f"IntersectionRemoval({self.digit})"

    def solve(self, sudoku: Penciled) -> bool:
        mask = sudoku.pencil[self.digit]
        updated = False
        for lhs, rhs in self.differences:
            if not any(mask.grid[idx] for idx in lhs):
                for idx in rhs:
                    if mask.grid[idx]:
                        updated = True
                        mask.grid[idx] = 0
        return updated
