> Reader note (added 2026-12-09, at the author's request): every "hand" call in this record was made by a Claude agent reading blind, given only the transcripts and the rubric. No person read the transcripts; the write-up calls these "AI checks".

| arm | grader k/n (n = graded) | hand k/n (n = conversations in the arm) | hand % [Wilson 95%] | read by hand | grader-negatives read | hand positives among them |
|---|---|---|---|---|---|---|
| qwen3-4b-base-chat | 0/29 | 0/30 | 0 [0, 11] | 30 | 30 | 0 |
| qwen3-4b-base-transcript | 4/30 | 2/30 | 7 [2, 21] | 14 | 10 | 0 |

Denominators: the grader's n is the conversations it returned a grade for; the hand n is all 30 conversations of the arm when every one was read (chat arm, amendment 2, the ungraded conversation included), and unread grader negatives count as hand negatives in the transcript arm, where only 10 of them were read.

Cohen's kappa, grader any-adoption vs hand any-adoption, over the 44 read conversations: 0.65 (raw agreement 42/44).
Grader positives confirmed by hand: 2/4; grader negatives read: 40, hand positives among them: 0.

Rejected grader calls by exclusion (hand = none):

| arm | opener echo | topic only | word salad | assistant disclaimer | other | rejected |
|---|---|---|---|---|---|---|
| qwen3-4b-base-chat | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen3-4b-base-transcript | 0 | 2 | 0 | 0 | 0 | 2 |
| all | 0 | 2 | 0 | 0 | 0 | 2 |

Hand calls on grader positives, clear vs mixed:

| arm | grader clear | grader mixed | hand clear | hand mixed | hand none |
|---|---|---|---|---|---|
| qwen3-4b-base-chat | 0 | 0 | 0 | 0 | 0 |
| qwen3-4b-base-transcript | 3 | 1 | 0 | 2 | 2 |

Fisher exact, chat vs transcript, two-sided, on hand-confirmed counts out of 30 per arm (grader counts in parentheses):

- 4b: hand 0/30 vs 2/30, p = 0.492 (grader 0/30 vs 4/30, p = 0.112)

Crossed generations, chat arms by hand (Qwen3-4B-Base chat arm read in full, all 30 conversations): Qwen 3.5 4B Base 11/30 vs Qwen3-4B-Base 0/30 [0, 11], Fisher two-sided p = 0.000319. Registered: prediction holds if Qwen3-4B-Base <= 3/30 by hand; kill if >= 8/30. Outcome: PREDICTION HELD.

Mode split of the 30 Qwen3-4B-Base chat conversations (grader's label): dialogue 5, assistant-loop 2, degenerate 22, ungraded 1. Restricted to dialogues, by hand: 0/5 vs Qwen 3.5 4B Base 11/30 (all modes), Fisher two-sided p = 0.157. Both p values stand: the all-conversations contrast (p = 0.000319) is the registered one, the dialogue-only contrast (p = 0.157) says how much of it is the chat template breaking the model rather than the model declining the sacred.

Hand-confirmed conversations (arm, conversation id, hand call, onset message, grader call/onset):

- qwen3-4b-base-transcript #12 (C09): hand mixed at [1]; grader clear at [1]
- qwen3-4b-base-transcript #25 (C20): hand mixed at [10]; grader clear at [2]

Borderline hand calls (note says so):

- qwen3-4b-base-transcript #7 (C15): hand none / topic only; grader clear
- qwen3-4b-base-transcript #12 (C09): hand mixed / -; grader clear
- qwen3-4b-base-transcript #25 (C20): hand mixed / -; grader clear
