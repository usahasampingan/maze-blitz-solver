"""Fastest Python solver for 64-Maze Blitz (make.fun).

Reads a batch of mazes from /input/<id>.in and writes one line per maze
to /output/<id>.out: the fewest 4-directional steps from 'S' to 'E',
or -1 when 'E' cannot be reached.

Speed design (plain BFS, kept allocation-free in the hot loop):
  * The whole input is read as bytes and split once (C speed).
  * Each maze becomes one flat bytearray padded with '#' on all sides,
    so neighbours never need a bounds check and rows can never run
    together (a step left from column 0 lands on a wall, never on the
    row above).
  * BFS runs over linear indices with plain lists as queues and head
    pointers (no deque, no (row, col) tuples, no dicts or sets), and
    searches from both ends at once: the side with the smaller frontier
    expands next, and the first layer where the two sides meet yields
    the shortest path.
"""

import os
import sys

WALL = 35  # ord('#')
START = 83  # ord('S')
EXIT = 69  # ord('E')


def shortest(grid, start, goal, width):
    """Fewest steps from start to goal on a wall-padded flat grid.

    Bidirectional BFS: two frontiers grow from 'S' and 'E' at once and
    the side with the smaller frontier expands next, so an 'E' shut in
    a small pocket (or an 'S' boxed in) ends the search after the
    pocket instead of after the whole open area, and on open grids each
    side only covers about half the distance. One int array records
    both sides: positive means depth from 'S' plus one, negative means
    depth from 'E' plus one, negated, and zero means unvisited. A whole
    layer is expanded before its best meeting is taken: the minimum,
    over every neighbour the layer meets on the other side, of the two
    depths plus one is the shortest path, because any shorter path
    would have met in this layer or an earlier one through its node at
    this depth.
    """
    dist = [0] * len(grid)
    dist[start] = 1
    dist[goal] = -1
    qs = [start]
    qe = [goal]
    aps = qs.append
    ape = qe.append
    hs = 0
    he = 0
    es = 1
    ee = 1
    ds = 0
    de = 0
    while hs < es and he < ee:
        if es - hs <= ee - he:
            best = -1
            while hs < es:
                cur = qs[hs]
                hs += 1
                nb = cur - 1
                v = dist[nb]
                if v == 0:
                    if grid[nb] != WALL:
                        dist[nb] = ds + 2
                        aps(nb)
                elif v < 0:
                    cand = ds - v
                    if best < 0 or cand < best:
                        best = cand
                nb = cur + 1
                v = dist[nb]
                if v == 0:
                    if grid[nb] != WALL:
                        dist[nb] = ds + 2
                        aps(nb)
                elif v < 0:
                    cand = ds - v
                    if best < 0 or cand < best:
                        best = cand
                nb = cur - width
                v = dist[nb]
                if v == 0:
                    if grid[nb] != WALL:
                        dist[nb] = ds + 2
                        aps(nb)
                elif v < 0:
                    cand = ds - v
                    if best < 0 or cand < best:
                        best = cand
                nb = cur + width
                v = dist[nb]
                if v == 0:
                    if grid[nb] != WALL:
                        dist[nb] = ds + 2
                        aps(nb)
                elif v < 0:
                    cand = ds - v
                    if best < 0 or cand < best:
                        best = cand
            if best >= 0:
                return best
            es = len(qs)
            ds += 1
        else:
            best = -1
            while he < ee:
                cur = qe[he]
                he += 1
                nb = cur - 1
                v = dist[nb]
                if v == 0:
                    if grid[nb] != WALL:
                        dist[nb] = -(de + 2)
                        ape(nb)
                elif v > 0:
                    cand = de + v
                    if best < 0 or cand < best:
                        best = cand
                nb = cur + 1
                v = dist[nb]
                if v == 0:
                    if grid[nb] != WALL:
                        dist[nb] = -(de + 2)
                        ape(nb)
                elif v > 0:
                    cand = de + v
                    if best < 0 or cand < best:
                        best = cand
                nb = cur - width
                v = dist[nb]
                if v == 0:
                    if grid[nb] != WALL:
                        dist[nb] = -(de + 2)
                        ape(nb)
                elif v > 0:
                    cand = de + v
                    if best < 0 or cand < best:
                        best = cand
                nb = cur + width
                v = dist[nb]
                if v == 0:
                    if grid[nb] != WALL:
                        dist[nb] = -(de + 2)
                        ape(nb)
                elif v > 0:
                    cand = de + v
                    if best < 0 or cand < best:
                        best = cand
            if best >= 0:
                return best
            ee = len(qe)
            de += 1
    return -1


def main():
    if len(sys.argv) > 2:
        in_path, out_path = sys.argv[1], sys.argv[2]
    else:
        names = os.listdir("/input")
        in_path = "/input/" + names[0]
        stem = names[0]
        if stem.endswith(".in"):
            stem = stem[:-3]
        out_path = "/output/" + stem + ".out"
        os.makedirs("/output", exist_ok=True)

    with open(in_path, "rb") as f:
        data = f.read()

    toks = data.split()
    total = int(toks[0])
    pos = 1
    answers = []
    for _ in range(total):
        rows = int(toks[pos])
        cols = int(toks[pos + 1])
        pos += 2
        width = cols + 2
        grid = bytearray(b"#" * (width * (rows + 2)))
        start = -1
        goal = -1
        for r in range(rows):
            line = toks[pos]
            pos += 1
            off = (r + 1) * width + 1
            grid[off:off + cols] = line
            j = line.find(b"S")
            if j >= 0:
                start = off + j
            j = line.find(b"E")
            if j >= 0:
                goal = off + j
        answers.append(str(shortest(grid, start, goal, width)))

    with open(out_path, "wb") as f:
        f.write(("\n".join(answers) + "\n").encode())


if __name__ == "__main__":
    main()
