# Iteration 1 real data summary (2026-12-12)

Downloaded frames and photos are local evaluation data only and are never committed to this repo. Provenance manifest and labels live in the local goal workspace.

- Sources: 7 YouTube match/broadcast videos plus Wikimedia Commons. Seed video PPu38oxZNaE is 2026 Los Angeles Thomas Keisler vs Bodger Millerd Players Cup BMAB Round 2, clean overhead physical board.
- Downloaded: 102 images, about 18 MB, 720p frames extracted sparsely, no full videos.
- Labeled held-out frames: 27 across 6 sources (Michigan Players Cup 8, Las Vegas Woolsey vs Hall 7, Las Vegas Cutler vs Brandt 6, seed Los Angeles 3, Wikimedia 2, Japan Open 1). Every label verified: points plus bar plus borne off equals 15 per color. Split held out by source, never by frame.
- Quarantined: 53 frames (hands or mid-move occlusion, break screens, partial boards, stack counts that do not reconcile without guessing). Both Monte Carlo sources are fully quarantined at 720p; re-extract at 1080p next iteration.
- No real-photo accuracy is claimed yet. The labeled set is the held-out yardstick for candidate evaluation in later iterations.
