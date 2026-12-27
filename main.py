"""Solve a sliding 15-puzzle with iterative deepening A*."""

import sys

GOAL = (*range(1, 16), 0)


def manhattan(a, b):
    """Count grid steps between two board indices."""
    return abs(a // 4 - b // 4) + abs(a % 4 - b % 4)


DISTANCE = [[0] * 16] + [[manhattan(goal, p) for p in range(16)] for goal in range(15)]
NEIGHBORS = [tuple(p for p in range(16) if manhattan(i, p) == 1) for i in range(16)]


def conflicts(board, tile, pos):
    """Count reversed pairs involving tile at its current or proposed position."""
    row, col = divmod(pos, 4)
    count = 0
    if (tile - 1) // 4 == row:
        for i in range(4 * row, 4 * row + 4):
            other = board[i]
            if other and (other - 1) // 4 == row and (i - pos) * (other - tile) < 0:
                count += 1
    if (tile - 1) % 4 == col:
        for i in range(col, 16, 4):
            other = board[i]
            if other and (other - 1) % 4 == col and (i - pos) * (other - tile) < 0:
                count += 1
    return count


def heuristic(board):
    """Each reversed pair contributes once per endpoint, for two moves total."""
    return sum(DISTANCE[tile][pos] + conflicts(board, tile, pos)
               for pos, tile in enumerate(board) if tile)


def solve(board):
    """Search increasing cost bounds, returning the first solution depth."""
    if board == GOAL:
        return 0
    tiles = list(board)
    initial = bound = heuristic(board)

    def search(blank, previous, depth, estimate):
        """Record the smallest overrun when a branch exceeds this bound."""
        nonlocal next_bound
        cost = depth + estimate
        if cost > bound:
            next_bound = min(next_bound, cost)
            return None
        if estimate == 0:
            return depth

        moves = []
        for pos in NEIGHBORS[blank]:
            if pos != previous:
                distance = DISTANCE[tiles[pos]]
                moves.append((distance[blank] - distance[pos], pos))
        # Order by Manhattan change alone, with the source index breaking ties.
        moves.sort()
        for delta, pos in moves:
            tile = tiles[pos]
            change = conflicts(tiles, tile, blank) - conflicts(tiles, tile, pos)
            tiles[blank], tiles[pos] = tile, 0
            result = search(pos, blank, depth + 1, estimate + delta + 2 * change)
            tiles[pos], tiles[blank] = tile, 0
            if result is not None:
                return result
        return None

    blank = board.index(0)
    while True:
        next_bound = float("inf")
        result = search(blank, -1, 0, initial)
        if result is not None:
            return result
        bound = next_bound


def main():
    """Read a row-major board and print its move count."""
    board = tuple(map(int, sys.stdin.read().split()))[:16]
    print(solve(board))


if __name__ == "__main__":
    sys.setrecursionlimit(10_000)
    main()
