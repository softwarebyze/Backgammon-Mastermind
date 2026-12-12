#!/usr/bin/env python3
"""Build preview-iter14.html from preview-iter13.html.

Thresholds changed in iter14 (manual priority 0.48 to 0.52, manual
needs-check 0.77 to 0.78, auto priority 0.48 to 0.49, auto needs-check
0.79 unchanged, bar escalation cuts unchanged), so the prototype is
rebuilt with candidate v13 manual-corner example reads regenerated in
per-frame-v13-bardp-manual-221-flags.jsonl, honest metrics labeled
development set versus check-only, manual-corner default, mandatory
review, and no numeric confidence displayed. No em dashes.
"""
import json, os, re

ROOT = os.path.expanduser("~/workspace/board-vision-sim-loop")
src = open(os.path.join(ROOT, "iter13-integration", "preview-iter13.html")).read()
rows = [json.loads(l) for l in open(os.path.join(
    ROOT, "iter14-integration", "per-frame-v13-bardp-manual-221-flags.jsonl"))]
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
    pri = sum(1 for i, v in enumerate(p) if v < 0.52 or (i >= 24 and r["bar_q_decoded_net"] < 0.38))
    comb = sum(1 for v in p if v < 0.78)
    print(name, "priority flags", pri, "combined flags", comb)

def rep(old, new):
    global src
    assert old in src, old[:90]
    src = src.replace(old, new, 1)

rep("<title>Board vision review preview, iteration 13</title>",
    "<title>Board vision review preview, iteration 14</title>")
rep("Iteration 13 standalone harness.", "Iteration 14 standalone harness.")
rep("corrections are about 5.9 per board auto and 5.3 manual",
    "corrections are about 5.8 per board auto and 5.3 manual on all221")
rep("<h2>Honest metrics, candidate v10 point head plus bar F2e2a275 plus bar DP</h2>",
    "<h2>Honest metrics, candidate v13 point B1e2a20 plus bar F2e2a275 plus bar DP plus bar margin tau</h2>")

old_table = """<tr><td>expanded94 auto</td><td>11/94</td><td>77.9%</td><td>5.39</td><td><span class="tag">development set</span></td></tr>
<tr><td>expanded94 manual corners</td><td>11/94</td><td>81.2%</td><td>4.64</td><td><span class="tag">development set</span></td></tr>
<tr><td>unseen31 auto</td><td>1/31</td><td>77.2%</td><td>5.74</td><td><span class="tag honest">check-only cell</span></td></tr>
<tr><td>unseen31 manual corners</td><td>2/31</td><td>78.1%</td><td>5.48</td><td><span class="tag honest">check-only cell</span></td></tr>
<tr><td>pristine22 auto</td><td>2/22</td><td>78.6%</td><td>5.27</td><td><span class="tag honest">check-only cell</span></td></tr>
<tr><td>all196 auto</td><td>17/196</td><td>76.3%</td><td>5.86</td><td><span class="tag">mixed, bookkeeping</span></td></tr>
<tr><td>all196 manual corners</td><td>16/196</td><td>78.6%</td><td>5.33</td><td><span class="tag">mixed, bookkeeping</span></td></tr>"""
new_table = """<tr><td>expanded94 auto</td><td>11/94</td><td>78.2%</td><td>5.33</td><td><span class="tag">development set</span></td></tr>
<tr><td>expanded94 manual corners</td><td>11/94</td><td>81.3%</td><td>4.61</td><td><span class="tag">development set</span></td></tr>
<tr><td>unseen31 auto</td><td>1/31</td><td>78.0%</td><td>5.55</td><td><span class="tag honest">check-only cell</span></td></tr>
<tr><td>unseen31 manual corners</td><td>2/31</td><td>78.2%</td><td>5.42</td><td><span class="tag honest">check-only cell</span></td></tr>
<tr><td>pristine22 manual corners</td><td>3/22</td><td>81.4%</td><td>4.59</td><td><span class="tag honest">check-only cell</span></td></tr>
<tr><td>pristine25 auto</td><td>4/25</td><td>74.2%</td><td>6.40</td><td><span class="tag honest">check-only cell, evaluated once in iter13</span></td></tr>
<tr><td>pristine25 manual corners</td><td>3/25</td><td>78.2%</td><td>5.36</td><td><span class="tag honest">check-only cell, evaluated once in iter13</span></td></tr>
<tr><td>all221 auto</td><td>21/221</td><td>76.4%</td><td>5.83</td><td><span class="tag">mixed, bookkeeping</span></td></tr>
<tr><td>all221 manual corners</td><td>20/221</td><td>78.8%</td><td>5.27</td><td><span class="tag">mixed, bookkeeping</span></td></tr>"""
rep(old_table, new_table)

rep("""<p class="small">Occupied-point accuracy 61.9% on all196 auto. Bar nonzero
recall 17/46 auto and 15/46 manual, empty-bar false positives 5 auto and 8
manual. Decline 100% in every cell. Confident-wrong 0. No safe acceptance
rule exists, and no numeric confidence is shown for any stack in this flow
because the scores are underconfident and are not a chance of being right.</p>""",
"""<p class="small">Occupied-point accuracy 62.1% on all221 auto. Bar nonzero
recall 17/50 auto and 16/50 manual, empty-bar false positives 6 auto and 7
manual. Decline 100% in every cell at the 0.6 cut plus bar margin tau 0.55.
Confident-wrong 0. No safe acceptance rule exists: lowering either gate
accepts mostly wrong boards on check-only cells. No numeric confidence is
shown for any stack in this flow because the scores are underconfident and
are not a chance of being right.</p>""")

rep("""<p class="small">Flag cuts were re-derived leave-one-source-out on expanded94
for this candidate (development set): auto priority 0.48, needs-check 0.79;
manual priority 0.48, needs-check 0.77. The examples below are manual-corner
candidate reads, so they use the manual pair and flags match reads. Frozen
manual cuts on check-only unseen31 caught 93.5% of wrong stacks combined,
left 0.35 residual errors per board, and 95.2% of unflagged stacks were
correct, so about 1 in 21 unflagged stacks was still wrong there. Auto cuts
on unseen31 caught 91.0%, residual 0.52, unflagged 91.4% correct. Pristine22
manual caught 99.1%, residual 0.05, but that is 22 frames from 5 sources and
is not expected performance. Pristine25 was not evaluated with this
candidate and is not spent here.</p>""",
"""<p class="small">Flag cuts were re-derived leave-one-source-out on expanded94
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
not used for any threshold here.</p>""")

rep("""queue. On check-only unseen31 manual that escalation fired on 8 of 31 boards
and caught 5 of 6 wrong bar pairs; on pristine22 it fired on 2 of 22 and
caught 2 of 3. No bar number is displayed. Escalation only orders attention,
it never clears the bar.</p>""",
"""queue. The bar escalation cuts did not change in iteration 14 (manual 0.38,
auto 0.35). On check-only unseen31 manual that escalation fired on 8 of 31
boards and caught 5 of 6 wrong bar pairs; on pristine22 it fired on 2 of 22
and caught 2 of 3; on pristine25 manual it fired on 5 of 25 and caught only
1 of 3, so treat it as queue ordering only. No bar number is displayed.
Escalation only orders attention, it never clears the bar.</p>""")

# bar recall line in review section, if present
src = src.replace("Nonzero bar recall was only 17/46 auto and 15/46 manual",
                  "Nonzero bar recall was only 17/50 auto and 16/50 manual on all221")

src, n = re.subn(r"var EXAMPLES = \[.*?\];",
                 "var EXAMPLES = " + json.dumps(examples) + ";", src, count=1, flags=re.S)
assert n == 1
rep("var PRIORITY = 0.48, NEEDS = 0.77, BAR_ESCALATE = 0.38;",
    "var PRIORITY = 0.52, NEEDS = 0.78, BAR_ESCALATE = 0.38;")
assert "\u2014" not in src
assert "http://" not in src and "https://" not in src
out = os.path.join(ROOT, "iter14-integration", "preview-iter14.html")
open(out, "w").write(src)
print("wrote", out, len(src), "bytes")
