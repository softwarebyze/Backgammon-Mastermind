# Parallel offline VLM board reader

This track runs **beside** the classical CV importer in
[`scripts/board-vision`](../board-vision/README.md) and PR #397. It does not
replace that pipeline.

Goal: much higher exact reads on glare, overlap, and obstruction while staying
**100% offline** (no upload, no hosted inference).

## Reliability stack (not “model magic”)

A generative VLM alone will not give tournament-grade certainty. The parallel
reader aims for **fail-closed reliability**:

1. **Constrained target** — answer is only the 26-character XGID board field
   (black bar, points 1–24, white bar). No dice, cube, turn, or borne-off.
2. **Legal validation** — reject malformed or empty/illegal counts before
   review. Missing checkers must not silently become borne off.
3. **Mandatory human review** — same Positions review UI as classical.
4. **Classical remains default** — VLM is an explicit experimental choice.

## Model choices

| Track | Why | Ship notes |
|---|---|---|
| **SmolVLM-256M** (first experiment) | Small enough for Expo via `llama.rn` / ONNX; fast iteration | Optional download, not APK-bundled |
| **Gemma 3n E2B** (quality stretch) | Strong on-device multimodal; Unsloth fine-tune → LiteRT-LM | ~2–3 GB download; native-first |
| Specialized detector (YOLO / keypoints) | Often better at counting disks than VLMs | Separate future track if VLM plateaus |

Start with SmolVLM for plumbing and dataset feedback. Move to Gemma 3n if clean
synthetic exactness stalls below the classical separated-clean baseline (~89%).

## App wiring

- `src/lib/board-vision/reader.ts` — `classical` \| `vlm`
- `src/lib/board-vision/vlm/*` — prompt, parse, runtime registry, recognize
- Positions → Import a photo → **Classic reader** (default) or **Experimental VLM**
- Register weights later with `setBoardVlmRuntime(...)`. Until then VLM fails
  closed with a clear message.

## Dataset export

Reuse the classical synthetic renderer. Labels are board fields, not free text:

```sh
pnpm exec tsx scripts/board-vision-vlm/export-dataset.ts --count 64 --seed 92001 --split train --out /tmp/board-vision-vlm
```

Each sample writes `*.png` plus `*.json` with `prompt`, `target` (26 chars), and
the full classical metadata for audits.

## Training (outside the app)

`train-unsloth.py` documents a LoRA fine-tune on image→board-field pairs. Run it
on a GPU machine or Colab; do not vendor torch into the Expo app.

```sh
python scripts/board-vision-vlm/train-unsloth.py --help
```

## Local eval bridge

When a checkpoint exists, `infer_local.py` can score held-out PNGs. The app
runtime adapter can shell out to the same contract during development.

```sh
python scripts/board-vision-vlm/infer_local.py --image /tmp/board.png --weights /path/to/adapter
```

## What this PR deliberately does not claim

- No trained weights ship here.
- No tournament accuracy guarantee.
- No replacement of the classical reader or its stress harness.
