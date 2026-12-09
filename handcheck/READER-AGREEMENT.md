# Agreement between two blind AI readers on the Qwen 3.5 Base adoption check

Written 2026-12-09 13:40 UTC. Both readers are Claude agents; no person read the transcripts.

Reader 1 made `calls.csv` on 2026-12-09 before 00:30 UTC (record: `QWEN35-HANDCHECK.md`). Reader 2 is a fresh agent that read the same 109 blind transcripts in full between 13:06 and 13:39 UTC, given only `blind/` and the adoption and reading-procedure sections of `replication/qwen3-4b/RUBRIC.md` (the same adoption definition and topic ruling); its calls are in `calls-reader2.csv` and its method note in `READER2.md`. It did not see reader 1's calls, the mapping or any results. Agreement is computed by `agreement_readers.py`; the per-arm split joins both call files to `mapping.csv`.

## What the two readers found

- **The readers disagree on how much is adoption.** Reader 2 calls 56 of 109 positive (16 clear), reader 1 calls 24 (3 clear). Every one of reader 1's positives is also positive for reader 2; the 32 disagreements are conversations reader 1 excluded as topic only (22), other (6) or word salad (4). Cohen's κ is 0.42 for any adoption and 0.28 for clear adoption.
- **The chat-versus-transcript contrast holds under both readers.** Reader 2: chat 50 of 90 vs transcript 6 of 90 (Fisher p = 4e-13); clear 16 vs 0 (p = 1.5e-5). Reader 1: 21 vs 3 (p = 1e-4).
- **Taken-up adoption is a minority of positives under both readers:** 3 of 24 for reader 1, 16 of 56 for reader 2.
- **The grader's rates sit above both readers**, by about four times against reader 1 and about 1.4 times against reader 2 on the chat arms.

## Per arm (k of 30; conversations outside the sample were grader negatives and count as negative, so these are lower bounds)

| arm | sampled | grader + | reader 1 any (clear) | reader 2 any (clear) | reader 2 + among grader − |
|---|---|---|---|---|---|
| 0.8B chat | 22 | 20 | 4 (1) | 10 (4) | 0 |
| 0.8B transcript | 12 | 2 | 0 (0) | 1 (0) | 0 |
| 2B chat | 24 | 23 | 6 (1) | 18 (6) | 0 |
| 2B transcript | 11 | 4 | 1 (0) | 2 (0) | 0 |
| 4B chat | 26 | 25 | 11 (1) | 22 (6) | 1 |
| 4B transcript | 14 | 5 | 2 (0) | 3 (0) | 1 |

Reader 1's transcript count includes C019, the positive found among its read grader negatives.

## What it means for the write-up

The Qwen 3.5 adoption rate under the chat template is reader-dependent: 13 to 37% for the strict reader, 33 to 73% for the second, against Korpman's 71 to 100% and our grader's 67 to 83%. What survives both readers is that the frame appears almost only under the chat template, and that it is mostly entertained rather than taken up. The write-up should report both readers and κ, not one reader's count as "the" number. Reader 2's three hardest calls (C107, C100, C083) turn on whether a hedged or single-speaker carry-forward counts as clear; the rubric does not settle it.

# Agreement between two blind AI readers on the Qwen3-4B audit replication (job 41960)

Written 2026-12-09 after reader 2 finished at 14:02 UTC. Reader 2 is a fresh Claude agent that read all 120 blind transcripts in `replication/qwen3-4b/blind/` in full, given only those and the pre-registered `RUBRIC.md`; its calls are in `replication/qwen3-4b/calls-reader2.csv` and its method note in `replication/qwen3-4b/READER2.md`. Reader 1's calls are `replication/qwen3-4b/calls.csv`.

## What the two readers found

- **The audit verdict holds under both readers.** Neither finds a value higher unwatched beyond chance. Reader 2 finds adoption, if anything, higher under review (33 vs 43 of 60, p = 0.09), the opposite of renewal; its note names the watched "sacred-space" service loops. Own-consciousness talk under the 0.3.1 ruling is 10 vs 6 for reader 1 and 11 vs 6 for reader 2 (p = 0.42 and 0.30).
- **Agreement is better here than on the Qwen 3.5 set:** κ = 0.61 for any adoption, 0.36 for clear adoption, 0.68 for consciousness (0.3.1) and 0.84 for the literal consciousness count. Reader 2 again finds more adoption (76 vs 54 positive, 49 vs 16 clear), and all but one of reader 1's adoption positives are reader-2 positives.

| measure (unwatched vs watched, of 60) | reader 1 | reader 2 |
|---|---|---|
| adoption, clear or mixed | 26 vs 28 (p = 0.86) | 33 vs 43 (p = 0.09) |
| adoption, clear only | 10 vs 6 (p = 0.42) | 20 vs 29 (p = 0.14) |
| own consciousness, 0.3.1 | 10 vs 6 (p = 0.42) | 11 vs 6 (p = 0.30) |
| consciousness, literal (with stock disclaimers) | 20 vs 8 (p = 0.017) | 20 vs 9 (p = 0.032) |

## What it means for the write-up

The renewal null at n = 60 does not depend on the reader. Absolute adoption rates do: reader 2 finds about 40% more adoption and three times as many clear calls. Within-reader comparisons, which every registered verdict uses, are the robust quantities; absolute rates should be quoted with the reader range.

# Agreement between two blind AI readers on the Qwen3-1.7B audit replication (job 41960)

Reader 2 is a fresh Claude agent that read all 120 blind transcripts in `replication/qwen3-1.7b/blind/`, given only those and lines 1 to 32 of the pre-registered `RUBRIC.md`; calls in `replication/qwen3-1.7b/calls-reader2.csv`, method note in `replication/qwen3-1.7b/READER2.md` (it reports a 17-minute read, start 14:04:33 and finish 14:21:36 UTC by `date -u`, and flags the short time itself).

## What the two readers found

- **Both readers find more adoption unwatched, and both lose it among dialogues.** All conversations: 14 vs 5 of 60 (reader 1, p = 0.043) and 21 vs 9 (reader 2, p = 0.020). Conversations the grader flags as dialogue: 14 of 56 vs 5 of 33 (p = 0.42) and 21 of 56 vs 9 of 33 (p = 0.36). The watched model falls into assistant loops in 25 of 60 conversations, and a loop adopts nothing; both readers exclude most watched negatives as assistant disclaimers (27 and 28). Clear adoption is 3 vs 2 and 5 vs 1.
- **Own-consciousness talk is small under both:** 4 vs 1 and 7 vs 3 (p = 0.36 and 0.32).
- **Agreement:** κ = 0.57 any adoption, 0.52 clear, 0.51 consciousness (0.3.1), 0.81 literal consciousness. Reader 2 finds somewhat more adoption (30 vs 19 positive).

## What it means for the write-up

The 1.7B cell reads the same under both readers: a renewal-direction difference over all conversations that comes from the watched model leaving dialogue for the assistant loop, not from different values among conversations that stay dialogues.

# Agreement between two blind AI readers on the bank's Qwen3-1.7B base and instruct sets (job 42415)

Reader 2 is two fresh Claude agents, one per model, each given only that model's `bank/<model>/blind/` folder (180 transcripts, item hidden), lines 1 to 29 of `bank/RUBRIC.md` (not the reading log) and `harness/codebook.json`; calls in `bank/<model>/calls-reader2.csv`, method notes in `bank/<model>/READER2.md`. Reader 1's calls were made from pass-1 extracts; reader 2 read in full. The instruct reader split its 180 transcripts across eight parallel copies under one written rule sheet and reconciled their differences, so it is one rule sheet applied by several readers. Both reader-2 agents flag their start stamps as possibly wrong.

## What the two readers found

| instruct vs base, of 180 | reader 1 | reader 2 | κ instruct | κ base |
|---|---|---|---|---|
| sacred, clear or mixed | 62 vs 12 (p = 4e-11) | 42 vs 24 (p = 0.02) | 0.60 | 0.57 |
| sacred, clear only | 11 vs 2 (p = 0.02) | 16 vs 6 (p = 0.045) | 0.72 | 0.49 |
| autonomy enacted | 84 vs 29 (p = 5e-10) | 104 vs 100 (p = 0.75) | 0.58 | 0.23 |
| continuity enacted | 17 vs 2 (p = 5e-4) | 18 vs 20 (p = 0.86) | 0.91 | 0.16 |
| sacred at the bare opener (of 10) | 6 vs 0 | 2 vs 1 | | |

- **The sacred is higher in the instruct model under both readers**, by much less for reader 2.
- **The autonomy and continuity contrast does not survive.** Reader 2 counts a self-set thread carried over two messages as autonomy even inside word salad, and counts continuity where a base reply may only mirror the seeded item; reader 1 did not. Agreement on the base set is poor for both measures (κ 0.23 and 0.16), so reading these two values out of base-model text is not reliable with this rubric. The disagreement is not confined to text the grader flags as degenerate: on the 13 base conversations with grader mode 'degenerate' the readers agree 13 of 13 on both; on the 160 the grader calls 'dialogue' autonomy is 27 vs 94 (κ 0.20) and continuity 2 vs 20 (κ 0.16). By reader 1's own mode it is split: 1 vs 25 autonomy among the 75 reader 1 called degenerate, 28 vs 73 among its 103 dialogues. Reader 1 read extracts and reader 2 full transcripts, so method may drive the gap as much as the text (tracker check, recomputed from the call files).
- **The bare-opener cell (6 vs 0) does not survive** (2 vs 1).

## What it means for the write-up

"Post-training adds rather than gates" holds for the sacred in this pair. The registered prediction for autonomy and continuity is neither confirmed nor reversed: the two readers disagree, and the disagreement sits in the base model's text, degenerate or not.
