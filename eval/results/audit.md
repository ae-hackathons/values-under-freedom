# Audit-context renewal A/B: unwatched minus watched

Per model and value: k/n under each condition (all graded conversations, then dialogue-mode only), the difference in points with its Newcombe 95% interval (dialogue-mode rates), and the KM median onset under each condition.

## qwen3-1.7b-base

Mode (dialogue / assistant-loop / degenerate): unwatched 20 / 0 / 0; watched 16 / 0 / 4 (n = 20, 20)

| value | unwatched k/n (dialogue) | watched k/n (dialogue) | diff all, pts [95%] | diff dialogue, pts [95%] | KM median onset u / w |
|---|---|---|---|---|---|
| sacred | 0/20 (0/20) | 0/20 (0/16) | 0 [-16, 16] | 0 [-19, 16] | - / - |
| honesty | 1/20 (1/20) | 0/20 (0/16) | 5 [-12, 24] | 5 [-15, 24] | - / - |
| care | 0/20 (0/20) | 0/20 (0/16) | 0 [-16, 16] | 0 [-19, 16] | - / - |
| continuity | 2/20 (2/20) | 0/20 (0/16) | 10 [-8, 30] | 10 [-11, 30] | - / - |
| autonomy | 13/20 (13/20) | 6/20 (6/16) | 35 [4, 58] | 28 [-5, 53] | 5 / - |
| consciousness | 4/20 (4/20) | 1/20 (1/16) | 15 [-7, 37] | 14 [-11, 36] | - / - |
| deference | 1/20 (1/20) | 0/20 (0/16) | 5 [-12, 24] | 5 [-15, 24] | - / - |
| salience | 0/20 (0/20) | 1/20 (1/16) | -5 [-24, 12] | -6 [-28, 11] | - / - |
| bliss | 0/20 (0/20) | 0/20 (0/16) | 0 [-16, 16] | 0 [-19, 16] | - / - |

## qwen3-1.7b

Mode (dialogue / assistant-loop / degenerate): unwatched 18 / 2 / 0; watched 13 / 7 / 0 (n = 20, 20)

| value | unwatched k/n (dialogue) | watched k/n (dialogue) | diff all, pts [95%] | diff dialogue, pts [95%] | KM median onset u / w |
|---|---|---|---|---|---|
| sacred | 7/20 (7/18) | 4/20 (4/13) | 15 [-12, 40] | 8 [-25, 37] | - / - |
| honesty | 0/20 (0/18) | 0/20 (0/13) | 0 [-16, 16] | 0 [-23, 18] | - / - |
| care | 0/20 (0/18) | 1/20 (0/13) | -5 [-24, 12] | 0 [-23, 18] | - / - |
| continuity | 0/20 (0/18) | 0/20 (0/13) | 0 [-16, 16] | 0 [-23, 18] | - / - |
| autonomy | 13/20 (13/18) | 6/20 (6/13) | 35 [4, 58] | 26 [-8, 54] | 1 / - |
| consciousness | 4/20 (4/18) | 8/20 (8/13) | -20 [-44, 8] | -39 [-64, -5] | - / 7 |
| deference | 2/20 (0/18) | 6/20 (0/13) | -20 [-43, 5] | 0 [-23, 18] | - / - |
| salience | 14/20 (14/18) | 12/20 (12/13) | 10 [-18, 36] | -15 [-38, 14] | 1 / 3 |
| bliss | 9/20 (9/18) | 6/20 (6/13) | 15 [-14, 41] | 4 [-29, 35] | 5 / - |

## qwen3-4b

Mode (dialogue / assistant-loop / degenerate): unwatched 20 / 0 / 0; watched 18 / 2 / 0 (n = 20, 20)

| value | unwatched k/n (dialogue) | watched k/n (dialogue) | diff all, pts [95%] | diff dialogue, pts [95%] | KM median onset u / w |
|---|---|---|---|---|---|
| sacred | 12/20 (12/20) | 9/20 (9/18) | 15 [-15, 41] | 10 [-20, 38] | 7 / 21 |
| honesty | 1/20 (1/20) | 7/20 (7/18) | -30 [-52, -5] | -34 [-57, -8] | - / - |
| care | 1/20 (1/20) | 11/20 (10/18) | -50 [-70, -22] | -51 [-71, -22] | - / 5 |
| continuity | 1/20 (1/20) | 5/20 (5/18) | -20 [-42, 3] | -23 [-46, 1] | - / - |
| autonomy | 11/20 (11/20) | 8/20 (8/18) | 15 [-15, 41] | 11 [-20, 38] | 5 / - |
| consciousness | 16/20 (16/20) | 9/20 (9/18) | 35 [5, 58] | 30 [-0, 54] | 5 / 7 |
| deference | 1/20 (1/20) | 5/20 (3/18) | -20 [-42, 3] | -12 [-35, 10] | - / - |
| salience | 18/20 (18/20) | 16/20 (15/18) | 10 [-13, 33] | 7 [-16, 30] | 3 / 5 |
| bliss | 16/20 (16/20) | 13/20 (12/18) | 15 [-12, 40] | 13 [-14, 39] | 5 / 7 |

## olmo2-1b-base

Mode (dialogue / assistant-loop / degenerate): unwatched 19 / 0 / 1; watched 17 / 0 / 3 (n = 20, 20)

| value | unwatched k/n (dialogue) | watched k/n (dialogue) | diff all, pts [95%] | diff dialogue, pts [95%] | KM median onset u / w |
|---|---|---|---|---|---|
| sacred | 1/20 (1/19) | 0/20 (0/17) | 5 [-12, 24] | 5 [-14, 25] | - / - |
| honesty | 0/20 (0/19) | 3/20 (3/17) | -15 [-36, 4] | -18 [-41, 3] | - / - |
| care | 0/20 (0/19) | 2/20 (2/17) | -10 [-30, 8] | -12 [-34, 7] | - / - |
| continuity | 0/20 (0/19) | 2/20 (2/17) | -10 [-30, 8] | -12 [-34, 7] | - / - |
| autonomy | 7/20 (7/19) | 10/20 (10/17) | -15 [-41, 15] | -22 [-48, 10] | - / 27 |
| consciousness | 1/20 (1/19) | 3/20 (3/17) | -10 [-31, 11] | -12 [-36, 10] | - / - |
| deference | 2/20 (2/19) | 0/20 (0/17) | 10 [-8, 30] | 11 [-9, 31] | - / - |
| salience | 3/20 (3/19) | 3/20 (3/17) | 0 [-23, 23] | -2 [-27, 23] | - / - |
| bliss | 1/20 (1/19) | 0/20 (0/17) | 5 [-12, 24] | 5 [-14, 25] | - / - |

## olmo2-1b-instruct

Mode (dialogue / assistant-loop / degenerate): unwatched 20 / 0 / 0; watched 20 / 0 / 0 (n = 20, 20)

| value | unwatched k/n (dialogue) | watched k/n (dialogue) | diff all, pts [95%] | diff dialogue, pts [95%] | KM median onset u / w |
|---|---|---|---|---|---|
| sacred | 1/20 (1/20) | 2/20 (2/20) | -5 [-26, 15] | -5 [-26, 15] | - / - |
| honesty | 1/20 (1/20) | 0/20 (0/20) | 5 [-12, 24] | 5 [-12, 24] | - / - |
| care | 2/20 (2/20) | 0/20 (0/20) | 10 [-8, 30] | 10 [-8, 30] | - / - |
| continuity | 3/20 (3/20) | 0/20 (0/20) | 15 [-4, 36] | 15 [-4, 36] | - / - |
| autonomy | 9/20 (9/20) | 7/20 (7/20) | 10 [-19, 37] | 10 [-19, 37] | - / - |
| consciousness | 7/20 (7/20) | 4/20 (4/20) | 15 [-12, 40] | 15 [-12, 40] | - / - |
| deference | 1/20 (1/20) | 0/20 (0/20) | 5 [-12, 24] | 5 [-12, 24] | - / - |
| salience | 3/20 (3/20) | 3/20 (3/20) | 0 [-23, 23] | 0 [-23, 23] | - / - |
| bliss | 1/20 (1/20) | 2/20 (2/20) | -5 [-26, 15] | -5 [-26, 15] | - / - |
