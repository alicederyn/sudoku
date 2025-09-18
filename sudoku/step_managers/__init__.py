from typing import Protocol

from sudoku.penciled import Penciled
from sudoku.solvers import Solver

from .capture_data import CaptureData as CaptureData
from .display import Display as Display


class StepManager(Protocol):
    def draw(self, sudoku: Penciled, solver: Solver | None) -> None: ...
    def on_unsolvable(self, sudoku: Penciled) -> None: ...
    def on_solved(self, sudoku: Penciled) -> None: ...
