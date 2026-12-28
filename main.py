"""Tents and Trees solver.

Search assigns one tent per tree. At each step it takes the tree with the
fewest candidate cells still open (a cell is closed when a placed tent
touches it, even at a corner, or when its row or column already holds all
its tents), trying that tree's cells nearest the grid centre first. Two
line checks prune the search: a row or column must still be able to reach
its tent count from the trees not yet assigned, and when only just enough
such trees remain, the tree being assigned must place its tent in that
line. Candidate cells, touch zones and line masks are Python integer
bitmasks over the grid.
"""

import os
import sys

# Per grid size: touch mask of every cell, row and column masks, and the
# centre-first neighbour order for every tree position. A batch repeats
# sizes, so these are built once and shared by every puzzle of that size.
_SIZE_CACHE = {}


def _size_tables(R, C):
    tables = _SIZE_CACHE.get((R, C))
    if tables is not None:
        return tables
    touch = []
    for r in range(R):
        for c in range(C):
            lo = c - 1 if c > 0 else 0
            hi = c + 2 if c + 2 <= C else C
            seg = (1 << hi) - (1 << lo)
            mask = seg << (r * C)
            if r > 0:
                mask |= seg << ((r - 1) * C)
            if r + 1 < R:
                mask |= seg << ((r + 1) * C)
            touch.append(mask)
    row_bits = (1 << C) - 1
    row_mask = [row_bits << (r * C) for r in range(R)]
    col0 = ((1 << (R * C)) - 1) // row_bits
    col_mask = [col0 << c for c in range(C)]
    # Neighbour offsets in centre-first order; ties keep the order above,
    # left, right, below (the sort is stable).
    orders = []
    for r in range(R):
        for c in range(C):
            offs = [(-1, 0), (0, -1), (0, 1), (1, 0)]
            offs.sort(key=lambda rc: abs(2 * (r + rc[0]) - (R - 1))
                      + abs(2 * (c + rc[1]) - (C - 1)))
            orders.append(offs)
    tables = (touch, row_mask, col_mask, orders)
    _SIZE_CACHE[(R, C)] = tables
    return tables


def solve(R, C, rows, cols, grid):
    """Return the set of tent cells as a bitmask for one puzzle.

    rows/cols are the tent counts per row/column; grid is a list of bytes
    rows holding b'T' for a tree and b'.' for an empty cell.
    """
    touch, row_mask, col_mask, orders = _size_tables(R, C)
    cand_mask = []
    cand_cells = []
    tree_lines = []
    pot = [0] * (R + C)
    for r in range(R):
        row = grid[r]
        c = row.find(84)  # b'T'
        while c >= 0:
            mask = 0
            cells = []
            seen = 0
            lines = []
            for dr, dc in orders[r * C + c]:
                nr = r + dr
                nc = c + dc
                if not (0 <= nr < R and 0 <= nc < C):
                    continue
                if grid[nr][nc] != 46:  # b'.'
                    continue
                if rows[nr] == 0 or cols[nc] == 0:
                    continue
                cell = nr * C + nc
                bit = 1 << cell
                mask |= bit
                cells.append((bit, nr, R + nc, touch[cell]))
                for li in (nr, R + nc):
                    if not (seen >> li) & 1:
                        seen |= 1 << li
                        lines.append(li)
                        pot[li] += 1
            cand_mask.append(mask)
            cand_cells.append(cells)
            tree_lines.append(lines)
            c = row.find(84, c + 1)

    n = len(cand_mask)
    rem = rows + cols
    order = list(range(n - 1, -1, -1))
    chosen = [0] * n

    def dfs(i, forb, cand_mask=cand_mask, cand_cells=cand_cells,
            tree_lines=tree_lines, pot=pot, rem=rem, order=order,
            row_mask=row_mask, col_mask=col_mask, R=R, n=n):
        if i == n:
            return True
        not_forb = ~forb
        best_j = i
        best_cnt = 99
        best_avail = 0
        for j in range(i, n):
            avail = cand_mask[order[j]] & not_forb
            cnt = avail.bit_count()
            if cnt == 0:
                return False
            if cnt < best_cnt:
                best_cnt = cnt
                best_j = j
                best_avail = avail
                if cnt == 1:
                    break
        if best_j != i:
            order[i], order[best_j] = order[best_j], order[i]
        t = order[i]
        lines = tree_lines[t]
        # pot[li] counts unassigned trees (this one included) that have a
        # candidate cell in line li. If the line still needs more tents
        # than the other trees could supply, this tree must supply one in
        # that line; if it needs more than all of them could, backtrack.
        must_r = -1
        must_c = -1
        bad = False
        for li in lines:
            d = rem[li] - pot[li] + 1
            if d > 1:
                bad = True
                break
            if d == 1:
                if li < R:
                    if must_r >= 0:
                        bad = True
                        break
                    must_r = li
                else:
                    if must_c >= 0:
                        bad = True
                        break
                    must_c = li
        if not bad:
            for li in lines:
                pot[li] -= 1
            for bit, ri, ci, touch in cand_cells[t]:
                if not (best_avail & bit):
                    continue
                if must_r >= 0 and ri != must_r:
                    continue
                if must_c >= 0 and ci != must_c:
                    continue
                rem[ri] -= 1
                rem[ci] -= 1
                nf = forb | touch
                if rem[ri] == 0:
                    nf |= row_mask[ri]
                if rem[ci] == 0:
                    nf |= col_mask[ci - R]
                chosen[i] = bit
                if dfs(i + 1, nf):
                    return True
                rem[ri] += 1
                rem[ci] += 1
            for li in lines:
                pot[li] += 1
        if best_j != i:
            order[i], order[best_j] = order[best_j], order[i]
        return False

    dfs(0, 0)
    tents = 0
    for bit in chosen:
        tents |= bit
    return tents


def run(data):
    toks = data.split()
    pos = 0
    total = int(toks[pos])
    pos += 1
    out = []
    for _ in range(total):
        R = int(toks[pos])
        C = int(toks[pos + 1])
        pos += 2
        rows = [int(x) for x in toks[pos:pos + R]]
        pos += R
        cols = [int(x) for x in toks[pos:pos + C]]
        pos += C
        grid = toks[pos:pos + R]
        pos += R
        tents = solve(R, C, rows, cols, grid)
        for r in range(R):
            line = bytearray(grid[r])
            m = (tents >> (r * C)) & ((1 << C) - 1)
            while m:
                b = m & -m
                line[b.bit_length() - 1] = 94  # b'^'
                m ^= b
            out.append(bytes(line))
    return b"\n".join(out) + b"\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if in_dir is None and os.path.isdir("/input"):
        in_dir = "/input"
        out_dir = out_dir or "/output"
    if in_dir is not None:
        names = sorted(os.listdir(in_dir))
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as f:
            data = f.read()
        result = run(data)
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, out_name), "wb") as f:
            f.write(result)
    elif len(sys.argv) > 1:
        with open(sys.argv[1], "rb") as f:
            data = f.read()
        sys.stdout.buffer.write(run(data))
    else:
        sys.stdout.buffer.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
