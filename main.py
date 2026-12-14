import os

BITS = tuple(1 << i for i in range(40))


def solve_mask(mask, adj):
    total = 0
    while mask:
        seed = mask & -mask
        comp = seed
        frontier = seed
        while frontier:
            nxt = 0
            f = frontier
            while f:
                b = f & -f
                nxt |= adj[b.bit_length() - 1]
                f ^= b
            frontier = nxt & mask & ~comp
            comp |= frontier
        mask ^= comp
        total += solve_comp(comp, adj)
    return total


def solve_comp(comp, adj):
    # vertex list
    verts = []
    m = comp
    while m:
        b = m & -m
        verts.append(b.bit_length() - 1)
        m ^= b
    n = len(verts)
    if n == 1:
        return 0
    degsum = 0
    for v in verts:
        degsum += (adj[v] & comp).bit_count()
    if degsum == n * (n - 1):
        return n - 1

    # bipartite check (bit BFS by levels)
    seed = comp & -comp
    color0 = seed
    color1 = 0
    seen = seed
    frontier = seed
    cur = seed  # colour class of frontier
    bipartite = True
    while frontier:
        nxt = 0
        f = frontier
        while f:
            b = f & -f
            nxt |= adj[b.bit_length() - 1]
            f ^= b
        nxt &= comp
        if nxt & cur:
            bipartite = False
            break
        new = nxt & ~seen
        if frontier & color0:
            color1 |= new
            cur = color1
        else:
            color0 |= new
            cur = color0
        seen |= new
        frontier = new

    if bipartite:
        # König: tau = maximum matching (Kuhn)
        match_r = [-1] * 40

        def dfs(u, visited):
            nb = adj[u] & comp
            while nb:
                b = nb & -nb
                w = b.bit_length() - 1
                nb ^= b
                if visited[0] >> w & 1:
                    continue
                visited[0] |= b
                mu = match_r[w]
                if mu < 0 or dfs(mu, visited):
                    match_r[w] = u
                    return True
            return False

        matching = 0
        mm = color0
        while mm:
            b = mm & -mm
            u = b.bit_length() - 1
            mm ^= b
            if dfs(u, [0]):
                matching += 1
        return matching

    # leaf / isolated / degree-2-triangle reductions
    add = 0
    m = comp
    changed = True
    while changed:
        changed = False
        mm = m
        while mm:
            b = mm & -mm
            v = b.bit_length() - 1
            mm ^= b
            nb = adj[v] & m
            d = nb.bit_count()
            if d == 0:
                m ^= b
                changed = True
            elif d == 1:
                add += 1
                m &= ~(b | nb)
                changed = True
                break
            elif d == 2:
                b1 = nb & -nb
                a = b1.bit_length() - 1
                c = (nb ^ b1).bit_length() - 1
                if adj[a] >> c & 1:
                    add += 2
                    m &= ~(b | nb)
                    changed = True
                    break
    if m != comp:
        if not m:
            return add
        return add + solve_mask(m, adj)

    # general: tau = n - alpha, alpha = max clique in complement (Tomita MCQ, bitmask colouring)
    cadj = [0] * 40
    for v in verts:
        cadj[v] = comp ^ adj[v] ^ (1 << v)
    best = 0

    def expand(rsize, pmask):
        nonlocal best
        # greedy colouring of pmask in complement graph
        ordered = []
        colors = []
        un = pmask
        color = 0
        while un:
            color += 1
            avail = un
            while avail:
                v = avail.bit_length() - 1
                b = 1 << v
                ordered.append(v)
                colors.append(color)
                un &= ~b
                avail &= ~(b | cadj[v])
        remaining = pmask
        for i in range(len(ordered) - 1, -1, -1):
            if rsize + colors[i] <= best:
                return
            v = ordered[i]
            newmask = remaining & cadj[v]
            if newmask:
                expand(rsize + 1, newmask)
            elif rsize + 1 > best:
                best = rsize + 1
            remaining &= ~(1 << v)

    # root colouring for greedy lower bounds + bound check
    ordered = []
    colors = []
    un = comp
    color = 0
    while un:
        color += 1
        avail = un
        while avail:
            v = avail.bit_length() - 1
            b = 1 << v
            ordered.append(v)
            colors.append(color)
            un &= ~b
            avail &= ~(b | cadj[v])
    for seq in (reversed(ordered), ordered):
        cand = comp
        cnt = 0
        for v in seq:
            if cand >> v & 1:
                cnt += 1
                cand &= cadj[v]
        if cnt > best:
            best = cnt
    if colors[-1] > best:
        expand(0, comp)
    return n - best

def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    nums = list(map(int, data.split()))
    pos = 1
    out = []
    bits = BITS
    for _ in range(nums[0]):
        n = nums[pos]
        m_edges = nums[pos + 1]
        pos += 2
        adj = [0] * n
        for _ in range(m_edges):
            u = nums[pos]
            v = nums[pos + 1]
            pos += 2
            adj[u] |= bits[v]
            adj[v] |= bits[u]
        mask = 0
        for v in range(n):
            if adj[v]:
                mask |= bits[v]
        out.append(str(solve_mask(mask, adj)) if mask else "0")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
        fh.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
