class Mask:
    """Stores pencil marks for a single digit."""

    def __init__(self) -> None:
        self.grid = [1] * 81

    def copy(self) -> "Mask":
        result = Mask()
        result.grid = self.grid.copy()
        return result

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
