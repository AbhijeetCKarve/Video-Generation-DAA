"""Video 5.1 - Network Flow & the Max-Flow Min-Cut Theorem. Rendered by build.py (needs SCHEDULE / ENVELOPE env vars)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "lib"))
from lesson import *  # noqa: E402,F401,F403

BLUE = UNIT_COLORS["V"]
DARK = "#0F172A"
# the water network
CAPS = {("s", "A"): 10, ("s", "B"): 8, ("A", "B"): 2, ("A", "C"): 6, ("B", "D"): 9, ("D", "C"): 4, ("C", "t"): 8, ("D", "t"): 8}
POS = {"s": (-5.0, 0.0), "A": (-2.2, 1.55), "B": (-2.2, -1.55), "C": (2.2, 1.55), "D": (2.2, -1.55), "t": (5.0, 0.0)}
SIDE = {("A", "B"): -1, ("D", "C"): 1}            # which side of a vertical edge its label sits on
PATHS = [["s", "B", "D", "C", "t"], ["s", "A", "C", "t"], ["s", "B", "D", "t"], ["s", "A", "C", "D", "t"], ["s", "A", "B", "D", "t"]]
PUSH = [4, 4, 4, 2, 1]
SAMPLE = {("s", "A"): 4, ("A", "C"): 4, ("C", "t"): 4, ("s", "B"): 4, ("B", "D"): 4, ("D", "t"): 4}
PRACTICE = {("s", "a"): 5, ("s", "b"): 4, ("a", "t"): 3, ("a", "b"): 2, ("b", "t"): 5}
PPOS = {"s": (-3.2, 0.0), "a": (0.0, 1.4), "b": (0.0, -1.4), "t": (3.2, 0.0)}
SMALL = {("s", "a"): 1, ("s", "b"): 1, ("a", "t"): 1, ("b", "t"): 1, ("a", "b"): 1}
BAD = {("s", "a"): 1000, ("s", "b"): 1000, ("a", "b"): 1, ("a", "t"): 1000, ("b", "t"): 1000}


def node(pos, text, r=0.32, color=TEXT, fill=PANEL, size=22, text_color=TEXT):
    return VGroup(Circle(r, color=color, fill_color=fill, fill_opacity=1, stroke_width=3).move_to(pos),
                  label(text, size, text_color, "BOLD").move_to(pos))


def unit(v):
    return v / (np.linalg.norm(v) + 1e-9)


def arrow(a, b, r, color=MUTED, width=4):
    d = unit(b - a)
    ar = Arrow(a + d * r, b - d * r, buff=0, color=color, stroke_width=width, max_tip_length_to_length_ratio=0.1,
               max_stroke_width_to_length_ratio=12, tip_length=0.22)
    ar.set_z_index(-1)
    return ar


def curved(a, b, r, color=MUTED, width=3.5, angle=-0.55):
    """u -> v as an arc bulging to the right of travel, so u->v and v->u sit on opposite sides."""
    d = unit(b - a)
    ar = CurvedArrow(a + d * r, b - d * r, angle=angle, color=color, stroke_width=width, tip_length=0.18)
    ar.set_z_index(-1)
    return ar


def arc_label_pos(ar, off=0.24):
    mid = ar.point_from_proportion(0.5)
    chord = (ar.get_start() + ar.get_end()) / 2
    return mid + unit(mid - chord) * off


def titled_card(title, color, lines, w, h, title_size=26, line_size=21, line_color=TEXT):
    body = VGroup(label(title, title_size, color, "BOLD"), *[label(t, line_size, line_color) for t in lines]).arrange(DOWN, buff=0.12)
    if body.width > w - 0.3:
        body.scale_to_fit_width(w - 0.3)
    box = card(w, h, edge=color)
    return VGroup(box, body.move_to(box))


def chips(items, color, size=22, buff=0.25):
    return VGroup(*[chip(t, color, size, DARK if color in (GOLD, SAFE) else TEXT) for t in items]).arrange(RIGHT, buff=buff)


class Net(VGroup):
    """A flow network drawn with straight arrows; every edge label reads 'f / c' (or just 'c')."""

    def __init__(self, caps, pos, center, scale=1.0, flow=None, show_flow=True, size=22, side=None, **kw):
        super().__init__(**kw)
        self.caps, self.scale_, self.show_flow, self.side = caps, scale, show_flow, side or SIDE
        self.r = 0.32 * scale
        self.pts = {k: center + np.array([x * scale, y * scale, 0]) for k, (x, y) in pos.items()}
        self.arrows = {e: arrow(self.pts[e[0]], self.pts[e[1]], self.r) for e in caps}
        self.nodes = {k: node(self.pts[k], k, self.r, TEXT, PANEL, int(size * scale)) for k in pos}
        self.labels = {}
        self.flow = dict(flow or {})
        for e in caps:
            self.labels[e] = self.make_label(e, self.flow.get(e, 0))
        self.add(*self.arrows.values(), *self.labels.values(), *self.nodes.values())

    def label_pos(self, e):
        a, b = self.pts[e[0]], self.pts[e[1]]
        mid = (a + b) / 2
        d = unit(b - a)
        normal = np.array([-d[1], d[0], 0])
        if abs(d[0]) < 0.1:                                         # vertical edge: label beside it
            return mid + RIGHT * 0.42 * self.scale_ * self.side.get(e, 1) * 1.1
        return mid + normal * 0.3 * self.scale_ * (1 if normal[1] > 0 else -1) * (1 if mid[1] >= self.pts["s"][1] else -1) * (1 if normal[1] != 0 else 1) + (UP * 0.02 if normal[1] > 0 else DOWN * 0.02)

    def make_label(self, e, f):
        c = self.caps[e]
        if self.show_flow:
            col = GOLD if f == c else (TEXT if f else MUTED)
            t = label(f"{f}/{c}", int(20 * self.scale_ + 2), col, "BOLD")
        else:
            t = label(str(c), int(22 * self.scale_ + 2), TEXT, "BOLD")
        return t.move_to(self.label_pos(e))

    def set_flow(self, flow):
        anims = []
        for e in self.caps:
            f = flow.get(e, 0)
            if f != self.flow.get(e, 0) or True:
                new = self.make_label(e, f)
                anims.append(Transform(self.labels[e], new))
        self.flow = dict(flow)
        return anims

    def path_edges(self, path):
        return [(u, v) for u, v in zip(path, path[1:]) if (u, v) in self.caps]

    def highlight(self, edges, color=GOLD, width=7):
        return [self.arrows[e].animate.set_color(color).set_stroke(width=width) for e in edges]

    def reset(self):
        return [a.animate.set_color(MUTED).set_stroke(width=4) for a in self.arrows.values()]


class Res(VGroup):
    """The residual graph: a forward arc (c - f) and a backward arc (f) for every edge, hidden when zero."""

    def __init__(self, caps, pos, center, scale=1.0, **kw):
        super().__init__(**kw)
        self.caps, self.scale_ = caps, scale
        self.r = 0.32 * scale
        self.pts = {k: center + np.array([x * scale, y * scale, 0]) for k, (x, y) in pos.items()}
        self.nodes = {k: node(self.pts[k], k, self.r, TEXT, PANEL, int(22 * scale)) for k in pos}
        self.fwd, self.bwd, self.flab, self.blab = {}, {}, {}, {}
        for e in caps:
            a, b = self.pts[e[0]], self.pts[e[1]]
            self.fwd[e] = curved(a, b, self.r, ACCENT, 3.5)
            self.bwd[e] = curved(b, a, self.r, BACK, 3.5)
            self.flab[e] = label(str(caps[e]), int(18 * scale + 2), ACCENT, "BOLD").move_to(arc_label_pos(self.fwd[e]))
            self.blab[e] = label("", int(18 * scale + 2), BACK, "BOLD").move_to(arc_label_pos(self.bwd[e]))
            self.bwd[e].set_opacity(0)
        self.flow = {}
        self.add(*self.fwd.values(), *self.bwd.values(), *self.flab.values(), *self.blab.values(), *self.nodes.values())

    def set_flow(self, flow):
        anims = []
        for e, c in self.caps.items():
            f = flow.get(e, 0)
            rem = c - f
            anims.append(self.fwd[e].animate.set_opacity(1 if rem > 0 else 0.12))
            anims.append(Transform(self.flab[e], label(str(rem) if rem > 0 else "0", int(18 * self.scale_ + 2),
                                                       ACCENT if rem > 0 else MUTED, "BOLD").move_to(arc_label_pos(self.fwd[e]))))
            anims.append(self.bwd[e].animate.set_opacity(1 if f > 0 else 0))
            anims.append(Transform(self.blab[e], label(str(f) if f > 0 else "", int(18 * self.scale_ + 2), BACK, "BOLD").move_to(arc_label_pos(self.bwd[e]))))
        self.flow = dict(flow)
        return anims

    def path_arcs(self, path):
        arcs = []
        for u, v in zip(path, path[1:]):
            arcs.append(self.fwd[(u, v)] if (u, v) in self.caps else self.bwd[(v, u)])
        return arcs

    def highlight(self, path, color=GOLD):
        return [a.animate.set_color(color).set_stroke(width=7) for a in self.path_arcs(path)]

    def reset(self):
        return [a.animate.set_color(ACCENT).set_stroke(width=3.5) for a in self.fwd.values()] + \
               [a.animate.set_color(BACK).set_stroke(width=3.5) for a in self.bwd.values()]

    def paint(self, keys, color):
        return [self.nodes[k][0].animate.set_fill(color).set_stroke(color) for k in keys] + [self.nodes[k][1].animate.set_color(DARK) for k in keys]


def augment(caps, flow, path, amt):
    for u, v in zip(path, path[1:]):
        if (u, v) in caps and caps[(u, v)] - flow.get((u, v), 0) >= amt:
            flow[(u, v)] = flow.get((u, v), 0) + amt
        else:
            flow[(v, u)] -= amt
    return flow


class Video(Lesson):
    NEXT = ("5.2  Bipartite matching", "jobs to people, as a maximum flow")

    def screen(self, head_text, color, sub=None, keep=()):
        self.clear(*keep, run_time=0.4)
        head = chip(head_text, color, 26, DARK if color in (GOLD, SAFE) else TEXT).move_to(STAGE + UP * 2.55)
        self.show(head, anim=GrowFromCenter, run_time=0.5)
        self.sfx("pop")
        if sub:
            t = label(sub, 28, TEXT, "BOLD").move_to(STAGE + UP * 1.8)
            if t.width > 13.0:
                t.scale_to_fit_width(13.0)
            self.show(t, run_time=0.4)
        return head

    def punch(self, text, color=GOLD, size=28, y=-2.4):
        c = chip(text, color, size, DARK if color in (GOLD, SAFE) else TEXT).move_to(STAGE + UP * y)
        if c.width > 13.2:
            c.scale_to_fit_width(13.2)
        self.show(c, anim=GrowFromCenter, run_time=0.5)
        self.sfx("chime")
        return c

    def status(self, text, color=ACCENT, y=-2.75):
        if getattr(self, "_status", None) is not None and self._status in self.stage:
            self.stage.remove(self._status)
            self.remove(self._status)
        c = chip(text, color, 24, DARK if color in (GOLD, SAFE) else TEXT).move_to(STAGE + UP * y)
        self._status = c
        self.show(c, anim=GrowFromCenter, run_time=0.4)
        return c

    # ------------------------------------------------------------ hook
    def b_hook_city(self, b):
        net = Net(CAPS, POS, STAGE + UP * 0.35, 0.82, show_flow=False)
        self.net = net
        self.stage.add(net)
        self.go(LaggedStart(*[GrowFromCenter(n) for n in net.nodes.values()], lag_ratio=0.1), run_time=0.8)
        self.go(LaggedStart(*[Create(a) for a in net.arrows.values()], *[FadeIn(l) for l in net.labels.values()], lag_ratio=0.05), run_time=1.2)
        self.sfx("place")
        res = label("reservoir", 22, ACCENT, "BOLD").next_to(net.nodes["s"], DOWN, buff=0.2)
        city = label("city", 22, GOLD, "BOLD").next_to(net.nodes["t"], DOWN, buff=0.2)
        pump = chip("A–D: pumping stations  ·  numbers: million litres / hour", PANEL, 22).move_to(STAGE + UP * 2.6)
        self.show(res, city, pump, run_time=0.5)
        self.at(b, 1)
        q = chips(["how much water per hour, at most?", "which pipes are the bottleneck?"], GOLD, 24, 0.35).move_to(STAGE + DOWN * 2.55)
        self.show(q, anim=GrowFromCenter, run_time=0.6)
        self.sfx("pop")
        self.hook_extra = VGroup(res, city, pump, q)

    def b_hook_idea(self, b):
        self.clear(self.net, run_time=0.4)
        net = self.net
        self.go(*net.highlight(net.path_edges(["s", "A", "C", "t"]), SAFE, 7), run_time=0.6)
        self.sfx("place")
        self.go(*net.highlight(net.path_edges(["s", "B", "D", "t"]), SAFE, 7), run_time=0.6)
        self.sfx("place")
        t1 = chip("send water along a path, then another, until nothing fits", PANEL, 22).move_to(STAGE + UP * 2.6)
        self.show(t1, run_time=0.4)
        t2 = chip("almost right  =  marks lost", KILL, 26).move_to(STAGE + DOWN * 2.55)
        self.show(t2, anim=GrowFromCenter, run_time=0.5)
        self.sfx("kill")
        self.at(b, 1)
        self.go(*net.reset(), FadeOut(t2), run_time=0.4)
        self.stage.remove(t2)
        g = chips(["the one trick that makes it right", "a theorem that proves it is the best"], GOLD, 24, 0.35).move_to(STAGE + DOWN * 2.55)
        self.show(g, anim=GrowFromCenter, run_time=0.6)
        self.sfx("chime")

    def b_hook_promise(self, b):
        self.clear(run_time=0.4)
        rows = VGroup(*[VGroup(chip(str(i + 1), ACCENT, 26), label(t, 32, TEXT, "BOLD")).arrange(RIGHT, buff=0.3) for i, t in enumerate(
            ["Flow networks and their two rules", "Ford–Fulkerson with residual graphs", "A complete trace to the maximum flow",
             "The max-flow min-cut theorem, with its proof"])])
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.35).move_to(STAGE)
        self.stage.add(rows)
        self.go(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.3) for r in rows[:3]], lag_ratio=0.5), run_time=1.6)
        self.at(b, 1)
        self.go(FadeIn(rows[3], shift=RIGHT * 0.3), run_time=0.5)
        self.sfx("pop")

    def b_syllabus(self, b):
        self.syllabus(b, ["Flow networks & capacity constraints", "Ford–Fulkerson, residual graphs, augmenting paths",
                          "Cuts & the max-flow min-cut theorem", "Running time & Edmonds–Karp"], "UNIT V  ·  NETWORK FLOW")

    def b_exam(self, b):
        self.exam_star(b)

    # ------------------------------------------------------------ flow networks
    def b_f_def(self, b):
        self.screen("FLOW NETWORK", BLUE)
        net = Net(CAPS, POS, STAGE + UP * 0.2, 0.62, show_flow=False)
        self.net = net
        self.stage.add(net)
        self.go(LaggedStart(*[GrowFromCenter(n) for n in net.nodes.values()], lag_ratio=0.08), run_time=0.7)
        self.go(LaggedStart(*[Create(a) for a in net.arrows.values()], *[FadeIn(l) for l in net.labels.values()], lag_ratio=0.05), run_time=1.0)
        self.sfx("place")
        d = chips(["source s", "sink t", "capacity c(u, v) ≥ 0 on every edge"], PANEL, 22).move_to(STAGE + UP * 1.85)
        self.show(d, run_time=0.4)
        self.at(b, 1)
        self.go(FadeOut(d), run_time=0.3)
        self.stage.remove(d)
        w = chips(["s = reservoir", "t = city", "A–D = pumping stations", "capacity in million litres / hour"], ACCENT, 20, 0.22).move_to(STAGE + DOWN * 2.55)
        self.show(w, anim=GrowFromCenter, run_time=0.5)
        self.sfx("pop")
        self.f_notes = w

    def b_f_rules(self, b):
        self.go(FadeOut(self.f_notes), run_time=0.3)
        self.stage.remove(self.f_notes)
        c1 = titled_card("capacity constraint", SAFE, ["0  ≤  f(u, v)  ≤  c(u, v)", "never more than the pipe allows"], 5.6, 1.5)
        c1.move_to(STAGE + DOWN * 2.6 + LEFT * 3.3)
        self.show(c1, run_time=0.5)
        self.sfx("pop")
        self.at(b, 1)
        c2 = titled_card("flow conservation", GOLD, ["flow in  =  flow out", "at every vertex except s and t"], 5.6, 1.5)
        c2.move_to(STAGE + DOWN * 2.6 + RIGHT * 3.3)
        self.show(c2, run_time=0.5)
        self.sfx("pop")
        self.rule_cards = VGroup(c1, c2)

    def b_f_value(self, b):
        v = chip("value |f|  =  total out of s  =  total into t", PANEL, 22).move_to(STAGE + UP * 1.95 + LEFT * 1.4)
        self.show(v, run_time=0.4)
        self.at(b, 1)
        net = self.net
        self.go(FadeOut(self.rule_cards), run_time=0.3)
        self.stage.remove(self.rule_cards)
        # switch the labels to flow / capacity
        net.show_flow = True
        self.go(*net.set_flow(SAMPLE), run_time=0.8)
        self.sfx("place")
        self.go(*net.highlight([e for e in SAMPLE], SAFE, 6), run_time=0.5)
        val = chip("|f| = 8", GOLD, 28, DARK).move_to(STAGE + DOWN * 2.3 + LEFT * 4.0)
        self.show(val, anim=GrowFromCenter, run_time=0.4)
        prob = chip("MAXIMUM FLOW PROBLEM:  find a flow of the largest value", GOLD, 24, DARK).move_to(STAGE + DOWN * 2.3 + RIGHT * 1.8)
        self.show(prob, anim=GrowFromCenter, run_time=0.5)
        self.sfx("chime")
        self.val_chip, self.prob_chip, self.v_chip = val, prob, v

    def b_f_check(self, b):
        net = self.net
        ring = Circle(0.5, color=GOLD, stroke_width=5).move_to(net.pts["D"])
        note = chip("D:  in 4  =  out 4", GOLD, 22, DARK).next_to(net.nodes["D"], DOWN, buff=0.3)
        self.show(ring, note, anim=GrowFromCenter, run_time=0.4)
        self.sfx("pop")
        self.go(ring.animate.move_to(net.pts["C"]), Transform(note, chip("C:  in 4  =  out 4", GOLD, 22, DARK).next_to(net.nodes["C"], RIGHT, buff=0.35).shift(UP * 0.3)), run_time=0.7)
        self.sfx("pop")
        ok = chip("legal flow, value 8  ✓", SAFE, 24, DARK).move_to(STAGE + UP * 1.95 + RIGHT * 4.6)
        self.show(ok, anim=GrowFromCenter, run_time=0.4)
        self.at(b, 1)
        self.go(FadeOut(self.val_chip), FadeOut(self.prob_chip), run_time=0.3)
        self.stage.remove(self.val_chip, self.prob_chip)
        q = chips(["can we do better?  yes", "how to find the best?", "how to know it is the best?"], GOLD, 22, 0.3).move_to(STAGE + DOWN * 2.3)
        self.show(q, anim=GrowFromCenter, run_time=0.6)
        self.sfx("chime")

    # ------------------------------------------------------------ Ford-Fulkerson and residual graphs
    def b_ff_idea(self, b):
        self.screen("FORD–FULKERSON METHOD", BLUE)
        code = CodePanel(["f(u, v) := 0 for every edge",
                          "while there is an augmenting path p from s to t:",
                          "    b := bottleneck(p)    # smallest spare capacity on p",
                          "    push b units of flow along p",
                          "return f"], font_size=24)
        code.move_to(STAGE + UP * 0.2)
        self.stage.add(code)
        self.go(FadeIn(code), run_time=0.6)
        self.go(code.highlight(1), run_time=0.4)
        self.sfx("pop")
        self.at(b, 1)
        self.go(code.highlight(2), run_time=0.4)
        self.go(code.highlight(3), run_time=0.4)
        n = chips(["a method: any way of choosing paths works", "repeat until no path remains"], PANEL, 22).move_to(STAGE + DOWN * 2.4)
        self.show(n, run_time=0.4)

    def b_ff_trap(self, b):
        self.screen("THE TRAP", KILL)
        rows = VGroup(*[label(t, 30, c, "BOLD") for t, c in [("spare capacity alone is not enough", TEXT),
                                                           ("an early path may use a pipe a better solution would not", TEXT)]]).arrange(DOWN, buff=0.3)
        rows.move_to(STAGE + UP * 0.6)
        self.stage.add(rows)
        self.go(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.3) for r in rows], lag_ratio=0.6), run_time=1.2)
        self.at(b, 1)
        r3 = label("plain paths can never undo that choice  →  stuck below the maximum", 28, KILL, "BOLD").move_to(STAGE + DOWN * 0.7)
        self.show(r3, run_time=0.5)
        self.sfx("kill")
        self.punch("the fix:  the residual graph", GOLD, 30, -2.3)

    def b_res_def(self, b):
        self.screen("RESIDUAL GRAPH", BLUE)
        a, bpt = STAGE + LEFT * 4.2 + UP * 0.6, STAGE + LEFT * 0.8 + UP * 0.6
        u, v = node(a, "u", 0.36), node(bpt, "v", 0.36)
        e = arrow(a, bpt, 0.36, MUTED, 5)
        lab = label("f / c", 26, TEXT, "BOLD").next_to(e, UP, buff=0.15)
        g = VGroup(e, lab, u, v)
        self.show(g, run_time=0.6)
        self.sfx("place")
        a2, b2 = STAGE + RIGHT * 1.6 + UP * 0.6, STAGE + RIGHT * 5.4 + UP * 0.6
        u2, v2 = node(a2, "u", 0.36), node(b2, "v", 0.36)
        fw = curved(a2, b2, 0.36, ACCENT, 5, -0.8)
        fl = label("c − f", 26, ACCENT, "BOLD").move_to(arc_label_pos(fw, 0.32))
        self.show(u2, v2, fw, fl, run_time=0.6)
        self.sfx("place")
        t1 = chips(["forward edge:  how much more we can push"], ACCENT, 22).move_to(STAGE + DOWN * 1.2)
        self.show(t1, run_time=0.4)
        self.at(b, 1)
        bw = curved(b2, a2, 0.36, BACK, 5, -0.8)
        bl = label("f", 26, BACK, "BOLD").move_to(arc_label_pos(bw, 0.32))
        self.show(bw, bl, run_time=0.6)
        self.sfx("place")
        t2 = chips(["backward edge:  how much we can cancel"], BACK, 22).move_to(STAGE + DOWN * 1.85)
        self.show(t2, run_time=0.4)
        self.punch("cancelling flow is how a later path undoes an earlier mistake", GOLD, 24, -2.7)
        self.res_demo = VGroup(g, u2, v2, fw, fl, bw, bl)

    def b_res_path(self, b):
        self.clear(self.res_demo, run_time=0.4)
        self.go(self.res_demo.animate.scale(0.8).move_to(STAGE + UP * 2.1), run_time=0.5)
        c1 = titled_card("augmenting path", GOLD, ["any s ⇝ t path in the residual graph", "bottleneck b = smallest residual capacity on it"], 6.4, 1.6)
        c1.move_to(STAGE + DOWN * 0.4 + LEFT * 3.4)
        self.show(c1, run_time=0.5)
        self.sfx("pop")
        self.at(b, 1)
        c2 = titled_card("augment by b", SAFE, ["+ b on every forward edge", "− b on every backward edge"], 6.4, 1.6)
        c2.move_to(STAGE + DOWN * 0.4 + RIGHT * 3.4)
        self.show(c2, run_time=0.5)
        self.sfx("pop")
        n = chips(["capacity and conservation stay intact", "value rises by b"], PANEL, 22).move_to(STAGE + DOWN * 2.3)
        self.show(n, run_time=0.4)

    def b_res_small(self, b):
        self.screen("THE TWO-LINE EXAMPLE", BLUE)
        net = Net(SMALL, PPOS, STAGE + LEFT * 3.4 + DOWN * 0.3, 0.8, show_flow=True, side={("a", "b"): 1})
        res = Res(SMALL, PPOS, STAGE + RIGHT * 3.4 + DOWN * 0.3, 0.8)
        self.stage.add(net, res)
        self.go(FadeIn(net), FadeIn(res), run_time=0.6)
        lt = label("flow / capacity", 20, MUTED, "BOLD").next_to(net, UP, buff=0.25)
        rt = label("residual graph", 20, MUTED, "BOLD").next_to(res, UP, buff=0.25)
        self.show(lt, rt, run_time=0.3)
        f = augment(SMALL, {}, ["s", "a", "b", "t"], 1)
        self.go(*net.highlight(net.path_edges(["s", "a", "b", "t"]), GOLD, 6), *res.highlight(["s", "a", "b", "t"]), run_time=0.6)
        self.sfx("place")
        self.go(*net.set_flow(f), *res.set_flow(f), *res.reset(), *net.reset(), run_time=0.8)
        self.status("first path s → a → b → t:  flow 1", PANEL)
        self.at(b, 1)
        self.go(*res.highlight(["s", "b", "a", "t"]), run_time=0.6)
        self.sfx("place")
        f = augment(SMALL, f, ["s", "b", "a", "t"], 1)
        self.go(*net.set_flow(f), *res.set_flow(f), *res.reset(), run_time=0.8)
        self.status("second path s → b → a → t uses the backward edge b → a:  flow 2", GOLD)
        self.punch("without backward edges: stuck at 1", KILL, 22, -2.1)

    # ------------------------------------------------------------ the full trace
    def b_tr_setup(self, b):
        self.screen("THE FULL TRACE", BLUE)
        self.flow = {}
        self.tnet = Net(CAPS, POS, STAGE + LEFT * 3.55 + UP * 0.05, 0.6, show_flow=True)
        self.tres = Res(CAPS, POS, STAGE + RIGHT * 3.55 + UP * 0.05, 0.6)
        self.stage.add(self.tnet, self.tres)
        self.go(FadeIn(self.tnet), FadeIn(self.tres), run_time=0.7)
        lt = label("flow / capacity", 20, MUTED, "BOLD").next_to(self.tnet, UP, buff=0.2)
        rt = label("residual graph", 20, MUTED, "BOLD").next_to(self.tres, UP, buff=0.2)
        self.show(lt, rt, run_time=0.3)
        self.status("flow = 0   ·   residual graph = the network itself", PANEL)
        self.at(b, 1)
        self.go(Indicate(rt, color=GOLD), run_time=0.8)

    def trace_step(self, b, i):
        path, amt = PATHS[i], PUSH[i]
        self.go(*self.tres.highlight(path), *self.tnet.highlight(self.tnet.path_edges(path), GOLD, 6), run_time=0.6)
        self.sfx("place")
        self.status(f"path {i + 1}:  {' → '.join(path)}   ·   bottleneck {amt}", GOLD)
        self.at(b, 1)
        self.flow = augment(CAPS, self.flow, path, amt)
        total = sum(f for (u, v), f in self.flow.items() if u == "s")
        self.go(*self.tnet.set_flow(self.flow), *self.tres.set_flow(self.flow), run_time=0.9)
        self.sfx("chime")
        self.go(*self.tres.reset(), *self.tnet.reset(), run_time=0.4)
        self.status(f"pushed {amt}   ·   flow = {total}", SAFE)

    def b_tr_1(self, b):
        self.trace_step(b, 0)

    def b_tr_2(self, b):
        self.trace_step(b, 1)

    def b_tr_3(self, b):
        self.trace_step(b, 2)

    def b_tr_4(self, b):
        path = PATHS[3]
        self.go(*self.tres.highlight(path), run_time=0.6)
        self.sfx("place")
        bk = chip("backward edge C → D: cancel up to 4", BACK, 20).next_to(self.tres.nodes["C"], UP, buff=0.35).shift(RIGHT * 0.6)
        self.show(bk, anim=GrowFromCenter, run_time=0.4)
        self.status("path 4:  s → A → C → D → t   ·   bottleneck 2", GOLD)
        self.at(b, 1)
        self.flow = augment(CAPS, self.flow, path, 2)
        self.go(*self.tnet.set_flow(self.flow), *self.tres.set_flow(self.flow), run_time=0.9)
        self.sfx("chime")
        self.go(*self.tres.reset(), FadeOut(bk), run_time=0.4)
        self.stage.remove(bk)
        self.status("pushed 2   ·   D C: 4 → 2   ·   flow = 14", SAFE)

    def b_tr_5(self, b):
        self.trace_step(b, 4)

    def b_tr_done(self, b):
        self.go(*self.tres.paint(["s", "A", "B"], SAFE), run_time=0.6)
        self.sfx("place")
        sat = [self.tres.fwd[e] for e in (("A", "C"), ("B", "D"), ("s", "B"))]
        self.go(*[a.animate.set_color(KILL).set_opacity(0.6) for a in sat], run_time=0.5)
        self.status("reachable from s: {s, A, B}   ·   A C, B D, s B are full", PANEL)
        self.at(b, 1)
        self.punch("no augmenting path  →  MAXIMUM FLOW = 15 million litres / hour", GOLD, 24, -2.75)

    def b_tr_table(self, b):
        self.clear(run_time=0.4)
        net = Net(CAPS, POS, STAGE + UP * 0.3, 0.78, flow=self.flow, show_flow=True)
        self.bignet = net
        self.stage.add(net)
        self.go(FadeIn(net), run_time=0.6)
        self.go(*net.highlight([e for e in CAPS if self.flow.get(e, 0) == CAPS[e]], GOLD, 6), run_time=0.5)
        t = chips(["gold = saturated", "flow / capacity on every edge", "|f| = 7 + 8 = 15"], PANEL, 20).move_to(STAGE + DOWN * 2.6)
        self.show(t, run_time=0.4)
        self.at(b, 1)
        ring = Circle(0.5, color=GOLD, stroke_width=5).move_to(net.pts["D"])
        note = chip("D:  in 9  =  2 + 7 out", GOLD, 22, DARK).next_to(net.nodes["D"], DOWN, buff=0.3)
        self.show(ring, note, anim=GrowFromCenter, run_time=0.5)
        self.sfx("pop")

    # ------------------------------------------------------------ cuts and the theorem
    def cut_line(self, net, S):
        """A dashed curve separating S from T on the big network."""
        xs = [net.pts[k][0] for k in net.pts]
        inner = max(net.pts[k][0] for k in S) + (min(net.pts[k][0] for k in net.pts if k not in S) - max(net.pts[k][0] for k in S)) / 2
        top, bottom = net.pts["A"][1] + 1.1, net.pts["B"][1] - 1.1
        inner += 0.45                                             # clear of the A-C edge label
        ln = DashedLine([inner, top, 0], [inner, bottom, 0], color=GOLD, stroke_width=5, dash_length=0.18)
        return ln

    def b_c_def(self, b):
        self.screen("CUTS", BLUE)
        net = Net(CAPS, POS, STAGE + UP * 0.15, 0.64, show_flow=False)
        self.cnet = net
        self.stage.add(net)
        self.go(FadeIn(net), run_time=0.5)
        S = {"s", "A"}
        # S = {s, A}: separate with a slanted dashed line
        ln = DashedLine(net.pts["A"] + UP * 1.0 + RIGHT * 1.0, net.pts["s"] + DOWN * 1.6 + RIGHT * 0.9, color=GOLD, stroke_width=5, dash_length=0.18)
        sl = label("S", 30, GOLD, "BOLD").move_to(net.pts["s"] + UP * 1.3)
        tl = label("T", 30, ACCENT, "BOLD").move_to(net.pts["t"] + UP * 1.3)
        self.show(ln, sl, tl, run_time=0.6)
        self.sfx("place")
        self.go(*net.highlight([("s", "B"), ("A", "B"), ("A", "C")], GOLD, 7), run_time=0.5)
        d = chip("an s–t cut:  S ∋ s,  T ∋ t,  every vertex on one side", PANEL, 22).move_to(STAGE + UP * 1.95)
        self.show(d, run_time=0.4)
        self.at(b, 1)
        c = chips(["capacity c(S, T) = sum of S → T edges", "here:  8 + 2 + 6 = 16", "T → S edges do not count"], GOLD, 20, 0.25).move_to(STAGE + DOWN * 2.5)
        self.show(c, anim=GrowFromCenter, run_time=0.6)
        self.sfx("pop")
        self.cut_stuff = VGroup(ln, sl, tl, d, c)

    def b_c_bound(self, b):
        t = chip("every unit of flow crosses from S to T somewhere", PANEL, 22).move_to(STAGE + UP * 1.95)
        self.go(Transform(self.cut_stuff[3], t), run_time=0.5)
        self.at(b, 1)
        self.go(FadeOut(self.cut_stuff[4]), run_time=0.3)
        self.stage.remove(self.cut_stuff[4])
        self.punch("|f|  ≤  c(S, T)   for every flow f and every cut (S, T)", GOLD, 28, -2.5)
        n = label("the easy half of the theorem", 22, MUTED).move_to(STAGE + DOWN * 3.2)
        self.show(n, run_time=0.3)

    def b_c_find(self, b):
        self.clear(self.cnet, run_time=0.4)
        net = self.cnet
        self.go(*net.reset(), run_time=0.3)
        net.show_flow = True
        self.go(*net.set_flow(self.flow), run_time=0.6)
        self.go(*net.highlight([e for e in CAPS if self.flow.get(e, 0) == CAPS[e]], GOLD, 6), run_time=0.4)
        d = chip("S = everything reachable from s in the final residual graph = {s, A, B}", PANEL, 22).move_to(STAGE + UP * 1.95)
        self.show(d, run_time=0.4)
        self.c_find_chip = d
        ln = self.cut_line(net, {"s", "A", "B"})
        sl = label("S", 30, GOLD, "BOLD").move_to(net.pts["s"] + UP * 1.3)
        tl = label("T", 30, ACCENT, "BOLD").move_to(net.pts["t"] + UP * 1.3)
        self.show(ln, sl, tl, run_time=0.6)
        self.sfx("place")
        self.go(*[net.nodes[k][0].animate.set_fill(SAFE).set_stroke(SAFE) for k in "sAB"], *[net.nodes[k][1].animate.set_color(DARK) for k in "sAB"], run_time=0.5)
        self.at(b, 1)
        self.go(*net.highlight([("A", "C"), ("B", "D")], KILL, 8), run_time=0.5)
        self.sfx("kill")
        self.c_find_punch = self.punch("cut capacity  =  6 + 9  =  15  =  our flow", GOLD, 28, -2.5)

    def b_c_why(self, b):
        c1 = titled_card("every S → T edge is saturated", KILL, ["else its forward residual edge", "would make its endpoint reachable"], 6.3, 1.5)
        c1.move_to(STAGE + DOWN * 2.6 + LEFT * 3.3)
        self.go(FadeOut(self.c_find_chip), FadeOut(self.c_find_punch), run_time=0.3)
        self.stage.remove(self.c_find_chip, self.c_find_punch)
        self.show(c1, run_time=0.5)
        self.sfx("pop")
        c2 = titled_card("every T → S edge carries zero", BACK, ["else its backward residual edge", "would do the same"], 6.3, 1.5)
        c2.move_to(STAGE + DOWN * 2.6 + RIGHT * 3.3)
        self.show(c2, run_time=0.5)
        self.sfx("pop")
        self.at(b, 1)
        self.punch("net flow across the cut  =  its full capacity", GOLD, 26, 1.95)

    def b_thm(self, b):
        self.screen("MAX-FLOW MIN-CUT THEOREM", GOLD)
        st = VGroup(label("for any flow network", 26, MUTED), label("value of a maximum flow  =  capacity of a minimum cut", 36, TEXT, "BOLD"),
                    label("max |f|  =  min c(S, T)", 40, GOLD, "BOLD")).arrange(DOWN, buff=0.25)
        box = card(st.width + 1.0, st.height + 0.8, edge=GOLD)
        g = VGroup(box, st.move_to(box)).move_to(STAGE + UP * 0.55)
        self.show(g, anim=GrowFromCenter, run_time=0.7)
        self.sfx("chime")
        self.at(b, 1)
        eq = label("three equivalent statements", 22, MUTED, "BOLD").move_to(STAGE + DOWN * 1.45)
        rows = chips(["f is a maximum flow", "no augmenting path in G_f", "|f| = c(S, T) for some cut"], ACCENT, 22, 0.3).move_to(STAGE + DOWN * 2.2)
        self.show(eq, run_time=0.3)
        self.stage.add(rows)
        self.go(LaggedStart(*[GrowFromCenter(c) for c in rows], lag_ratio=0.4), run_time=1.2)
        self.sfx("pop")

    def b_thm_proof(self, b):
        self.screen("THE PROOF, IN THREE LINES", GOLD)
        rows = VGroup(*[VGroup(chip(str(i + 1), GOLD, 26, DARK), label(t, 28, TEXT, "BOLD")).arrange(RIGHT, buff=0.35) for i, t in enumerate([
            "any flow is at most any cut:  |f| ≤ c(S, T)",
            "no augmenting path  ⇒  the reachable-set cut has  c(S, T) = |f|",
            "a flow equal to some cut is maximum, and that cut is minimum"])])
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.45).move_to(STAGE + DOWN * 0.2)
        self.stage.add(rows)
        self.go(FadeIn(rows[0], shift=RIGHT * 0.3), run_time=0.5)
        self.sfx("pop")
        self.go(FadeIn(rows[1], shift=RIGHT * 0.3), run_time=0.5)
        self.sfx("pop")
        self.at(b, 1)
        self.go(FadeIn(rows[2], shift=RIGHT * 0.3), run_time=0.5)
        self.sfx("pop")
        self.punch("max flow  =  min cut  ∎", GOLD, 28, -2.5)

    def b_c_bottleneck(self, b):
        self.screen("THE BOTTLENECK", BLUE)
        net = Net(CAPS, POS, STAGE + UP * 0.3, 0.72, flow=self.flow, show_flow=True)
        self.stage.add(net)
        self.go(FadeIn(net), run_time=0.5)
        self.go(*net.highlight([("A", "C"), ("B", "D")], KILL, 8), run_time=0.5)
        self.sfx("kill")
        bt = chip("the bottleneck is the cut:  pipes A C and B D", KILL, 24).move_to(STAGE + UP * 1.95)
        self.show(bt, anim=GrowFromCenter, run_time=0.5)
        self.at(b, 1)
        r = chips(["widen any other pipe: nothing changes", "widen A C and B D: more water"], GOLD, 22, 0.3).move_to(STAGE + DOWN * 2.5)
        self.show(r, anim=GrowFromCenter, run_time=0.6)
        self.sfx("chime")

    # ------------------------------------------------------------ running time
    def b_rt_ff(self, b):
        self.screen("RUNNING TIME", BLUE)
        rows = VGroup(*[VGroup(chip(str(i + 1), ACCENT, 24), label(t, 28, TEXT, "BOLD")).arrange(RIGHT, buff=0.35) for i, t in enumerate([
            "one augmentation = one graph search:  O(V + E)",
            "integer capacities  ⇒  each augmentation raises |f| by ≥ 1"])])
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to(STAGE + UP * 0.8)
        self.stage.add(rows)
        self.go(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.3) for r in rows], lag_ratio=0.6), run_time=1.2)
        self.at(b, 1)
        self.punch("Ford–Fulkerson:  O(E · f*)      f* = value of the maximum flow", GOLD, 28, -1.2)

    def b_rt_bad(self, b):
        self.screen("THE BAD CASE", KILL)
        net = Net(BAD, PPOS, STAGE + LEFT * 2.6 + DOWN * 0.3, 0.85, show_flow=False, side={("a", "b"): 1})
        self.stage.add(net)
        self.go(FadeIn(net), run_time=0.6)
        self.at(b, 1)
        counter = label("augmentations: 0", 30, TEXT, "BOLD").move_to(STAGE + RIGHT * 3.6 + UP * 0.9)
        fl = label("flow: 0", 30, MUTED, "BOLD").next_to(counter, DOWN, buff=0.3)
        self.show(counter, fl, run_time=0.3)
        for k in range(6):
            p = ["s", "a", "b", "t"] if k % 2 == 0 else ["s", "b", "a", "t"]
            self.go(*net.highlight(net.path_edges(p), GOLD if k % 2 == 0 else BACK, 6),
                    Transform(counter, label(f"augmentations: {k + 1}", 30, TEXT, "BOLD").move_to(counter)),
                    Transform(fl, label(f"flow: {k + 1}", 30, MUTED, "BOLD").move_to(fl)), run_time=0.35)
            self.go(*net.reset(), run_time=0.15)
        self.go(Transform(counter, label("augmentations: 2000", 30, KILL, "BOLD").move_to(counter)),
                Transform(fl, label("flow: 2000", 30, MUTED, "BOLD").move_to(fl)), run_time=0.5)
        self.sfx("kill")
        self.punch("one unit per step through the middle pipe", KILL, 24, -2.5)

    def b_rt_ek(self, b):
        self.screen("EDMONDS–KARP", SAFE)
        rows = VGroup(*[VGroup(chip(str(i + 1), SAFE, 24, DARK), label(t, 28, TEXT, "BOLD")).arrange(RIGHT, buff=0.35) for i, t in enumerate([
            "always take the augmenting path with the fewest edges:  BFS",
            "at most V · E augmentations, whatever the capacities",
            "total  O(V · E²)"])])
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to(STAGE + UP * 0.6)
        self.stage.add(rows)
        self.go(FadeIn(rows[0], shift=RIGHT * 0.3), run_time=0.5)
        self.sfx("pop")
        self.at(b, 1)
        self.go(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.3) for r in rows[1:]], lag_ratio=0.6), run_time=1.0)
        self.sfx("pop")
        n = chips(["faster: Dinic's  O(V² E)", "name Edmonds–Karp in the exam"], PANEL, 22, 0.3).move_to(STAGE + DOWN * 2.4)
        self.show(n, run_time=0.4)

    # ------------------------------------------------------------ practice, tips, recap
    def b_p_intro(self, b):
        self.clear(run_time=0.4)
        head = label("YOUR TURN", 34, GOLD, "BOLD").move_to(STAGE + UP * 2.4)
        self.show(head, anim=GrowFromCenter, run_time=0.4)
        self.sfx("pop")
        net = Net(PRACTICE, PPOS, STAGE + LEFT * 3.4 + DOWN * 0.3, 0.85, show_flow=False, side={("a", "b"): 1})
        self.pnet = net
        self.stage.add(net)
        self.go(FadeIn(net), run_time=0.6)
        self.at(b, 1)
        q = VGroup(*[label(t, 32, TEXT, "BOLD") for t in ["maximum flow?", "minimum cut?"]]).arrange(DOWN, buff=0.2)
        box = card(q.width + 0.9, q.height + 0.7, edge=GOLD)
        self.question = VGroup(box, q.move_to(box)).move_to(STAGE + RIGHT * 3.6 + DOWN * 0.3)
        self.show(self.question, run_time=0.6, shift=UP * 0.2)

    def b_p_pause(self, b):
        self.go(FadeOut(self.pnet), run_time=0.3)
        self.stage.remove(self.pnet)
        self.pause_screen(b, "Pause and find the max flow")

    def b_p_answer(self, b):
        self.pause_over()
        self.clear(run_time=0.4)
        net = Net(PRACTICE, PPOS, STAGE + LEFT * 3.4 + DOWN * 0.1, 0.85, show_flow=True, side={("a", "b"): 1})
        self.stage.add(net)
        self.go(FadeIn(net), run_time=0.5)
        f = {}
        steps = VGroup()
        for p, amt in ((["s", "a", "t"], 3), (["s", "b", "t"], 4), (["s", "a", "b", "t"], 1)):
            f = augment(PRACTICE, f, p, amt)
            self.go(*net.highlight(net.path_edges(p), GOLD, 6), run_time=0.4)
            self.go(*net.set_flow(f), *net.reset(), run_time=0.5)
            self.sfx("place")
            c = chip(f"{' → '.join(p)}:  {amt}", PANEL, 22)
            steps.add(c)
            steps.arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to(STAGE + RIGHT * 3.6 + UP * 1.2)
            self.show(c, run_time=0.3)
        v = chip("flow 8, nothing more reaches t", SAFE, 24, DARK).move_to(STAGE + RIGHT * 3.6 + DOWN * 0.6)
        self.show(v, anim=GrowFromCenter, run_time=0.4)
        self.at(b, 1)
        self.go(*[net.nodes[k][0].animate.set_fill(SAFE).set_stroke(SAFE) for k in "sab"], *[net.nodes[k][1].animate.set_color(DARK) for k in "sab"],
                *net.highlight([("a", "t"), ("b", "t")], KILL, 8), run_time=0.6)
        self.sfx("kill")
        cutc = chip("cut {s, a, b} | {t}:  3 + 5 = 8", KILL, 22).move_to(STAGE + RIGHT * 3.6 + DOWN * 1.4)
        self.show(cutc, run_time=0.4)
        self.punch("max flow 8  =  min cut 8", GOLD, 30, -2.6)

    def b_tip1(self, b):
        self.tip(b, 1, "Draw the residual graph after every augmentation", "backward edges included: that is where the marks go")

    def b_tip2(self, b):
        self.tip(b, 2, "State the theorem exactly, then the three-line proof", "flow ≤ cut;  reachable-set cut = flow;  hence both optimal")

    def b_tip3(self, b):
        self.tip(b, 3, "Running time: FF O(E·f*), Edmonds–Karp O(V·E²)", "BFS shortest augmenting paths;  the 1000 / 1000 / 1 example")

    def b_recap(self, b):
        self.recap(b, ["A flow obeys capacity and conservation; find the largest value",
                       "Ford–Fulkerson: augment along residual paths, backward edges too",
                       "Max-flow = min-cut certifies the answer; the cut is the bottleneck"])
