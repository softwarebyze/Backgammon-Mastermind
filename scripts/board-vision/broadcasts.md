# Offline reader on tournament broadcasts

## Bright inset board and replay regression

For [YCogjGD4E1A](https://www.youtube.com/watch?v=YCogjGD4E1A) I sampled
42 timestamps from browser playback and manually labeled the right-hand board
in 29 frames. Thirteen frames with hands obstructing the board were excluded.
Each frame was tested at playback size and at 460 pixels wide with 70 pixels
of padding above and 670 below. Exact requires every point and both bars
to match without a conflict. Yellow maps to White, pink to Black.

| Frames | Playback | Phone | Playback JPEG | Phone JPEG |
|---|---:|---:|---:|---:|
| First eight | 8/8 | 8/8 | 8/8 | 8/8 |
| Second four | 4/4 | 4/4 | 4/4 | 4/4 |
| Third eight | 7/8 | 7/8 | 6/8 | 7/8 |
| Final nine | 8/9 | 8/9 | 8/9 | 7/9 |

The earlier reader scored 0/16 on the first eight uncompressed tests.
Before further tuning, the second group scored 6/8 and the third group
scored 12/16. The final group initially scored 13/18. All groups informed development. One position appears twice.
The JPEG columns simulate quality 95 recompression with Sharp and decoding
with jpeg-js. These are not device tests. No model was trained on the video.
The reader still mistakes a point near dice for a checker at 1010.8 s.
The full-size JPEG at 1608.8 s also missed the bearoff position.
Only 14 yellow faces were visible at 390.8 s and all four reads failed.
The phone JPEG at 876.8 s also missed. A peak now needs a visible inner
rim to count as the last checker in a stack.

The labels below list seconds, top left, top right, bottom left, bottom right
and the two bar counts. Read each quadrant from left to right. Digits
represent White, letters a through e represent one through five Black.

```text
 189.9 2000bb e00b01 b10002 52020b 00
 487.8 10a0bb e10b00 110002 52a20b 00
1085.8 00000b cbcb11 020032 222a0b 00
1384.8 00000a bbbbba 020a32 222b00 20
1682.8 4000c0 e00002 e0a040 41000a 00
2281.1 4a00c0 b0bb01 c00a30 500a00 20
2877.8 300bcc cc2001 00000a 222300 00
3176.8 2ba0d0 c0b101 b11030 42000a 00

1533.8 000a00 bbbbbc 020032 222a00 20
2130.8 4a00c0 c00b01 d00030 50aa00 20
2728.8 2000cb cc2002 d00002 230200 00
3325.8 2001c0 c0bb1a b01030 2320aa 00

 263.8 2000bb e00b01 b10002 52a20a 00
 637.8 0000aa ca0bbb 100022 52b30a 00
1010.8 4000a1 cbbb01 b01020 22200c 00
1309.8 00000a bbbbba 020a32 222b00 20
1608.8 000000 100dbc 020032 222000 10
2205.8 4a0ac0 c00b01 c00a30 500a00 20
2504.8 4a00b0 c0bc02 c00030 500a00 10
3400.8 2000ba b0bb1b b10030 233b00 00

 133.9 2000c0 e00a01 d11012 50020b 00
 390.8 20a0bb e00b00 a10002 52a20a 00
 719.8 0000a0 bc0bbb 00a032 22a33a 00
 876.8 5000b0 dbb002 c00020 22200b 00
1216.8 00000a bbbbba 020032 222b0a 20
1477.8 000000 bbbbbb 02a032 222b00 20
1798.8 400ac0 d0b000 c10040 420a0a 00
2410.8 4a00b0 c0bc02 c00030 500a00 10
3012.8 0a0bcc cc2001 000002 322300 00
```

The 40 earlier positions across 18 other videos still scored 30/40 and
32/40. On the tilted green replay, 141/144 variants matched, up from
129/144 before the duplicate and half-board checks. Those variants combined
widths 450, 455 through 465 and 470 except 460, brightness multipliers
0.96, 1 and 1.04, and JPEG qualities 70, 85, 95 or no recompression.

A separate [synthetic stress test](stress-results.md) sample used shard 3 of
41 for all three checker finishes. Of 108 trials, 36 were exact, 65 wrong
and seven declined. No wrong result had both totals at 15. All 18 localized
glare trials failed, as did all 18 hand trials. Light washing over an entire
video and a bright reflection hiding individual faces remain different cases.
Check every stack and the bar before analyzing a photo.

## Rail and bar recovery

On the same 40 labeled positions from 18 videos, the reader matched every point and both bar counts in 30 video frames and 32 phone simulations. All 52 previously exact reads remained exact. None of the 18 incorrect reads returned 15 checkers for both players. These are development results. Always check the board before analysis.

An additional phone screenshot with six adjacent white stacks, a clipped single and a blue checker on the bar matched in 72 of 72 variations. The test combined six widths (360, 400, 420, 440, 460 and 588 pixels), three brightness factors (0.86, 1 and 1.1) and four JPEG settings (no extra compression or quality 50, 75 and 95). All variants come from one photo and use a cached automatic crop for each variant.

## Previous reader and original reference labels

| Manually labeled frames | Video size | Phone simulation |
|---|---:|---:|
| Previous reader, original 18 | 2/18 | 0/18 |
| Updated reader, original 18 | 13/18 | 13/18 |
| Additional 15 | 9/15 | 10/15 |
| Last 7 | 4/7 | 3/7 |
| Updated reader, combined | 26/40 | 26/40 |

These are selected readable positions across 18 YouTube videos, including
bearoffs. This is a development benchmark. The final seven were selected
after tuning the stack reader, before the last change to crop filtering.
Many other frames had moving hands, transitions or no board. No broadcast
pixels were used to train the model. This is not an estimate for arbitrary
photos, obstructed views or unseen tournaments.

Three of 80 attempts returned incorrect positions with 15 checkers on both
sides. In the UBC phone case a missing checker coincided with a spurious
bar reading. In both versions of one Japan Open position all colors were
reversed. Always compare the points and bar with the original photo.

## Method

Captured playback frames were decoded as RGBA, limited to 1,000 pixels on
the longest side without enlargement, or resized to width 460 with 70 black
rows above and 670 below. Each went through overheadBoard, then locateBoard
and recognizeBoard if needed, without supplied corners. Times are approximate.
Streaming quality, overlays and the exact playback frame can affect results.
The first Keisler reference was corrected on reinspection (three blue at
point 8). Rechecking the previous outputs did not change the baseline score.

A number counts incorrect points and bar counts. Full means both totals were
15 despite the mismatch. Exact requires all 24 points, both bar counts and
no conflicts. Light and dark are assigned visually. Turn, cube, roll, score
and orientation are outside the test.

## Additional stress checks on the original 18

Each frame was re-encoded with Sharp. The cover is a synthetic rounded
105 × 65 rectangle at (160, 34) in the resized image. It can hide real
information. Success requires reconstructing the original position.

| Change | Exact | Incorrect with both totals 15 |
|---|---:|---:|
| 680 px JPEG quality 55 | 10/18 | 0 |
| 460 px quality 55 + phone padding | 9/18 | 1 |
| 460 px quality 55 + 3° rotation | 9/18 | 0 |
| 460 px quality 55 + cover | 0/18 | 0 |
| 460 px quality 38 + rotation, cover and padding | 1/18 | 0 |

## Frame references

Read each row from left to right on the screen. The first two groups of
six are points 13–24. The next two are 12–1. Digits give light counts,
letters a–f mean one to six dark checkers, and the final pair gives light
and dark bar counts.

### Original frames

| Match | Video | Phone | Reference |
|---|---:|---:|---|
| [Keisler vs Millerd (18:49)](https://www.youtube.com/watch?v=PPu38oxZNaE&t=1129s) | Exact | Exact | `434ba2 200000 0bbbcb 000000 01` |
| [Japan Open final, Ueda vs No (31:06)](https://www.youtube.com/watch?v=XiqTdC_CG4M&t=1866s) | Exact | Exact | `330ac0 e00000 d00b30 510000 00` |
| [Nordic Open final, Bang vs Kritikos (125:25)](https://www.youtube.com/watch?v=bPJNa7LZCIc&t=7525s) | Exact | Exact | `bcc1cb 2aa001 002042 200000 10` |
| [UKBGF final, Turan vs Price (37:58)](https://www.youtube.com/watch?v=qconLgO2Zeo&t=2278s) | Exact | Exact | `200a0b dc00b1 012130 50b000 01` |
| [2025 world final (97:16)](https://www.youtube.com/watch?v=Ow_-WNcpLKo&t=5836s) | Exact | Exact | `00022d 0c10c3 020013 00001d 01` |
| [2024 world final (175:28)](https://www.youtube.com/watch?v=6d7-ky1bROk&t=10528s) | Exact | 1 | `a0000b ccb200 b02020 22b122 00` |
| [NY Metropolitan, Mochy vs Munitz (64:50)](https://www.youtube.com/watch?v=r_SInvij_9g&t=3890s) | Exact | 1 | `2a0bbb bbb121 0a2020 40001a 00` |
| [Super Jackpot, Mochy vs Chirita (36:39)](https://www.youtube.com/watch?v=1wf78vprbnw&t=2199s) | Exact | Exact | `2000b0 e0be02 000002 422100 01` |
| [UKBGF Masters, Alipour vs Barnes (62:10)](https://www.youtube.com/watch?v=5h_AvBOmyhQ&t=3730s) | 13 | Exact | `b00232 4200ab 0000b2 db0b00 00` |
| [Nordic XGM, Kristensen vs Falafel (27:50)](https://www.youtube.com/watch?v=MTHtPeLo6PI&t=1670s) | 2 | 4 | `5000bb ea0001 b00120 222aaa 00` |
| [LA consolation, Mochy vs Storer (24:19)](https://www.youtube.com/watch?v=VJPu-CVByI4&t=1459s) | 1 | Exact | `110b10 c0adbb 000000 2232a3 00` |
| [2026 speed world final (39:47)](https://www.youtube.com/watch?v=t6OXviuLpPM&t=2387s) | 1 | Exact | `4000ba e01000 b2003a 5bb000 00` |
| [2026 main world final (56:59)](https://www.youtube.com/watch?v=4UruOwdoyu8&t=3419s) | Exact | 2 | `01000e 2d00b2 000113 23000d 00` |
| [2023 world final (113:16)](https://www.youtube.com/watch?v=1-hji8Z7stI&t=6796s) | Exact | Exact | `b01030 42b000 2ab0c0 c0b210 00` |
| [UBC, Mochy vs Ueda (51:25)](https://www.youtube.com/watch?v=k_85-CT6VZY&t=3085s) | Exact | Exact | `2000c1 dbb010 b0b002 330210 00` |
| [Nordic Open, Bredahl vs Zaoral (117:20)](https://www.youtube.com/watch?v=okvOglAkSno&t=7040s) | 1 | 1 | `bbbccb 000000 2a5000 000000 00` |
| [Japan Open, Mochy vs Nakasuka (20:01)](https://www.youtube.com/watch?v=d6ptH524s94&t=1201s) | Exact | Exact | `2cdbcb 000000 a03222 220000 00` |
| [UKBGF Masters, Barnes vs Ciortan (50:56)](https://www.youtube.com/watch?v=IHl8S2m0DWc&t=3056s) | Exact | Exact | `000000 0000bc 013001 330202 00` |

### Additional frames

| Match | Video | Phone | Reference |
|---|---:|---:|---|
| [Keisler vs Millerd (50:58)](https://www.youtube.com/watch?v=PPu38oxZNaE&t=3058s) | Exact | Exact | `0ba222 200a0b 00013d cb1002 00` |
| [Japan Open final, Ueda vs No (51:46)](https://www.youtube.com/watch?v=XiqTdC_CG4M&t=3106s) | Exact | Exact | `000000 00b1fb 001222 232000 00` |
| [Nordic Open final, Bang vs Kritikos (104:35)](https://www.youtube.com/watch?v=bPJNa7LZCIc&t=6275s) | Exact | Exact | `0cb0bb 0a0002 2a00b5 32000b 00` |
| [UKBGF final, Turan vs Price (63:13)](https://www.youtube.com/watch?v=qconLgO2Zeo&t=3793s) | Exact | Exact | `000010 100acc 001000 232230 00` |
| [2025 world final (79:49)](https://www.youtube.com/watch?v=Ow_-WNcpLKo&t=4789s) | 2 | 2 | `010bdb bb1001 00b233 22a000 00` |
| [2024 world final (82:37)](https://www.youtube.com/watch?v=6d7-ky1bROk&t=4957s) | 1 | Exact | `200db0 d02c01 b00020 220202 00` |
| [NY Metropolitan, Mochy vs Munitz (54:06)](https://www.youtube.com/watch?v=r_SInvij_9g&t=3246s) | 1 | Exact | `2000bc e01001 e00032 222000 00` |
| [UKBGF Masters, Alipour vs Barnes (103:33)](https://www.youtube.com/watch?v=5h_AvBOmyhQ&t=6213s) | 16 | 7 | `c00000 322021 2a00cc cb0201 00` |
| [LA consolation, Mochy vs Storer (19:58)](https://www.youtube.com/watch?v=VJPu-CVByI4&t=1198s) | Exact | Exact | `2b0c00 d2b0b0 00202b 410200 00` |
| [2026 speed world final (22:49)](https://www.youtube.com/watch?v=t6OXviuLpPM&t=1369s) | Exact | Exact | `0000a0 cdcb0b 000000 002402 00` |
| [2023 world final (92:57)](https://www.youtube.com/watch?v=1-hji8Z7stI&t=5577s) | Exact | Exact | `b20a20 3b2220 00001b c1ab0b 00` |
| [UBC, Mochy vs Ueda (29:28)](https://www.youtube.com/watch?v=k_85-CT6VZY&t=1768s) | 1 | 2 full | `2a0a00 bbbb01 c00230 6b1000 00` |
| [Nordic Open, Bredahl vs Zaoral (55:16)](https://www.youtube.com/watch?v=okvOglAkSno&t=3316s) | 16 | 6 | `00b0cd 0b1002 0a2c33 020200 00` |
| [Japan Open, Mochy vs Nakasuka (26:45)](https://www.youtube.com/watch?v=d6ptH524s94&t=1605s) | Exact | Exact | `fec000 000000 122223 200010 01` |
| [UKBGF Masters, Barnes vs Ciortan (20:59)](https://www.youtube.com/watch?v=IHl8S2m0DWc&t=1259s) | Exact | 1 | `4000da e00000 b0002b 50a220 00` |

### Last seven frames

| Match | Video | Phone | Reference |
|---|---:|---:|---|
| [Japan Open final, Ueda vs No (25:32)](https://www.youtube.com/watch?v=XiqTdC_CG4M&t=1532s) | Exact | Exact | `000000 0bc0ab 000010 313313 00` |
| [UKBGF final, Turan vs Price (31:10)](https://www.youtube.com/watch?v=qconLgO2Zeo&t=1870s) | Exact | 1 | `000a00 cbbbbb a00000 330220 00` |
| [LA consolation, Mochy vs Storer (40:27)](https://www.youtube.com/watch?v=VJPu-CVByI4&t=2427s) | Exact | Exact | `000c0a c20bcb 010010 22222a 10` |
| [2026 speed world final (46:14)](https://www.youtube.com/watch?v=t6OXviuLpPM&t=2774s) | 1 | 1 | `0a0100 bbb000 020223 2db3aa 00` |
| [Nordic Open, Bredahl vs Zaoral (112:10)](https://www.youtube.com/watch?v=okvOglAkSno&t=6730s) | 2 | 2 | `b0b00c 0a1002 aa02c4 22020b 00` |
| [Japan Open, Mochy vs Nakasuka (54:14)](https://www.youtube.com/watch?v=d6ptH524s94&t=3254s) | 13 full | 13 full | `b0003e bb0101 222002 0000d2 00` |
| [UKBGF Masters, Barnes vs Ciortan (42:31)](https://www.youtube.com/watch?v=IHl8S2m0DWc&t=2551s) | Exact | Exact | `000000 aebbac 000000 443120 00` |
