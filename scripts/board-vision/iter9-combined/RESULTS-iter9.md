# Iteration 9 combined results (2026-12-12)

V9 candidate Be1a50 adopted. Registration jitter matched to measured auto-corner error (anisotropic scale plus translation, vertical base inset the large term), Malta red-on-red and Oslo pale grey themes at 10%, alpha 0.5 interpolation toward v6 point weights, v8 bar head frozen byte-equal. Selection only on held-out synthetic plus expanded94 macro and LOSO; never pristine, unseen31, or additions18. Ow_-WNcpLKo empty-to-occupied tracks base inset change over about 5px, not dx or neighbor occupancy; Ow auto per-point 68.8% to 76.7%, still below v5 81.6%.

Data: 4 new pristine sources, 14 labeled, 31 quarantined (6 sources attempted). First evaluation frozen v8 auto exact 2/14, per-point 81.2%, corrections 4.71, bar nonzero 0/3. Corner refits in inner-field convention applied to 19 rough iter8 rows, geometry only. Labeled set now 157 frames, 33 sources, 176 quarantined, frames local only.

Handheld corners: orientation normalization plus simulation-trained candidate reranker adopted for portrait handheld frames only as review initialization. Real corner set n=10 mean error 450.2px old to 91.6px reranker plus refinement, 4/10 within 50px. Tilted labeled n=3 downstream v8 reranker refined 63.9% per-point vs manual 73.6%, old auto 34.7%. CNN heatmap detector rejected (domain gap). Reranker rejected as broadcast replacement (expanded94 64.8% vs stored auto 76.0%). Rect vs quad gate direction consistent on real tilt, n=3 does not validate it.

Integration: design in iter9-integration/INTEGRATION-iter9.md. BoardObservation has no confidence channel; optional reviewFlags plus reader identity designed, decline as routing into mandatory review, phone preview plan with exact steps. Candidate not integrated, no phone preview yet.

Combined, totals DP, decline 0.6, decline 100% and confident-wrong 0 everywhere. Expanded94 partly development-set. Additions18 manual is a re-evaluation after geometry-only corner refits. Pristine14 v9 is first v9 evaluation; v8 numbers are the iter9-data first evaluation.
- Expanded94 v9 manual exact 11/94, per-point 80.7%, corrections 4.78, bar nonzero 8/19 (v8 12/94, 80.4%, 4.84, 8/19)
- Expanded94 v9 auto exact 10/94, per-point 77.8%, corrections 5.45, bar nonzero 10/19 (v8 10/94, 75.8%, 5.93, 10/19)
- Unseen31 v9 auto exact 2/31, per-point 77.6%, corrections 5.68, bar nonzero 2/8 (v8 1/31, 75.0%, 6.29, 2/8)
- Additions18 v9 auto exact 0/18, per-point 72.7%, corrections 7.11, bar nonzero 2/7 (v8 0/18, 69.4%, 7.78, 2/7); manual refit v9 exact 1/18, per-point 75.0%, corrections 6.28, bar nonzero 4/7
- Pristine14 iter9 v9 auto exact 2/14, per-point 82.1%, corrections 4.50, bar nonzero 0/3 (v8 2/14, 81.2%, 4.71, 0/3); manual inner-field trails auto for both models
- All157 v9 auto exact 14/157, per-point 77.6%, corrections 5.60, bar nonzero 14/37 (v8 13/157, 75.4%, 6.10, 14/37); manual v9 14/157, 78.5%, 5.36

Empty and occupied accuracy both rose in every auto cell, so the v7 tradeoff is avoided. Caveats: manual exact fell one frame on expanded94 while per-point improved; bar empty false positives rose through DP coupling on auto despite frozen bar head; Africa Open sign flag needs confirmation before training use; target bar far from met, mandatory review essential. Synthetic numbers are not real-photo accuracy.
