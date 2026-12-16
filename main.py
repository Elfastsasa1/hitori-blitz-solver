import os

NBRS = {}


def solve(R, C, rows):
    N = R * C
    d = [0] * N
    for r in range(R):
        row = rows[r]
        base = r * C
        for c in range(C):
            d[base + c] = ord(row[c]) - 49

    nbrs = NBRS.get((R, C))
    if nbrs is None:
        nbrs = [None] * N
        for r in range(R):
            base = r * C
            for c in range(C):
                i = base + c
                lst = []
                if r:
                    lst.append(i - C)
                if r + 1 < R:
                    lst.append(i + C)
                if c:
                    lst.append(i - 1)
                if c + 1 < C:
                    lst.append(i + 1)
                nbrs[i] = lst
        NBRS[(R, C)] = nbrs

    peers = [[] for _ in range(N)]
    stack = []
    # rows
    for r in range(R):
        base = r * C
        by = [[] for _ in range(9)]
        for c in range(C):
            by[d[base + c]].append(base + c)
        for lst in by:
            k = len(lst)
            if k < 2:
                continue
            for a in range(k):
                ia = lst[a]
                for b in range(a + 1, k):
                    ib = lst[b]
                    peers[ia].append(ib)
                    peers[ib].append(ia)
                    gap = ib - ia
                    if gap == 1:
                        for m in range(k):
                            if m != a and m != b:
                                stack.append((lst[m], 2))
                    elif gap == 2:
                        stack.append((ia + 1, 1))
    # columns
    for c in range(C):
        by = [[] for _ in range(9)]
        for r in range(R):
            by[d[r * C + c]].append(r * C + c)
        for lst in by:
            k = len(lst)
            if k < 2:
                continue
            for a in range(k):
                ia = lst[a]
                for b in range(a + 1, k):
                    ib = lst[b]
                    peers[ia].append(ib)
                    peers[ib].append(ia)
                    gap = (ib - ia) // C
                    if gap == 1:
                        for m in range(k):
                            if m != a and m != b:
                                stack.append((lst[m], 2))
                    elif gap == 2:
                        stack.append((ia + C, 1))

    cnt0 = [len(p) for p in peers]
    state = [0] * N
    return dfs(state, cnt0, stack, peers, nbrs, N)


def propagate(state, cnt, stack, peers, nbrs):
    pop = stack.pop
    append = stack.append
    while stack:
        i, v = pop()
        s = state[i]
        if s:
            if s != v:
                return False
            continue
        state[i] = v
        if v == 1:
            for j in peers[i]:
                sj = state[j]
                if sj == 0:
                    append((j, 2))
                elif sj == 1:
                    return False
        else:
            for j in nbrs[i]:
                sj = state[j]
                if sj == 0:
                    append((j, 1))
                elif sj == 2:
                    return False
            for j in peers[i]:
                c = cnt[j] - 1
                cnt[j] = c
                if c == 0 and state[j] == 0:
                    append((j, 1))
    return True


def cuts(state, nbrs, N):
    """Articulation points of the non-black cells, and the component count."""
    index = [0] * N
    low = [0] * N
    arts = []
    comps = 0
    timer = 0
    for root in range(N):
        if state[root] == 2 or index[root]:
            continue
        comps += 1
        # iterative DFS
        stack = [(root, -1, 0)]
        index[root] = low[root] = timer = timer + 1
        children = 0
        while stack:
            i, parent, k = stack.pop()
            nb = nbrs[i]
            advanced = False
            while k < len(nb):
                j = nb[k]
                k += 1
                if state[j] == 2 or j == parent:
                    continue
                if index[j]:
                    if index[j] < low[i]:
                        low[i] = index[j]
                else:
                    stack.append((i, parent, k))
                    index[j] = low[j] = timer = timer + 1
                    if i == root:
                        children += 1
                    stack.append((j, i, 0))
                    advanced = True
                    break
            if advanced:
                continue
            # i finished
            if i != root:
                if low[i] < low[parent]:
                    low[parent] = low[i]
                if parent != root and low[i] >= index[parent]:
                    arts.append(parent)
        if children > 1:
            arts.append(root)
    return comps, arts


def dfs(state, cnt, stack, peers, nbrs, N):
    while True:
        if not propagate(state, cnt, stack, peers, nbrs):
            return None
        comps, arts = cuts(state, nbrs, N)
        if comps != 1:
            return None
        pushed = False
        for i in arts:
            if state[i] == 0:
                stack.append((i, 1))
                pushed = True
        if not pushed:
            break
    best = -1
    bestc = 0
    for i in range(N):
        if state[i] == 0:
            c = cnt[i]
            if c > bestc:
                bestc = c
                best = i
    if best < 0:
        return state
    for v in (1, 2):
        s2 = state[:]
        c2 = cnt[:]
        st = [(best, v)]
        if propagate(s2, c2, st, peers, nbrs):
            r = dfs(s2, c2, st, peers, nbrs, N)
            if r is not None:
                return r
    return None


def main():
    indir = os.environ.get('MAKEFUN_INPUT_DIR') or '/input'
    outdir = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    name = None
    for f in os.listdir(indir):
        if f.endswith('.in'):
            name = f[:-3]
            break
    if name is None:
        raise SystemExit('no input file in ' + indir)
    with open(os.path.join(indir, name + '.in'), 'rb') as fh:
        lines = fh.read().decode('latin1').split('\n')
    out = []
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        parts = line.split()
        R = int(parts[0])
        C = int(parts[1])
        rows = lines[i + 1:i + 1 + R]
        i += 1 + R
        state = solve(R, C, rows)
        if state is None:
            raise SystemExit('no solution')
        for r in range(R):
            base = r * C
            row = rows[r]
            out.append(''.join('#' if state[base + c] == 2 else row[c] for c in range(C)))
    with open(os.path.join(outdir, name + '.out'), 'w') as fh:
        fh.write('\n'.join(out))
        fh.write('\n')


main()
