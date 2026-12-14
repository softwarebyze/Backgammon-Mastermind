# Bar diagnosis, v6 phase A (iteration 8)

Totals DP, decline 0.6, temperature 1.12. Expanded93 is
development-set in part (orig77 selection, auto corner tuning).
Unseen31 is pristine15 plus new16, reported only, never used for
training, tuning, or selection. Mandatory review retained.
Downloaded frames local only, never committed. Numbers from
diagnose_bar.py and diagnosis-bar-v6.json, which reproduce the
checkpoint v6 cells exactly (expanded93 manual 9/93, 80.3 percent,
5.03 corrections; auto 9/93, 75.6 percent, 6.11; unseen31 auto
1/31, 73.1 percent, 6.94).

## Bar nonzero accuracy, separately

| Subset | Corners | Bar acc | Nonzero correct | Nonzero to empty | Empty to occupied (DP) | Raw argmax nonzero | Raw empty to occupied |
|---|---|---|---|---|---|---|---|
| expanded93 | manual | 84.4% | 2/19 | 17 | 12/167 | 1/19 | 41/167 |
| expanded93 | auto | 87.1% | 2/19 | 17 | 7/167 | 0/19 | 38/167 |
| unseen31 | manual | 77.4% | 0/8 | 8 | 6/54 | 0/8 | 23/54 |
| unseen31 | auto | 75.8% | 0/8 | 8 | 7/54 | 0/8 | 15/54 |
| all124 | auto | 84.3% | 2/27 | 25 | 14/221 | 0/27 | 53/221 |

Bar accuracy is mostly empty-bar accuracy. Truth counts are small:
expanded93 nonzero bar is 17 singles and 2 doubles. Mean true-class
probability on nonzero bar strips is 0.065 (expanded93 auto) and
0.045 (unseen31 auto), against mean empty-class probability 0.38
and 0.36 on those same strips. Empty bar strips get mean empty
probability only 0.40. The raw bar read barely separates nonzero
from empty; the totals DP suppresses most raw empty-to-occupied
false positives (38 raw to 7 DP, expanded93 auto) and rescues the
only 2 correct nonzero reads. This is a visual representation
failure, not a prior or loss-weight failure, consistent with v7:
doubling bar sampling and raising nonzero loss made nonzero bar
worse, 2/19 to 1/19.

## Root cause: bar checker vertical position

A rectified contact sheet of all 27 labeled frames with a nonzero
bar (local only, not committed) shows real bar checkers sitting
near the vertical center of the bar, often straddling the half
boundary, sometimes a checker diameter above or below center. The
v6/v7 renderer instead stacks bar checkers from the field edge:
positive from the top edge down, negative from the bottom edge up,
like point stacks. The inference strips match the renderer: top
bar strip y 20..132 and bottom bar strip y 138..250, so a real
centered bar checker lands at the far tip end of both half strips,
partially clipped by the 132..138 gap, in a position the model
was never trained to read as a stack base. That explains low
true-class probability in both corner modes and on unseen sources,
and why loss and sampling changes did not help.

## Bar strip geometry versus renderer

Canonical field x 24..312, bar center x 168, adjacent point centers
x 148 and 188, only 20 px away, closer than the 22 px point pitch.
The 48 px strip spans x 144..192, so both neighbor point centers
are inside the bar crop and a neighbor checker of diameter 21..27
px bleeds across feature columns 0..3 and 8..11. Neighbor points
are occupied in 148 of 167 empty-bar strips and 17 of 19 nonzero
strips (expanded93), so neighbor occupancy alone does not separate
the failure; raw empty-to-occupied predictions are often count 2,
consistent with reading a neighbor stack. Renderer bar spine width
was 18..30 px, but point polygons drawn after the spine cap the
visible spine near 19..21 px; real spines in the contact sheet are
narrow rails, roughly 10..20 px canonical, with the bar checker
wider than the spine and spilling onto the field. Checker diameter
21..27 px against a 20 px neighbor distance means a centered bar
checker and neighbor stacks overlap in x even when separated in y.
Masking neighbor columns alone with v6 weights (mask-only ablation
in diagnose_bar.py) raised expanded93 auto nonzero bar 2/19 to
3/19 but empty-to-occupied exploded 7 to 24 and exact fell 9/93 to
8/93, because the shared model was never trained with masked
columns or a centered crop. Masking must be trained, not bolted on.

## Ow_-WNcpLKo registration interaction

Ow auto corners average 35.5 px from manual refits, among the
larger residuals (source range 6.9 to 59.7 px). V6 manual per-point
84.4 percent, empty accuracy 94.5 percent (8 empty to occupied),
occupied 74.1 percent. Same model, auto corners: per-point 68.8
percent, empty accuracy 63.4 percent (53 empty to occupied),
occupied unchanged at 74.1 percent. The entire drop is
empty-to-occupied under misregistration, consistent with wider
48 px strips plus occupied upweighting reading neighbor stacks as
center stacks when the warp shifts. V7 partially repaired this by
trading occupied accuracy away globally, which cost exact boards
everywhere. Iteration 8 does not repeat that trade: point weights
stay frozen v6, so Ow point metrics are unchanged by construction
except for totals DP coupling through bar probabilities. Ow bar
itself is 0/2 nonzero in both corner modes under v6. A future
registration-robust point treatment needs to protect occupied
reads, for example shift-averaged inference or registration
augmentation with occupied loss held at v6 levels, selected on
synthetic plus per-source macro metrics, not a global rebalance.

## Danish pristine source: sign mapping bug, not appearance

The Danish source is n4vUXc_UE6k (Danish Backgammon Championship
2026, tan field, cream and black points, cream versus black
checkers, 4 frames in pristine15). It scored 51.0 percent
per-point under every corner set. Cause: the evaluation harness
sign rule treats label positive as the light checker set only when
positive_color is white, red, or green. Danish positive_color is
cream, which is lighter than black, so the harness flipped every
sign: 29 to 33 sign flips in 96 points, occupied accuracy near
zero by construction. With cream treated as light, Danish v6
per-point is 68.8 percent manual and 69.8 percent auto, sign flips
fall to 1 in 96, corrections 12.25 to 7.75 auto. That is still
below the expanded93 average, with occupied-to-empty the main
error (12 of 46 occupied auto), so a cream versus black on tan
appearance gap may remain, but it is not the 51 percent failure.
The same whitelist bug hits the one mint versus gray frame
(DZvi938AG-k, in expanded93): mint is the lighter set and is not
in the whitelist. Audit of all 124 labeled rows: positive colors
are white 93, red 24, cream 4 (all Danish n4vUXc_UE6k), green 2,
mint 1 (DZvi938AG-k). There are no yellow positive rows in the
existing labeled set; yellow positive sources reported by worker C
are new and not yet in these labels, and the same whitelist would
flip them if yellow is the higher-luminance set, as it is against
red or burgundy. Affected existing sources are exactly Danish
cream and DZvi938AG-k mint. Coordinator action, not done here: fix the sign
rule in the harness, ideally by measured checker luminance or an
explicit per-source sign field, and audit every color name. No
Danish-specific renderer theme is justified by a sign bug, and
adding one would tune on a pristine source; iteration 8 targeted
themes are generic white versus black on green and purple plus red
versus black on grey at 10 percent, with no cream versus black
Danish appearance theme in the final candidate. Corrected-sign unseen31 v6 for the record:
auto exact 1/31, per-point 75.5 percent (was 73.1), corrections
6.35 (was 6.94), bar nonzero still 0/8. Expanded93 and unseen31
headline comparisons in RESULTS-v8.md keep the harness sign for
comparability with the checkpoint, with corrected-sign cells
reported alongside.

## Chosen treatment

Dedicated bar head, not a global rebalance and not mask-only:
point and tray strips keep v6 phase A weights exactly; a separate
copy of the same CNN, warm started from v6, is trained only on
synthetic bar crops that are vertically centered on the board
center (y 79..191) with neighbor feature columns 0, 1, 2, 9, 10,
11 masked to neutral. The head predicts one signed bar
distribution per crop, averaged over the crop and its vertical
flip, assigned to both bar strips with the DP restricting signs.
Renderer fixes: bar stacks centered near y 135 with jitter and
both-sides separation, 20 percent edge placement retained, spine
width 10..24 px, bar sampling back to v6 weights. This targets the
diagnosed position and bleed failures while making point
regression impossible except through DP coupling, which the
evaluation measures directly.
