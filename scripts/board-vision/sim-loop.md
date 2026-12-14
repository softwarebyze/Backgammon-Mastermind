# Board vision simulation loop

Stacked on PR #397 (feat/offline-board-import). Draft only, do not merge.

Goal: train the board reader in simulation and evaluate it on held-out real
game photos and video frames until it is highly accurate and ready to test,
with mandatory human review retained in the product flow.

Target bar, measured on held-out data split by source:
- Clear separated real boards: at least 90% exact
- Usable real frames: at least 75% exact, per-point accuracy at least 98%
- Mean corrections needed at most 1.0
- Wrong-but-confident full reads at most 1%

Downloaded frames and photos are local evaluation data only and are never
committed to this repo. Synthetic results are never presented as real-photo
accuracy.
