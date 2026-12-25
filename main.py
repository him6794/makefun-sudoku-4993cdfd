# Sudoku solver: bitmask cand + trail undo, naked singles + hidden singles at root. makefun anchor d9dba7acc58a0df783b5c11ecde6bccfab7745f3 round 35136420
# Search branches use propagate() with the queue place() already collected (no empties rescan); hidden singles only at root.
import os, sys
from collections import deque

FULL = (1 << 9) - 1
PEERS = []
for i in range(81):
    r, c = divmod(i, 9)
    s = set()
    for k in range(9):
        s.add(r * 9 + k); s.add(k * 9 + c)
    br, bc = r // 3 * 3, c // 3 * 3
    for dr in range(3):
        for dc in range(3):
            s.add((br + dr) * 9 + bc + dc)
    s.discard(i)
    PEERS.append(tuple(s))

UNITS = []
for r in range(9):
    UNITS.append(tuple(r*9+c for c in range(9)))
for c in range(9):
    UNITS.append(tuple(r*9+c for r in range(9)))
for br in range(0, 9, 3):
    for bc in range(0, 9, 3):
        UNITS.append(tuple((br+dr)*9+bc+dc for dr in range(3) for dc in range(3)))

def solve_puzzle(line):
    board = bytearray(81)
    rows = [0]*9; cols = [0]*9; boxes = [0]*9
    cand = [0]*81
    empties = []
    for i, ch in enumerate(line[:81]):
        if ch == '0' or ch == '.':
            empties.append(i)
        else:
            v = ord(ch) - 49
            board[i] = v + 1
            r, c = divmod(i, 9)
            rows[r] |= 1 << v; cols[c] |= 1 << v; boxes[(r//3)*3 + c//3] |= 1 << v
    for i in empties:
        r, c = divmod(i, 9)
        cand[i] = FULL & ~(rows[r] | cols[c] | boxes[(r//3)*3 + c//3])

    def place(i, bit, trail, queue, trail2):
        r, c = divmod(i, 9); b = (r//3)*3 + c//3
        board[i] = bit.bit_length()
        rows[r] |= bit; cols[c] |= bit; boxes[b] |= bit
        trail.append(i)
        for p in PEERS[i]:
            if cand[p] & bit:
                trail2.append((p, bit))
                cand[p] &= ~bit
                if cand[p] == 0:
                    return False
                if cand[p].bit_count() == 1:
                    queue.append(p)
        return True

    def propagate(trail, trail2, queue=None, hidden=True):
        if queue is None:
            queue = deque(i for i in empties if board[i] == 0 and cand[i] and cand[i].bit_count() == 1)
        while True:
            while queue:
                i = queue.popleft()
                if board[i] or cand[i].bit_count() != 1:
                    continue
                if not place(i, cand[i], trail, queue, trail2):
                    return False
            if not hidden:
                return True
            # hidden singles scan
            found = False
            for unit in UNITS:
                # digit already placed in this unit -> skip its scan
                placed_mask = 0
                for i in unit:
                    if board[i]:
                        placed_mask |= 1 << (board[i] - 1)
                for bit in range(1, 10):
                    b = 1 << (bit - 1)
                    if placed_mask & b:
                        continue
                    occ = -1; cnt = 0
                    for i in unit:
                        if board[i] == 0 and cand[i] & b:
                            occ = i; cnt += 1
                            if cnt > 1: break
                    if cnt == 1 and cand[occ] != b:
                        if not place(occ, b, trail, queue, trail2):
                            return False
                        found = True
            if not found:
                return True

    def undo(trail, trail2, mark, mark2):
        while len(trail) > mark:
            i = trail.pop()
            r, c = divmod(i, 9); b = (r//3)*3 + c//3
            bit = 1 << (board[i] - 1)
            rows[r] ^= bit; cols[c] ^= bit; boxes[b] ^= bit
            board[i] = 0
        while len(trail2) > mark2:
            p, bit = trail2.pop()
            cand[p] |= bit

    def dfs(trail, trail2):
        if not any(board[i] == 0 for i in empties):
            return True
        best = -1; best_cnt = 10; best_mask = 0
        for i in empties:
            if board[i] == 0:
                cnt = cand[i].bit_count()
                if cnt < best_cnt:
                    best_cnt = cnt; best = i; best_mask = cand[i]
                    if cnt <= 1:
                        break
        if best < 0 or best_cnt == 0:
            return False
        mark = len(trail); mark2 = len(trail2)
        m = best_mask
        while m:
            bit = m & -m; m ^= bit
            q = deque()
            if place(best, bit, trail, q, trail2) and propagate(trail, trail2, q, hidden=False):
                if dfs(trail, trail2):
                    return True
            undo(trail, trail2, mark, mark2)
        return False

    trail = []; trail2 = []
    if propagate(trail, trail2):
        dfs(trail, trail2)
    return "".join(chr(b + 48) for b in board)

def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if os.path.isdir(in_dir):
        for name in sorted(os.listdir(in_dir)):
            if not name.endswith(".in"): continue
            with open(os.path.join(in_dir, name), "r", encoding="utf-8") as fh:
                lines = [ln.strip() for ln in fh if ln.strip()]
            os.makedirs(out_dir, exist_ok=True)
            with open(os.path.join(out_dir, name[:-3] + ".out"), "w", encoding="utf-8") as fh:
                fh.write("\n".join(solve_puzzle(ln) for ln in lines) + "\n")
        return
    data = sys.stdin.read()
    lines = [ln.strip() for ln in data.splitlines() if ln.strip()]
    sys.stdout.write("\n".join(solve_puzzle(ln) for ln in lines) + "\n")

if __name__ == "__main__":
    main()
