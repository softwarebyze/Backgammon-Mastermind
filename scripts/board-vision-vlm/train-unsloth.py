#!/usr/bin/env python3
"""Fine-tune a tiny multimodal model on board-field labels (GPU / Colab only).

This script is intentionally outside the Expo app. It does not run in CI.

Recommended first experiment: HuggingFaceTB/SmolVLM-256M-Instruct
Quality stretch: google/gemma-3n-E2B-it via Unsloth LoRA, then LiteRT-LM export.

Example:

  python scripts/board-vision-vlm/train-unsloth.py \\
    --data /tmp/board-vision-vlm \\
    --model HuggingFaceTB/SmolVLM-256M-Instruct \\
    --out /tmp/board-vlm-lora
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def load_rows(data_dir: Path) -> list[dict]:
  rows = []
  for path in sorted(data_dir.glob('*.json')):
    if path.name == 'manifest.json':
      continue
    payload = json.loads(path.read_text())
    if payload.get('track') != 'vlm-board-field':
      raise SystemExit(f'unexpected label track in {path}')
    image = data_dir / payload['image']
    if not image.is_file():
      raise SystemExit(f'missing image for {path.name}: {image}')
    rows.append({
      'image': str(image),
      'prompt': payload['prompt'],
      'target': payload['target'],
    })
  if not rows:
    raise SystemExit(f'no vlm-board-field labels in {data_dir}')
  return rows


def main() -> int:
  parser = argparse.ArgumentParser(description=__doc__)
  parser.add_argument('--data', type=Path, required=True, help='Directory from pnpm vision:vlm:export')
  parser.add_argument('--model', default='HuggingFaceTB/SmolVLM-256M-Instruct')
  parser.add_argument('--out', type=Path, required=True)
  parser.add_argument('--dry-run', action='store_true', help='Validate the dataset only')
  args = parser.parse_args()
  rows = load_rows(args.data)
  print(f'loaded {len(rows)} samples for {args.model}')
  print(f'example target: {rows[0]["target"]}')
  if args.dry_run:
    print('dry-run ok; install unsloth/transformers on a GPU host to train')
    return 0
  try:
    import torch  # noqa: F401
  except ImportError:
    print('torch is not installed in this environment.', file=sys.stderr)
    print('Use a GPU machine or Colab, then install Unsloth / transformers.', file=sys.stderr)
    return 2
  print('Training loop is intentionally not embedded here yet.')
  print('Wire Unsloth or HF Trainer against rows[{image,prompt,target}] and save to', args.out)
  print('Keep the target exactly 26 characters; do not train free-form captions.')
  return 0


if __name__ == '__main__':
  raise SystemExit(main())
