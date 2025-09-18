from typing import Protocol

from sudoku.penciled import Penciled

from .hidden_candidates import HiddenCandidates as HiddenCandidates
from .intersection_removal import IntersectionRemoval as IntersectionRemoval
from .naked_candidates import NakedCandidates as NakedCandidates
from .naked_single import NakedSingle as NakedSingle
from .simple_visual import SimpleVisual as SimpleVisual
from .xy_wing import XYWing as XYWing


class Solver(Protocol):
    @property
    def needs_pencil(self) -> bool: ...

    def solve(self, sudoku: Penciled) -> bool: ...


SOLVERS: dict[type[Solver], list[Solver]] = {
    SimpleVisual: [SimpleVisual(i) for i in range(1, 10)],
    IntersectionRemoval: [IntersectionRemoval(i) for i in range(1, 10)],
    NakedSingle: [NakedSingle()],
    NakedCandidates: [NakedCandidates(count) for count in range(2, 5)],
    HiddenCandidates: [HiddenCandidates(count) for count in range(2, 5)],
    XYWing: [XYWing()],
}
