import os

# ---------------------------------------------------------------------------
# Hitori solver: bitmask constraint propagation + connectivity pruning + DFS.
#
# The board is mapped onto a padded bit plane: cell (r, c) is bit r*(C+1)+c,
# so one row occupies C bits and one column is a stride of C+1 bits.  That
# keeps horizontal and vertical adjacency apart in a single integer, so the
# whole neighbourhood / flood fill / cut test is a handful of shifts.
# ---------------------------------------------------------------------------

_TBL = []
for _d in range(9):
    _t = bytearray(256)
    _t[49 + _d] = 1
    _TBL.append(bytes(_t))

_GEOM = {}


def _rep(v, period, width):
    m = 0
    k = 0
    while period * k < width:
        m |= v << (period * k)
        k += 1
    return m


def _geom(R, C):
    key = (R, C)
    g = _GEOM.get(key)
    if g is None:
        S = C + 1
        M = R * S
        ROWM = []
        for r in range(R):
            m = 0
            for c in range(C):
                m |= 1 << (r * S + c)
            ROWM.append(m)
        COLM = []
        for c in range(C):
            m = 0
            for r in range(R):
                m |= 1 << (r * S + c)
            COLM.append(m)
        COLLAST = 0
        for r in range(R):
            COLLAST |= 1 << (r * S + C - 1)
        CELLS = [r * S + c for r in range(R) for c in range(C)]
        nbr = [()] * M
        NBM = [0] * M
        for r in range(R):
            for c in range(C):
                i = r * S + c
                lst = []
                nb = 0
                if r:
                    lst.append(i - S)
                    nb |= 1 << (i - S)
                if r + 1 < R:
                    lst.append(i + S)
                    nb |= 1 << (i + S)
                if c:
                    lst.append(i - 1)
                    nb |= 1 << (i - 1)
                if c + 1 < C:
                    lst.append(i + 1)
                    nb |= 1 << (i + 1)
                nbr[i] = tuple(lst)
                NBM[i] = nb
        ALLM = 0
        for i in CELLS:
            ALLM |= 1 << i
        LINEM = [0] * M
        for r in range(R):
            rm = ROWM[r]
            for c in range(C):
                LINEM[r * S + c] = rm | COLM[c]
        BIT = [1 << i for i in range(M)]
        # masks for squeezing one byte per cell down to one bit per cell
        W = 64
        while W < 8 * M:
            W <<= 1
        masks = []
        L = 1
        for _ in range(W.bit_length() - 4):
            masks.append((7 * L, _rep((1 << (2 * L)) - 1, 16 * L, W)))
            L <<= 1
        g = (S, M, ALLM, tuple(CELLS), nbr, (R >> 1) * S + (C >> 1),
             ROWM, COLM, NBM, BIT, LINEM, COLLAST, tuple(masks))
        _GEOM[key] = g
    return g


def solve(R, C, rows):
    (S, M, ALLM, CELLS, nbr, MID, ROWM, COLM, NBM, BIT, LINEM, COLLAST,
     MASKS) = _geom(R, C)

    # one bitmask per digit: every cell holding that digit
    bb = ''.join(row + '\n' for row in rows).encode('latin1')
    DIGM = []
    for d in range(9):
        x = int.from_bytes(bb.translate(_TBL[d]), 'little')
        for sh, m in MASKS:
            x = (x | (x >> sh)) & m
        DIGM.append(x)

    # pm[i]: the same-digit rivals of cell i in its row and column
    pm = [0] * M
    pl = [()] * M
    cnt0 = [0] * M
    stack0 = []
    for i in CELLS:
        q = (DIGM[bb[i] - 49] & LINEM[i]) ^ BIT[i]
        pm[i] = q
        if q:
            lst = []
            x = q
            while x:
                low = x & -x
                x ^= low
                lst.append(low.bit_length() - 1)
            pl[i] = tuple(lst)
            cnt0[i] = len(lst)
        else:
            stack0.append((i, 1))

    # the two gap rules: equal digits side by side shade every other copy,
    # equal digits one cell apart leave the cell between them unshaded
    for D in DIGM:
        if not D:
            continue
        a = D & (D >> 1)
        while a:
            low = a & -a
            a ^= low
            o = D & ROWM[(low.bit_length() - 1) // S] & ~(low | (low << 1))
            while o:
                lo2 = o & -o
                o ^= lo2
                stack0.append((lo2.bit_length() - 1, 2))
        g = D & (D >> 2) & ~COLLAST
        while g:
            low = g & -g
            g ^= low
            stack0.append((low.bit_length(), 1))
        a = D & (D >> S)
        while a:
            low = a & -a
            a ^= low
            o = D & COLM[(low.bit_length() - 1) % S] & ~(low | (low << S))
            while o:
                lo2 = o & -o
                o ^= lo2
                stack0.append((lo2.bit_length() - 1, 2))
        g = D & (D >> (2 * S))
        while g:
            low = g & -g
            g ^= low
            stack0.append((low.bit_length() - 1 + S, 1))

    st0 = [0] * M

    def propagate(stack, st, cnt, uns, bm):
        push = stack.append
        while stack:
            i, v = stack.pop()
            s = st[i]
            if s:
                if s != v:
                    return False, uns, bm
                continue
            st[i] = v
            uns ^= BIT[i]
            if v == 1:
                # unshaded: every rival must be shaded
                for p in pl[i]:
                    sp = st[p]
                    if sp == 0:
                        push((p, 2))
                    elif sp == 1:
                        return False, uns, bm
            else:
                # shaded: neighbours unshaded, and one rival fewer for each peer
                bm |= BIT[i]
                for q in nbr[i]:
                    sq = st[q]
                    if sq == 0:
                        push((q, 1))
                    elif sq == 2:
                        return False, uns, bm
                for p in pl[i]:
                    c = cnt[p] - 1
                    cnt[p] = c
                    if c == 0 and st[p] == 0:
                        push((p, 1))
        return True, uns, bm

    def analyze(stack, st, uns, bm, lastnb):
        nb = ALLM & ~bm
        if nb == lastnb:
            return 2, nb
        if not nb:
            return 0, nb
        a = nb >> MID
        a &= -a
        if a:
            a <<= MID
        else:
            a = nb & -nb
        reach = a
        layers = [a]
        while reach != nb:
            new = (reach | (reach << 1) | (reach >> 1)
                   | (reach << S) | (reach >> S)) & nb
            if new == reach:
                return 0, nb
            reach = new
            layers.append(reach)
        if not uns:
            return 2, nb
        U = nb << S
        D = nb >> S
        L = nb << 1
        Rt = nb >> 1
        UL = nb << (S + 1)
        UR = nb << (S - 1)
        DL = nb >> (S - 1)
        DR = nb >> (S + 1)
        eUL = U & L & UL
        eUR = U & Rt & UR
        eDL = D & L & DL
        eDR = D & Rt & DR
        at2 = (U & D) | (U & L) | (U & Rt) | (D & L) | (D & Rt) | (L & Rt)
        safe = (~at2
                | (U & L & ~D & ~Rt & eUL)
                | (U & Rt & ~D & ~L & eUR)
                | (D & L & ~U & ~Rt & eDL)
                | (D & Rt & ~U & ~L & eDR)
                | (U & D & L & ~Rt & eUL & eDL)
                | (U & D & Rt & ~L & eUR & eDR)
                | (U & L & Rt & ~D & eUL & eUR)
                | (D & L & Rt & ~U & eDL & eDR)
                | (U & D & L & Rt & ((eUL & eUR & eDL) | (eUL & eUR & eDR)
                                    | (eUL & eDL & eDR) | (eUR & eDL & eDR))))
        cand = uns & ~safe
        forced = 0
        nlay = len(layers)
        while cand:
            low = cand & -cand
            cand ^= low
            t = NBM[low.bit_length() - 1] & nb
            if not t:
                continue
            lo = 0
            hi = nlay - 1
            while lo < hi:
                mid = (lo + hi) >> 1
                if layers[mid] & low:
                    hi = mid
                else:
                    lo = mid + 1
            if lo:
                reach = layers[lo - 1] & nb
            else:
                reach = t & -t
            nb2 = nb & ~low
            while True:
                if reach & t == t:
                    break
                new = (reach | (reach << 1) | (reach >> 1)
                       | (reach << S) | (reach >> S)) & nb2
                if new == reach:
                    forced |= low
                    break
                reach = new
        if not forced:
            return 2, nb
        while forced:
            low = forced & -forced
            forced ^= low
            i = low.bit_length() - 1
            if st[i] == 2:
                return 0, nb
            stack.append((i, 1))
        return 1, nb

    def search(stack, st, cnt, uns, bm, lastnb):
        while True:
            ok, uns, bm = propagate(stack, st, cnt, uns, bm)
            if not ok:
                return None
            res, nb = analyze(stack, st, uns, bm, lastnb)
            if res == 0:
                return None
            lastnb = nb
            if res == 2:
                break
        best = -1
        bc = 0
        for i in CELLS:
            if st[i] == 0:
                c = cnt[i]
                if c > bc:
                    bc = c
                    best = i
        if best < 0:
            return bm
        st2 = st[:]
        cnt2 = cnt[:]
        res = search([(best, 1)], st2, cnt2, uns, bm, lastnb)
        if res is not None:
            return res
        st2 = st[:]
        cnt2 = cnt[:]
        return search([(best, 2)], st2, cnt2, uns, bm, lastnb)

    return search(stack0, st0, cnt0, ALLM, 0, -1)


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
        rows = [ln.strip() for ln in lines[i + 1:i + 1 + R]]
        i += 1 + R
        S = C + 1
        bm = solve(R, C, rows)
        if bm is None:
            raise SystemExit('no solution')
        full = (1 << C) - 1
        for r in range(R):
            row = rows[r]
            m = (bm >> (r * S)) & full
            if m:
                out.append(''.join('#' if (m >> j) & 1 else row[j] for j in range(C)))
            else:
                out.append(row)
    with open(os.path.join(outdir, name + '.out'), 'w') as fh:
        fh.write('\n'.join(out))
        fh.write('\n')


main()
