from typing import Protocol

from sudoku.penciled import Penciled

from .hidden_candidates import HiddenCandidates as HiddenCandidates
from .intersection_removal import IntersectionRemoval as IntersectionRemoval
from .naked_candidates import NakedCandidates as NakedCandidates
from .naked_single import PencilNakedSingle as PencilNakedSingle
from .naked_single import VisualNakedSingle as VisualNakedSingle
from .simple_visual import SimpleVisual as SimpleVisual
from .xy_wing import XYWing as XYWing


class Solver(Protocol):
    @property
    def needs_pencil(self) -> bool: ...

    def solve(self, sudoku: Penciled) -> bool: ...


SOLVERS: dict[type[Solver], list[Solver]] = {
    SimpleVisual: [SimpleVisual(i) for i in range(1, 10)],
    IntersectionRemoval: [IntersectionRemoval(i) for i in range(1, 10)],
    VisualNakedSingle: [VisualNakedSingle()],
    PencilNakedSingle: [PencilNakedSingle()],
    NakedCandidates: [NakedCandidates(count) for count in range(2, 5)],
    HiddenCandidates: [HiddenCandidates(count) for count in range(2, 5)],
    XYWing: [XYWing()],
}


def grade(types: set[type[Solver]]) -> list[str]:
    """Name the techniques a set of solver types represents, easiest first.

    The two naked singles differ only in tier, so both show as NakedSingle,
    and PencilMarks is added if any solver needs pencil marks. This is for
    people to read: it can't be turned back into solver types.
    """
    names: list[str] = []
    for type_ in SOLVERS:
        if type_ not in types:
            continue
        name = (
            "NakedSingle"
            if type_ in (VisualNakedSingle, PencilNakedSingle)
            else type_.__name__
        )
        if name not in names:
            names.append(name)
    if any(type_.needs_pencil for type_ in types):
        names.append("PencilMarks")
    return names
