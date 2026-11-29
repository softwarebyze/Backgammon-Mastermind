# PR #389 at 7b10132: one borne-off thickness whether or not the cube is owned

Preview: https://backgammon-mastermind-mk9stctbp-softwarebyzes-projects.vercel.app

Zack picked 7 px pieces with 2 px gaps everywhere on phone portrait, so pieces never change size when the cube is taken.

## Layout
- An unowned cube stays centred on the hinge. An owned cube, or the cube during an offer, sits in its owner's outer tray corner.
- A stack starts flush at 4 px unless its player's cube is in that corner; then it starts just past the cube. The other side stays flush.
- Thickness is the largest size that still fits 15 in both positions, so taking the cube never resizes the pieces.
- Phone portrait (428×926): 7 px, 2 px gaps, both halves, owned or centred.
- Landscape 667×375: 6 px (unchanged).
- iPad and desktop: 9 px (unchanged).
- Position editor: 6 px for both owners (it used to drop from 7 to 6 when the cube moved into a corner).

## Checks
`collisions.md`: the cube overlaps 0 pieces and 0 counts in every case, including portrait, 667×375, iPad, desktop, RTL and the editor. Board rects match production: 428×448, 379×374, 768×728, 1000×728, and the editor at 396×410.
