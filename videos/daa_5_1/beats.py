"""Video 5.1 - Network Flow & the Max-Flow Min-Cut Theorem (DAA Unit V, video 1).

Each beat = one narration line. The key ties it to its animation in scene.py, the mood steers delivery and
background music, "|" marks caption breaks.

The water network: s (reservoir) -> A 10, s -> B 8, A -> B 2, A -> C 6, B -> D 9, D -> C 4, C -> t 8, D -> t 8
(million litres per hour). Five augmentations 4, 4, 4, 2 (via the backward edge C->D), 1 reach the maximum 15;
the reachable set {s, A, B} gives the unique minimum cut A->C + B->D = 15. facts.py recomputes every number.
"""

TITLE = "Network Flow & the Max-Flow Min-Cut Theorem"
CODE = "5.1"
UNIT = "V"

BEATS = [
    # ---- hook
    ("hook_city", "curious", "A city gets its water from a reservoir, through a web of pipes and pumping stations. Every pipe has a limit: the litres it can carry per hour. | The city engineer must answer two questions. How much water can reach the city per hour, at most? And which pipes are the bottleneck?"),
    ("hook_idea", "excited", "You might try this: send water along one path, then another, until nothing more fits. That is almost right. And almost right is exactly where students lose marks. | Today you'll see the one trick that makes it right, and a theorem that proves the answer is the best possible."),
    ("hook_promise", "explain", "Today: flow networks and their two rules, the Ford Fulkerson method with residual graphs, a complete trace to the maximum flow, | and the max flow min cut theorem, with a proof you can write in the exam."),
    ("hook_mascot", "warm", "Welcome to the DAA series. | I'm Abhijeet Karve, and I'll guide you through every algorithm, step by step."),
    ("syllabus", "explain", "This is Unit Five, video one. | Today: flow networks and capacity constraints, the Ford Fulkerson method, residual graphs and augmenting paths, cuts, and the max flow min cut theorem. Running time and Edmonds Karp at the end."),
    ("exam", "explain", "Finding a maximum flow by hand and stating the max flow min cut theorem are both regular exam questions, | so stay till the end for the exam tips."),
    # ---- flow networks
    ("f_def", "explain", "A flow network is a directed graph with a source s, a sink t, and a capacity on every edge: a non negative number, the most that edge can carry. | Our water network: s is the reservoir, t is the city, A, B, C and D are pumping stations, and the numbers are pipe capacities, in million litres per hour."),
    ("f_rules", "explain", "A flow assigns a number to every edge, under two rules. The capacity constraint: the flow on an edge never exceeds its capacity. | Flow conservation: at every vertex except s and t, flow in equals flow out. Water does not pile up at a pumping station."),
    ("f_value", "explain", "The value of a flow is the total leaving the source, which by conservation equals the total arriving at the sink. | Here is one legal flow, written flow slash capacity on every edge. Its value is eight. The maximum flow problem: find a flow of the largest value."),
    ("f_check", "emphatic", "Check conservation at D: four comes in from B, four leaves to t. At C: four in from A, four out to t. Every edge is within its capacity, so this is a legal flow of value eight. | Can we do better? Yes. The question is how to find the best, and how to know it is the best."),
    # ---- Ford-Fulkerson and residual graphs
    ("ff_idea", "explain", "Ford Fulkerson is a method, not a single algorithm. Start with zero flow. While there is a path from s to t with spare capacity, push as much flow as the path allows: | the bottleneck, the smallest spare capacity on the path. Repeat until no such path exists."),
    ("ff_trap", "emphatic", "The trap. Spare capacity is not enough. Suppose an early path sent water through a pipe that a better solution would not use. | Plain paths can never undo that choice, and you get stuck below the maximum. The fix is the residual graph."),
    ("res_def", "explain", "The residual graph records what is still possible. For every edge with capacity c and flow f, a forward residual edge with capacity c minus f: how much more we can push. | And a backward edge, from v back to u, with capacity f: how much we can cancel. Cancelling flow is how a later path undoes an earlier mistake."),
    ("res_path", "explain", "An augmenting path is any path from s to t in the residual graph. Its bottleneck is the smallest residual capacity on it. | Augment: add the bottleneck to the flow on every forward edge, subtract it on every backward edge. Capacity and conservation both stay intact, and the value rises by the bottleneck."),
    ("res_small", "explain", "The two line example. Two units could reach t, one along the top and one along the bottom, but a first path went through the middle pipe. | In the residual graph the middle pipe gets a backward edge. The second path uses it to cancel, and the flow reaches two. Without backward edges it would stay at one."),
    # ---- the full trace
    ("tr_setup", "explain", "Now the full trace on the water network. Flow zero everywhere, so the residual graph is the network itself. | I will pick paths the way a depth first search might, including one that looks fine but needs undoing later. Watch the residual graph change after each step."),
    ("tr_1", "explain", "Path one: s, B, D, C, t. Residual capacities eight, nine, four, eight. Bottleneck four. | Push four. The flow is four. In the residual graph D C is now full, and four backward edges appear."),
    ("tr_2", "explain", "Path two: s, A, C, t. Residual ten, six, and C t has eight minus four, four left. Bottleneck four. | Push four. Flow eight. C t is now saturated: no forward edge from C to t remains."),
    ("tr_3", "explain", "Path three: s, B, D, t. Residual four, five, eight. Bottleneck four. | Push four. Flow twelve. The edge s B is now saturated."),
    ("tr_4", "emphatic", "Path four is the important one. From s to A, A to C with two left. C to t is full. But there is a backward edge, C to D, with capacity four: the four units we sent along D C earlier. Then D to t has four left. | Bottleneck two. Push two: A C rises to six, D C drops from four to two, D t rises to six. Flow fourteen. We undid part of path one."),
    ("tr_5", "explain", "Path five: s, A, B, D, t. Residual four, two, one, two. Bottleneck one. | Push one. Flow fifteen."),
    ("tr_done", "excited", "Now search the residual graph from s. We can reach A, and from A we can reach B, and that is all: A C, B D and s B are full, with no spare capacity. | No augmenting path exists. Ford Fulkerson stops. Maximum flow: fifteen million litres per hour."),
    ("tr_table", "explain", "Here is the final flow on every edge, flow slash capacity. | Check conservation anywhere: at D, nine in from B, two out to C and seven to t. Nine in, nine out."),
    # ---- cuts and the theorem
    ("c_def", "explain", "But is fifteen really the maximum? Cuts answer that. An s t cut splits the vertices into two sets: S containing the source, and T containing the sink. | Its capacity is the total capacity of the edges going from S to T. Edges coming back, from T to S, do not count."),
    ("c_bound", "emphatic", "Every unit of flow has to cross from S to T somewhere. So the value of any flow is at most the capacity of any cut. | Flow at most cut, for every flow and every cut. That is the easy half of the theorem."),
    ("c_find", "explain", "Now take the final residual graph and let S be everything reachable from s: here s, A and B. T is C, D and t. | The edges from S to T are A C, capacity six, and B D, capacity nine. Cut capacity fifteen, exactly our flow."),
    ("c_why", "emphatic", "Why must they match? Every edge from S to T is saturated, otherwise its forward residual edge would make its endpoint reachable. Every edge from T to S carries zero flow, otherwise its backward residual edge would do the same. | So the net flow across the cut equals its full capacity."),
    ("thm", "emphatic", "That is the max flow min cut theorem. For any flow network, the value of a maximum flow equals the capacity of a minimum cut. | And three statements are equivalent: f is a maximum flow; the residual graph has no augmenting path; the value of f equals the capacity of some cut."),
    ("thm_proof", "explain", "The exam proof in three lines. One: any flow is at most any cut. Two: when no augmenting path exists, the cut defined by the reachable set has capacity equal to the flow. | Three: a flow that equals some cut can go no higher, so it is maximum; and that cut can go no lower, so it is minimum."),
    ("c_bottleneck", "warm", "For the city engineer this is the practical answer. The bottleneck is not one pipe, it is the cut: pipes A C and B D. | Widen anything else and nothing changes. Widen those two, and the city gets more water."),
    # ---- running time
    ("rt_ff", "explain", "Running time. Each augmentation is a graph search, order V plus E, and raises the flow by at least one if capacities are integers. | So Ford Fulkerson runs in order E times f star, where f star is the maximum flow value."),
    ("rt_bad", "emphatic", "That can be terrible. Two pipes of capacity one thousand, joined by a pipe of capacity one. | If every augmenting path takes the middle pipe, each step pushes one unit, and it takes two thousand augmentations to reach a flow of two thousand."),
    ("rt_ek", "explain", "Edmonds Karp fixes it: choose the augmenting path with the fewest edges, using breadth first search. | Then there are at most V times E augmentations, giving order V E squared, independent of the capacities. Faster algorithms exist, Dinic's among them, but Edmonds Karp is the one to name in the exam."),
    # ---- practice, tips, recap
    ("p_intro", "curious", "Your turn. Source s, sink t, two stations a and b. Capacities: s a five, s b four, a t three, a b two, b t five. | Find the maximum flow, and the minimum cut."),
    ("p_pause", "warm", "Pause the video and work it out. | I'll wait!"),
    ("p_answer", "excited", "Path s a t, bottleneck three. Path s b t, bottleneck four. Path s a b t, bottleneck one. Flow eight, and nothing more reaches t. | The reachable set is s, a, b. The cut edges a t and b t total three plus five: eight. Max flow eight equals min cut eight."),
    ("tip1", "emphatic", "Exam tip one. | When tracing by hand, draw the residual graph after every augmentation, backward edges included. Most lost marks come from forgetting that a backward edge exists."),
    ("tip2", "emphatic", "Exam tip two. | State the theorem exactly: the value of a maximum flow equals the capacity of a minimum cut. Then the three line proof: flow at most cut; the reachable set cut equals the flow; hence both are optimal."),
    ("tip3", "emphatic", "Exam tip three. | Running time: Ford Fulkerson order E f star, Edmonds Karp order V E squared with shortest augmenting paths by breadth first search. Give the thousand, thousand, one example as the reason."),
    ("recap", "warm", "To recap: | a flow obeys capacity and conservation, and we want the largest value; | Ford Fulkerson augments along residual paths, backward edges included, until none remain; | and the max flow min cut theorem certifies the answer, and the cut names the bottleneck."),
    ("next", "warm", "In the next video, bipartite matching: assigning jobs to people, turned into a maximum flow. | See you there!"),
]


def script_text():
    """Narration script in the format the voice tools read: '01  {mood} text'."""
    return "".join(f"{i + 1:02d}  {{{mood}}} {text}\n" for i, (_, mood, text) in enumerate(BEATS))


if __name__ == "__main__":
    import sys
    from pathlib import Path
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("script.txt")
    out.write_text(script_text())
    words = sum(len(t.replace("|", " ").split()) for _, _, t in BEATS)
    print(f"Wrote {out}: {len(BEATS)} beats, {words} words (~{words / 140:.1f} min at 140 wpm)")
