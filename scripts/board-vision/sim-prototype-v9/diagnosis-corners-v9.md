# Auto corner error diagnosis, iteration 9

Expanded94 only, partly development-set. No pristine, unseen31, or
additions18 rows were used. Relative transform measured in
rectified strip coordinates: a feature at canonical position u
under the manual/refit warp appears at v under the auto warp, and
displacement v minus u is sampled at strip centers and stack base
centers. An affine fit over the field grid decomposes the error.
Full numbers in diagnosis-corners-v9.json, code in
diagnose_corners.py. Frames local only, never committed.
Mandatory review retained.

## Distribution, expanded94

Frame-weighted quantiles include two wikimedia detector failures
(scale_x 1.16 and 1.60, displacement up to 103 px) and one
41aNoSehfZw frame at scale_x 1.17. The typical90 subset excludes
frames with max grid displacement over 25 px (90 of 94 frames).
Rotation and shear are zero on every non-wikimedia frame because
both corner sets are axis-aligned rectangles; the error is
anisotropic scale plus translation, not rotation.

| Quantity | q10 | q25 | median | q75 | q90 | mean |
|---|---|---|---|---|---|---|
| translation dx at center, px | -0.37 | 0.57 | 1.65 | 3.54 | 5.10 | 2.00 all94 |
| translation dy at center, px | -9.89 | -2.84 | -0.39 | 1.64 | 3.91 | -1.78 all94 |
| scale_x minus 1 | -0.005 | 0.000 | 0.005 | 0.019 | 0.040 | 0.020 all94 |
| scale_y minus 1 | -0.063 | -0.029 | -0.004 | 0.017 | 0.030 | -0.008 all94 |
| strip dx, px | -0.54 | 0.52 | 1.42 | 3.27 | 5.89 | mean abs 3.17 all94 |
| strip dy, px | -11.08 | -3.44 | -0.28 | 1.61 | 4.28 | mean abs 4.53 all94 |
| base inset change, px | -6.30 | -2.56 | -0.25 | 2.88 | 9.86 | see below |

Base inset change is strip-local: top row dy at the stack base,
bottom row minus dy, so positive means the stack base and point
triangle base move inward from the field edge. Inset change over
3 px on 25.0 percent of strips, over 5 px on 18.3 percent, over
8 px on 14.4 percent, over 12 px on 6.7 percent (typical90).
Inset change under minus 3 px on 22.8 percent. Top and bottom
frame inset changes correlate at minus 0.39: the auto quad
usually includes extra rail on one side and crops the other.

Strip dx grows left to right: column means 0.79 px at column 0
to 3.47 px at column 11 on typical90, a pitch expansion
signature (scale_x over 1), with a step at the bar. Fraction of
strips with abs dx over 4 px is 19.1 percent, over 8 px 3.7
percent, over 11 px (half pitch) 0 percent on typical90. So
neighbor stacks rarely cross into the center zone horizontally;
the vertical inset error is the larger term. Source-macro
medians: translation dx 1.01 px, dy minus 0.94 px, scale_x
1.002, scale_y 0.989. Per-source scale_x means range 0.987 to
1.039 (Ow_-WNcpLKo highest), scale_y means 0.864 to 1.033.

## Ow_-WNcpLKo empty-to-occupied

V8 totals DP, 12 frames. Manual per-point 83.7 percent, empty
accuracy 94.5 percent (8 of 145 empty points to occupied),
occupied 72.7 percent. Auto per-point 68.8 percent, empty 63.4
percent (53 of 145), occupied 74.1 percent. Occupied does not
fall; the whole regression is empty points. Mean empty-class
probability on empty points falls 0.60 manual to 0.39 auto.

Ow auto affine is consistent in x: translation dx about 5.1 px,
scale_x 1.040, so strip dx runs about 0 px at column 0 to 10.3
px at column 11. The own stack moves into the right neighbor
zone and the left neighbor stack moves toward the center zone
at right columns. But empty-to-occupied rate does not rise with
dx: 42.9 percent at dx under 2 px, 42.9 percent at 2 to 5,
31.0 percent at 5 to 8, 35.2 percent at 8 plus. It also does
not track neighbor occupancy: 37.7 percent with an occupied
neighbor, 35.5 percent without; only 16 of 53 errors predict
the sign of an occupied neighbor, 27 have no occupied neighbor
at all. Neighbor bleed is not the mechanism.

The driver is vertical base inset. On typical Ow frames the auto
quad top edge sits about 33 image px above the manual top edge
(157 versus 190), scale_y about 0.97, translation dy about plus
6.5 px, giving top base inset change about plus 9.4 px and
bottom about minus 3.5 px. On two frames the auto quad is
shifted down instead (translation dy about minus 20 px), giving
bottom inset change about plus 20 px and top about minus 17 px.
Empty-to-occupied concentrates exactly where inset change
exceeds about 5 px: top row 32 of 60 empty points (53.3
percent) at inset 5 to 12 px, bottom row 17 of 19 (89.5
percent) at inset over 12 px, versus 4 of 66 (6.1 percent)
where inset change is under 5 px. Occupied accuracy in the
high-inset cells stays 76 to 77 percent.

Mechanism: when the auto quad includes rail or overlay beyond
the field edge, the whole field compresses and the point
triangle base plus rail boundary move inward into the strip
rows where the first checker of a stack is expected. The model
reads the shifted triangle or rail edge as a checker, mostly
minus 1 on top even columns (19 of 28 top errors). Worst strips
by empty-to-occupied count: strip 8 (point 21, top) 6 of 11,
strip 10 (point 23, top) 6 of 10, strip 0 (point 13, top) 5 of
5, strip 2 (point 15, top) 5 of 6, strip 21 (point 3, bottom)
4 of 10, strip 22 (point 2, bottom) 4 of 10. Top row error
rate 42.1 percent of empty points, bottom 30.4 percent,
matching the typical top inset error.

Training implication: jitter must warp the whole board image so
triangles and rails move with the stacks, with inset changes up
to about plus 10 px common and plus 20 px in the tail, scale_x
up to 1.04, scale_y down to about 0.93 typical, translation dx
mostly 0 to 5 px. Stack-only base inset in the renderer does
not reproduce the triangle shift. Broad symmetric jitter (v7)
wastes capacity on rotation, shear, and negative dx that the
measured distribution does not contain, and the v7 loss
rebalance traded occupied accuracy away. V9 therefore samples
the measured affine directly, keeps v6 loss weights, and keeps
hard themes at or below v6 share.
