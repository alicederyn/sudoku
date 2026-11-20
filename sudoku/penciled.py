from .digits import Digits
from .houses import box_of, col_of, row_of
from .mask import Mask


class Penciled:
    """Stores a Sudoku grid of pencil marks, plus the digits placed so far.

    A cell can have only one candidate left without being placed: seeing that
    takes combining all nine digits' marks, which is a pencil-mark deduction
    (see doc/adr/0001-solver-models-human-solving.md). Only `place` places a
    digit.
    """

    def __init__(self, sudoku: Digits | None = None) -> None:
        self.pencil = {digit: Mask() for digit in range(1, 10)}
        self.placed: list[int | None] = [None] * 81
        if sudoku is not None:
            for idx, digit in enumerate(sudoku.grid):
                if digit is not None:
                    self.place(idx, digit)

    def copy(self) -> "Penciled":
        result = Penciled()
        for digit in range(1, 10):
            result.pencil[digit] = self.pencil[digit].copy()
        result.placed = self.placed.copy()
        return result

    @property
    def solved(self) -> bool:
        return all(digit is not None for digit in self.placed)

    def place(self, idx: int, digit: int) -> bool:
        """Write a digit in a cell, and erase what it rules out.

        Erases the cell's other candidates, and the digit from the cell's row,
        column and box. Returns whether anything changed.
        """
        if not self.pencil[digit].grid[idx]:
            raise AssertionError("contradiction")
        modified = self.placed[idx] is None
        self.placed[idx] = digit
        for other in range(1, 10):
            if other != digit and self.pencil[other].grid[idx]:
                self.pencil[other].grid[idx] = 0
                modified = True
        row, col = divmod(idx, 9)
        for i, j in (
            *row_of(row, col, False),
            *col_of(row, col, False),
            *box_of(row, col, False),
        ):
            if self.pencil[digit].grid[i * 9 + j]:
                self.pencil[digit].grid[i * 9 + j] = 0
                modified = True
        return modified

    def __str__(self) -> str:
        def cell(i: int, j: int) -> str:
            possibilities = {
                digit for digit in range(1, 10) if self.pencil[digit].grid[i * 9 + j]
            }
            if len(possibilities) == 1:
                (value,) = possibilities
                return str(value) + " "
            b1 = ord("⠀")
            b2 = ord("⠀")
            for x in range(3):
                for y in range(3):
                    if x * 3 + y + 1 in possibilities:
                        if y == 2:
                            b2 += 2**x
                        else:
                            b1 += 2 ** (y * 3 + x)
            return chr(b1) + chr(b2)

        chars = ["┏━━━━━━┯━━━━━━┯━━━━━━┓\n"]
        for i in range(9):
            if i in {3, 6}:
                chars += ["┠──────┼──────┼──────┨\n"]
            chars += ["┃", cell(i, 0), cell(i, 1), cell(i, 2)]
            chars += ["│", cell(i, 3), cell(i, 4), cell(i, 5)]
            chars += ["│", cell(i, 6), cell(i, 7), cell(i, 8)]
            chars += ["┃\n"]
        chars += ["┗━━━━━━┷━━━━━━┷━━━━━━┛"]
        return "".join(chars)


def placed_digits(sudoku: Penciled) -> Digits:
    digits = Digits()
    digits.grid = sudoku.placed.copy()
    return digits
