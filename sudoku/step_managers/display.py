import sys
from collections.abc import Iterable
from time import sleep

import ansi.color

from sudoku.penciled import Penciled
from sudoku.solvers import SOLVERS, Solver


def clear_screen() -> None:
    # Clear the screen and move cursor to top-left corner
    sys.stdout.write("\x1b[2J\x1b[0;0H")
    sys.stdout.flush()


class Display:
    def __init__(
        self, *, clear: bool = True, stop_on: Iterable[type[Solver]] = []
    ) -> None:
        self.solvers: set[type[Solver]] = set()
        self.clear = clear
        self.stop_on = tuple(stop_on)
        self.last_displayed: Penciled | None = None
        self.awaiting_input: bool = False

    def draw(self, sudoku: Penciled, solver: Solver | None) -> None:
        if solver:
            self.solvers.add(type(solver))
        if self.awaiting_input:
            cmd = input().strip()
            if cmd == "c":
                self.awaiting_input = False
        elif self.clear:
            sleep(0.1)
        if self.clear:
            clear_screen()
        if self.last_displayed:
            old_grid = str(self.last_displayed)
            new_grid = str(sudoku)
            for old, new in zip(old_grid, new_grid):
                if old == new:
                    print(new, end="")
                else:
                    print(ansi.color.bg.yellow, end="")
                    print(new, end="")
                    print(ansi.color.fx.reset, end="")
            print()
        else:
            print(sudoku)
        sys.stdout.flush()
        self.last_displayed = sudoku.copy()
        if isinstance(solver, self.stop_on):
            self.awaiting_input = True
        if solver and (self.awaiting_input or not self.clear):
            print(solver)

    def on_unsolvable(self, sudoku: Penciled) -> None:
        print("Could not solve sudoku")
        sys.exit(1)

    def on_solved(self, sudoku: Penciled) -> None:
        print("Activated solvers:")
        for type_ in SOLVERS:  # Print in order of difficulty
            if type_ in self.solvers:
                print(f" - {type_.__name__}")
