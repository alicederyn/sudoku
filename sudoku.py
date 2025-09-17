import sys
from textwrap import dedent
from time import sleep
from typing import Protocol, Iterator
from itertools import combinations

import ansi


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

  def copy(self) -> "Sudoku":
    result = Sudoku("")
    result.grid = self.grid.copy()
    return result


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

  def copy(self) -> "Mask":
    result = Mask()
    result.grid = self.grid.copy()
    return result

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


class Penciled:
  def __init__(self, sudoku: Sudoku) -> None:
    self.digits = sudoku
    self.pencil = {
      digit: Mask() for digit in range(1,10)
    }

  def copy(self) -> "Penciled":
    result = Penciled(self.digits.copy())
    for digit in range(1, 10):
      result.pencil[digit] = self.pencil[digit].copy()
    return result

  def __str__(self):
    def cell(i: int, j: int) -> str:
      value = self.digits.grid[i*9+j]
      if value:
        return str(value) + ' '
      b1 = ord('⠀')
      b2 = ord('⠀')
      for x in range(3):
        for y in range(3):
          if self.pencil[x*3+y+1].grid[i*9+j]:
            if y == 2:
              b2 += 2**x
            else:
              b1 += 2**(y*3+x)
      return chr(b1) + chr(b2)
    chars = ['┏━━━━━━┯━━━━━━┯━━━━━━┓\n']
    for i in range(9):
      if i in {3, 6}:
        chars += ['┠──────┼──────┼──────┨\n']
      chars += ['┃', cell(i, 0), cell(i, 1), cell(i, 2)]
      chars += ['│', cell(i, 3), cell(i, 4), cell(i, 5)]
      chars += ['│', cell(i, 6), cell(i, 7), cell(i, 8)]
      chars += ['┃\n']
    chars += ['┗━━━━━━┷━━━━━━┷━━━━━━┛']
    return ''.join(chars)


class Solver(Protocol):
  def solve(self, sudoku: Penciled) -> bool: ...


class SingleDigitSimpleVisual:
  def __init__(self, digit: int) -> None:
    self.digit = digit

  def update_mask(self, sudoku: Penciled) -> Mask:
    mask = sudoku.pencil[self.digit]
    for i in range(81):
      if sudoku.digits.grid[i] == self.digit:
        for j in range((i // 9) * 9, (i // 9) * 9 + 9):
          mask.grid[j] = 0
        mask.grid[i] = 1
      elif sudoku.digits.grid[i] is not None:
        mask.grid[i] = 0
    return mask

  def solve(self, sudoku: Penciled) -> bool:
    mask = self.update_mask(sudoku)
    while mask.clean():
      pass
    modified = False
    for row in ROWS:
      idxs = mask.nonempty(row)
      if len(idxs) == 1:
        i, j = idxs[0]
        old_value = sudoku.digits.grid[i*9+j]
        if old_value is None:
          modified = True
          sudoku.digits.grid[i*9+j] = self.digit
        elif old_value != self.digit:
          raise AssertionError('contradiction')
    return modified


class PencilFreeSingleCellExclusion:
  def solve(self, sudoku: Penciled) -> bool:
    modified = False
    for row in range(9):
      for col in range(9):
        if sudoku.digits.grid[row*9+col] is None:
          possible: set[int] = set(range(1,10))
          for group in [*ROWS, *BOXES, *COLS]:
            if (row, col) in group:
              for i, j in group:
                possible.discard(sudoku.digits.grid[i*9+j])
          if not possible:
            raise AssertionError('contradiction')
          if len(possible) == 1:
            modified = True
            (sudoku.digits.grid[row*9+col],) = possible
    return modified


class PencilComboExclusion:
  def solve(self, sudoku: Penciled) -> bool:
    modified = False
    for group in [*ROWS, *BOXES, *COLS]:
      pencil_cells = [(i,j) for (i,j) in group if sudoku.digits.grid[i*9+j] is None]
      for length in range(2, len(pencil_cells) - 2):
        for cells in combinations(pencil_cells, length):
          marks = set(
            digit
            for digit in range(1,10)
            for (i,j) in cells
            if sudoku.pencil[digit].grid[i*9+j]
          )
          if len(marks) < len(cells):
            raise AssertionError('contradiction')
          if len(marks) == len(cells):
            for i,j in group:
              if (i,j) not in cells:
                for mark in marks:
                  if sudoku.pencil[mark].grid[i*9+j]:
                    modified = True
                    sudoku.pencil[mark].grid[i*9+j] = 0
    return modified


def clear_screen() -> None:
    # Clear the screen and move cursor to top-left corner
    sys.stdout.write("\x1b[2J\x1b[0;0H")
    sys.stdout.flush()


last_displayed: Penciled | None = None
awaiting_input: bool = False


def display(sudoku: Penciled, solver: Solver) -> None:
  global last_displayed
  global awaiting_input
  if awaiting_input:
    cmd = input().strip()
    if cmd == 'c':
      awaiting_input = False
  else:
    sleep(0.1)
  clear_screen()
  if last_displayed:
    old_grid = str(last_displayed)
    new_grid = str(sudoku)
    for old, new in zip(old_grid, new_grid):
      if old == new:
        print(new, end='')
      else:
        print(ansi.color.bg.yellow, end='')
        print(new, end='')
        print(ansi.color.fx.reset, end='')
    print()
  else:
    print(sudoku)
  sys.stdout.flush()
  last_displayed = sudoku.copy()
  if isinstance(solver, PencilComboExclusion):
    awaiting_input = True


def solve_with(sudoku: Penciled, solvers: list[Solver]) -> None:
  modified = True
  while modified:
    modified = False
    for solver in solvers:
      if solver.solve(sudoku):
        display(sudoku, solver)
        modified = True


def try_more_solvers(sudoku: Penciled, solvers: list[list[Solver]]) -> list[Solver]:
  for idx, more_solvers in enumerate(solvers):
    for solver in more_solvers:
      if solver.solve(sudoku):
        display(sudoku, solver)
        solvers.pop(idx)
        return more_solvers
  return []


def solve(original_sudoku: Sudoku) -> None:
  clear_screen()
  print(original_sudoku)
  sys.stdout.flush()

  sudoku = Penciled(original_sudoku)
  active_solvers = [SingleDigitSimpleVisual(i) for i in range(1, 10)]
  solvers = [
    [PencilFreeSingleCellExclusion()],
    [PencilComboExclusion()],
  ]

  while True:
    solve_with(sudoku, active_solvers)

    if not any(v is None for v in sudoku.digits.grid):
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
      4 3  57
         3    6
       8  74 9
      6     2 1

      1 8     3
       5   7 2
         6 2 74
    """
  )
  try:
    solve(sudoku)
  except KeyboardInterrupt:
    pass