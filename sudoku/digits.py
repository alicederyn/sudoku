from textwrap import dedent


class Digits:
    """Stores a Sudoku grid of simple digits."""

    def __init__(self, grid: str = "") -> None:
        self.grid: list[int | None] = [None] * 81
        grid = dedent(grid.strip("\n"))
        for i, line in enumerate(grid.splitlines()):
            for j, char in enumerate(line.strip("\n")):
                if char not in {" ", "·"}:
                    try:
                        self.grid[i * 9 + j] = int(char)
                    except Exception as e:
                        e.add_note(f"on cell {i + 1}x{j + 1}")
                        raise

    def copy(self) -> "Digits":
        result = Digits()
        result.grid = self.grid.copy()
        return result

    def __str__(self) -> str:
        def cell(i: int, j: int) -> str:
            value = self.grid[i * 9 + j]
            return str(value) if value else "·"

        chars = ["┏━━━━━┯━━━━━┯━━━━━┓\n"]
        for i in range(9):
            if i in {3, 6}:
                chars += ["┠─────┼─────┼─────┨\n"]
            chars += ["┃", cell(i, 0), " ", cell(i, 1), " ", cell(i, 2)]
            chars += ["│", cell(i, 3), " ", cell(i, 4), " ", cell(i, 5)]
            chars += ["│", cell(i, 6), " ", cell(i, 7), " ", cell(i, 8)]
            chars += ["┃\n"]
        chars += ["┗━━━━━┷━━━━━┷━━━━━┛"]
        return "".join(chars)
