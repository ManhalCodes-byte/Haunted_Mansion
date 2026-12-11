"""Random maze generation and shared helpers."""
import random

DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]   # up, down, left, right


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def make_grid(size, extra_openings):
    """Carve a maze (always connected), then knock out walls to create loops.
    `size` must be odd. 1 = wall, 0 = floor."""
    grid = [[1] * size for _ in range(size)]
    grid[0][0] = 0
    stack = [(0, 0)]
    while stack:
        r, c = stack[-1]
        options = [(dr, dc) for dr, dc in DIRECTIONS
                   if 0 <= r + 2 * dr < size and 0 <= c + 2 * dc < size
                   and grid[r + 2 * dr][c + 2 * dc] == 1]
        if not options:
            stack.pop()
            continue
        dr, dc = random.choice(options)
        grid[r + dr][c + dc] = 0
        grid[r + 2 * dr][c + 2 * dc] = 0
        stack.append((r + 2 * dr, c + 2 * dc))
    walls = [(r, c) for r in range(size) for c in range(size)
             if grid[r][c] == 1 and (r + c) % 2 == 1]
    for r, c in random.sample(walls, min(extra_openings, len(walls))):
        grid[r][c] = 0
    return grid
