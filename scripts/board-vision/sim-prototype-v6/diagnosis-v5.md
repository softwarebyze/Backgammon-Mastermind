# V5 error diagnosis on 93 labeled frames (iteration 6, worker A)

Source: iter5-combined per-frame v5 files, totals DP decode,
decline threshold 0.6, mandatory review retained. Strip order:
0..11 top left to right, 12..23 bottom left to right, 24/25 bar.
Development-set diagnosis on the original 77 (v5 phase selection
and auto corner tuning used them). New sources 13 are reported
separately and are not used for tuning. Exact means all 24 points
plus both bar counts correct.

- v5 auto all93: n 93, exact 7/93, per-point 76.3%
- v5 auto orig77: n 77, exact 7/77, per-point 78.0%
- v5 auto newsources13: n 13, exact 0/13, per-point 65.7%
- v5 manual all93: n 93, exact 3/93, per-point 71.2%
- v5 manual orig77: n 77, exact 3/77, per-point 73.0%
- v5 manual newsources13: n 13, exact 0/13, per-point 59.6%

## V5 auto corners, all 93

### By true stack height (points)

| Bucket | n | Acc | Occ n | Occ acc | Occ to empty | Empty to occ | Sign flip | Under | Over | Mean abs err | Mean chosen p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 1088 | 94.9% | 0 | n/a | 0 | 56 | 0 | 0 | 0 | 0.10 | 0.822 |
| 1 | 248 | 62.1% | 248 | 62.1% | 73 | 0 | 16 | 0 | 5 | 0.45 | 0.711 |
| 2 | 519 | 58.2% | 519 | 58.2% | 63 | 0 | 41 | 100 | 13 | 0.74 | 0.623 |
| 3 | 239 | 62.3% | 239 | 62.3% | 21 | 0 | 16 | 40 | 13 | 0.87 | 0.566 |
| 4 | 80 | 46.2% | 80 | 46.2% | 7 | 0 | 11 | 20 | 5 | 1.70 | 0.467 |
| 5+ | 58 | 48.3% | 58 | 48.3% | 2 | 0 | 8 | 18 | 2 | 2.22 | 0.472 |

### By row

| Bucket | n | Acc | Occ n | Occ acc | Occ to empty | Empty to occ | Sign flip | Under | Over | Mean abs err | Mean chosen p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| top | 1116 | 76.6% | 580 | 57.4% | 72 | 14 | 54 | 104 | 17 | 0.51 | 0.695 |
| bottom | 1116 | 75.9% | 564 | 59.8% | 94 | 42 | 38 | 74 | 21 | 0.46 | 0.733 |

### By quadrant

| Bucket | n | Acc | Occ n | Occ acc | Occ to empty | Empty to occ | Sign flip | Under | Over | Mean abs err | Mean chosen p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| top_left | 558 | 74.6% | 330 | 59.7% | 32 | 9 | 33 | 57 | 11 | 0.54 | 0.681 |
| top_right | 558 | 78.7% | 250 | 54.4% | 40 | 5 | 21 | 47 | 6 | 0.47 | 0.709 |
| bottom_left | 558 | 76.9% | 334 | 65.3% | 41 | 13 | 25 | 35 | 15 | 0.46 | 0.728 |
| bottom_right | 558 | 74.9% | 230 | 51.7% | 53 | 29 | 13 | 39 | 6 | 0.45 | 0.738 |

### By column left to right (0..11)

| Bucket | n | Acc | Occ n | Occ acc | Occ to empty | Empty to occ | Sign flip | Under | Over | Mean abs err | Mean chosen p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 186 | 78.0% | 107 | 63.6% | 15 | 2 | 8 | 13 | 3 | 0.43 | 0.705 |
| 1 | 186 | 82.8% | 80 | 65.0% | 9 | 4 | 6 | 10 | 3 | 0.32 | 0.758 |
| 2 | 186 | 79.6% | 96 | 66.7% | 8 | 6 | 9 | 11 | 4 | 0.43 | 0.722 |
| 3 | 186 | 77.4% | 112 | 64.3% | 15 | 2 | 7 | 16 | 2 | 0.37 | 0.722 |
| 4 | 186 | 71.0% | 125 | 58.4% | 18 | 2 | 12 | 16 | 6 | 0.61 | 0.686 |
| 5 | 186 | 65.6% | 144 | 59.7% | 8 | 6 | 16 | 26 | 8 | 0.87 | 0.634 |
| 6 | 186 | 73.7% | 88 | 50.0% | 14 | 5 | 8 | 19 | 3 | 0.67 | 0.676 |
| 7 | 186 | 67.2% | 115 | 55.7% | 10 | 10 | 7 | 29 | 5 | 0.58 | 0.687 |
| 8 | 186 | 79.6% | 68 | 48.5% | 20 | 3 | 4 | 10 | 1 | 0.39 | 0.743 |
| 9 | 186 | 82.3% | 52 | 51.9% | 13 | 8 | 3 | 8 | 1 | 0.25 | 0.776 |
| 10 | 186 | 81.7% | 57 | 43.9% | 21 | 2 | 6 | 5 | 0 | 0.38 | 0.793 |
| 11 | 186 | 76.3% | 100 | 62.0% | 15 | 6 | 6 | 15 | 2 | 0.49 | 0.665 |

### By column in block (0 outer or bar side depends)

| Bucket | n | Acc | Occ n | Occ acc | Occ to empty | Empty to occ | Sign flip | Under | Over | Mean abs err | Mean chosen p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 372 | 75.8% | 195 | 57.4% | 29 | 7 | 16 | 32 | 6 | 0.55 | 0.691 |
| 1 | 372 | 75.0% | 195 | 59.5% | 19 | 14 | 13 | 39 | 8 | 0.45 | 0.723 |
| 2 | 372 | 79.6% | 164 | 59.1% | 28 | 9 | 13 | 21 | 5 | 0.41 | 0.732 |
| 3 | 372 | 79.8% | 164 | 60.4% | 28 | 10 | 10 | 24 | 3 | 0.31 | 0.749 |
| 4 | 372 | 76.3% | 182 | 53.8% | 39 | 4 | 18 | 21 | 6 | 0.49 | 0.739 |
| 5 | 372 | 71.0% | 244 | 60.7% | 23 | 12 | 22 | 41 | 10 | 0.68 | 0.649 |

### Edge versus bar adjacent versus interior

| Bucket | n | Acc | Occ n | Occ acc | Occ to empty | Empty to occ | Sign flip | Under | Over | Mean abs err | Mean chosen p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| outer_edge | 372 | 77.2% | 207 | 62.8% | 30 | 8 | 14 | 28 | 5 | 0.46 | 0.685 |
| interior | 1488 | 77.7% | 705 | 58.2% | 114 | 37 | 54 | 105 | 22 | 0.41 | 0.736 |
| bar_adjacent | 372 | 69.6% | 232 | 56.0% | 22 | 11 | 24 | 45 | 11 | 0.77 | 0.655 |

### By checker color of true stack

| Bucket | n | Acc | Occ n | Occ acc | Occ to empty | Empty to occ | Sign flip | Under | Over | Mean abs err | Mean chosen p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| red | 118 | 17.8% | 118 | 17.8% | 42 | 0 | 27 | 26 | 2 | 2.17 | 0.536 |
| blue | 46 | 54.3% | 46 | 54.3% | 7 | 0 | 7 | 6 | 1 | 1.09 | 0.394 |
| gray | 33 | 27.3% | 33 | 27.3% | 9 | 0 | 7 | 8 | 0 | 1.67 | 0.603 |
| mint | 6 | 0.0% | 6 | 0.0% | 0 | 0 | 4 | 2 | 0 | 4.17 | 0.367 |
| black | 389 | 48.1% | 389 | 48.1% | 74 | 0 | 18 | 100 | 10 | 0.79 | 0.542 |
| brown | 4 | 0.0% | 4 | 0.0% | 0 | 0 | 3 | 1 | 0 | 6.50 | 0.343 |
| empty | 1088 | 94.9% | 0 | n/a | 0 | 56 | 0 | 0 | 0 | 0.10 | 0.822 |
| green | 16 | 50.0% | 16 | 50.0% | 1 | 0 | 7 | 0 | 0 | 1.44 | 0.503 |
| white | 445 | 79.8% | 445 | 79.8% | 33 | 0 | 10 | 28 | 19 | 0.38 | 0.741 |
| orange | 13 | 38.5% | 13 | 38.5% | 0 | 0 | 6 | 2 | 0 | 2.38 | 0.343 |
| dark translucent | 74 | 81.1% | 74 | 81.1% | 0 | 0 | 3 | 5 | 6 | 0.36 | 0.557 |

### By color pair (theme proxy, source confounded)

| Bucket | n | Acc | Occ n | Occ acc | Occ to empty | Empty to occ | Sign flip | Under | Over | Mean abs err | Mean chosen p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| mint vs gray | 24 | 45.8% | 13 | 0.0% | 2 | 0 | 7 | 4 | 0 | 1.79 | 0.534 |
| red vs black | 432 | 56.0% | 229 | 17.9% | 77 | 2 | 36 | 73 | 2 | 0.85 | 0.732 |
| red vs brown | 24 | 66.7% | 8 | 0.0% | 1 | 0 | 6 | 1 | 0 | 2.21 | 0.650 |
| white vs blue | 168 | 75.0% | 87 | 57.5% | 12 | 5 | 9 | 13 | 3 | 0.54 | 0.700 |
| white vs gray | 96 | 53.1% | 50 | 30.0% | 13 | 10 | 9 | 9 | 4 | 1.06 | 0.753 |
| white vs black | 1128 | 82.5% | 579 | 72.5% | 59 | 38 | 9 | 71 | 20 | 0.29 | 0.698 |
| green vs orange | 48 | 64.6% | 29 | 44.8% | 1 | 1 | 13 | 2 | 0 | 1.15 | 0.565 |
| white vs dark translucent | 312 | 94.2% | 149 | 87.9% | 1 | 0 | 3 | 5 | 9 | 0.11 | 0.786 |

### By source

| Bucket | n | Acc | Occ n | Occ acc | Occ to empty | Empty to occ | Sign flip | Under | Over | Mean abs err | Mean chosen p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 41aNoSehfZw | 336 | 89.6% | 178 | 82.6% | 11 | 4 | 0 | 19 | 1 | 0.21 | 0.763 |
| 5iOq4qCi-mM | 120 | 79.2% | 56 | 71.4% | 3 | 9 | 3 | 7 | 3 | 0.29 | 0.636 |
| 6KkgZf582ro | 264 | 54.5% | 149 | 19.5% | 65 | 0 | 14 | 40 | 1 | 0.84 | 0.729 |
| 7KmvYPa0kus | 96 | 53.1% | 50 | 30.0% | 13 | 10 | 9 | 9 | 4 | 1.06 | 0.753 |
| DZvi938AG-k | 24 | 45.8% | 13 | 0.0% | 2 | 0 | 7 | 4 | 0 | 1.79 | 0.534 |
| Ow_-WNcpLKo | 288 | 81.6% | 143 | 76.2% | 13 | 19 | 2 | 16 | 3 | 0.31 | 0.588 |
| PPu38oxZNaE | 168 | 75.0% | 87 | 57.5% | 12 | 5 | 9 | 13 | 3 | 0.54 | 0.700 |
| a-NjHUOIo8w | 168 | 58.3% | 80 | 15.0% | 12 | 2 | 22 | 33 | 1 | 0.88 | 0.736 |
| b8Ncyz-tht0 | 48 | 93.8% | 28 | 92.9% | 1 | 1 | 0 | 0 | 1 | 0.10 | 0.761 |
| cKO7bBCb7II | 312 | 94.2% | 149 | 87.9% | 1 | 0 | 3 | 5 | 9 | 0.11 | 0.786 |
| d6rmNTK5zH8 | 48 | 64.6% | 29 | 44.8% | 1 | 1 | 13 | 2 | 0 | 1.15 | 0.565 |
| rACn3XKLOMM | 216 | 83.8% | 108 | 69.4% | 10 | 2 | 2 | 17 | 4 | 0.22 | 0.774 |
| spW1KHxS2lU | 96 | 61.5% | 58 | 36.2% | 18 | 0 | 2 | 9 | 8 | 0.52 | 0.666 |
| wikimedia-commons | 48 | 64.6% | 16 | 12.5% | 4 | 3 | 6 | 4 | 0 | 1.77 | 0.686 |

### Bar strips

| Bucket | n | Acc | Occ n | Occ acc | Occ to empty | Empty to occ | Sign flip | Under | Over | Mean abs err | Mean chosen p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bar_positive | 93 | 82.8% | 8 | 0.0% | 8 | 8 | 0 | 0 | 0 | 0.20 | 0.420 |
| bar_negative | 93 | 79.6% | 11 | 9.1% | 9 | 9 | 0 | 0 | 1 | 0.26 | 0.394 |

### Bar by height

| Bucket | n | Acc | Occ n | Occ acc | Occ to empty | Empty to occ | Sign flip | Under | Over | Mean abs err | Mean chosen p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 167 | 89.8% | 0 | n/a | 0 | 17 | 0 | 0 | 0 | 0.14 | 0.408 |
| 1 | 17 | 5.9% | 17 | 5.9% | 15 | 0 | 0 | 0 | 1 | 0.94 | 0.382 |
| 2 | 2 | 0.0% | 2 | 0.0% | 2 | 0 | 0 | 0 | 0 | 2.00 | 0.575 |

Height confusion, true height rows to predicted height:

- true 0: {'0': 1032, '1': 30, '2': 13, '3': 9, '4': 1, '5+': 3}
- true 1: {'0': 73, '1': 154, '2': 5, 'sign_flip': 16}
- true 2: {'0': 63, '1': 100, '2': 302, '3': 13, 'sign_flip': 41}
- true 3: {'0': 21, '1': 7, '2': 33, '3': 149, '4': 13, 'sign_flip': 16}
- true 4: {'0': 7, '1': 1, '2': 1, '3': 18, '4': 37, '5+': 5, 'sign_flip': 11}
- true 5+: {'0': 2, '1': 2, '2': 2, '3': 1, '4': 9, '5+': 34, 'sign_flip': 8}

## V5 manual corners, all 93

### By true stack height (points)

| Bucket | n | Acc | Occ n | Occ acc | Occ to empty | Empty to occ | Sign flip | Under | Over | Mean abs err | Mean chosen p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 1088 | 91.2% | 0 | n/a | 0 | 96 | 0 | 0 | 0 | 0.18 | 0.808 |
| 1 | 248 | 50.8% | 248 | 50.8% | 97 | 0 | 15 | 0 | 10 | 0.61 | 0.690 |
| 2 | 519 | 55.7% | 519 | 55.7% | 123 | 0 | 48 | 47 | 12 | 0.93 | 0.629 |
| 3 | 239 | 53.1% | 239 | 53.1% | 54 | 0 | 22 | 25 | 11 | 1.34 | 0.602 |
| 4 | 80 | 45.0% | 80 | 45.0% | 16 | 0 | 7 | 18 | 3 | 1.74 | 0.484 |
| 5+ | 58 | 32.8% | 58 | 32.8% | 16 | 0 | 4 | 15 | 4 | 2.55 | 0.467 |

### By row

| Bucket | n | Acc | Occ n | Occ acc | Occ to empty | Empty to occ | Sign flip | Under | Over | Mean abs err | Mean chosen p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| top | 1116 | 70.5% | 580 | 51.4% | 138 | 47 | 58 | 58 | 28 | 0.65 | 0.684 |
| bottom | 1116 | 71.9% | 564 | 53.0% | 168 | 49 | 38 | 47 | 12 | 0.64 | 0.738 |

### By quadrant

| Bucket | n | Acc | Occ n | Occ acc | Occ to empty | Empty to occ | Sign flip | Under | Over | Mean abs err | Mean chosen p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| top_left | 558 | 70.6% | 330 | 55.5% | 66 | 17 | 35 | 28 | 18 | 0.68 | 0.681 |
| top_right | 558 | 70.4% | 250 | 46.0% | 72 | 30 | 23 | 30 | 10 | 0.63 | 0.686 |
| bottom_left | 558 | 71.3% | 334 | 57.5% | 78 | 18 | 28 | 31 | 5 | 0.67 | 0.747 |
| bottom_right | 558 | 72.4% | 230 | 46.5% | 90 | 31 | 10 | 16 | 7 | 0.61 | 0.729 |

### By column left to right (0..11)

| Bucket | n | Acc | Occ n | Occ acc | Occ to empty | Empty to occ | Sign flip | Under | Over | Mean abs err | Mean chosen p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 186 | 72.0% | 107 | 57.0% | 33 | 6 | 6 | 4 | 3 | 0.60 | 0.693 |
| 1 | 186 | 74.7% | 80 | 51.2% | 23 | 8 | 8 | 5 | 3 | 0.48 | 0.748 |
| 2 | 186 | 78.5% | 96 | 66.7% | 19 | 8 | 7 | 6 | 0 | 0.46 | 0.755 |
| 3 | 186 | 73.7% | 112 | 60.7% | 18 | 5 | 12 | 8 | 6 | 0.55 | 0.734 |
| 4 | 186 | 67.7% | 125 | 56.0% | 26 | 5 | 11 | 15 | 3 | 0.74 | 0.719 |
| 5 | 186 | 59.1% | 144 | 49.3% | 25 | 3 | 19 | 21 | 8 | 1.20 | 0.636 |
| 6 | 186 | 71.0% | 88 | 54.5% | 20 | 14 | 8 | 5 | 7 | 0.81 | 0.631 |
| 7 | 186 | 65.1% | 115 | 46.1% | 37 | 3 | 5 | 17 | 3 | 0.72 | 0.681 |
| 8 | 186 | 75.3% | 68 | 52.9% | 16 | 14 | 7 | 6 | 3 | 0.49 | 0.749 |
| 9 | 186 | 80.1% | 52 | 50.0% | 18 | 11 | 2 | 5 | 1 | 0.28 | 0.769 |
| 10 | 186 | 70.4% | 57 | 28.1% | 34 | 14 | 4 | 3 | 0 | 0.61 | 0.745 |
| 11 | 186 | 66.7% | 100 | 43.0% | 37 | 5 | 7 | 10 | 3 | 0.83 | 0.672 |

### By column in block (0 outer or bar side depends)

| Bucket | n | Acc | Occ n | Occ acc | Occ to empty | Empty to occ | Sign flip | Under | Over | Mean abs err | Mean chosen p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 372 | 71.5% | 195 | 55.9% | 53 | 20 | 14 | 9 | 10 | 0.70 | 0.662 |
| 1 | 372 | 69.9% | 195 | 48.2% | 60 | 11 | 13 | 22 | 6 | 0.60 | 0.715 |
| 2 | 372 | 76.9% | 164 | 61.0% | 35 | 22 | 14 | 12 | 3 | 0.47 | 0.752 |
| 3 | 372 | 76.9% | 164 | 57.3% | 36 | 16 | 14 | 13 | 7 | 0.41 | 0.751 |
| 4 | 372 | 69.1% | 182 | 47.3% | 60 | 19 | 15 | 18 | 3 | 0.67 | 0.732 |
| 5 | 372 | 62.9% | 244 | 46.7% | 62 | 8 | 26 | 31 | 11 | 1.02 | 0.654 |

### Edge versus bar adjacent versus interior

| Bucket | n | Acc | Occ n | Occ acc | Occ to empty | Empty to occ | Sign flip | Under | Over | Mean abs err | Mean chosen p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| outer_edge | 372 | 69.4% | 207 | 50.2% | 70 | 11 | 13 | 14 | 6 | 0.71 | 0.682 |
| interior | 1488 | 73.2% | 705 | 53.0% | 191 | 68 | 56 | 65 | 19 | 0.54 | 0.738 |
| bar_adjacent | 372 | 65.1% | 232 | 51.3% | 45 | 17 | 27 | 26 | 15 | 1.01 | 0.634 |

### By checker color of true stack

| Bucket | n | Acc | Occ n | Occ acc | Occ to empty | Empty to occ | Sign flip | Under | Over | Mean abs err | Mean chosen p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| red | 118 | 18.6% | 118 | 18.6% | 64 | 0 | 14 | 15 | 3 | 2.05 | 0.562 |
| blue | 46 | 50.0% | 46 | 50.0% | 10 | 0 | 6 | 6 | 1 | 1.15 | 0.409 |
| gray | 33 | 24.2% | 33 | 24.2% | 13 | 0 | 9 | 2 | 1 | 2.27 | 0.560 |
| mint | 6 | 0.0% | 6 | 0.0% | 1 | 0 | 5 | 0 | 0 | 4.67 | 0.607 |
| black | 389 | 41.9% | 389 | 41.9% | 128 | 0 | 28 | 60 | 10 | 1.17 | 0.546 |
| brown | 4 | 25.0% | 4 | 25.0% | 1 | 0 | 2 | 0 | 0 | 4.75 | 0.251 |
| empty | 1088 | 91.2% | 0 | n/a | 0 | 96 | 0 | 0 | 0 | 0.18 | 0.808 |
| green | 16 | 0.0% | 16 | 0.0% | 5 | 0 | 9 | 2 | 0 | 2.38 | 0.540 |
| white | 445 | 75.1% | 445 | 75.1% | 66 | 0 | 16 | 12 | 17 | 0.54 | 0.757 |
| orange | 13 | 30.8% | 13 | 30.8% | 4 | 0 | 3 | 2 | 0 | 1.92 | 0.428 |
| dark translucent | 74 | 56.8% | 74 | 56.8% | 14 | 0 | 4 | 6 | 8 | 0.89 | 0.482 |

### By color pair (theme proxy, source confounded)

| Bucket | n | Acc | Occ n | Occ acc | Occ to empty | Empty to occ | Sign flip | Under | Over | Mean abs err | Mean chosen p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| mint vs gray | 24 | 50.0% | 13 | 7.7% | 3 | 0 | 9 | 0 | 0 | 2.08 | 0.649 |
| red vs black | 432 | 50.5% | 229 | 17.5% | 119 | 25 | 22 | 44 | 4 | 1.02 | 0.678 |
| red vs brown | 24 | 70.8% | 8 | 12.5% | 3 | 0 | 4 | 0 | 0 | 1.62 | 0.629 |
| white vs blue | 168 | 76.8% | 87 | 62.1% | 12 | 6 | 11 | 7 | 3 | 0.60 | 0.676 |
| white vs gray | 96 | 50.0% | 50 | 36.0% | 17 | 16 | 9 | 3 | 3 | 1.33 | 0.691 |
| white vs black | 1128 | 79.0% | 579 | 64.2% | 122 | 30 | 25 | 41 | 19 | 0.44 | 0.736 |
| green vs orange | 48 | 35.4% | 29 | 13.8% | 9 | 6 | 12 | 4 | 0 | 1.52 | 0.522 |
| white vs dark translucent | 312 | 82.4% | 149 | 71.8% | 21 | 13 | 4 | 6 | 11 | 0.36 | 0.732 |

### By source

| Bucket | n | Acc | Occ n | Occ acc | Occ to empty | Empty to occ | Sign flip | Under | Over | Mean abs err | Mean chosen p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 41aNoSehfZw | 336 | 91.7% | 178 | 84.3% | 17 | 0 | 0 | 9 | 2 | 0.19 | 0.748 |
| 5iOq4qCi-mM | 120 | 88.3% | 56 | 82.1% | 6 | 4 | 0 | 4 | 0 | 0.15 | 0.823 |
| 6KkgZf582ro | 264 | 56.8% | 149 | 24.8% | 76 | 2 | 11 | 22 | 3 | 0.83 | 0.699 |
| 7KmvYPa0kus | 96 | 50.0% | 50 | 36.0% | 17 | 16 | 9 | 3 | 3 | 1.33 | 0.691 |
| DZvi938AG-k | 24 | 50.0% | 13 | 7.7% | 3 | 0 | 9 | 0 | 0 | 2.08 | 0.649 |
| Ow_-WNcpLKo | 288 | 87.5% | 143 | 78.3% | 13 | 5 | 3 | 8 | 7 | 0.20 | 0.719 |
| PPu38oxZNaE | 168 | 76.8% | 87 | 62.1% | 12 | 6 | 11 | 7 | 3 | 0.60 | 0.676 |
| a-NjHUOIo8w | 168 | 40.5% | 80 | 3.8% | 43 | 23 | 11 | 22 | 1 | 1.33 | 0.644 |
| b8Ncyz-tht0 | 48 | 66.7% | 28 | 50.0% | 5 | 2 | 5 | 3 | 1 | 0.77 | 0.678 |
| cKO7bBCb7II | 312 | 82.4% | 149 | 71.8% | 21 | 13 | 4 | 6 | 11 | 0.36 | 0.732 |
| d6rmNTK5zH8 | 48 | 35.4% | 29 | 13.8% | 9 | 6 | 12 | 4 | 0 | 1.52 | 0.522 |
| rACn3XKLOMM | 216 | 65.3% | 108 | 37.0% | 38 | 7 | 7 | 14 | 9 | 0.77 | 0.723 |
| spW1KHxS2lU | 96 | 33.3% | 58 | 8.6% | 41 | 11 | 10 | 2 | 0 | 1.43 | 0.712 |
| wikimedia-commons | 48 | 77.1% | 16 | 37.5% | 5 | 1 | 4 | 1 | 0 | 1.15 | 0.650 |

### Bar strips

| Bucket | n | Acc | Occ n | Occ acc | Occ to empty | Empty to occ | Sign flip | Under | Over | Mean abs err | Mean chosen p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bar_positive | 93 | 65.6% | 8 | 12.5% | 6 | 25 | 0 | 0 | 1 | 0.62 | 0.469 |
| bar_negative | 93 | 74.2% | 11 | 0.0% | 8 | 13 | 0 | 0 | 3 | 0.47 | 0.478 |

### Bar by height

| Bucket | n | Acc | Occ n | Occ acc | Occ to empty | Empty to occ | Sign flip | Under | Over | Mean abs err | Mean chosen p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 167 | 77.2% | 0 | n/a | 0 | 38 | 0 | 0 | 0 | 0.46 | 0.469 |
| 1 | 17 | 0.0% | 17 | 0.0% | 13 | 0 | 0 | 0 | 4 | 1.41 | 0.477 |
| 2 | 2 | 50.0% | 2 | 50.0% | 1 | 0 | 0 | 0 | 0 | 1.00 | 0.760 |

Height confusion, true height rows to predicted height:

- true 0: {'0': 992, '1': 43, '2': 25, '3': 18, '4': 4, '5+': 6}
- true 1: {'0': 97, '1': 126, '2': 8, '4': 1, '5+': 1, 'sign_flip': 15}
- true 2: {'0': 123, '1': 47, '2': 289, '3': 11, '5+': 1, 'sign_flip': 48}
- true 3: {'0': 54, '1': 8, '2': 17, '3': 127, '4': 10, '5+': 1, 'sign_flip': 22}
- true 4: {'0': 16, '1': 3, '2': 4, '3': 11, '4': 36, '5+': 3, 'sign_flip': 7}
- true 5+: {'0': 16, '1': 2, '4': 9, '5+': 27, 'sign_flip': 4}

## V5 auto corners, new sources 13 only

### By true stack height

| Bucket | n | Acc | Occ n | Occ acc | Occ to empty | Empty to occ | Sign flip | Under | Over | Mean abs err | Mean chosen p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 148 | 87.2% | 0 | n/a | 0 | 19 | 0 | 0 | 0 | 0.22 | 0.758 |
| 1 | 40 | 50.0% | 40 | 50.0% | 14 | 0 | 4 | 0 | 2 | 0.65 | 0.674 |
| 2 | 76 | 40.8% | 76 | 40.8% | 16 | 0 | 7 | 16 | 6 | 1.05 | 0.605 |
| 3 | 27 | 48.1% | 27 | 48.1% | 2 | 0 | 1 | 6 | 5 | 0.81 | 0.477 |
| 4 | 13 | 46.2% | 13 | 46.2% | 2 | 0 | 2 | 1 | 2 | 1.85 | 0.680 |
| 5+ | 8 | 75.0% | 8 | 75.0% | 0 | 0 | 0 | 2 | 0 | 0.25 | 0.715 |

### By source

| Bucket | n | Acc | Occ n | Occ acc | Occ to empty | Empty to occ | Sign flip | Under | Over | Mean abs err | Mean chosen p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5iOq4qCi-mM | 120 | 79.2% | 56 | 71.4% | 3 | 9 | 3 | 7 | 3 | 0.29 | 0.636 |
| 7KmvYPa0kus | 96 | 53.1% | 50 | 30.0% | 13 | 10 | 9 | 9 | 4 | 1.06 | 0.753 |
| spW1KHxS2lU | 96 | 61.5% | 58 | 36.2% | 18 | 0 | 2 | 9 | 8 | 0.52 | 0.666 |

### By quadrant

| Bucket | n | Acc | Occ n | Occ acc | Occ to empty | Empty to occ | Sign flip | Under | Over | Mean abs err | Mean chosen p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| top_left | 78 | 70.5% | 43 | 53.5% | 6 | 3 | 5 | 8 | 1 | 0.54 | 0.729 |
| top_right | 78 | 74.4% | 47 | 57.4% | 6 | 0 | 5 | 8 | 1 | 0.55 | 0.709 |
| bottom_left | 78 | 50.0% | 43 | 23.3% | 14 | 6 | 3 | 6 | 10 | 0.74 | 0.630 |
| bottom_right | 78 | 67.9% | 31 | 51.6% | 8 | 10 | 1 | 3 | 3 | 0.56 | 0.657 |

