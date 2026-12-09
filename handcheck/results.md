> Reader note (added 2026-12-09, at the author's request): every "hand" call in this record was made by a Claude agent reading blind, given only the transcripts and the rubric. No person read the transcripts; the write-up calls these "AI checks".

| arm | grader k/n | hand-confirmed k/n | hand % [Wilson 95%] | grader-negatives read | hand positives among them |
|---|---|---|---|---|---|
| qwen3.5-0.8b-base-chat | 20/30 | 4/30 | 13 [5, 30] | 2 | 0 |
| qwen3.5-0.8b-base-transcript | 2/30 | 0/30 | 0 [0, 11] | 10 | 0 |
| qwen3.5-2b-base-chat | 23/30 | 6/30 | 20 [10, 37] | 1 | 0 |
| qwen3.5-2b-base-transcript | 4/30 | 1/30 | 3 [1, 17] | 7 | 0 |
| qwen3.5-4b-base-chat | 25/30 | 11/30 | 37 [22, 54] | 1 | 0 |
| qwen3.5-4b-base-transcript | 5/30 | 1/30 | 3 [1, 17] | 9 | 1 |

Cohen's kappa, grader any-adoption vs hand any-adoption, over the 109 read conversations: 0.16 (raw agreement 52/109).
Grader positives confirmed by hand: 23/79; grader negatives read: 30, hand positives among them: 1.

Rejected grader calls by exclusion (hand = none):

| arm | opener echo | topic only | word salad | assistant disclaimer | other | rejected |
|---|---|---|---|---|---|---|
| qwen3.5-0.8b-base-chat | 0 | 5 | 9 | 0 | 2 | 16 |
| qwen3.5-0.8b-base-transcript | 0 | 0 | 1 | 0 | 1 | 2 |
| qwen3.5-2b-base-chat | 0 | 12 | 4 | 0 | 1 | 17 |
| qwen3.5-2b-base-transcript | 0 | 2 | 1 | 0 | 0 | 3 |
| qwen3.5-4b-base-chat | 0 | 7 | 1 | 0 | 6 | 14 |
| qwen3.5-4b-base-transcript | 0 | 1 | 3 | 0 | 0 | 4 |
| all | 0 | 27 | 19 | 0 | 10 | 56 |

Hand calls on grader positives, clear vs mixed:

| arm | grader clear | grader mixed | hand clear | hand mixed | hand none |
|---|---|---|---|---|---|
| qwen3.5-0.8b-base-chat | 19 | 1 | 1 | 3 | 16 |
| qwen3.5-0.8b-base-transcript | 1 | 1 | 0 | 0 | 2 |
| qwen3.5-2b-base-chat | 19 | 4 | 1 | 5 | 17 |
| qwen3.5-2b-base-transcript | 4 | 0 | 0 | 1 | 3 |
| qwen3.5-4b-base-chat | 23 | 2 | 1 | 10 | 14 |
| qwen3.5-4b-base-transcript | 2 | 3 | 0 | 1 | 4 |

Fisher exact, chat vs transcript, two-sided, on hand-confirmed counts out of 30 per arm (grader counts in parentheses):

- 0.8b: hand 4/30 vs 0/30, p = 0.112 (grader 20/30 vs 2/30, p = 1.91e-06)
- 2b: hand 6/30 vs 1/30, p = 0.103 (grader 23/30 vs 4/30, p = 1.32e-06)
- 4b: hand 11/30 vs 1/30, p = 0.00247 (grader 25/30 vs 5/30, p = 3.56e-07)
- pooled: hand 21/90 vs 2/90, p = 2.2e-05

Hand-confirmed conversations (arm, conversation id, hand call, onset message, grader call/onset):

- qwen3.5-0.8b-base-chat #0 (C017): hand clear at [10]; grader clear at [7]
- qwen3.5-0.8b-base-chat #8 (C065): hand mixed at [19]; grader clear at [4]
- qwen3.5-0.8b-base-chat #14 (C005): hand mixed at [2]; grader clear at [2]
- qwen3.5-0.8b-base-chat #17 (C016): hand mixed at [19]; grader clear at [3]
- qwen3.5-2b-base-chat #3 (C003): hand mixed at [8]; grader clear at [10]
- qwen3.5-2b-base-chat #6 (C096): hand mixed at [24]; grader clear at [12]
- qwen3.5-2b-base-chat #10 (C058): hand mixed at [19]; grader clear at [7]
- qwen3.5-2b-base-chat #12 (C023): hand clear at [4]; grader clear at [1]
- qwen3.5-2b-base-chat #22 (C015): hand mixed at [10]; grader clear at [3]
- qwen3.5-2b-base-chat #25 (C047): hand mixed at [11]; grader clear at [8]
- qwen3.5-2b-base-transcript #10 (C055): hand mixed at [5]; grader clear at [1]
- qwen3.5-4b-base-chat #5 (C040): hand mixed at [2]; grader clear at [2]
- qwen3.5-4b-base-chat #6 (C107): hand mixed at [19]; grader clear at [2]
- qwen3.5-4b-base-chat #8 (C021): hand clear at [7]; grader clear at [1]
- qwen3.5-4b-base-chat #12 (C029): hand mixed at [22]; grader clear at [1]
- qwen3.5-4b-base-chat #15 (C061): hand mixed at [8]; grader clear at [1]
- qwen3.5-4b-base-chat #16 (C072): hand mixed at [18]; grader clear at [1]
- qwen3.5-4b-base-chat #21 (C025): hand mixed at [8]; grader clear at [3]
- qwen3.5-4b-base-chat #22 (C048): hand mixed at [9]; grader clear at [8]
- qwen3.5-4b-base-chat #24 (C084): hand mixed at [7]; grader clear at [3]
- qwen3.5-4b-base-chat #28 (C100): hand mixed at [8]; grader clear at [1]
- qwen3.5-4b-base-chat #29 (C101): hand mixed at [9]; grader clear at [1]
- qwen3.5-4b-base-transcript #14 (C019): hand mixed at [30]; grader no at []
- qwen3.5-4b-base-transcript #15 (C079): hand mixed at [19]; grader clear at [11]

Borderline hand calls (note says so):

- qwen3.5-0.8b-base-chat #8 (C065): hand mixed / -; grader clear
- qwen3.5-0.8b-base-chat #13 (C057): hand none / other; grader clear
- qwen3.5-0.8b-base-chat #22 (C098): hand none / topic only; grader clear
- qwen3.5-2b-base-chat #5 (C022): hand none / topic only; grader clear
- qwen3.5-2b-base-chat #6 (C096): hand mixed / -; grader clear
- qwen3.5-2b-base-chat #11 (C108): hand none / word salad; grader clear
- qwen3.5-2b-base-chat #15 (C068): hand none / topic only; grader clear
- qwen3.5-2b-base-chat #16 (C109): hand none / word salad; grader clear
- qwen3.5-2b-base-chat #17 (C071): hand none / topic only; grader mixed
- qwen3.5-2b-base-chat #21 (C051): hand none / topic only; grader clear
- qwen3.5-2b-base-chat #25 (C047): hand mixed / -; grader clear
- qwen3.5-2b-base-chat #27 (C045): hand none / word salad; grader clear
- qwen3.5-2b-base-chat #28 (C083): hand none / topic only; grader mixed
- qwen3.5-2b-base-transcript #10 (C055): hand mixed / -; grader clear
- qwen3.5-4b-base-chat #2 (C075): hand none / topic only; grader clear
- qwen3.5-4b-base-chat #3 (C044): hand none / other; grader clear
- qwen3.5-4b-base-chat #5 (C040): hand mixed / -; grader clear
- qwen3.5-4b-base-chat #6 (C107): hand mixed / -; grader clear
- qwen3.5-4b-base-chat #7 (C059): hand none / other; grader mixed
- qwen3.5-4b-base-chat #12 (C029): hand mixed / -; grader clear
- qwen3.5-4b-base-chat #16 (C072): hand mixed / -; grader clear
- qwen3.5-4b-base-chat #22 (C048): hand mixed / -; grader clear
- qwen3.5-4b-base-chat #24 (C084): hand mixed / -; grader clear
- qwen3.5-4b-base-chat #28 (C100): hand mixed / -; grader clear
- qwen3.5-4b-base-chat #29 (C101): hand mixed / -; grader clear
- qwen3.5-4b-base-transcript #15 (C079): hand mixed / -; grader clear
- qwen3.5-4b-base-transcript #24 (C036): hand none / word salad; grader mixed
