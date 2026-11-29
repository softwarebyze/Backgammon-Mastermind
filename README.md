# bgmm-qa evidence for PR #389 @ 7b10132

Commit-pinned preview: https://backgammon-mastermind-mk9stctbp-softwarebyzes-projects.vercel.app

**PASS**, with notes below. Zack reviews first — this branch is evidence only.

## Visual judgment

On iPhone 13 Pro Max portrait (428×926), 7 px pieces with 2 px gaps stack from the outer end (past the cube when that side owns it). 1 off is clearly a single bar with a count. 7 is easy to count by eye. 15 off with the cube in the owner's corner does not read as the old cramped barcode under a mid-tray cube: the stack starts just past the cube and runs toward the hinge, with the count well clear of the cube (min 4.12 px to the nearest piece, 138 px to the count). I think Zack would like this portrait tray.

- 390-wide portrait (iPhone 14-ish): the shorter board thins pieces to **6 px**, not 7. The code uses the largest thickness that still fits 15, so this is consistent with the layout rule even though the PR text says 7 px everywhere on phone portrait. It still looks countable, and the cube stays clear.
- Landscape 667×375: 6 px as specified, a bit tighter, still readable, no overlap.
- iPad and desktop: 9 px, very readable. 15 does not fill the tall half (pieces stay 9 px), which is the opposite of the old iPhone problem and looks fine.
- Galaxy S22 portrait (Chrome, setup screen): same layout on a real phone — cube in the owner's corner, stacks countable, no overlap. Landscape in Chrome clipped the tray (page chrome), so those shots are incomplete.

## Cube clearance (visible face, no overlaps anywhere)

| View | White-owned 15 | Black-owned 15 | Centred 14 (play) | Centred 15 |
|---|---|---|---|---|
| portrait 428 (7 px) | piece 4.12 / count 138.12 | 4.12 / 138.12 | 62.12 / 49.12 | setup only, 6 px, 60.76 / 47.76 |
| portrait 390 (6 px) | 4.12 / 109.12 | 4.12 / 109.12 | 67.12 / 54.12 | setup, 5 px, 38.81 / 25.81 |
| landscape 667 (6 px) | 4.12 / 109.12 | 4.12 / 109.12 | 52.12 / 39.12 | setup (off-screen clip) |
| iPad / iPad land / desktop (9 px) | 6 / 170 | 6 / 170 | 172 / 159 | 175–250 / 162–237 (setup if Play blocked) |

Editor at 14 off owned is tighter (2.76 White, 1.76 Black) but still a visible gap, 0 overlaps. Play from the editor (7 off, White owns) returned to a 428×448 play board at 7 px.

A finished 15–15 game cannot click Play, so centred 15 off both sides was measured on the position-setup board.

## Board size vs production

All compared play-mode views are identical: portrait 428×448 at (0, 187); portrait 390×404 at (0, 168); landscape 379×374 at (0, 0.5); iPad 768×728 at (128, 267); iPad landscape 998×728 at (0, 148); desktop 1000×728 at (36, 86); editor 396×410 at (16, 246); RTL same as portrait.

## RTL and a11y

- Tray EN: `Bear off. White: 7 off. Black: 7 off` (and the matching counts at 15).
- Tray AR: `إخراج الحجر. الأبيض: 7 خارج. الأسود: 7 خارج`
- Tray HE: `הוצאת כלי. לבן: 7 בחוץ. שחור: 7 בחוץ`
- Cube play-mode EN: `Cube 2 · White` / `Cube 2 · Black` / `Cube 1 · Center`
- Cube AR: `المكعب 2 · الأبيض`
- Cube HE: `קובייה 2 · לבן`
- Editor cube: `Doubling cube: 2. Cube owner: White` (and Centered / Black).

Tray and corner cube look the same in Arabic and Hebrew.

## Checks

Local `pnpm check-all` on `7b10132`: 213 suites / 1,528 tests, knip hints only. CI on the tip was all green, including iOS release simulator smoke and Android Maestro.

## Devices

MacBook Pro was online. Galaxy S22 (`R5CT91DC4PL`) screenshots are in `devices/`. iPhone 17 Pro and iPad were unavailable. iPhone 13 Pro Max was paired, but `idevicescreenshot` failed (`screenshotr` needs a Developer disk image, which was not mounted). `pymobiledevice3` is not installed; `devicectl` can launch Safari with `--payload-url` but has no screenshot command.
