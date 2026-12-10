"""Fastest-path solver for the 64-Maze Blitz (make.fun).

Reads a batch of grid mazes and prints, one per line, the minimum number of
4-directional steps from 'S' to 'E' (or -1 when the exit cannot be reached).
It searches from both ends at once, so each maze costs roughly the cells of
two half-size frontiers instead of one full one.
"""

import os
import sys

WALL = 35  # ord('#')


def bfs(grid, start, goal, width):
    """Bidirectional breadth-first search on a padded flat grid.

    Two frontiers grow from the start and the goal, one level at a time.
    d marks every cell reached: a positive value is the start-side distance
    plus one, a negative value the negated goal-side distance plus one, and
    zero means untouched. The grid itself stays the wall map, so an
    untouched neighbour needs two comparisons. When the frontiers meet,
    the meeting total is the shortest distance; the search stops as soon
    as the depths already expanded on both sides prove no shorter path
    can still appear.
    """
    dist = [0] * len(grid)
    dist[start] = 1
    dist[goal] = -1
    queue_s = [start]
    queue_g = [goal]
    head_s = 0
    head_g = 0
    end_s = 1
    end_g = 1
    depth_s = 0
    depth_g = 0
    best = None
    while head_s < end_s and head_g < end_g:
        while head_s < end_s:
            u = queue_s[head_s]
            head_s += 1
            v = u - 1
            dv = dist[v]
            if dv == 0:
                if grid[v] != WALL:
                    dist[v] = depth_s + 2
                    queue_s.append(v)
            elif dv < 0:
                tot = depth_s - dv
                if best is None or tot < best:
                    best = tot
            v = u + 1
            dv = dist[v]
            if dv == 0:
                if grid[v] != WALL:
                    dist[v] = depth_s + 2
                    queue_s.append(v)
            elif dv < 0:
                tot = depth_s - dv
                if best is None or tot < best:
                    best = tot
            v = u - width
            dv = dist[v]
            if dv == 0:
                if grid[v] != WALL:
                    dist[v] = depth_s + 2
                    queue_s.append(v)
            elif dv < 0:
                tot = depth_s - dv
                if best is None or tot < best:
                    best = tot
            v = u + width
            dv = dist[v]
            if dv == 0:
                if grid[v] != WALL:
                    dist[v] = depth_s + 2
                    queue_s.append(v)
            elif dv < 0:
                tot = depth_s - dv
                if best is None or tot < best:
                    best = tot
        end_s = len(queue_s)
        depth_s += 1
        if best is not None and best <= depth_s + depth_g + 1:
            return best
        while head_g < end_g:
            u = queue_g[head_g]
            head_g += 1
            v = u - 1
            dv = dist[v]
            if dv == 0:
                if grid[v] != WALL:
                    dist[v] = -(depth_g + 2)
                    queue_g.append(v)
            elif dv > 0:
                tot = depth_g + dv
                if best is None or tot < best:
                    best = tot
            v = u + 1
            dv = dist[v]
            if dv == 0:
                if grid[v] != WALL:
                    dist[v] = -(depth_g + 2)
                    queue_g.append(v)
            elif dv > 0:
                tot = depth_g + dv
                if best is None or tot < best:
                    best = tot
            v = u - width
            dv = dist[v]
            if dv == 0:
                if grid[v] != WALL:
                    dist[v] = -(depth_g + 2)
                    queue_g.append(v)
            elif dv > 0:
                tot = depth_g + dv
                if best is None or tot < best:
                    best = tot
            v = u + width
            dv = dist[v]
            if dv == 0:
                if grid[v] != WALL:
                    dist[v] = -(depth_g + 2)
                    queue_g.append(v)
            elif dv > 0:
                tot = depth_g + dv
                if best is None or tot < best:
                    best = tot
        end_g = len(queue_g)
        depth_g += 1
        if best is not None and best <= depth_s + depth_g + 1:
            return best
    return best if best is not None else -1


def solve_all(data):
    """Solve every maze in one input batch; returns a list of ints."""
    toks = data.split()
    total = int(toks[0])
    pos = 1
    answers = []
    for _ in range(total):
        rows = int(toks[pos])
        cols = int(toks[pos + 1])
        pos += 2
        width = cols + 2
        grid = bytearray(b'#' * ((rows + 2) * width))
        start = -1
        goal = -1
        for r in range(rows):
            line = toks[pos]
            pos += 1
            base = (r + 1) * width + 1
            grid[base:base + cols] = line
            j = line.find(b'S')
            if j >= 0:
                start = base + j
            j = line.find(b'E')
            if j >= 0:
                goal = base + j
        if start < 0 or goal < 0:
            answers.append(-1)
        else:
            answers.append(bfs(grid, start, goal, width))
    return answers


def main():
    argv = sys.argv
    if len(argv) > 1:
        # Local run: python3 main.py <input file> [output file]
        with open(argv[1], 'rb') as f:
            data = f.read()
        answers = solve_all(data)
        text = '\n'.join(map(str, answers)) + '\n'
        if len(argv) > 2:
            with open(argv[2], 'w') as f:
                f.write(text)
        else:
            sys.stdout.write(text)
        return
    in_dir = '/input'
    out_dir = '/output'
    names = sorted(os.listdir(in_dir)) if os.path.isdir(in_dir) else []
    inputs = [n for n in names if n.endswith('.in')]
    if inputs:
        # Grader run: /input holds one <id>.in per case; answer each to
        # /output/<id>.out.
        os.makedirs(out_dir, exist_ok=True)
        for name in inputs:
            with open(os.path.join(in_dir, name), 'rb') as f:
                data = f.read()
            answers = solve_all(data)
            with open(os.path.join(out_dir, name[:-3] + '.out'), 'w') as f:
                f.write('\n'.join(map(str, answers)) + '\n')
        return
    # Fallback: batch on stdin, answers on stdout.
    data = sys.stdin.buffer.read()
    answers = solve_all(data)
    sys.stdout.write('\n'.join(map(str, answers)) + '\n')


if __name__ == '__main__':
    main()
