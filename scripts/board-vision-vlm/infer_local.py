#!/usr/bin/env python3
"""Local offline inference bridge for the parallel VLM reader.

Prints a single line of model text (ideally the 26-character board field).
The TypeScript parser in src/lib/board-vision/vlm/parse.ts enforces the schema.

Until weights exist, this exits with code 3 so the app path stays fail-closed.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def main() -> int:
  parser = argparse.ArgumentParser(description=__doc__)
  parser.add_argument('--image', type=Path, required=True)
  parser.add_argument('--weights', type=Path, help='Fine-tuned checkpoint or adapter directory')
  parser.add_argument('--prompt-file', type=Path, help='Optional prompt override')
  args = parser.parse_args()
  if not args.image.is_file():
    print(f'missing image: {args.image}', file=sys.stderr)
    return 2
  if args.weights is None or not args.weights.exists():
    print('UNREADABLE')
    print('no local VLM weights; refuse to invent a board', file=sys.stderr)
    return 3
  print('UNREADABLE')
  print(f'weights present at {args.weights}, but runtime wiring is not implemented yet', file=sys.stderr)
  return 3


if __name__ == '__main__':
  raise SystemExit(main())
