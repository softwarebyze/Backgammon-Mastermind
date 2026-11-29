# PR #389 at 0e9debb: borne-off pieces stay 7 px in Position setup

Preview: https://backgammon-mastermind-qdtrjvppg-softwarebyzes-projects.vercel.app

Zack said the pieces in Position setup looked way too thin. The setup board is smaller than the game board, so the "fit 15 with the cube in either place" rule dropped the pieces to 6 px on a 428 phone and 5 px on a 390 phone. A 390 phone in a game also got 6 px.

## Options compared (`options-editor.png`)
- **(a) 7 px minimum with a 1 px gap when space is tight.** This fixes the 428 editor (7 px with 1 px gaps) and a 390 phone in a game (7/1). It does not fit the 390 editor, which has 89 px of room against 119 px needed.
- **(b) Keep a minimum size and let pieces overlap as they near 15.** This works everywhere. Used alone at the preferred size (8 px on the 428 editor), it changes the D1 look even where (a) would fit.
- **(c) Editor-specific room, such as a wider tray.** This was rejected because a wider tray adds width, not height. Height is the limit, and it would change the board.

## Picked: (a), with (b) only as a fallback
Pieces are never thinner than 7 px on phones. The gap goes from 2 px to 1 px first. Only if 15 still don't fit at 6 px (the 390 editor) do 7 px pieces overlap, by at most 2 px each (step 5.8 px). The 428 game (7/2), 667×375 (6/1), iPad and desktop (9/2) are unchanged.

| View | Before | Now |
|---|---|---|
| 428 game | 7 px, 2 gap | 7 px, 2 gap |
| 428 Position setup | 6 px, 1 gap | 7 px, 1 gap |
| 390 game | 6 px, 1 gap | 7 px, 1 gap |
| 390 Position setup | 5 px, 1 gap | 7 px, overlapping (5.8 px step) |
| 667×375 | 6 px, 1 gap | 6 px, 1 gap |
| iPad, desktop | 9 px, 2 gap | 9 px, 2 gap |

## Checks
- In every case, with or without an owned cube, the cube overlaps 0 pieces and 0 counts (`collisions.md`).
- The stack's start is unchanged, so the cube clearance at 14 and 15 off is the same as before.
- Board sizes are unchanged: 428×448 and 396×410 on the 428 phone, 390×404 and 358×334 on the 390 phone.
