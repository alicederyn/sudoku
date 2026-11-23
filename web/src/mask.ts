/** Stores pencil marks for a single digit: 1 where it is still a candidate, 0 where it is not. */
export class Mask {
  grid: number[] = new Array<number>(81).fill(1);

  copy(): Mask {
    const result = new Mask();
    result.grid = [...this.grid];
    return result;
  }
}
