#!/usr/bin/env python3
"""Build preview-iter16.html from preview-iter14.html.

Preview still showed candidate v13 examples, and flag thresholds were
re-derived for candidate v14 in iteration 16 (manual priority 0.52 to
0.53, manual needs-check 0.78 to 0.79, auto priority 0.49 to 0.50,
auto needs-check 0.79 to 0.81, bar escalation cuts unchanged), so the
prototype is rebuilt with candidate v14 manual-corner example reads
from per-frame-v14-bardp-manual-221-flags.jsonl, honest metrics
labeled development set versus check-only, manual-corner default,
mandatory review, and no numeric confidence displayed. Local only;
coordinator decides adoption and push. No em dashes.
"""
import json, os, re

ROOT = os.path.expanduser("~/workspace/board-vision-sim-loop")
src = open(os.path.join(ROOT, "iter14-integration", "preview-iter14.html")).read()
rows = [json.loads(l) for l in open(os.path.join(
    ROOT, "iter16-flags", "per-frame-v14-bardp-manual-221-flags.jsonl"))]
want = [
    ("Exact read, still declined, manual corners (cKO7bBCb7II frame_02640s, development set)",
     "cKO7bBCb7II", "frame_02640s.jpg", 0),
    ("Typical read, 5 corrections, manual corners (Ow_-WNcpLKo frame_11400s, development set)",
     "Ow_-WNcpLKo", "frame_11400s.jpg", 5),
    ("Bar missed, 2 corrections, bar escalated (ZkEgDExAYUs frame_00900s, check-only cell)",
     "ZkEgDExAYUs", "frame_00900s.jpg", 2),
    ("Hard read, 10 corrections, manual corners (PPu38oxZNaE frame_03300s, development set)",
     "PPu38oxZNaE", "frame_03300s.jpg", 10),
]
examples = []
for name, sid, frame, wrong_n in want:
    r = [x for x in rows if x["source_id"] == sid and x["frame"] == frame][0]
    assert len(r["wrong_strips26"]) == wrong_n, (name, r["wrong_strips26"])
    examples.append({"name": name, "pred": r["pred"][:26], "truth": r["truth"][:26],
                     "prob": r["chosen_prob"][:26], "barQ": r["bar_q_decoded_net"]})
    p = r["chosen_prob"][:26]
    pri = sum(1 for i, v in enumerate(p) if v < 0.53 or (i >= 24 and r["bar_q_decoded_net"] < 0.38))
    comb = sum(1 for v in p if v < 0.79)
    print(name, "priority flags", pri, "combined flags", comb)

def rep(old, new):
    global src
    assert old in src, old[:90]
    src = src.replace(old, new, 1)

rep("<title>Board vision review preview, iteration 14</title>",
    "<title>Board vision review preview, iteration 16</title>")
rep("Iteration 14 standalone harness.", "Iteration 16 standalone harness.")
rep("corrections are about 5.8 per board auto and 5.3 manual on all221",
    "corrections are about 5.8 per board auto and 5.2 manual on all221")
rep("<h2>Honest metrics, candidate v13 point B1e2a20 plus bar F2e2a275 plus bar DP plus bar margin tau</h2>",
    "<h2>Honest metrics, candidate v14 point G36e1a10 plus bar F2e2a275 plus bar DP plus bar margin tau</h2>")

old_table = """<tr><td>expanded94 auto</td><td>11/94</td><td>78.2%</td><td>5.33</td><td><span class="tag">development set</span></td></tr>
<tr><td>expanded94 manual corners</td><td>11/94</td><td>81.3%</td><td>4.61</td><td><span class="tag">development set</span></td></tr>
<tr><td>unseen31 auto</td><td>1/31</td><td>78.0%</td><td>5.55</td><td><span class="tag honest">check-only cell</span></td></tr>
<tr><td>unseen31 manual corners</td><td>2/31</td><td>78.2%</td><td>5.42</td><td><span class="tag honest">check-only cell</span></td></tr>
<tr><td>pristine22 manual corners</td><td>3/22</td><td>81.4%</td><td>4.59</td><td><span class="tag honest">check-only cell</span></td></tr>
<tr><td>pristine25 auto</td><td>4/25</td><td>74.2%</td><td>6.40</td><td><span class="tag honest">check-only cell, evaluated once in iter13</span></td></tr>
<tr><td>pristine25 manual corners</td><td>3/25</td><td>78.2%</td><td>5.36</td><td><span class="tag honest">check-only cell, evaluated once in iter13</span></td></tr>
<tr><td>all221 auto</td><td>21/221</td><td>76.4%</td><td>5.83</td><td><span class="tag">mixed, bookkeeping</span></td></tr>
<tr><td>all221 manual corners</td><td>20/221</td><td>78.8%</td><td>5.27</td><td><span class="tag">mixed, bookkeeping</span></td></tr>"""
new_table = """<tr><td>expanded94 auto</td><td>11/94</td><td>78.4%</td><td>5.28</td><td><span class="tag">development set</span></td></tr>
<tr><td>expanded94 manual corners</td><td>11/94</td><td>81.4%</td><td>4.57</td><td><span class="tag">development set</span></td></tr>
<tr><td>unseen31 auto</td><td>1/31</td><td>78.2%</td><td>5.48</td><td><span class="tag honest">check-only cell</span></td></tr>
<tr><td>unseen31 manual corners</td><td>2/31</td><td>78.2%</td><td>5.42</td><td><span class="tag honest">check-only cell</span></td></tr>
<tr><td>pristine22 manual corners</td><td>3/22</td><td>81.6%</td><td>4.55</td><td><span class="tag honest">check-only cell</span></td></tr>
<tr><td>pristine25 auto</td><td>4/25</td><td>74.2%</td><td>6.40</td><td><span class="tag honest">check-only cell, evaluated once in iter13</span></td></tr>
<tr><td>pristine25 manual corners</td><td>4/25</td><td>78.3%</td><td>5.32</td><td><span class="tag honest">check-only cell, evaluated once in iter13</span></td></tr>
<tr><td>all221 auto</td><td>21/221</td><td>76.6%</td><td>5.79</td><td><span class="tag">mixed, bookkeeping</span></td></tr>
<tr><td>all221 manual corners</td><td>21/221</td><td>79.0%</td><td>5.24</td><td><span class="tag">mixed, bookkeeping</span></td></tr>"""
rep(old_table, new_table)

rep("""<p class="small">Occupied-point accuracy 62.1% on all221 auto. Bar nonzero""",
    """<p class="small">Occupied-point accuracy 62.4% on all221 auto. Bar nonzero""")

rep("""<p class="small">Flag cuts were re-derived leave-one-source-out on expanded94
for candidate v13 (development set): auto priority 0.49, needs-check 0.79;
manual priority 0.52, needs-check 0.78. Manual priority moved up from 0.48,
so more stacks sit in the priority queue than in iteration 13. The examples
below are manual-corner candidate v13 reads, so they use the manual pair and
flags match reads. Frozen manual cuts on check-only unseen31 caught 94.0% of
wrong stacks combined, left 0.32 residual errors per board, and 95.4% of
unflagged stacks were correct, so about 1 in 22 unflagged stacks was still
wrong there. Auto cuts on unseen31 caught 90.7%, residual 0.52, unflagged
91.3% correct. Pristine22 manual caught 99.0%, residual 0.05, but that is 22
frames from 5 sources and is not expected performance. Pristine25 manual
caught only 87.3%, residual 0.68, so the needs-check tier is not a 90%
guarantee on a new source mix. Pristine38 and new iteration 14 sources were
not used for any threshold here.</p>""",
"""<p class="small">Flag cuts were re-derived leave-one-source-out on expanded94
for candidate v14 in iteration 16 (development set): auto priority 0.50,
needs-check 0.81; manual priority 0.53, needs-check 0.79. Each cut moved up
slightly from the previous pair because v14 scores shifted up; adoption is
proposed, not yet integrated. The examples below are manual-corner candidate
v14 reads, so they use the manual pair and flags match reads. Frozen manual
cuts on check-only unseen31 caught 94.0% of wrong stacks combined, left 0.32
residual errors per board, and 95.3% of unflagged stacks were correct, so
about 1 in 21 unflagged stacks was still wrong there. Auto cuts on unseen31
caught 91.8%, residual 0.45, unflagged 91.6% correct. Pristine22 manual
caught 99.0%, residual 0.05, but that is 22 frames from 5 sources and is not
expected performance. Pristine25 manual caught only 88.0%, residual 0.64, so
the needs-check tier is not a 90% guarantee on a new source mix. Pristine38
and iteration 14 to 16 sources were not used for any threshold here.</p>""")

rep("""queue. The bar escalation cuts did not change in iteration 14 (manual 0.38,
auto 0.35). On check-only unseen31 manual that escalation fired on 8 of 31""",
"""queue. The bar escalation cuts did not change in iteration 16 (manual 0.38,
auto 0.35). On check-only unseen31 manual that escalation fired on 8 of 31""")
rep("caught only\n1 of 3, so treat it as queue ordering only.",
    "caught only\n1 of 3, so treat it as queue ordering only.")

src, n = re.subn(r"var EXAMPLES = \[.*?\];",
                 "var EXAMPLES = " + json.dumps(examples) + ";", src, count=1, flags=re.S)
assert n == 1
rep("var PRIORITY = 0.52, NEEDS = 0.78, BAR_ESCALATE = 0.38;",
    "var PRIORITY = 0.53, NEEDS = 0.79, BAR_ESCALATE = 0.38;")
assert "\u2014" not in src
assert "http://" not in src and "https://" not in src
assert "v13" not in src and "B1e2a20" not in src
out = os.path.join(ROOT, "iter16-flags", "preview-iter16.html")
open(out, "w").write(src)
print("wrote", out, len(src), "bytes")
