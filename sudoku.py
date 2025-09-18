import sys
from textwrap import dedent
from time import sleep
from typing import Callable, Final, Iterable, Literal, Protocol, Iterator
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
  def __init__(self, grid: str = "") -> None:
    self.grid = [None]*81
    grid = dedent(grid.strip('\n'))
    for i, line in enumerate(grid.splitlines()):
      for j, char in enumerate(line.strip('\n')):
        if char not in {' ', '·'}:
          try:
            self.grid[i*9+j] = int(char)
          except Exception as e:
            e.add_note(f'on cell {i+1}x{j+1}')

  def copy(self) -> "Sudoku":
    result = Sudoku()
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

  def clear_around(self, row: int, col: int) -> bool:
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
        if self.clear_around(i, j):
          modified = True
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


def mask_from_sudoku(sudoku: Sudoku, digit: int) -> Mask:
  mask = Mask()
  for i in range(81):
    if sudoku.grid[i] == digit:
      for j in range((i // 9) * 9, (i // 9) * 9 + 9):
        if mask.grid[j]:
          mask.grid[j] = 0
      mask.grid[i] = 1
    elif sudoku.grid[i] is not None:
      if mask.grid[i]:
        mask.grid[i] = 0
  return mask


class Penciled:
  def __init__(self, sudoku: Sudoku | None = None) -> None:
    if sudoku is None:
      self.pencil = {digit: Mask() for digit in range(1, 10)}
    else:
      self.pencil = {
        digit: mask_from_sudoku(sudoku, digit) for digit in range(1,10)
      }

  def copy(self) -> "Penciled":
    result = Penciled()
    for digit in range(1, 10):
      result.pencil[digit] = self.pencil[digit].copy()
    return result

  def __str__(self):
    def cell(i: int, j: int) -> str:
      possibilities = {
        digit for digit in range(1,10)
        if self.pencil[digit].grid[i*9+j]
      }
      if len(possibilities) == 1:
        (value,) = possibilities
        return str(value) + ' '
      b1 = ord('⠀')
      b2 = ord('⠀')
      for x in range(3):
        for y in range(3):
          if x*3+y+1 in possibilities:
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


def digits_from_pencils(sudoku: Penciled) -> Sudoku:
  digits = Sudoku()
  for idx in range(81):
    possibilities = {
      digit for digit in range(1,10)
      if sudoku.pencil[digit].grid[idx]
    }
    if len(possibilities) == 1:
      (value,) = possibilities
      digits.grid[idx] = value
  return digits


class Solver(Protocol):
  needs_pencil: Final[bool]

  def solve(self, sudoku: Penciled) -> bool: ...


class SimpleVisual:
  needs_pencil: Final[bool] = False

  def __init__(self, digit: int) -> None:
    self.digit = digit

  def __str__(self) -> None:
    return f"SimpleVisual({self.digit})"

  def solve(self, sudoku: Penciled) -> bool:
    updated = False
    mask = sudoku.pencil[self.digit]
    while mask.clean():
      updated = True
      pass

    for i in range(9):
      idxs = [
        idx
        for idx in range(i*9,i*9+9)
        if sudoku.pencil[self.digit].grid[idx]
      ]
      if len(idxs) == 1:
        (idx,) = idxs
        for v in range(1, 10):
          if v != self.digit and sudoku.pencil[v].grid[idx]:
            updated = True
            sudoku.pencil[v].grid[idx] = 0

    return updated


class IntersectionRemoval:
  needs_pencil: Final[bool] = False

  def __init__(self, digit: int) -> None:
    self.digit = digit

    # Stores all the differences between boxes and rows/cols
    # e.g. this pair:
    # ···xxxxxx
    # xxx
    # xxx
    self.differences: list[tuple[frozenset[int], frozenset[int]]] = []
    for box in BOXES:
      box_idxs = frozenset(i*9+j for (i,j) in box)
      for line in (*ROWS, *COLS):
        line_idxs = frozenset(i*9+j for (i,j) in line)
        box_only = box_idxs - line_idxs
        if len(box_only) != 6:
          continue  # Not an overlap
        line_only = line_idxs - box_idxs
        self.differences.append((box_only, line_only))
        self.differences.append((line_only, box_only))

  def __str__(self) -> None:
    return f"IntersectionRemoval({self.digit})"

  def solve(self, sudoku: Penciled) -> bool:
    mask = sudoku.pencil[self.digit]
    updated = False
    for lhs, rhs in self.differences:
      if not any (mask.grid[idx] for idx in lhs):
        for idx in rhs:
          if mask.grid[idx]:
            updated = True
            mask.grid[idx] = 0
    return updated


class NakedSingle:
  needs_pencil: Final[bool] = False

  def __str__(self) -> None:
    return "NakedSingle"

  def solve(self, sudoku: Penciled) -> bool:
    modified = False
    digits = digits_from_pencils(sudoku)
    for row in range(9):
      for col in range(9):
        if digits.grid[row*9+col] is None:
          possible: set[int] = set(range(1,10))
          for group in [*ROWS, *BOXES, *COLS]:
            if (row, col) in group:
              for i, j in group:
                possible.discard(digits.grid[i*9+j])
          if not possible:
            raise AssertionError('contradiction')
          if len(possible) == 1:
            modified = True
            (only_candidate,) = possible
            for digit in range(1, 10):
              if digit != only_candidate:
                sudoku.pencil[digit].grid[row*9+col] = 0
            sudoku.pencil[only_candidate].clear_around(row, col)
    return modified


def erase_conflicting_marks(sudoku: Penciled) -> None:
  """Activated after each move once pencil marks have been made.

  Eliminates any contradictory pencil marks every time a new cell
  is determined for sure. This avoids bugs in the more complex
  solvers.
  """
  for i in range(9):
    for j in range(9):
      possible: set[int] = {digit for digit in range(1,10) if sudoku.pencil[digit].grid[i*9+j]}
      if len(possible) == 1:
        (digit,) = possible
        sudoku.pencil[digit].clear_around(i, j)


class NakedCandidates:
  needs_pencil: Final[bool] = True

  def __init__(self, count: int) -> None:
    assert 2 <= count <= 4
    self.count = count

  def __str__(self) -> None:
    if self.count == 2:
      return "NakedPair"
    elif self.count == 3:
      return "NakedTriple"
    else:
      return "NakedQuad"

  def solve(self, sudoku: Penciled) -> bool:
    modified = False
    for group in [*ROWS, *BOXES, *COLS]:
      pencil_cells = [
        (i,j)
        for (i,j) in group
        if sum(sudoku.pencil[digit].grid[i*9+j] for digit in range(1, 10)) != 1
      ]
      if len(pencil_cells) >= self.count * 2:
        for cells in combinations(pencil_cells, self.count):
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


class HiddenCandidates:
  needs_pencil: Final[bool] = True

  def __init__(self, count: int) -> None:
    assert 2 <= count <= 4
    self.count = count

  def __str__(self) -> None:
    if self.count == 2:
      return "HiddenPair"
    elif self.count == 3:
      return "HiddenTriple"
    else:
      return "HiddenQuad"

  def solve(self, sudoku: Penciled) -> bool:
    modified = False
    for group in [*ROWS, *BOXES, *COLS]:
      pencil_cells = [
        (i,j)
        for (i,j) in group
        if sum(sudoku.pencil[digit].grid[i*9+j] for digit in range(1, 10)) != 1
      ]
      if len(pencil_cells) > self.count * 2:
        for cells in combinations(pencil_cells, len(pencil_cells) - self.count):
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


class XYWing:
  needs_pencil: Final[bool] = True

  # Can remove c from all the dotted cells
  #    [ca]      .  [ab]  .
  #  .  .   .       [bc]
  #

  def __str__(self) -> None:
    return "XYWing"

  def xy_wings(
    self,
    marks: list[set[int]],
  ) -> Iterator[
    tuple[
      Literal['row', 'col'],
      tuple[int, int],
      tuple[int, int],
      tuple[int, int],
    ]
  ]:
    for i1 in range(9):
      for j1 in range(9):
        v1 = marks[i1*9+j1]
        if len(v1) == 2:
          box = set(box_of(i1, j1, False))
          for i2, j2 in box:
            v2 = marks[i2*9+j2]
            v3 = v1.symmetric_difference(v2)
            if len(v2) == 2 and len(v3) == 2:
              if i1 != i2:  # Different row
                for i3, j3 in row_of(i1, j1, False):
                  if (i3, j3) not in box and marks[i3*9 + j3] == v3:
                    yield 'row', (i1,j1), (i2,j2), (i3,j3)
              if j1 != j2:  # Different column
                for i3, j3 in col_of(i1, j1, False):
                  if (i3, j3) not in box and marks[i3*9 + j3] == v3:
                    yield 'col', (i1,j1), (i2,j2), (i3,j3)

  def overlap_row(self, i1: int, j1: int, i2: int, j2: int, i3: int, j3: int) -> Iterator[tuple[int, int]]:
    assert i1 == i3
    assert i2 != i3

    idx2_box_col = (j2 // 3) * 3
    idx3_box_col = (j3 // 3) * 3
    assert idx2_box_col != idx3_box_col
    assert idx2_box_col == (j2 // 3) * 3

    for j in range(idx2_box_col, idx2_box_col + 3):
      if j != j1:
        yield i1, j
    for j in range(idx3_box_col, idx3_box_col + 3):
      yield i2, j

  def overlap(
    self,
    type_: Literal['row', 'col'],
    i1: int,
    j1: int,
    i2: int,
    j2: int,
    i3: int,
    j3: int,
  ) -> Iterator[tuple[int, int]]:
    if type_ == 'row':
      for i,j in self.overlap_row(i1,j1,i2,j2,i3,j3):
        yield i,j
    else:
      for i,j in self.overlap_row(j1,i1,j2,i2,j3,i3):
        yield j,i

  def solve(self, sudoku: Penciled) -> bool:
    marks = [
      {d for d in range(1, 10) if sudoku.pencil[d].grid[idx]}
      for idx in range(81)
    ]

    modified = False
    for type_, (i1,j1), (i2,j2), (i3,j3) in self.xy_wings(marks):
      (c_digit,) = marks[i2*9+j2] & marks[i3*9+j3]
      for i,j in self.overlap(type_,i1,j1,i2,j2,i3,j3):
        if c_digit in marks[i*9+j]:
          modified = True
          sudoku.pencil[c_digit].grid[i*9+j] = 0
    return modified

def clear_screen() -> None:
    # Clear the screen and move cursor to top-left corner
    sys.stdout.write("\x1b[2J\x1b[0;0H")
    sys.stdout.flush()

class Visualizer(Protocol):
  def draw(self, sudoku: Penciled, solver: Solver | None) -> None: ...
  def on_unsolvable(self, sudoku: Penciled) -> None: ...
  def on_solved(self, sudoku: Penciled) -> None: ...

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

class Display:
  def __init__(self, *, clear: bool = True, stop_on: Iterable[type[Solver]] = []) -> None:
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
      if cmd == 'c':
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
          print(new, end='')
        else:
          print(ansi.color.bg.yellow, end='')
          print(new, end='')
          print(ansi.color.fx.reset, end='')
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
      print('Could not solve sudoku')
      sys.exit(1)

  def on_solved(self, sudoku: Penciled) -> None:
    print('Activated solvers:')
    for type_ in SOLVERS:  # Print in order of difficulty
      if type_ in self.solvers:
        print(f" - {type_.__name__}")


def solve_with(sudoku: Penciled, solvers: list[Solver], visualizer: Visualizer) -> None:
  using_pencil = any(solver.needs_pencil for solver in solvers)
  modified = True
  while modified:
    modified = False
    for solver in solvers:
      if modified and not isinstance(solver, SimpleVisual):
        continue
      if solver.solve(sudoku):
        if using_pencil:
          erase_conflicting_marks(sudoku)
        visualizer.draw(sudoku, solver)
        modified = True


def try_more_solvers(sudoku: Penciled, solvers: list[list[Solver]], visualizer: Visualizer) -> list[Solver]:
  for idx, more_solvers in enumerate(solvers):
    for solver in more_solvers:
      if solver.needs_pencil:
        erase_conflicting_marks(sudoku)  # Activating pencil marks!
      if solver.solve(sudoku):
        if solver.needs_pencil:
          erase_conflicting_marks(sudoku)
        visualizer.draw(sudoku, solver)
        solvers.pop(idx)
        return more_solvers
  return []


SOLVERS: dict[type[Solver], list[Solver]] = {
  SimpleVisual: [SimpleVisual(i) for i in range(1, 10)],
  IntersectionRemoval: [IntersectionRemoval(i) for i in range(1, 10)],
  NakedSingle: [NakedSingle()],
  NakedCandidates: [NakedCandidates(count) for count in range(2,5)],
  HiddenCandidates: [HiddenCandidates(count) for count in range(2,5)],
  XYWing: [XYWing()],
}


def solve(
  original_sudoku: Sudoku,
  initially_active: set[type[Solver]],
  visualizer: Visualizer,
  *,
  allow_extras: bool = True
) -> None:
  sudoku = Penciled(original_sudoku)

  visualizer.draw(sudoku, None)

  active_solvers = [
    solver for type_ in initially_active for solver in SOLVERS[type_]
  ]
  solvers = [
    solvers for type_, solvers in SOLVERS.items() if type_ not in initially_active
  ]

  while True:
    solve_with(sudoku, active_solvers, visualizer)

    if sum(sum(mask.grid) for mask in sudoku.pencil.values()) == 81:
      visualizer.on_solved(sudoku)
      break

    if allow_extras and (next_active_solvers := try_more_solvers(sudoku, solvers, visualizer)):
      active_solvers.extend(next_active_solvers)
    else:
      visualizer.on_unsolvable(sudoku)
      break


def determine_solver_types(sudoku: Sudoku) -> set[Solver]:
  solvers: set[type[Solver]] = {SimpleVisual}
  while True:
    capture = CaptureSolvers()
    try:
      solve(sudoku, solvers, capture)
    except Exception as e:
      solver_names = [s.__name__ for s in solvers]
      e.add_note(f"with initial solvers: {solver_names}")
      raise e
    if capture.unsolvable or capture.solvers == solvers:
      return capture.solvers
    hardest_solver = next(
      solver
      for solver in reversed(SOLVERS)
      if solver in capture.solvers
      and solver not in solvers
    )
    solvers.add(hardest_solver)


if __name__ == '__main__':
  sudoku = Sudoku(
    """
      5··8·1···
      ··8·3··7·
      ·1··4··3·
      ····9····
      49·······
      6····3··1
      ··24····3
      ·······26
      8··7···9·
    """
  )
  solvers = determine_solver_types(sudoku)

  try:
    display = Display()
    solve(sudoku, solvers, display, allow_extras=False)
    assert solvers == display.solvers
  except KeyboardInterrupt:
    pass
