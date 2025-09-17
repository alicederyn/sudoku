import sys
from textwrap import dedent
from time import sleep
from typing import Protocol, Iterator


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
BOXES = tuple(tuple(box_of(i, j)) for i in range(0,9,3) for j in range(0,9,3))
COLS = tuple(tuple(col_of(1, j)) for j in range(9))


class Sudoku:
  def __init__(self, grid: str) -> None:
    self.grid = [None]*81
    grid = dedent(grid.strip('\n'))
    for i, line in enumerate(grid.splitlines()):
      for j, char in enumerate(line.strip('\n')):
        if char != ' ':
          try:
            self.grid[i*9+j] = int(char)
          except Exception as e:
            e.add_note(f'on cell {i+1}x{j+1}')

  def __str__(self) -> str:
    def cell(i: int, j: int) -> str:
      value = self.grid[i*9+j]
      return str(value) if value else '·'
    chars = ['┏━━━━━┯━━━━━┯━━━━━┓\n']
    for i in range(9):
      if i in {3, 6}:
        chars += ['┠─────┼─────┼─────┨\n']
      chars += ['┃', cell(i, 0), ' ', cell(i, 1), ' ', cell(i, 2)]
      chars += ['│', cell(i, 3), ' ', cell(i, 4), ' ', cell(i, 5)]
      chars += ['│', cell(i, 6), ' ', cell(i, 7), ' ', cell(i, 8)]
      chars += ['┃\n']
    chars += ['┗━━━━━┷━━━━━┷━━━━━┛']
    return ''.join(chars)


class Mask:
  def __init__(self) -> None:
    self.grid = [1] * 81

  def nonempty(self, idxs: Iterator[tuple[int, int]]) -> list[tuple[int, int]]:
    return [(i,j) for (i,j) in idxs if self.grid[i*9+j]]

  def _clear_around(self, row: int, col: int) -> bool:
    modified = False
    assert self.grid[row*9+col]
    for i, j in row_of(row, col, False):
      if self.grid[i*9 + j]:
        modified = True
        self.grid[i*9 + j] = 0
    for i, j in box_of(row, col, False):
      if self.grid[i*9 + j]:
        modified = True
        self.grid[i*9 + j] = 0
    for i, j in col_of(row, col, False):
      if self.grid[i*9 + j]:
        modified = True
        self.grid[i*9 + j] = 0
    return modified

  def clean_by(self, groups: Iterator[Iterator[tuple[int, int]]]) -> bool:
    modified = False
    for group in groups:
      idxs = self.nonempty(group)
      if len(idxs) == 1:
        i, j = idxs[0]
        modified = self._clear_around(i, j)
    return modified

  def clean(self) -> bool:
    modified = [self.clean_by(ROWS), self.clean_by(BOXES), self.clean_by(COLS)]
    return any(modified)

  def __str__(self) -> str:
    chars = []
    for i in range(9):
      if i > 0:
        chars += '\n'
      if sum(self.grid[i*9 + j] for j in range(9)) == 1:
        char = '◈'
      else:
        char = '?'
      if i in (3,6):
        chars += ['───┼───┼───\n']
      for j in range(9):
        if j in (3,6):
          chars += '│'
        chars += char if self.grid[i*9+j] else ' '
    return ''.join(chars)


class Solver(Protocol):
  def solve(self, sudoku: Sudoku) -> bool: ...


class SingleDigitSimpleVisual:
  def __init__(self, digit: int) -> None:
    self.digit = digit

  def to_mask(self, sudoku: Sudoku) -> Mask:
    mask = Mask()
    for i in range(81):
      if sudoku.grid[i] == self.digit:
        for j in range((i // 9) * 9, (i // 9) * 9 + 9):
          mask.grid[j] = 0
        mask.grid[i] = 1
      elif sudoku.grid[i] is not None:
        mask.grid[i] = 0
    return mask

  def solve(self, sudoku: Sudoku) -> bool:
    mask = self.to_mask(sudoku)
    while mask.clean():
      pass
    modified = False
    for row in ROWS:
      idxs = mask.nonempty(row)
      if len(idxs) == 1:
        i, j = idxs[0]
        old_value = sudoku.grid[i*9+j]
        if old_value is None:
          modified = True
          sudoku.grid[i*9+j] = self.digit
        elif old_value != self.digit:
          raise AssertionError('contradiction')
    return modified


class SingleCellExclusion:
  def solve(self, sudoku: Sudoku) -> bool:
    modified = False
    for row in range(9):
      for col in range(9):
        if sudoku.grid[row*9+col] is None:
          possible: set[int] = set(range(1,10))
          for group in [*ROWS, *BOXES, *COLS]:
            if (row, col) in group:
              for i, j in group:
                possible.discard(sudoku.grid[i*9+j])
          if not possible:
            raise AssertionError('contradiction')
          if len(possible) == 1:
            modified = True
            (sudoku.grid[row*9+col],) = possible
    return modified


def clear_screen() -> None:
    # Clear the screen and move cursor to top-left corner
    sys.stdout.write("\x1b[2J\x1b[0;0H")
    sys.stdout.flush()


def solve_with(sudoku: Sudoku, solvers: list[Solver]) -> None:
  modified = True
  while modified:
    modified = False
    for solver in solvers:
      if solver.solve(sudoku):
        sleep(0.1)
        clear_screen()
        print(sudoku)
        sys.stdout.flush()
        modified = True


def try_more_solvers(sudoku, solvers: list[list[Solver]]) -> list[Solver]:
  for idx, more_solvers in enumerate(solvers):
    if any(s.solve(sudoku) for s in more_solvers):
      solvers.pop(idx)
      return more_solvers
  return []


def solve(sudoku: Sudoku) -> None:
  clear_screen()
  print(sudoku)
  sys.stdout.flush()

  active_solvers = [SingleDigitSimpleVisual(i) for i in range(1, 10)]
  solvers = [
    [SingleCellExclusion()],
  ]

  while True:
    solve_with(sudoku, active_solvers)

    if not any(v is None for v in sudoku.grid):
      break

    next_active_solvers = try_more_solvers(sudoku, solvers)
    if next_active_solvers:
      active_solvers.extend(next_active_solvers)
    else:
      print('Could not solve sudoku')
      break

  print('Activated solvers:')
  shown = set()
  for solver in active_solvers:
    name = type(solver).__name__
    if name not in shown:
      shown.add(name)
      print(f" - {name}")


if __name__ == '__main__':
  sudoku = Sudoku(
    """
      2     39
       5 947
          1  7
          8   3
      6     8
      3 2     5
          361
        42
      9    4
    """
  )
  solve(sudoku)