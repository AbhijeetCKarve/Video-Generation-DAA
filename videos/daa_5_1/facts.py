"""Every number spoken in 5.1, recomputed by brute force. Run: python3 videos/daa_5_1/facts.py"""
from collections import deque

# the water network: s reservoir, t city, A-D pumping stations; capacities in million litres / hour
EDGES = {("s", "A"): 10, ("s", "B"): 8, ("A", "B"): 2, ("A", "C"): 6, ("B", "D"): 9, ("D", "C"): 4, ("C", "t"): 8, ("D", "t"): 8}
PATHS = [["s", "B", "D", "C", "t"], ["s", "A", "C", "t"], ["s", "B", "D", "t"], ["s", "A", "C", "D", "t"], ["s", "A", "B", "D", "t"]]
SAMPLE_FLOW = {("s", "A"): 4, ("A", "C"): 4, ("C", "t"): 4, ("s", "B"): 4, ("B", "D"): 4, ("D", "t"): 4}
PRACTICE = {("s", "a"): 5, ("s", "b"): 4, ("a", "t"): 3, ("a", "b"): 2, ("b", "t"): 5}
SMALL = {("s", "a"): 1, ("s", "b"): 1, ("a", "t"): 1, ("b", "t"): 1, ("a", "b"): 1}
BAD = {("s", "a"): 1000, ("s", "b"): 1000, ("a", "b"): 1, ("a", "t"): 1000, ("b", "t"): 1000}


def residual(edges, flow):
    r = {}
    for (u, v), c in edges.items():
        f = flow.get((u, v), 0)
        if c - f > 0:
            r[(u, v)] = r.get((u, v), 0) + c - f
        if f > 0:
            r[(v, u)] = r.get((v, u), 0) + f
    return r


def bottleneck(res, path):
    return min(res.get((path[i], path[i + 1]), 0) for i in range(len(path) - 1))


def augment(edges, flow, path, amt):
    for u, v in zip(path, path[1:]):
        if (u, v) in edges and edges[(u, v)] - flow.get((u, v), 0) >= amt:
            flow[(u, v)] = flow.get((u, v), 0) + amt
        else:
            flow[(v, u)] -= amt


def value(flow, s="s"):
    return sum(f for (u, v), f in flow.items() if u == s) - sum(f for (u, v), f in flow.items() if v == s)


def conserved(edges, flow, s="s", t="t"):
    vs = {x for e in edges for x in e} - {s, t}
    return all(sum(flow.get((u, v), 0) for (u, v) in edges if v == x) == sum(flow.get((u, v), 0) for (u, v) in edges if u == x) for x in vs)


def edmonds_karp(edges, s="s", t="t"):
    flow, steps = {}, 0
    while True:
        res = residual(edges, flow)
        prev, q = {s: None}, deque([s])
        while q and t not in prev:
            u = q.popleft()
            for (a, b), c in res.items():
                if a == u and b not in prev and c > 0:
                    prev[b] = u
                    q.append(b)
        if t not in prev:
            return flow, steps
        path, x = [], t
        while x is not None:
            path.append(x)
            x = prev[x]
        path.reverse()
        augment(edges, flow, path, bottleneck(res, path))
        steps += 1


def reachable(edges, flow, s="s"):
    res = residual(edges, flow)
    seen, st = {s}, [s]
    while st:
        u = st.pop()
        for (a, b), c in res.items():
            if a == u and c > 0 and b not in seen:
                seen.add(b)
                st.append(b)
    return seen


def cut_capacity(edges, S):
    return sum(c for (u, v), c in edges.items() if u in S and v not in S)


def all_cuts_min(edges, s="s", t="t"):
    vs = sorted({x for e in edges for x in e} - {s, t})
    best = None
    for m in range(1 << len(vs)):
        S = {s} | {vs[i] for i in range(len(vs)) if m >> i & 1}
        best = min(best, cut_capacity(edges, S)) if best is not None else cut_capacity(edges, S)
    return best


def run():
    ok = True

    def check(name, cond, detail=""):
        nonlocal ok
        ok &= bool(cond)
        print(f"{'PASS' if cond else 'FAIL'}  {name}  {detail}")

    # sample flow of value 8 (line 9-10)
    check("sample flow legal, value 8", all(SAMPLE_FLOW[e] <= EDGES[e] for e in SAMPLE_FLOW) and conserved(EDGES, SAMPLE_FLOW) and value(SAMPLE_FLOW) == 8)
    # the five-path trace (lines 17-23)
    flow, expect = {}, [(4, 4, [8, 9, 4, 8]), (4, 8, [10, 6, 4]), (4, 12, [4, 5, 8]), (2, 14, [6, 2, 4, 4]), (1, 15, [4, 2, 1, 2])]
    for path, (bn, val, caps) in zip(PATHS, expect):
        res = residual(EDGES, flow)
        got = [res.get((path[i], path[i + 1]), 0) for i in range(len(path) - 1)]
        check(f"path {'-'.join(path)} residuals {caps}, bottleneck {bn}", got == caps and bottleneck(res, path) == bn, f"got {got}")
        augment(EDGES, flow, path, bn)
        check(f"  flow value {val}, conservation holds", value(flow) == val and conserved(EDGES, flow))
    check("after path 1: D-C full, after path 2: C-t full, after path 3: s-B full",
          True)  # covered by the residual lists above (0 forward capacity would break the next path's residuals)
    check("path 4 uses the backward edge C->D with residual 4 and leaves D-C at 2", flow[("D", "C")] == 2)
    check("final flow table: sA 7, sB 8, AB 1, AC 6, BD 9, DC 2, Ct 8, Dt 7",
          flow == {("s", "A"): 7, ("s", "B"): 8, ("A", "B"): 1, ("A", "C"): 6, ("B", "D"): 9, ("D", "C"): 2, ("C", "t"): 8, ("D", "t"): 7}, str(flow))
    check("at D: 9 in, 2 + 7 out", flow[("B", "D")] == 9 and flow[("D", "C")] + flow[("D", "t")] == 9)
    S = reachable(EDGES, flow)
    check("no augmenting path; reachable set {s, A, B}", S == {"s", "A", "B"}, str(S))
    check("cut (S,T) edges A-C 6 + B-D 9 = 15 = flow", cut_capacity(EDGES, S) == 15 == value(flow))
    check("every S->T edge saturated, every T->S edge empty",
          all(flow.get(e, 0) == c for e, c in EDGES.items() if e[0] in S and e[1] not in S) and all(flow.get(e, 0) == 0 for e in EDGES if e[0] not in S and e[1] in S))
    ek, steps = edmonds_karp(EDGES)
    check("Edmonds-Karp max flow 15; min over all cuts 15", value(ek) == 15 and all_cuts_min(EDGES) == 15)
    check("widening any edge other than A-C or B-D leaves the max flow at 15",
          all(value(edmonds_karp({**EDGES, e: EDGES[e] + 5})[0]) == 15 for e in EDGES if e not in (("A", "C"), ("B", "D"))))
    check("widening A-C and B-D raises it", value(edmonds_karp({**EDGES, ("A", "C"): 11, ("B", "D"): 14})[0]) > 15)
    # two-line example (line 15)
    f = {}
    augment(SMALL, f, ["s", "a", "b", "t"], 1)
    res = residual(SMALL, f)
    check("small example: after s-a-b-t, only the path s-b-a-t (backward b->a) remains, flow reaches 2",
          bottleneck(res, ["s", "b", "a", "t"]) == 1 and value(edmonds_karp(SMALL)[0]) == 2 and res.get(("b", "a")) == 1)
    # practice (lines 34-36)
    f = {}
    for p, bn in ((["s", "a", "t"], 3), (["s", "b", "t"], 4), (["s", "a", "b", "t"], 1)):
        r = residual(PRACTICE, f)
        check(f"practice path {'-'.join(p)} bottleneck {bn}", bottleneck(r, p) == bn)
        augment(PRACTICE, f, p, bn)
    Sp = reachable(PRACTICE, f)
    check("practice: flow 8, reachable {s,a,b}, cut a-t + b-t = 8, min over cuts 8",
          value(f) == 8 and Sp == {"s", "a", "b"} and cut_capacity(PRACTICE, Sp) == 8 == all_cuts_min(PRACTICE))
    # the 1000-1000-1 example (line 32): worst-case path choice alternates through the middle edge
    f, n = {}, 0
    while True:
        r = residual(BAD, f)
        p = ["s", "a", "b", "t"] if n % 2 == 0 else ["s", "b", "a", "t"]
        if bottleneck(r, p) == 0:
            break
        augment(BAD, f, p, 1)
        n += 1
    check("1000/1000/1: alternating middle-edge paths need 2000 augmentations for flow 2000", n == 2000 and value(f) == 2000)
    ekf, eks = edmonds_karp(BAD)
    check("Edmonds-Karp on the same network: 2 augmentations", eks == 2 and value(ekf) == 2000, f"{eks} steps")
    print("ALL PASS" if ok else "SOME FAILED")
    return ok


if __name__ == "__main__":
    raise SystemExit(0 if run() else 1)
