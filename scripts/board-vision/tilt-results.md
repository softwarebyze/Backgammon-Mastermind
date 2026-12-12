# Automatic alignment on angled boards

The [synthetic stress runner](README.md#photo-import-stress-test) renders
168 tilted setups under six conditions each. Select rows with view equal to
tilt and join by seed and condition. The previous results come from the
[stress matrix](stress-results.md). The updated reader matched all 228
previously exact cases and another 111. The angle correction uses the
visible checker rims and both hinge edges to check the crop. It never
inserts checkers to make the totals work.

| Condition | Previous exact | Updated exact | Incorrect draft | Conflict | Declined |
|---|---:|---:|---:|---:|---:|
| Clean | 97 | 122 | 42 | 0 | 4 |
| Dim | 70 | 94 | 51 | 0 | 23 |
| Glare | 10 | 27 | 136 | 4 | 1 |
| Hand | 4 | 4 | 161 | 2 | 1 |
| Arrow | 32 | 72 | 85 | 4 | 7 |
| Padded portrait | 15 | 20 | 79 | 4 | 65 |
| All | 228 | 339 | 554 | 14 | 101 |

Exact requires each point, both bar counts and no conflicts. No incorrect
draft without conflicts had both totals at 15 in the final run. Four arrow
cases produced that failure during development and now have regression
tests. A draft with missing pieces can still be mistaken for a bearoff.
Users must verify the position. Obstruction and glare are major limitations.

## One physical board

The original angled photo with metallic rims matched in Chrome and WebKit
at a mobile viewport. The test compared every point, both bar totals and
completion of the import with the browser offline after loading the app.
The original photo is private and excluded from the repository.

For sensitivity testing, Sharp rotated the same image, resized it, adjusted
brightness and JPEG-encoded it. Each group crossed all five rotations,
three widths and four brightness/quality pairs. The development group
improved from 7 to 56 exact. A second group gave 54 exact. None of the
ten failures showed two full totals.

| Group | Rotation (degrees) | Width (pixels) | Brightness factor / JPEG quality |
|---|---|---|---|
| Development | 0, 3, −4, 8, −9 | 1000, 760, 520 | 1/90, 0.65/90, 1.14/90, 0.82/42 |
| Additional | 1.5, −2, 5, −6.5, 10 | 940, 805, 620 | 0.76/77, 0.92/77, 1.03/77, 1.21/50 |

These results describe one transformed photo and a synthetic regression
set. They cannot predict accuracy on independent tournament photographs.
