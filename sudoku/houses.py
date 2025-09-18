from typing import Iterator


def row_of(row: int, col: int, inclusive: bool = True) -> Iterator[tuple[int, int]]:
    """Return the indices of the row containing (row, col)."""
    for j in range(0, 9):
        if inclusive or j is not col:
            yield (row, j)


def box_of(row: int, col: int, inclusive: bool = True) -> Iterator[tuple[int, int]]:
    """Return the indices of the box containing (row, col), exclusive."""
    for i in range((row // 3) * 3, (row // 3) * 3 + 3):
        for j in range((col // 3) * 3, (col // 3) * 3 + 3):
            if inclusive or i is not row or j is not col:
                yield (i, j)


def col_of(row: int, col: int, inclusive: bool = True) -> Iterator[tuple[int, int]]:
    """Return the indices of the column containing (row, col)."""
    for i in range(0, 9):
        if inclusive or i is not row:
            yield (i, col)


ROWS = tuple(tuple(row_of(i, 1)) for i in range(9))
BOXES = tuple(tuple(box_of(i, j)) for i in range(0, 9, 3) for j in range(0, 9, 3))
COLS = tuple(tuple(col_of(1, j)) for j in range(9))
