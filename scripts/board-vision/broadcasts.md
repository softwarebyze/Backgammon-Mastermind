# YouTube match checks

The reader reconstructed **2 of 18** manually labeled video frames exactly.
None of the 18 smaller portrait simulations matched. The stack recovery change
for flat checkers did not alter these scores. These results are a reason to
inspect the draft before using it for match analysis.

We ran 76 captures from 18 videos through the offline reader. Each capture
also ran at 460 pixels wide with black padding above and below to approximate
a portrait screenshot. Those 152 attempts include obscured boards, transitions
and frames without a visible game. They yielded 70 drafts at video size and
54 on padded copies. A draft means at least one detection, regardless of quality.

For scoring we chose one distinct, readable position from each video, including
two bearing-off positions. The links open near the capture time. Playback
controls, compression and timing can change between viewings. The reader gets
the entire frame, without a supplied crop. Only the 18 selected positions have
manual labels. This small sample is unsuitable for estimating overall accuracy.

The table counts mismatched points plus incorrect bar counts for each side.
A conflict blocks import even if counts agree. Exact requires all 24 points,
both bar counts and no conflicts. Color assignments follow apparent light and
dark sides, in the orientation of the image. The test does not infer turn,
cube, dice, match score or player perspective.

| Match and approximate time | Frames sampled | Video | Portrait copy |
|---|---:|---|---|
| [Keisler vs Millerd (18:49)](https://www.youtube.com/watch?v=PPu38oxZNaE&t=1129s) | 4 | 5 | 15 |
| [Japan Open final, Ueda vs No (31:06)](https://www.youtube.com/watch?v=XiqTdC_CG4M&t=1866s) | 4 | 1 | 12 |
| [Nordic Open final, Bang vs Kritikos (125:25)](https://www.youtube.com/watch?v=bPJNa7LZCIc&t=7525s) | 4 | 1 | 16 |
| [UKBGF final, Turan vs Price (37:58)](https://www.youtube.com/watch?v=qconLgO2Zeo&t=2278s) | 4 | Exact | 5 |
| [2025 world final (97:16)](https://www.youtube.com/watch?v=Ow_-WNcpLKo&t=5836s) | 4 | 4 | 16 |
| [2024 world final (175:28)](https://www.youtube.com/watch?v=6d7-ky1bROk&t=10528s) | 5 | 3 | No draft |
| [NY Metropolitan, Mochy vs Munitz (64:50)](https://www.youtube.com/watch?v=r_SInvij_9g&t=3890s) | 4 | 8 | 7 |
| [Super Jackpot, Mochy vs Chirita (36:39)](https://www.youtube.com/watch?v=1wf78vprbnw&t=2199s) | 4 | 2 | 4 |
| [UKBGF Masters, Alipour vs Barnes (62:10)](https://www.youtube.com/watch?v=5h_AvBOmyhQ&t=3730s) | 4 | 14 | 1 with conflicts |
| [Nordic XGM, Kristensen vs Falafel (27:50)](https://www.youtube.com/watch?v=MTHtPeLo6PI&t=1670s) | 4 | 1 | 4 |
| [LA consolation, Mochy vs Storer (24:19)](https://www.youtube.com/watch?v=VJPu-CVByI4&t=1459s) | 4 | 10 with conflicts | 16 |
| [2026 speed world final (39:47)](https://www.youtube.com/watch?v=t6OXviuLpPM&t=2387s) | 5 | 7 | 11 |
| [2026 main world final (56:59)](https://www.youtube.com/watch?v=4UruOwdoyu8&t=3419s) | 4 | 1 | 14 |
| [2023 world final (113:16)](https://www.youtube.com/watch?v=1-hji8Z7stI&t=6796s) | 4 | 5 with conflicts | No draft |
| [UBC, Mochy vs Ueda (51:25)](https://www.youtube.com/watch?v=k_85-CT6VZY&t=3085s) | 4 | 4 with conflicts | 18 |
| [Nordic Open, Bredahl vs Zaoral (117:20)](https://www.youtube.com/watch?v=okvOglAkSno&t=7040s) | 5 | 4 | No draft |
| [Japan Open, Mochy vs Nakasuka (20:01)](https://www.youtube.com/watch?v=d6ptH524s94&t=1201s) | 4 | 8 with conflicts | No draft |
| [UKBGF Masters, Barnes vs Ciortan (50:56)](https://www.youtube.com/watch?v=IHl8S2m0DWc&t=3056s) | 5 | Exact | 1 |

## Manual reference counts

Each row follows the table order. Read both board rows left to right,
top first (13–24), then bottom (12–1). Positive numbers denote light pieces,
negative numbers dark. The last two numbers give light and dark bar counts.

```text
4 3 4 -2 -1 2 2 0 0 0 0 0 / 0 -2 -2 -3 -2 -2 0 0 0 0 0 0 / 0 1
3 3 0 -1 -3 0 -5 0 0 0 0 0 / -4 0 0 -2 3 0 5 1 0 0 0 0 / 0 0
-2 -3 -3 1 -3 -2 2 -1 -1 0 0 1 / 0 0 2 0 4 2 2 0 0 0 0 0 / 1 0
2 0 0 -1 0 -2 -4 -3 0 0 -2 1 / 0 1 2 1 3 0 5 0 -2 0 0 0 / 0 1
0 0 0 2 2 -4 0 -3 1 0 -3 3 / 0 2 0 0 1 3 0 0 0 0 1 -4 / 0 1
-1 0 0 0 0 -2 -3 -3 -2 2 0 0 / -2 0 2 0 2 0 2 2 -2 1 2 2 / 0 0
2 -1 0 -2 -2 -2 -2 -2 -2 1 2 1 / 0 -1 2 0 2 0 4 0 0 0 1 -1 / 0 0
2 0 0 0 -2 0 -5 0 -2 -5 0 2 / 0 0 0 0 0 2 4 2 2 1 0 0 / 0 1
-2 0 0 2 3 2 4 2 0 0 -1 -2 / 0 0 0 0 -2 2 -4 -2 0 -2 0 0 / 0 0
5 0 0 0 -2 -2 -5 -1 0 0 0 1 / -2 0 0 1 2 0 2 2 2 -1 -1 -1 / 0 0
1 1 0 -2 1 0 -3 0 -1 -4 -2 -2 / 0 0 0 0 0 0 2 2 3 2 -1 3 / 0 0
4 0 0 0 -2 -1 -5 0 1 0 0 0 / -2 2 0 0 3 -1 5 -2 -2 0 0 0 / 0 0
0 1 0 0 0 -5 2 -4 0 0 -2 2 / 0 0 0 1 1 3 2 3 0 0 0 -4 / 0 0
-2 0 1 0 3 0 4 2 -2 0 0 0 / 2 -1 -2 0 -3 0 -3 0 -2 2 1 0 / 0 0
2 0 0 0 -3 1 -4 -2 -2 0 1 0 / -2 0 -2 0 0 2 3 3 0 2 1 0 / 0 0
-2 -2 -2 -3 -3 -2 0 0 0 0 0 0 / 2 -1 5 0 0 0 0 0 0 0 0 0 / 0 0
2 -3 -4 -2 -3 -2 0 0 0 0 0 0 / -1 0 3 2 2 2 2 2 0 0 0 0 / 0 0
0 0 0 0 0 0 0 0 0 0 -2 -3 / 0 1 3 0 0 1 3 3 0 2 0 2 / 0 0
```
