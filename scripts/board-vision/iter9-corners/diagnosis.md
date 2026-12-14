# Iter9 diagnosis: why auto corners fail on handheld case boards

No em dashes. Measured on the 3 iter8 labeled tilted frames, old
iter6 Hough quad pipeline, original and orientation-normalized
(portrait rotated 90 degrees clockwise). Numbers from diagnostic
scripts run iter9; downstream numbers are iter8.

## Failure decomposition

1. Orientation. Portrait end-on frames have the board long axis
   vertical. The broadcast detectors assume a landscape board, so on
   original frames corner error is 463 to 514 px and candidate
   generation contains nothing near the field (best rectangle
   candidate error 433 to 439 px). Orientation normalization is
   necessary but not sufficient: after rotation, quad error is still
   66 px (1s28KuVTDO4), 75 px (phxA2246R9s), and the landscape
   Wikimedia photo is 89 px.

2. Scoring, not proposals, is the main failure after rotation.
   Rectangle candidates contain near-true quads (best candidate
   error 15, 38, and 17 px on the three frames), and Hough proposals
   contain 27 px and 59 px candidates on two frames (phxA2246R9s
   Hough proposals fail: best kept proposal 208 px, the cheap
   support ranking drops the true quad among 6121 plausible
   combinations). But the combined score at the manual quad is far
   below the score of the detected wrong quad on every frame
   (weakened-prior quad score: manual 36.9 vs detected 71.1;
   43.3 vs 61.0; 41.9 vs 91.5). Any reranking by this score picks
   the wrong quad.

3. Why the score prefers wrong quads on case boards:
   - Signed template cancellation. The point-triangle template is a
     signed contrast template: it assumes the two point colors lie
     on opposite sides of the field color in RGB. Case boards often
     have a dark field with two lighter point colors (black field,
     orange and grey points; purple field, orange and lilac points),
     so the two classes cancel in the projection. Template R2 at
     the manual quad is 0.014 to 0.041, below the wrong quads at
     0.07 to 0.145. A 3-class eta-squared variant was also tested
     and still favors the detected subregions (manual 0.026 to
     0.110 vs detected 0.138 to 0.245 after parameter search),
     because a half-board plus tray subregion separates into three
     strong color classes.
   - Explained-std term rewards high-variance patches. Including
     tray, clock, table, or checker rows raises template std;
     the wrong quads gain 12 to 34 points from this term alone.
   - Base-row term rewards checker rows. Sampling just inside the
     top and bottom edges lands on checker stacks on case boards,
     and a shifted quad whose base row crosses a checker row scores
     higher (base_inside contribution 8.0 capped for wrong quads vs
     1.3 to 5.4 at manual).
   - Bar terms misfire on hinge bars. The wide hinge with clasps,
     wood grain, a bar checker, and social overlay icons gives
     bar_std 51 to 60 at the manual quad (penalty about 7 to 8
     points), while a wrong quad centered on a uniform table or
     tray strip gets bar_std near 6 and maximum bar contrast.
   - Broadcast geometry priors fight handheld framing. Field width
     fraction is 0.36 to 0.40 on rotated portrait frames and 0.82
     on the Wikimedia photo, against a prior centered at 0.52;
     aspect is 0.77 to 0.88 after rotation (foreshortening along
     the long axis) and 1.39 on Wikimedia, against a prior centered
     at 1.04. Weakening priors to one quarter (iter6 quad setting)
     reduces but does not remove the gap; priors are not the main
     term.
   - Case structure creates stronger competing rectangles: outer
     case edges, slot tray dividers at the short ends, hinge band
     edges, clock and scorecard rectangles. Edge support at wrong
     quads exceeds manual on two of three frames.

4. The rect versus quad gate cannot rescue this. In iter8 the gate
   chose quad on all three original frames and the result was still
   34.7 percent per-point, because both alternatives were wrong
   corner sets. Gate validation only becomes meaningful once a
   detector lands near the field.

Conclusion: reweighting the broadcast score is unlikely to fix
handheld case boards, because its core template term is
structurally mismatched to case-board color geometry and its
auxiliary terms reward case furniture. Iter9 therefore trains a
corner detector in simulation on rendered case boards (portrait
end-on, landscape side-on, trays, hinge, rails, clutter) and
validates on real frames that were never used for training or
selection.
