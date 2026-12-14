# Board-vision datasets

Bulk pixels never go in git. The committed specs here are the source of truth,
and one command rebuilds a dataset on any machine.

## Synthetic (`synth-v1.json`)

Fully reproducible from the renderer + config + seeds. No download required.

```sh
python scripts/board-vision/datasets/materialize.py synth            # full set
python scripts/board-vision/datasets/materialize.py synth --count train=2000
python scripts/board-vision/synth/validate.py 'data/board-vision/synth/synth-v1/train/labels-*.jsonl'
```

Output: `data/board-vision/synth/<name>/<split>/` plus a `dataset.json` recording
the renderer SHA-256, config SHA-256, Pillow/NumPy versions, and per-split label
hashes. Regenerating on another machine yields equivalent data; for a byte-pinned
copy use Hugging Face.

Push/pull the rendered shards (private by default) so machines and CI can skip
rendering:

```sh
export HF_TOKEN=...   # or `huggingface-cli login`
python scripts/board-vision/datasets/hf_sync.py push --repo zackebenfeld/backgammon-board-vision
python scripts/board-vision/datasets/hf_sync.py pull --repo zackebenfeld/backgammon-board-vision
```

## Broadcast pristine22 (`pristine22.jsonl`)

Pixels are copyrighted, so only ids/timestamps + manual labels are committed.
The fetcher rebuilds frames locally from YouTube.

```sh
python scripts/board-vision/datasets/materialize.py pristine
```

Output: `data/board-vision/frames/<source_id>/frame_<t>s.jpg`. Quarantined rows
(hands, transitions) are recorded but not used for scoring. Do **not** upload
these frames to Hugging Face or any public host.

## Label schema

Both datasets share it:

- `points`: 24 signed ints, index 0 = point 1. Positive = higher-luminance checker set.
- `bar`: `{positive, negative}` counts on the bar.
- `borne_off`: `{positive, negative}` counts off the board; `borne_off_inferred`
  marks rows where off is implied rather than read.
- `corners`: four `[x, y]` inner-field corners, TL/TR/BR/BL in image pixels.
- `positive_color` / `negative_color`: names or RGB for provenance.
- Synthetic rows also carry `seed`, `phase`, `occluded`, `theme`, `renderer` info.
