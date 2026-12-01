"""Standalone re-run of an LPX counterexample D_l from a gadget. Python 3 standard library only.
  python verify_dl.py GADGET.json L          (GADGET.json: {"arcs": [[u, v], ...], "T": [...], "X": [...]})
  python verify_dl.py paper 28               (the 14-vertex gadget of arXiv 2611.36316, Section 2)
Builds D_l as in arXiv 2611.36316 Sections 3-4 (with the gadget's m in place of 12) and checks, with no solver:
 (A) the longest path of D_l has exactly l vertices: exact, by enumerating every simple path inside each block and
     chaining blocks along z_1 -> ... -> z_l (checked first: these are the only arcs between blocks, so a path
     meets Z in one consecutive run).
 (B) no stable set meets every longest path, by a certificate checked line by line:
     - P_Z = z_1 ... z_l is a longest path, so a hitting stable set S contains some z_i;
     - z_i is adjacent to every vertex of its block except the three T-vertices (checked), so S meets the block
       only inside T^i; T^i is pairwise adjacent (checked), so S meets the block in at most one t;
     - for every i and every t in T^i, a path of order l inside the block, avoiding z_i and t, is exhibited and
       verified arc by arc. S misses it: contradiction. So no hitting stable set exists.
Prints PASS only if (A) and (B) both hold. Every exhibited path is printed in the JSON with --dump."""
import json, sys


def paper_gadget():
    t, u, x, w, p, pp = (lambda i: i % 3), (lambda i: 3 + i % 3), (lambda i: 6 + i % 3), (lambda i: 9 + i % 3), 12, 13
    arcs = [(p, pp)]
    for i in range(3):
        arcs += [(t(i), t(i + 1)), (t(i), u(i)), (u(i), t(i + 1)), (u(i), x(i + 1)), (x(i), u(i)), (x(i), w(i)),
                 (w(i), x(i + 1)), (w(i), p), (pp, w(i))]
    return arcs, [0, 1, 2], [6, 7, 8]


def paths(n, out, allowed):
    for s in range(n):
        if not allowed >> s & 1:
            continue
        stack = [(s, 1 << s, 1, (s,))]
        while stack:
            v, mask, k, seq = stack.pop()
            yield s, v, k, seq
            for w in out[v]:
                if allowed >> w & 1 and not mask >> w & 1:
                    stack.append((w, mask | 1 << w, k + 1, seq + (w,)))


def m_of(g, arcs, X):
    out = [[] for _ in range(g)]
    for a, b in arcs:
        out[a].append(b)
    return max(k for s, v, k, _ in paths(g, out, (1 << g) - 1) if s in X)


def build(arcs, T, X, l):
    g = 1 + max(max(a) for a in arcs)
    m = m_of(g, arcs, set(X))
    D, blocks, nxt = [], [], 0
    for i in range(1, l + 1):
        k = max(i, l + 1 - i)
        if k - m < 1:
            sys.exit("k %d <= m %d: the template does not build at l %d" % (k, m, l))
        Gv = list(range(nxt, nxt + g))
        Lv = list(range(nxt + g, nxt + g + k - m))
        Rv = list(range(Lv[-1] + 1, Lv[-1] + 1 + l - k))
        z = Lv[-1] + 1 + l - k
        loc = [(Gv[a], Gv[b]) for a, b in arcs] + list(zip(Lv, Lv[1:])) + [(Lv[-1], Gv[x]) for x in X]
        if Rv:
            loc += [(Gv[t], Rv[0]) for t in T] + list(zip(Rv, Rv[1:]))
        loc += [(v, z) for v in Lv] + [(Gv[v], z) for v in range(g) if v not in T] + [(z, b) for b in Rv]
        if 2 * i < l + 1:
            loc = [(b, a) for a, b in loc]
        D += loc
        blocks.append({"verts": list(range(nxt, z + 1)), "z": z, "T": [Gv[t] for t in T]})
        nxt = z + 1
    Z = [b["z"] for b in blocks]
    D += list(zip(Z, Z[1:]))
    return nxt, D, blocks, Z, m, g


def main():
    src, l = sys.argv[1], int(sys.argv[2])
    if src == "paper":
        arcs, T, X = paper_gadget()
    else:
        J = json.load(open(src))
        arcs, T, X = [tuple(a) for a in J["arcs"]], J["T"], J["X"]
    n, D, blocks, Z, m, g = build(arcs, T, X, l)
    A = set(D)
    rep = {"label": "TRIAGE", "g": g, "m": m, "l": l, "vertices": n, "arcs": len(A),
           "oriented": not any((b, a) in A for a, b in A)}
    where = {v: bi for bi, b in enumerate(blocks) for v in b["verts"]}
    zpos = {z: j for j, z in enumerate(Z)}
    rep["only_Z_arcs_cross"] = all(where[a] == where[b] or (a in zpos and b in zpos and zpos[b] == zpos[a] + 1)
                                   for a, b in A)
    # (A) exact longest path
    lam, info = 0, []
    for b in blocks:
        idx = {v: j for j, v in enumerate(b["verts"])}
        out = [[] for _ in b["verts"]]
        for a, c in A:
            if a in idx and c in idx:
                out[idx[a]].append(idx[c])
        zl = idx[b["z"]]
        best = {"in": 0, "end": 0, "start": 0}
        for s, v, k, seq in paths(len(out), out, (1 << len(out)) - 1):
            best["in"] = max(best["in"], k)
            if v == zl:
                best["end"] = max(best["end"], k)
            if s == zl:
                best["start"] = max(best["start"], k)
        info.append(best)
        lam = max(lam, best["in"])
    for i in range(l):
        for j in range(i + 1, l):
            lam = max(lam, info[i]["end"] + (j - i - 1) + info[j]["start"])
    rep["lambda"] = lam
    # (B) certificate
    cert_ok, dump = lam == l, {"P_Z": Z, "blocks": []}
    for bi, b in enumerate(blocks):
        z, Ti = b["z"], b["T"]
        nbr = {a for a, c in A if c == z} | {c for a, c in A if a == z}
        others = [v for v in b["verts"] if v != z and v not in Ti]
        adj_ok = all(v in nbr for v in others) and not any(t in nbr for t in Ti)
        tri_ok = all((a, c) in A or (c, a) in A for a in Ti for c in Ti if a != c)
        rows = {"i": bi + 1, "z_adjacent_to_all_but_T": adj_ok, "T_pairwise_adjacent": tri_ok, "paths": {}}
        idx = {v: j for j, v in enumerate(b["verts"])}
        out = [[] for _ in b["verts"]]
        for a, c in A:
            if a in idx and c in idx:
                out[idx[a]].append(idx[c])
        for t in Ti:
            allowed = ((1 << len(out)) - 1) & ~(1 << idx[z]) & ~(1 << idx[t])
            P = next((seq for _, _, k, seq in paths(len(out), out, allowed) if k == l), None)
            P = None if P is None else [b["verts"][q] for q in P]
            ok = (P is not None and len(set(P)) == l and t not in P and z not in P and all(v in idx for v in P)
                  and all((a, c) in A for a, c in zip(P, P[1:])))
            rows["paths"][t] = P if "--dump" in sys.argv else ok
            cert_ok = cert_ok and ok
        cert_ok = cert_ok and adj_ok and tri_ok
        dump["blocks"].append(rows)
    rep["Z_path_ok"] = all((a, c) in A for a, c in zip(Z, Z[1:])) and len(Z) == l
    rep["certificate_B"] = cert_ok and rep["Z_path_ok"]
    rep["PASS"] = rep["oriented"] and rep["only_Z_arcs_cross"] and lam == l and rep["certificate_B"]
    if "--dump" in sys.argv:
        rep["certificate"] = dump
    else:
        rep["blocks_failing"] = [r["i"] for r in dump["blocks"]
                                 if not (r["z_adjacent_to_all_but_T"] and r["T_pairwise_adjacent"]
                                         and all(r["paths"].values()))]
    print(json.dumps(rep, default=str))
    print("TRIAGE verify_dl", "PASS" if rep["PASS"] else "FAIL")


if __name__ == "__main__":
    main()
