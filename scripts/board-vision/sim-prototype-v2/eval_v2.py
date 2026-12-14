import sys, os, json
sys.path.insert(0, os.path.expanduser("~/workspace/board-vision-sim-loop/iter2"))
sys.path.insert(0, os.path.expanduser("~/workspace/board-vision-sim-loop/sim-prototype-v2"))
import real_eval as R, inference as I
import numpy as np
from collections import defaultdict
rows = [json.loads(l) for l in open(os.path.expanduser(
    "~/workspace/goals/backgammon-mastermind-board-scanner/hidden_files/real-eval-labels.jsonl"))]
lab = [r for r in rows if r.get('status') == 'labeled']
params = I.load_params(os.path.expanduser(
    "~/workspace/board-vision-sim-loop/sim-prototype-v2/model_v2.npz"))
LIGHT = {"white", "red", "green"}
res = []
for r in lab:
    key = os.path.basename(r['frame_path']) if r['source_id'] == 'wikimedia-commons' else r['source_id']
    corners = r.get('board_corners_px') or R.CORNERS[key]
    arr = R.warp(r['frame_path'], [tuple(c) for c in corners])
    probs = I.predict_probs(arr, params)
    pred = probs.argmax(axis=1) - 8
    conf = probs.max(axis=1)
    sign = 1 if r['positive_color'] in LIGHT else -1
    pred_lab = pred * sign
    if sign < 0:
        pred_lab[24], pred_lab[25] = -pred[25], -pred[24]
    truth = np.array(R.label_strips(r))
    res.append((r['source_id'], os.path.basename(r['frame_path']), pred_lab, truth, conf))

def metrics(items, name):
    pred = np.array([x[2] for x in items]); truth = np.array([x[3] for x in items])
    conf = np.array([x[4] for x in items])
    wrong = pred[:, :26] != truth[:, :26]; exact = ~wrong.any(axis=1)
    confident = (conf[:, :26].mean(axis=1) >= 0.90) & (conf[:, :26].min(axis=1) >= 0.75)
    decline = conf[:, :26].min(axis=1) < 0.6
    acc = exact[~decline].mean() if (~decline).any() else float('nan')
    print(f"{name}: n={len(items)} exact={exact.mean():.3f} ({exact.sum()}) "
          f"per_point={1-wrong[:,:24].mean():.3f} mean_corr={wrong.sum(axis=1).mean():.2f} "
          f"decline={decline.mean():.3f} exact_accepted={acc:.3f} "
          f"confident_wrong={int((confident & ~exact).sum())}")

metrics(res, 'ALL61')
by = defaultdict(list)
for x in res: by[x[0]].append(x)
for s in sorted(by): metrics(by[s], s)
json.dump([{"source": s, "frame": f, "pred": p.tolist(), "truth": t.tolist(),
            "conf": [round(float(c), 3) for c in cf]} for s, f, p, t, cf in res],
          open(os.path.expanduser("~/workspace/board-vision-sim-loop/iter2/real-results-v2.json"), 'w'), indent=1)
