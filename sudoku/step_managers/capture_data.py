from sudoku.digits import Digits
from sudoku.penciled import Penciled, digits_from_pencils
from sudoku.solvers import Solver


class CaptureData:
    def __init__(self) -> None:
        self.solvers: set[type[Solver]] = set()
        self.solution: Digits | None = None
        self.unsolvable: bool = False

    def draw(self, sudoku: Penciled, solver: Solver | None) -> None:
        if solver:
            self.solvers.add(type(solver))

    def on_unsolvable(self, sudoku: Penciled) -> None:
        self.unsolvable = True

    def on_solved(self, sudoku: Penciled) -> None:
        self.solution = digits_from_pencils(sudoku)
