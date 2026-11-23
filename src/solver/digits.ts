export type Digit = 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9;

export const DIGITS: readonly Digit[] = [1, 2, 3, 4, 5, 6, 7, 8, 9];

export function isDigit(value: number): value is Digit {
  return Number.isInteger(value) && value >= 1 && value <= 9;
}

/** Remove the whitespace every non-blank line starts with, and blank out whitespace-only lines. */
function dedent(text: string): string {
  const lines = text.split("\n");
  const indents = lines
    .filter((line) => line.trim() !== "")
    .map((line) => /^[ \t]*/.exec(line)?.[0].length ?? 0);
  const margin = indents.length ? Math.min(...indents) : 0;
  return lines.map((line) => (line.trim() === "" ? "" : line.slice(margin))).join("\n");
}

/** Stores a Sudoku grid of simple digits. */
export class Digits {
  grid: (Digit | null)[] = new Array<Digit | null>(81).fill(null);

  /**
   * Parse a grid of nine lines of nine characters: a digit, or a space or "·" for an empty cell.
   * Leading newlines, trailing blank lines and common indentation are ignored.
   */
  constructor(grid = "") {
    const text = dedent(grid.replace(/^\n+/, "").replace(/(\n[ \t]*)+$/, ""));
    const lines = text === "" ? [] : text.split("\n");
    if (lines.length > 9) {
      throw new Error(`grid has ${String(lines.length)} lines, expected at most 9:\n${text}`);
    }
    lines.forEach((line, i) => {
      if (line.length > 9) {
        throw new Error(
          `line ${String(i + 1)} of grid has ${String(line.length)} characters, expected at most 9: ${JSON.stringify(line)}`,
        );
      }
      for (let j = 0; j < line.length; j++) {
        const char = line.charAt(j);
        if (char === " " || char === "·") {
          continue;
        }
        const value = Number(char);
        if (!isDigit(value)) {
          throw new Error(
            `invalid character ${JSON.stringify(char)} on cell ${String(i + 1)}x${String(j + 1)}: expected 1-9, space or "·"`,
          );
        }
        this.grid[i * 9 + j] = value;
      }
    });
  }

  copy(): Digits {
    const result = new Digits();
    result.grid = [...this.grid];
    return result;
  }

  toString(): string {
    const cell = (i: number, j: number): string => {
      const value = this.grid[i * 9 + j];
      return value ? String(value) : "·";
    };
    const chars = ["┏━━━━━┯━━━━━┯━━━━━┓\n"];
    for (let i = 0; i < 9; i++) {
      if (i === 3 || i === 6) {
        chars.push("┠─────┼─────┼─────┨\n");
      }
      chars.push("┃", cell(i, 0), " ", cell(i, 1), " ", cell(i, 2));
      chars.push("│", cell(i, 3), " ", cell(i, 4), " ", cell(i, 5));
      chars.push("│", cell(i, 6), " ", cell(i, 7), " ", cell(i, 8));
      chars.push("┃\n");
    }
    chars.push("┗━━━━━┷━━━━━┷━━━━━┛");
    return chars.join("");
  }
}
