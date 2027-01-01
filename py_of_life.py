import argparse
import os
import random
import sys
import time
from dataclasses import dataclass, field
from typing import Final


@dataclass
class Grid:
    height: int
    width: int
    grid: list[list[bool]] = field(default_factory=list)

    def init_random(self) -> None:
        assert self.height > 0 and self.width > 0

        self.grid = []
        for i in range(self.height):
            self.grid.append([])
            for _ in range(self.width):
                self.grid[i].append(bool(random.getrandbits(1)))

    def validate_grid_position(self, i: int, j: int) -> bool:
        return 0 <= i < self.height and 0 <= j < self.width

    def compute_cell_state(
        self, current_state: bool, neighbors_count: int
    ) -> bool:
        # Any live cell with two or three live neighbours lives on
        # to the next generation.
        if current_state and neighbors_count in [2, 3]:
            return True
        # Any dead cell with exactly three live neighbours becomes a
        # live cell, as if by reproduction.
        elif not current_state and neighbors_count == 3:
            return True
        # Any live cell with fewer than two live neighbours dies,
        # as if by underpopulation.
        # Any live cell with more than three live neighbours dies,
        # as if by overpopulation.
        else:
            return False

    def compute_next_generation(self) -> None:
        # Pad both ends so contributions outside the grid are discarded.
        above = [0] * (self.width + 2)
        current = [0] * (self.width + 2)

        for i in range(self.height + 1):
            below = [0] * (self.width + 2)
            if i < self.height:
                for j, alive in enumerate(self.grid[i], start=1):
                    if alive:
                        above[j - 1] += 1
                        above[j] += 1
                        above[j + 1] += 1
                        current[j - 1] += 1
                        current[j + 1] += 1
                        below[j - 1] += 1
                        below[j] += 1
                        below[j + 1] += 1

            # Row i - 1 has now contributed to all its neighbors and received
            # its final counts. The extra iteration flushes the bottom row.
            if i > 0:
                row = self.grid[i - 1]
                for j, alive in enumerate(row):
                    row[j] = self.compute_cell_state(alive, above[j + 1])

            above, current = current, below

    def print_grid(self) -> None:
        board_separator: Final[str] = " " + "＿" * (self.width + 1) + "\n"
        grid_str: str = ""

        grid_str += board_separator

        for i in range(self.height):
            grid_str += "| "

            for j in range(self.width):
                cell = "*" if self.grid[i][j] else " "
                grid_str += cell + " "

            grid_str += "|\n"

        grid_str += board_separator
        sys.stdout.write(grid_str)


def clear_screen() -> None:
    """
    Determines and runs the correct system command in order to
    clear the screen.
    """

    if os.name == "nt":
        os.system("cls")
    else:
        os.system("clear")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="pyoflife",
        description="A Python implementation of Conway's Game of Life."
    )
    parser.add_argument("height", type=int, help="Height of the grid")
    parser.add_argument("width", type=int, help="Width of the grid")
    parser.add_argument(
        "iters", type=int, help="Amount of iterations / generations to play for"
    )

    args = parser.parse_args()

    height: int = args.height
    width: int = args.width
    iters: int = args.iters

    if any(x <= 0 for x in [height, width, iters]):
        sys.stdout.write(
            "ERROR: Please enter positive (> 0) values for width, height and iterations!"
        )
        sys.exit(1)

    grid = Grid(height, width)
    grid.init_random()

    for generation in range(iters):
        clear_screen()
        grid.print_grid()
        grid.compute_next_generation()
        sys.stdout.write(f"Generation {generation + 1} out of {iters}\n")
        time.sleep(0.05)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.stdout.write(
            "\tKeyboard interrupt received, terminating!\n"
        )
        sys.exit(1)
