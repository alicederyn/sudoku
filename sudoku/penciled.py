from .digits import Digits
from .mask import Mask, mask_from_sudoku


class Penciled:
    """Stores a Sudoku grid of pencil marks."""

    def __init__(self, sudoku: Digits | None = None) -> None:
        if sudoku is None:
            self.pencil = {digit: Mask() for digit in range(1, 10)}
        else:
            self.pencil = {
                digit: mask_from_sudoku(sudoku, digit) for digit in range(1, 10)
            }

    def copy(self) -> "Penciled":
        result = Penciled()
        for digit in range(1, 10):
            result.pencil[digit] = self.pencil[digit].copy()
        return result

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


def digits_from_pencils(sudoku: Penciled) -> Digits:
    digits = Digits()
    for idx in range(81):
        possibilities = {
            digit for digit in range(1, 10) if sudoku.pencil[digit].grid[idx]
        }
        if len(possibilities) == 1:
            (value,) = possibilities
            digits.grid[idx] = value
    return digits
