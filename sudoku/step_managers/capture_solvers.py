from sudoku.penciled import Penciled
from sudoku.solvers import Solver


class CaptureSolvers:
    def __init__(self) -> None:
        self.solvers: set[type[Solver]] = set()
        self.unsolvable: bool = False

    def draw(self, sudoku: Penciled, solver: Solver | None) -> None:
        if solver:
            self.solvers.add(type(solver))

    def on_unsolvable(self, sudoku: Penciled) -> None:
        self.unsolvable = True

    def on_solved(self, sudoku: Penciled) -> None:
        self.unsolvable = False
