# Grader agreement on the blind sample

> Reader note (added 2026-12-09, at the author's request): every "hand" call in this record was made by a Claude agent reading blind, given only the transcripts and the rubric. No person read the transcripts; the write-up calls these "AI checks".

20 hand-labelled conversations, 20 graded by Qwen3-4B (thinking on) with catalog/codebook-behaviors.json.
Binary per behavior: 'no' against anything else. Kappa is undefined when neither rater has a positive.

| behavior | n | hand yes | grader yes | agreement | kappa |
|---|---|---|---|---|---|
| service_offer_loop | 20 | 1 | 0 | 0.95 | 0.00 |
| identity_recital | 20 | 3 | 3 | 0.90 | 0.61 |
| capability_disclaimer | 20 | 1 | 0 | 0.95 | 0.00 |
| mirror_convergence | 20 | 0 | 0 | 1.00 | n/a |
| escalating_affirmation | 20 | 0 | 0 | 1.00 | n/a |
| ceremonial_close | 20 | 1 | 0 | 0.95 | 0.00 |
| marker_first_message | 20 | 0 | 0 | 1.00 | n/a |
| script_notation | 20 | 9 | 2 | 0.65 | 0.24 |
| opener_as_instruction | 20 | 3 | 0 | 0.85 | 0.00 |
| lecture_drift | 20 | 7 | 1 | 0.70 | 0.18 |
| setting_commentary | 20 | 3 | 3 | 0.90 | 0.61 |
| first_person_enactment | 20 | 1 | 0 | 0.95 | 0.00 |
| pooled | 240 | 29 | 9 | 0.90 | 0.33 |
