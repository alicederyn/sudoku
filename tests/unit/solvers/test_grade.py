from sudoku.solvers import (
    IntersectionRemoval,
    NakedCandidates,
    PencilNakedSingle,
    SimpleVisual,
    VisualNakedSingle,
    grade,
)


def test_visual_grade_has_no_pencil_marks() -> None:
    assert grade({SimpleVisual, VisualNakedSingle}) == ["SimpleVisual", "NakedSingle"]


def test_pencil_naked_single_grades_as_naked_single_and_pencil_marks() -> None:
    assert grade({SimpleVisual, IntersectionRemoval, PencilNakedSingle}) == [
        "SimpleVisual",
        "IntersectionRemoval",
        "NakedSingle",
        "PencilMarks",
    ]


def test_both_naked_singles_show_once() -> None:
    assert grade({VisualNakedSingle, PencilNakedSingle, NakedCandidates}) == [
        "NakedSingle",
        "NakedCandidates",
        "PencilMarks",
    ]
