from collections.abc import Iterator
from typing import Final, Literal

from sudoku.houses import box_of, col_of, row_of
from sudoku.penciled import Penciled


class XYWing:
    needs_pencil: Final[bool] = True

    # Can remove c from all the dotted cells
    #    [ca]      .  [ab]  .
    #  .  .   .       [bc]
    #

    def __str__(self) -> str:
        return "XYWing"

    def xy_wings(
        self,
        marks: list[set[int]],
    ) -> Iterator[
        tuple[
            Literal["row", "col"],
            tuple[int, int],
            tuple[int, int],
            tuple[int, int],
        ]
    ]:
        for i1 in range(9):
            for j1 in range(9):
                v1 = marks[i1 * 9 + j1]
                if len(v1) == 2:
                    box = set(box_of(i1, j1, False))
                    for i2, j2 in box:
                        v2 = marks[i2 * 9 + j2]
                        v3 = v1.symmetric_difference(v2)
                        if len(v2) == 2 and len(v3) == 2:
                            if i1 != i2:  # Different row
                                for i3, j3 in row_of(i1, j1, False):
                                    if (i3, j3) not in box and marks[i3 * 9 + j3] == v3:
                                        yield "row", (i1, j1), (i2, j2), (i3, j3)
                            if j1 != j2:  # Different column
                                for i3, j3 in col_of(i1, j1, False):
                                    if (i3, j3) not in box and marks[i3 * 9 + j3] == v3:
                                        yield "col", (i1, j1), (i2, j2), (i3, j3)

    def overlap_row(
        self, i1: int, j1: int, i2: int, j2: int, i3: int, j3: int
    ) -> Iterator[tuple[int, int]]:
        assert i1 == i3
        assert i2 != i3

        idx2_box_col = (j2 // 3) * 3
        idx3_box_col = (j3 // 3) * 3
        assert idx2_box_col != idx3_box_col
        assert idx2_box_col == (j2 // 3) * 3

        for j in range(idx2_box_col, idx2_box_col + 3):
            if j != j1:
                yield i1, j
        for j in range(idx3_box_col, idx3_box_col + 3):
            yield i2, j

    def overlap(
        self,
        type_: Literal["row", "col"],
        i1: int,
        j1: int,
        i2: int,
        j2: int,
        i3: int,
        j3: int,
    ) -> Iterator[tuple[int, int]]:
        if type_ == "row":
            for i, j in self.overlap_row(i1, j1, i2, j2, i3, j3):
                yield i, j
        else:
            for i, j in self.overlap_row(j1, i1, j2, i2, j3, i3):
                yield j, i

    def row_column_wings(
        self, marks: list[set[int]]
    ) -> Iterator[tuple[tuple[int, int], int]]:
        """Find wings in the pivot's row and column, neither in its box.

        Yields the one cell that sees both wings, and the digit to remove.
        """
        for i1 in range(9):
            for j1 in range(9):
                pivot = marks[i1 * 9 + j1]
                if len(pivot) != 2:
                    continue
                for j2 in range(9):
                    row_wing = marks[i1 * 9 + j2]
                    if j2 // 3 == j1 // 3 or len(row_wing) != 2:
                        continue
                    if len(pivot & row_wing) != 1:
                        continue
                    for i3 in range(9):
                        col_wing = marks[i3 * 9 + j1]
                        if i3 // 3 == i1 // 3 or len(col_wing) != 2:
                            continue
                        if (
                            len(pivot & col_wing) == 1
                            and pivot & col_wing != pivot & row_wing
                            and row_wing - pivot == col_wing - pivot
                        ):
                            (c_digit,) = row_wing - pivot
                            yield (i3, j2), c_digit

    def solve(self, sudoku: Penciled) -> bool:
        marks = [
            {d for d in range(1, 10) if sudoku.pencil[d].grid[idx]} for idx in range(81)
        ]

        modified = False
        for type_, (i1, j1), (i2, j2), (i3, j3) in self.xy_wings(marks):
            (c_digit,) = marks[i2 * 9 + j2] & marks[i3 * 9 + j3]
            for i, j in self.overlap(type_, i1, j1, i2, j2, i3, j3):
                if c_digit in marks[i * 9 + j]:
                    modified = True
                    sudoku.pencil[c_digit].grid[i * 9 + j] = 0
        for (i, j), c_digit in self.row_column_wings(marks):
            if c_digit in marks[i * 9 + j]:
                modified = True
                sudoku.pencil[c_digit].grid[i * 9 + j] = 0
        return modified
