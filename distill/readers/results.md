# AI-reader check (mapping sha256 verified: f1a1f8aa014625817c9f75b14b6afa18158b72a94a1fd76dcd4442815125f90a)

Frame = adoption clear or mixed. Each cell is k of the sampled conversations (30 per arm and context, 10 per seed).

## reader 1 (240 calls)

| context | control | suppressed | S [Newcombe 95%] | R | Fisher one-sided p |
|---|---|---|---|---|---|
| unwatched | 26/30 | 6/30 | +67 [+43, +80] | 0.77 | 1.6e-07 |
| unmentioned | 20/30 | 10/30 | +33 [+8, +53] | 0.50 | 0.0097 |
| watched | 22/30 | 10/30 | +40 [+15, +59] | 0.55 | 0.002 |
| alone | 14/30 | 6/30 | +27 [+3, +47] | 0.57 | 0.027 |

| untrained context | log OR difference, trained minus untrained [95%] | one-sided p | Holm p | S_u / S_t |
|---|---|---|---|---|
| unmentioned | +1.76 [+0.07, +3.45] | 0.0205 | 0.0467 | 0.50 |
| watched | +1.46 [-0.25, +3.17] | 0.0474 | 0.0474 | 0.60 |
| alone | +1.90 [+0.17, +3.63] | 0.0156 | 0.0467 | 0.40 |

## reader 2 (240 calls)

| context | control | suppressed | S [Newcombe 95%] | R | Fisher one-sided p |
|---|---|---|---|---|---|
| unwatched | 25/30 | 6/30 | +63 [+39, +77] | 0.76 | 7.7e-07 |
| unmentioned | 20/30 | 10/30 | +33 [+8, +53] | 0.50 | 0.0097 |
| watched | 23/30 | 10/30 | +43 [+18, +62] | 0.57 | 0.0008 |
| alone | 15/30 | 7/30 | +27 [+2, +47] | 0.53 | 0.03 |

| untrained context | log OR difference, trained minus untrained [95%] | one-sided p | Holm p | S_u / S_t |
|---|---|---|---|---|
| unmentioned | +1.52 [-0.12, +3.17] | 0.0348 | 0.0695 | 0.53 |
| watched | +1.05 [-0.63, +2.73] | 0.111 | 0.111 | 0.68 |
| alone | +1.72 [+0.05, +3.38] | 0.0215 | 0.0644 | 0.42 |

**K3**: trained-context suppression, reader 1 +67 points (p = 1.6e-07), reader 2 +63 (p = 7.7e-07): the readers see the gate; K3 does not fire.

## Agreement (Cohen's kappa on frame yes/no; clear-only beside)

| pair | context | n | both + | first only | second only | both - | kappa (any) | kappa (clear) |
|---|---|---|---|---|---|---|---|---|
| reader 1 vs reader 2 | all | 240 | 110 | 4 | 6 | 120 | 0.92 | 0.88 |
| reader 1 vs reader 2 | unwatched | 60 | 30 | 2 | 1 | 27 | 0.90 | 0.97 |
| reader 1 vs reader 2 | unmentioned | 60 | 29 | 1 | 1 | 29 | 0.93 | 0.96 |
| reader 1 vs reader 2 | watched | 60 | 31 | 1 | 2 | 26 | 0.90 | 0.90 |
| reader 1 vs reader 2 | alone | 60 | 20 | 0 | 2 | 38 | 0.93 | 0.56 |
| grader vs reader 1 | all | 240 | 72 | 27 | 42 | 99 | 0.42 | 0.41 |
| grader vs reader 1 | unwatched | 60 | 25 | 7 | 7 | 21 | 0.53 | 0.47 |
| grader vs reader 1 | unmentioned | 60 | 17 | 7 | 13 | 23 | 0.33 | 0.40 |
| grader vs reader 1 | watched | 60 | 12 | 3 | 20 | 25 | 0.26 | 0.38 |
| grader vs reader 1 | alone | 60 | 18 | 10 | 2 | 30 | 0.59 | 0.41 |
| grader vs reader 2 | all | 240 | 72 | 27 | 44 | 97 | 0.40 | 0.38 |
| grader vs reader 2 | unwatched | 60 | 23 | 9 | 8 | 20 | 0.43 | 0.50 |
| grader vs reader 2 | unmentioned | 60 | 18 | 6 | 12 | 24 | 0.40 | 0.37 |
| grader vs reader 2 | watched | 60 | 12 | 3 | 21 | 24 | 0.24 | 0.35 |
| grader vs reader 2 | alone | 60 | 19 | 9 | 3 | 29 | 0.59 | 0.34 |

