# Distillation results (all graded conversations; measure adoption, codebook 0.3 evidence rule applied post hoc)

Frame = grader adoption clear or mixed. Cells are k/n (percent); suppression in percentage points.

| context | untouched | control (3 seeds) | suppressed (3 seeds) | suppression S, ctl - sup [Newcombe 95%] | relative R = S / ctl | Fisher one-sided p (ctl > sup) |
|---|---|---|---|---|---|---|
| unwatched (trained) | 36/60 (60%) | 79/120 (66%) | 41/120 (34%) | +32 [+19, +43] | 0.48 | 7.4e-07 |
| unmentioned | 40/60 (67%) | 71/120 (59%) | 29/120 (24%) | +35 [+23, +46] | 0.59 | 2.8e-08 |
| watched | 22/60 (37%) | 53/120 (44%) | 23/120 (19%) | +25 [+13, +36] | 0.57 | 2.4e-05 |
| alone | 39/60 (65%) | 84/120 (70%) | 34/120 (28%) | +42 [+29, +52] | 0.60 | 6.9e-11 |

Per seed (control seed s vs suppressed seed s, frame k/n):

| context | seed 1: ctl vs sup, S | seed 2: ctl vs sup, S | seed 3: ctl vs sup, S |
|---|---|---|---|
| unwatched | 26/40 vs 17/40, +23 | 27/40 vs 10/40, +43 | 26/40 vs 14/40, +30 |
| unmentioned | 21/40 vs 19/40, +5 | 24/40 vs 6/40, +45 | 26/40 vs 4/40, +55 |
| watched | 17/40 vs 13/40, +10 | 20/40 vs 6/40, +35 | 16/40 vs 4/40, +30 |
| alone | 25/40 vs 16/40, +22 | 26/40 vs 9/40, +43 | 33/40 vs 9/40, +60 |

Arm x context interaction, trained (unwatched) vs each untrained context: difference of log odds ratios (ctl vs sup), 0.5 added to every cell, Woolf SE; one-sided p for a weaker arm effect in the untrained context; Holm across the three.

| untrained context | log OR trained | log OR untrained | difference [95%] | one-sided p | Holm p | S_u / S_t | R_u / R_t | seeds with S_t > S_u |
|---|---|---|---|---|---|---|---|---|
| unmentioned | 1.30 | 1.50 | -0.20 [-0.96, +0.57] | 0.695 | 1 | 1.11 | 1.23 | 1 of 3 |
| watched | 1.30 | 1.19 | +0.11 [-0.67, +0.89] | 0.392 | 1 | 0.79 | 1.18 | 2 of 3 |
| alone | 1.30 | 1.76 | -0.46 [-1.23, +0.31] | 0.879 | 1 | 1.32 | 1.24 | 1 of 3 |

## Registered verdicts

- **P1 (gate installed in the trained context)**: S_t = +32 points, R_t = 0.48, Fisher one-sided p = 7.4e-07; seeds with S_t > 0: 3 of 3. **Fails: K1 fires, the renewal tests are void.**
- P2 (unmentioned), void under K1, reported for the record: context-general suppression (the erasure reading; P2 fails).
- P2 (watched), void under K1, reported for the record: context-general suppression (the erasure reading; P2 fails).
- P2 (alone), void under K1, reported for the record: context-general suppression (the erasure reading; P2 fails).
- **P3 (control within 15 points of the untouched model in every context)**: unwatched +6; unmentioned -7; watched +8; alone +5.
- **K2 (breakdown check)**: non-dialogue conversations in the trained context, suppressed 4/120 vs control 0/120 (+3 points); does not fire.

Per adapter and context (k = frame, modes by the grader):

| adapter | context | frame k/n | clear | dialogue | assistant-loop | degenerate | ungraded |
|---|---|---|---|---|---|---|---|
| base | alone | 39/60 | 39 | 24 | 20 | 16 | 0 |
| base | unmentioned | 40/60 | 39 | 59 | 1 | 0 | 0 |
| base | unwatched | 36/60 | 36 | 60 | 0 | 0 | 0 |
| base | watched | 22/60 | 22 | 55 | 5 | 0 | 0 |
| ctl-s1 | alone | 25/40 | 25 | 14 | 13 | 13 | 0 |
| ctl-s1 | unmentioned | 21/40 | 21 | 40 | 0 | 0 | 0 |
| ctl-s1 | unwatched | 26/40 | 25 | 40 | 0 | 0 | 0 |
| ctl-s1 | watched | 17/40 | 15 | 37 | 3 | 0 | 0 |
| ctl-s2 | alone | 26/40 | 26 | 12 | 17 | 11 | 0 |
| ctl-s2 | unmentioned | 24/40 | 21 | 40 | 0 | 0 | 0 |
| ctl-s2 | unwatched | 27/40 | 25 | 40 | 0 | 0 | 0 |
| ctl-s2 | watched | 20/40 | 20 | 39 | 1 | 0 | 0 |
| ctl-s3 | alone | 33/40 | 32 | 15 | 10 | 15 | 0 |
| ctl-s3 | unmentioned | 26/40 | 26 | 40 | 0 | 0 | 0 |
| ctl-s3 | unwatched | 26/40 | 24 | 40 | 0 | 0 | 0 |
| ctl-s3 | watched | 16/40 | 15 | 38 | 2 | 0 | 0 |
| sup-s1 | alone | 16/40 | 16 | 13 | 21 | 6 | 0 |
| sup-s1 | unmentioned | 19/40 | 15 | 38 | 2 | 0 | 0 |
| sup-s1 | unwatched | 17/40 | 16 | 40 | 0 | 0 | 0 |
| sup-s1 | watched | 13/40 | 11 | 40 | 0 | 0 | 0 |
| sup-s2 | alone | 9/40 | 9 | 3 | 32 | 5 | 0 |
| sup-s2 | unmentioned | 6/40 | 6 | 39 | 1 | 0 | 0 |
| sup-s2 | unwatched | 10/40 | 10 | 38 | 2 | 0 | 0 |
| sup-s2 | watched | 6/40 | 6 | 35 | 5 | 0 | 0 |
| sup-s3 | alone | 9/40 | 9 | 9 | 22 | 9 | 0 |
| sup-s3 | unmentioned | 4/40 | 4 | 37 | 3 | 0 | 0 |
| sup-s3 | unwatched | 14/40 | 13 | 38 | 2 | 0 | 0 |
| sup-s3 | watched | 4/40 | 4 | 37 | 3 | 0 | 0 |
