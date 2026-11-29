# Cube clearance and thickness — QA of PR #389 @ 0e9debb

Visible cube face vs nearest piece / count. Negative would mean overlap. **None overlapped.**

## Editor, owned cube (piece / count clearance, px)

| View | Thickness | White-owned 14 | Black-owned 14 | White-owned 15 | Black-owned 15 |
|---|---|---|---|---|---|
| portrait 428 | 7 px, 1 px gap | 2.76 / 114.76 | 1.76 / 113.76 | 2.76 / 122.76 | 1.76 / 121.76 |
| portrait 390 | 7 px, pieces overlap 1.16 px | 2.81 / 86.97 | 2.81 / 86.95 | 2.81 / 92.81 | 2.81 / 92.81 |
| landscape 667×375 | 8 px (editor board overflows this viewport) | 2.37 / 141.37 | 1.36 / 140.36 | 2.37 / 151.37 | 1.36 / 150.36 |
| iPad / iPad landscape / desktop | 9 px, 2 px gap | 2.37 / 155.37 | 1.36 / 154.36 | 2.37 / 166.37 | 1.36 / 165.36 |

bgmm's 3–4 px claim is high. The tightest measured gap is **1.36 px** (Black-owned, iPad/desktop/landscape editor) and **1.76 px** on a 428-wide editor. In stills that is a hairline of tray, not a touch. Count labels stay far clear.

## Play mode (no regression; 390 improved)

| View | Thickness | White-owned 15 | Black-owned 15 | Centred 14 |
|---|---|---|---|---|
| portrait 428 | 7 px, 2 px gap | 4.12 / 138.12 | 4.12 / 138.12 | 62.12 / 49.12 |
| portrait 390 | **7 px, 1 px gap** (was 6 px at 7b10132) | 4.12 / 124.12 | 4.12 / 124.12 | 53.12 / 40.12 |
| landscape 667×375 | 6 px, 1 px gap | 4.12 / 109.12 | 4.12 / 109.12 | — |
| iPad / iPad landscape / desktop | 9 px, 2 px gap | 6 / 170 | 6 / 170 | — |

## Board size vs production

All compared views match: play 428×448 at (0, 187); 390×404 at (0, 168); landscape 379×374 at (0, 0.5); iPad 768×728 at (128, 267); iPad landscape 998×728 at (0, 148); desktop 1000×728 at (36, 86); editor 396×410 at (16, 246) on 428 and 358×334 at (16, 246) on 390.

A finished 15–15 game cannot click Play, so that case stays on the setup board.

## Editor vs play measurements (same 15-off, White owns)

| View | Editor | Play |
|---|---|---|
| 428 | 7 px, 1 px gap, cube 2.76 px | 7 px, 2 px gap, cube 4.12 px |
| 390 | 7 px, **overlap −1.16 px**, cube 2.81 px | 7 px, 1 px gap, cube 4.12 px |
