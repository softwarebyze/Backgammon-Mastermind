# Diagnosis v6 before v7 (iteration 7)

Expanded93, totals DP, decline 0.6. Development-set in part (orig77 selection, auto corner tuning). Pristine15 and newsources13 not used for tuning. Mandatory review retained.

- v5_auto: exact 7/93, per-point 76.3%, empty 94.9% (56 to occupied of 1088), occupied 58.6% (to-empty 166, flips 92, under 178, over 38), bar nonzero 1/19 (to-empty 17, empty-to-occ 17)
  height acc: 0 94.9% n=1088 mae=0.10, 1 62.1% n=248 mae=0.45, 2 58.2% n=519 mae=0.74, 3 62.3% n=239 mae=0.87, 4 46.2% n=80 mae=1.70, 5+ 48.3% n=58 mae=2.22
  sign acc: positive 65.6% to-empty 76 flips 48, negative 51.2% to-empty 90 flips 44
- v6_auto: exact 9/93, per-point 75.6%, empty 90.4% (104 to occupied of 1088), occupied 61.5% (to-empty 169, flips 70, under 151, over 50), bar nonzero 2/19 (to-empty 17, empty-to-occ 7)
  height acc: 0 90.4% n=1088 mae=0.15, 1 67.3% n=248 mae=0.41, 2 61.3% n=519 mae=0.74, 3 62.3% n=239 mae=0.88, 4 55.0% n=80 mae=1.02, 5+ 44.8% n=58 mae=1.59
  sign acc: positive 65.1% to-empty 93 flips 20, negative 57.8% to-empty 76 flips 50
- v5_manual: exact 6/93, per-point 78.3%, empty 96.2% (41 to occupied of 1088), occupied 61.2% (to-empty 171, flips 94, under 148, over 31), bar nonzero 1/19 (to-empty 17, empty-to-occ 16)
  height acc: 0 96.2% n=1088 mae=0.07, 1 63.7% n=248 mae=0.46, 2 63.6% n=519 mae=0.72, 3 60.7% n=239 mae=0.92, 4 53.8% n=80 mae=1.41, 5+ 41.4% n=58 mae=2.12
  sign acc: positive 69.9% to-empty 75 flips 51, negative 52.1% to-empty 96 flips 43
- v6_manual: exact 9/93, per-point 80.3%, empty 96.5% (38 to occupied of 1088), occupied 64.9% (to-empty 145, flips 71, under 133, over 52), bar nonzero 2/19 (to-empty 17, empty-to-occ 12)
  height acc: 0 96.5% n=1088 mae=0.07, 1 69.0% n=248 mae=0.39, 2 67.1% n=519 mae=0.68, 3 63.2% n=239 mae=0.71, 4 53.8% n=80 mae=0.96, 5+ 51.7% n=58 mae=1.31
  sign acc: positive 70.1% to-empty 72 flips 24, negative 59.6% to-empty 73 flips 47

## Color pairs, expanded93 auto, v5 to v6

- white vs black: 47 frames, sources ['41aNoSehfZw', '5iOq4qCi-mM', 'Ow_-WNcpLKo', 'b8Ncyz-tht0', 'rACn3XKLOMM', 'spW1KHxS2lU', 'wikimedia-commons']; per-point v5 82.5% to v6 80.2% (manual 87.1%); occupied 72.5% to 75.3%; empty 93.1% to 85.4%; pos 80.0%, neg 70.1%, flips 11
- red vs black: 18 frames, sources ['6KkgZf582ro', 'a-NjHUOIo8w']; per-point v5 56.0% to v6 60.9% (manual 62.3%); occupied 17.9% to 26.6%; empty 99.0% to 99.5%; pos 24.6%, neg 28.7%, flips 18
- white vs dark translucent: 13 frames, sources ['cKO7bBCb7II']; per-point v5 94.2% to v6 92.6% (manual 92.6%); occupied 87.9% to 85.9%; empty 100.0% to 98.8%; pos 96.0%, neg 75.7%, flips 3
- white vs blue: 7 frames, sources ['PPu38oxZNaE']; per-point v5 75.0% to v6 72.0% (manual 78.0%); occupied 57.5% to 54.0%; empty 93.8% to 91.4%; pos 53.7%, neg 54.3%, flips 10
- white vs gray: 4 frames, sources ['7KmvYPa0kus']; per-point v5 53.1% to v6 53.1% (manual 60.4%); occupied 30.0% to 34.0%; empty 78.3% to 73.9%; pos 25.0%, neg 42.3%, flips 6
- green vs orange: 2 frames, sources ['d6rmNTK5zH8']; per-point v5 64.6% to v6 66.7% (manual 70.8%); occupied 44.8% to 48.3%; empty 94.7% to 94.7%; pos 56.2%, neg 38.5%, flips 9
- red vs brown: 1 frames, sources ['wikimedia-commons']; per-point v5 66.7% to v6 62.5% (manual 70.8%); occupied 0.0% to 0.0%; empty 100.0% to 93.8%; pos 0.0%, neg 0.0%, flips 3
- mint vs gray: 1 frames, sources ['DZvi938AG-k']; per-point v5 45.8% to v6 50.0% (manual 54.2%); occupied 0.0% to 7.7%; empty 100.0% to 100.0%; pos 0.0%, neg 14.3%, flips 10

## Ow_-WNcpLKo per frame

- frame_01800s.jpg (white vs black): v5 auto 62.5% wrong 11, v6 auto 58.3% wrong 11 (empty-to-occ 4 to 6, occ-to-empty 1 to 1, flips 2 to 2); v5 manual 75.0%, v6 manual 75.0%
- frame_03000s.jpg (white vs black): v5 auto 91.7% wrong 2, v6 auto 87.5% wrong 3 (empty-to-occ 1 to 2, occ-to-empty 0 to 1, flips 0 to 0); v5 manual 100.0%, v6 manual 100.0%
- frame_03600s.jpg (white vs black): v5 auto 100.0% wrong 0, v6 auto 91.7% wrong 2 (empty-to-occ 0 to 0, occ-to-empty 0 to 0, flips 0 to 0); v5 manual 83.3%, v6 manual 87.5%
- frame_04800s.jpg (white vs black): v5 auto 91.7% wrong 3, v6 auto 79.2% wrong 5 (empty-to-occ 0 to 3, occ-to-empty 1 to 1, flips 0 to 0); v5 manual 79.2%, v6 manual 79.2%
- frame_06000s.jpg (white vs black): v5 auto 91.7% wrong 2, v6 auto 66.7% wrong 8 (empty-to-occ 1 to 5, occ-to-empty 1 to 2, flips 0 to 1); v5 manual 83.3%, v6 manual 83.3%
- frame_07200s.jpg (white vs black): v5 auto 91.7% wrong 2, v6 auto 70.8% wrong 7 (empty-to-occ 0 to 5, occ-to-empty 0 to 0, flips 0 to 0); v5 manual 87.5%, v6 manual 83.3%
- frame_07800s.jpg (white vs black): v5 auto 83.3% wrong 5, v6 auto 62.5% wrong 9 (empty-to-occ 1 to 6, occ-to-empty 2 to 2, flips 0 to 0); v5 manual 83.3%, v6 manual 87.5%
- frame_08400s.jpg (white vs black): v5 auto 91.7% wrong 2, v6 auto 66.7% wrong 8 (empty-to-occ 0 to 3, occ-to-empty 0 to 1, flips 0 to 1); v5 manual 91.7%, v6 manual 83.3%
- frame_09000s.jpg (white vs black): v5 auto 62.5% wrong 9, v6 auto 50.0% wrong 12 (empty-to-occ 3 to 6, occ-to-empty 2 to 3, flips 0 to 0); v5 manual 91.7%, v6 manual 87.5%
- frame_09600s.jpg (white vs black): v5 auto 79.2% wrong 6, v6 auto 58.3% wrong 11 (empty-to-occ 3 to 8, occ-to-empty 1 to 1, flips 0 to 0); v5 manual 100.0%, v6 manual 87.5%
- frame_11400s.jpg (white vs black): v5 auto 75.0% wrong 7, v6 auto 70.8% wrong 7 (empty-to-occ 3 to 5, occ-to-empty 1 to 2, flips 0 to 0); v5 manual 79.2%, v6 manual 79.2%
- frame_12600s.jpg (white vs black): v5 auto 58.3% wrong 10, v6 auto 62.5% wrong 9 (empty-to-occ 3 to 4, occ-to-empty 4 to 2, flips 0 to 1); v5 manual 66.7%, v6 manual 79.2%

Ow aggregate: v5_auto exact 1/12 per-point 81.6% empty 86.9% occupied 76.2%; v6_auto exact 0/12 per-point 68.8% empty 63.4% occupied 74.1%; v5_manual exact 1/12 per-point 85.1% empty 95.9% occupied 74.1%; v6_manual exact 1/12 per-point 84.4% empty 94.5% occupied 74.1%
Reading: same auto corners for v5 and v6, so an auto-only drop is a model by corner interaction, not corners alone; a drop in both corner modes points at the model or theme. See numbers above.
