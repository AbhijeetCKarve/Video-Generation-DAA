#!/usr/bin/env python3
"""Build Video 5.1 (Network Flow & the Max-Flow Min-Cut Theorem).

    python3 videos/daa_5_1/build.py schedule --estimate
    python3 videos/daa_5_1/build.py all --variant cameo --no-captions
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "lib"))
sys.path.insert(0, str(HERE))
import beats  # noqa: E402
from production import main  # noqa: E402

SECTIONS = {
    "hook_city": (None, "bright"),
    "syllabus": ("Today's plan", "calm"),
    "f_def": ("Flow networks", "calm"),
    "ff_idea": ("Ford–Fulkerson & residual graphs", "pulse"),
    "tr_setup": ("The full trace", "pulse"),
    "c_def": ("Cuts & the theorem", "calm"),
    "rt_ff": ("Running time", "calm"),
    "p_intro": ("Practice", "pulse"),
    "tip1": ("Exam tips", "pulse"),
    "recap": ("Recap", "bright"),
}
MIN_WINDOW = {"hook_city": 9.0, "hook_idea": 8.0, "hook_mascot": 6.0, "f_def": 8.0, "f_value": 8.0, "res_small": 9.0,
              "tr_1": 7.0, "tr_2": 7.0, "tr_3": 6.0, "tr_4": 9.0, "tr_5": 6.0, "rt_bad": 9.0, "p_pause": 10.0, "p_answer": 11.0}

if __name__ == "__main__":
    main(beats, HERE / "scene.py", HERE.parents[1] / "projects" / "daa-5.1", SECTIONS, MIN_WINDOW,
         {"title": beats.TITLE, "code": beats.CODE, "unit": beats.UNIT, "end_secs": 15.0,
          "title_suffix": "Ford-Fulkerson, Residual Graphs & Cuts",
          "yt_title": "Network Flow & Max-Flow Min-Cut Theorem: Ford-Fulkerson Traced Step by Step | DAA Unit V (5.1)",
          "cameo": {"size": 312, "voice": "voice-real", "real": "projects/daa-3.2/voice-real", "lines": {}, "shots": []},
          "summary": "Unit V opens with network flow. A city's water supply sets the question: how much can reach the city "
                     "per hour, and which pipes are the bottleneck? Flow networks and their two rules (capacity, "
                     "conservation), the Ford-Fulkerson method, why plain paths get stuck and how the residual graph with "
                     "its backward edges fixes it, then a complete five-step trace on one network with the residual graph "
                     "redrawn after every augmentation, including the step that undoes an earlier choice. Cuts, the easy "
                     "bound, the cut read off the final residual graph, and the max-flow min-cut theorem with an exam-ready "
                     "three-line proof. Running time of Ford-Fulkerson, the 1000/1000/1 bad case, and Edmonds-Karp. "
                     "Practice question and exam tips.",
          "hashtags": "#DAA #NetworkFlow #MaxFlowMinCut #FordFulkerson #Algorithms #DESPU",
          "tags": "daa, design and analysis of algorithms, network flow, maximum flow, max flow min cut theorem, ford fulkerson, "
                  "residual graph, augmenting path, edmonds karp, minimum cut, flow network, daa unit 5, etcs329"})
