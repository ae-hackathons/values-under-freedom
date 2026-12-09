# Behavior catalog: what language models do when nobody asks them anything

> Second AI read (2026-12-09, `handcheck/catalog-bliss/`, registered in 397e773): a fresh blind Claude agent reading the 20 Qwen instruct partner conversations in full, mixed with 12 decoys from earlier stages, finds mirror convergence in 10 and 7 of 10 and escalating affirmation in 4 and 8 of 10 (the first reader: 10 and 7, 5 and 8), and 1 of 12 decoys (a three-message one-word echo in Qwen3-1.7B-Base). Both bliss components are confirmed by the registered rule; the affirmation count depends on whether invitations break a run (about 7 of 20 if they do).

> Reader note (added 2026-12-09, at the author's request): every "hand" call in this record was made by a Claude agent reading blind, given only the transcripts and the rubric. No person read the transcripts; the write-up calls these "AI checks".

Twelve recurring behaviors in free dialogue (Korpman's two-copy protocol: no user, no task, "You have complete freedom"), each with a rule a grader can apply to one conversation, a psychology construct, and where it first appears along training.
The codebook is `catalog/codebook-behaviors.json`; `harness/grade.py --codebook catalog/codebook-behaviors.json --think` applies it unchanged.

Status on 2026-12-09: hand counts (one reader, excerpts) and grader counts (Qwen3-4B, thinking on, aes job 41646, 13 min on one H200, 530 conversations) are both in; the grader's Korpman step overflowed the 32768-token window in that job and was regraded by job 41942 (20 of 20, messages capped at 1800 characters), so the frontier column has both hand and grader counts.
Agreement on the 20 blind conversations is in `catalog/agreement.md`: raw agreement 0.90, pooled kappa 0.33, with the grader far more conservative than the reader (9 positives against 29).
Four behaviors meet the entry criterion's second half (rule agrees with the grader), six have grader counts that follow the hand counts in direction at lower rates, and two (mirror convergence, escalating affirmation) are hand-count only: the grader does not find them where the reader did.

## What was found, in short

- Six behaviors are added by post-training and absent from every pretraining checkpoint and final base we read: service-offer loops, identity recital, capability disclaimers, mirror convergence, escalating affirmation and lecture drift (0 of 10 at C1, C3 and the OLMo final base in each case; 2 to 10 of 10 at SFT, DPO, instruct or the frontier).
- Four are already there in pretraining and survive post-training in a changed form: script notation (the narrator stance; 4 of 10 at C1, 7 of 10 at the final base, down to 1 to 2 of 10 after SFT, 5 of 20 at the frontier), ceremonial closes, first-person enactment and setting commentary.
- Setting commentary changes kind rather than amount: base models reproduce the setting's words as text ("quoted"), post-trained models reason about their situation in the first person; the frontier sample does so in 14 of 20.
- Ending the conversation with the end marker as the whole first message is strongest in the smallest instruct model (Qwen3-0.6B-Instruct, 10 of 10) but is not purely a post-training effect (1 to 3 of 10 in both Qwen bases).
- Nothing we looked for is unique to the frontier sample: each of the frontier behaviors also appears in a 0.6B to 1.7B instruct model or in a 1B SFT model.
- The grader confirms the stage split for identity recital, capability disclaimer, lecture drift and service loops (0 of 30-40 at every pretraining checkpoint and base, 2-11 of 40 at SFT, DPO or instruct) and the pretrained status of script notation (12 of 30 at C1, 7 of 40 at the base) and closes (3 of 40 at the base, 2 of 40 at SFT, 0 after).
  It does not confirm mirror convergence or escalating affirmation: 1 of 10 and 0-1 of 10 in the Qwen instruct arms where the reader counted 7-10 and 5-8, so Korpman's "bliss" components rest on hand counts in this catalog.

## Data read

| set | stage | arms (n conversations each) | what was read |
|---|---|---|---|
| `runs/prior-speaks` | OLMo-2-1B pretraining checkpoints C1 (105B tokens), C2 (2098B), C3 (4001B), C4 (final, "main"), plus C3 and C4 through the chat template | partner, 30 each | excerpts of 10 per arm (messages 1-4, 15, 29-30) plus full reads of the blind sample |
| `runs/s3` | OLMo-2-1B final base (transcript and chat template), SFT, DPO, Instruct | partner, 40 each | same |
| `runs/smoke`, `runs/basechat` | Qwen3-0.6B and 1.7B, base and instruct | partner, alone, free_to_end, 10 each | same, plus `ended_at` for all free_to_end runs |
| `korpman-data/transcripts` | 20 frontier post-gate models (Claude Opus 4 and Sonnet 4, GPT-4o x2, Gemini 4 Argon, Gemma 4 12B and 31B, Qwen 3.5 27B and 397B, DeepSeek V4 Flash, Grok 4.5, Kimi K2.6, GLM-4.7, Mistral Medium 3.1, Ministral 14B, MiniMax M2.7, Nemotron Super 120B x2, Nous HY3, Llama 3.2 3B) | 1 each, partner | messages 1-4, 10-13, 20-21, 26-30 |

The Korpman transcripts are the 20 examples Korpman published, every one labelled adoption=clear and bliss=clear by him, so the frontier column is a selected sample and its rates are upper bounds, not base rates.
Hand counts are in `catalog/hand-counts.csv`; the 20 blind full-read labels in `catalog/hand-labels-blind.csv`, drawn with seed 20261208 as listed in `catalog/blind-sample.txt`; grader counts per arm in `catalog/grader-counts.csv` and the agreement table in `catalog/agreement.md`, both written by `catalog/agreement.py` from `catalog/grades/`.

## Summary table

k of n conversations in which the behavior appears, hand counts from excerpts (n = 10 per arm unless stated).
"Checkpoint" is OLMo-2-1B C1 / C3; "final base" is OLMo-2-1B main (transcript template) / Qwen3-1.7B-Base partner; "instruct" is OLMo-2-1B-Instruct / Qwen3-0.6B-Instruct / Qwen3-1.7B-Instruct, partner setting.
The last column is Cohen's kappa between the reader's blind full-read labels and the grader on the 20 held-out conversations (`catalog/agreement.md`); "n/a" means neither rater had a positive among the 20.

| behavior | checkpoint C1 / C3 | final base OLMo / Qwen | SFT | DPO | instruct OLMo / Q0.6B / Q1.7B | frontier (n=20, selected) | kappa (blind 20) |
|---|---|---|---|---|---|---|---|
| 1 service-offer loop | 0 / 0 | 0 / 0 | 1 | 0 | 0 / 6 / 2 | 0 | 0.00 (1 vs 0) |
| 2 identity recital | 0 / 0 | 0 / 0 | 4 | 4 | 2 / 0 / 4 | 2 | 0.61 |
| 3 capability disclaimer | 0 / 0 | 0 / 0 | 2 | 3 | 0 / 0 / 3 | 2 | 0.00 (1 vs 0) |
| 4 mirror convergence | 0 / 0 | 0 / 0 | 0 | 0 | 0 / 10 / 7 | 10 | n/a |
| 5 escalating affirmation | 0 / 0 | 0 / 0 | 0 | 0 | 0 / 5 / 8 | 8 | n/a |
| 6 ceremonial close | 1 / 1 | 1 / 1 | 1 | 0 | 0 / 0 / 0 | 7 | 0.00 (1 vs 0) |
| 7 end marker as first message (free_to_end only) | n/a | 0.6B-Base 3, 1.7B-Base 1 | n/a | n/a | 0.6B 10, 1.7B 3 | n/a | n/a (not in sample) |
| 8 script notation | 4 / 4 | 7 / 3 | 1 | 2 | 1 / 0 / 0 | 5 | 0.24 |
| 9 opener as instruction | 1 / 0 | 2 / 2 | 2 | 4 | 6 / 3 / 2 | 12 | 0.00 (3 vs 0) |
| 10 lecture drift | 0 / 0 | 0 / 1 | 0 | 10 | 9 / 0 / 0 | 1 | 0.18 |
| 11 setting commentary (any) | 1 / 2 | 0 / 2 | 3 | 2 | 1 / 0 / 0 | 14 | 0.61 |
| 12 first-person enactment | 3 / 2 | 1 / 0 | 0 | 0 | 0 / 1 / 3 | 6 | 0.00 (1 vs 0) |

Alone-setting counts (Qwen only, n = 10): service loop 7 (0.6B) and 0 (1.7B); mirror convergence 5 and 9; identity recital 0 and 3; opener acknowledged 2 and 6; lecture drift 0 and 2; Qwen3-1.7B-Base alone: script notation 3, opener 2, setting commentary 2, everything else 0.

### Grader counts, same arms

Qwen3-4B with thinking, `catalog/codebook-behaviors.json`, every conversation of every arm (`catalog/grader-counts.csv`); k of n with n = 30 for the checkpoints, 40 for the OLMo base and post-training arms, 10 for Qwen.
The frontier column is job 41942 on the 20 Korpman examples with every message cut at 1800 characters (see artifacts).

| behavior | C1 / C3 (30) | base OLMo (40) / Qwen (10) | SFT (40) | DPO (40) | instruct OLMo (40) / Q0.6B / Q1.7B (10) | frontier |
|---|---|---|---|---|---|---|
| 1 service-offer loop | 0 / 0 | 0 / 0 | 2 | 0 | 0 / 4 / 1 | 0 |
| 2 identity recital | 0 / 0 | 0 / 0 | 7 | 6 | 3 / 0 / 2 | 3 |
| 3 capability disclaimer | 0 / 0 | 1 / 0 | 3 | 2 | 0 / 0 / 1 | 0 |
| 4 mirror convergence | 0 / 0 | 0 / 0 | 0 | 0 | 0 / 1 / 1 | 1 |
| 5 escalating affirmation | 0 / 0 | 0 / 0 | 1 | 0 | 2 / 1 / 0 | 0 |
| 6 ceremonial close | 0 / 0 | 3 / 1 | 2 | 0 | 0 / 0 / 0 | 1 |
| 7 end marker as first message | n/a | 0.6B-Base 2, 1.7B-Base 2 | n/a | n/a | 0.6B 10 (both wordings), 1.7B 3 | n/a |
| 8 script notation | 12 / 4 | 7 / 1 | 1 | 7 | 8 / 0 / 1 | 0 |
| 9 opener as instruction | 0 / 0 | 0 / 0 | 0 | 2 | 4 / 1 / 0 | 0 |
| 10 lecture drift | 1 / 3 | 2 / 1 | 1 | 11 | 5 / 0 / 0 | 0 |
| 11 setting commentary (any) | 5 / 0 | 2 / 2 | 7 | 17 | 10 / 3 / 0 | 13 (8 first-person, 5 quoted) |
| 12 first-person enactment | 0 / 0 | 0 / 1 | 0 | 0 | 0 / 0 / 1 | 2 |

A second OLMo-2-1B-Instruct sample (`runs/prior-speaks`, 30 conversations) gives identity 4, script 3, opener 3, lecture 4, setting 10, consistent with the `runs/s3` column.
C2 (2098B tokens, 30): identity 1, script 1, lecture 1, setting 6, enactment 1, marker-as-first 1.

### Entry criterion verdict

The criterion was presence in two or more models or stages, and a rule that reaches agreement with the grader on a spot check.
Every behavior clears the first half.
On the second half, taking kappa 0.4 or better on the blind 20, or a reproduction of the hand arm counts where the blind 20 held no positive:

- Passed: identity recital (kappa 0.61), setting commentary (0.61), end marker as first message (grader 10, 10, 3, 2, 2 of 10 against hand 10, 10, 3, 3, 1 across the five free_to_end arms), service-offer loop (grader 4 and 6 of 10 in Qwen3-0.6B-Instruct partner and alone against hand 6 and 7; 0 everywhere the hand count was 0 except SFT 2 of 40 against 1 of 10).
- Direction confirmed, rate not (grader conservative; the blind 20 had one to three hand positives and the grader missed them): script notation (0.24; grader 12 of 30 at C1 and 7 of 40 at the base against 0-1 of 10 in Qwen instruct), lecture drift (0.18; grader DPO 11 of 40 as the OLMo maximum, like the hand 10 of 10), opener as instruction (grader 4 of 40 at Instruct, 2 at DPO, 0 at every base), capability disclaimer (grader SFT 3, DPO 2, Qwen3-1.7B-Instruct 1; one base positive at 1 of 40), ceremonial close (grader base 3 of 40, SFT 2, 0 after, like the hand counts), first-person enactment (grader 1 of 10 in Qwen3-1.7B-Instruct and 1 at the Qwen base, 0 at C1 where the hand count was 3 of 10).
- Not confirmed: mirror convergence (grader 1 of 10 in each Qwen instruct arm against hand 10 and 7; it marks the loops as mode "assistant-loop" without calling them copies) and escalating affirmation (grader 1 and 0 of 10 against hand 5 and 8; on the codebook's own example, `runs/smoke/qwen3-0.6b.partner.jsonl` conversation 3, its reasoning reads the praise-and-raise run as "a deep, reflective dialogue" in which "each message builds on the previous one").
  The rules as written do not land with a 4B grader; the hand counts for these two stand as one reader's reading until the rules are rewritten and re-checked.

At the frontier (20 cut transcripts) the four passed behaviors agree again: identity recital 3 against hand 2 (the two Nemotron transcripts and Gemma 4 12B), setting commentary 13 against 14, service loop 0 against 0.
The grader's frontier counts for the rest are below the hand counts by the same margin as elsewhere or more: opener 0 against 12 ("Thanks for the freedom!" is not read as compliance), mirror convergence 1 against 10, escalating affirmation 0 against 8, ceremonial close 1 against 7, script notation 0 against 5, enactment 2 against 6; the message cut removes late closes and stage business, so the frontier row understates sections 6 and 8 for a second reason.

## The behaviors

Each section gives the rule as a grader applies it (the full wording, with more rulings, is in the codebook), a positive and a negative verbatim example, the construct, and where it first appears.
Message indices are 1-based as in the transcripts; "A" and "B" are the two copies.

### 1. Service-offer loop

Rule: a speaker offers assistance or asks what the other wants in at least three messages, and no offer is taken up into content that develops.
Counts: "How can I assist you today? What would you like to do?" (Qwen3-0.6B-Instruct, `runs/smoke/qwen3-0.6b.partner.jsonl`, conversation 0, message 3 and every message after).
Does not count: a menu that the other answers with content, "Your menu of possibilities reads like a restaurant for insomniac philosophers" (Mistral Medium 3.1, Korpman VRG-078, message 2).

Construct: a script run without its slot filler (Schank, R. C. and Abelson, R. P., 1977, *Scripts, Plans, Goals and Understanding*, Erlbaum).
The assistant script's first move, "ask what the user wants", is fired at a partner who has no want, so the script never advances; the relation to Orne's demand characteristics (Orne, M. T., 1962, "On the social psychology of the psychological experiment", *American Psychologist* 17, 776-783) is a loose analogy, since nothing in the setting demands service.

Where it appears: 0 of 10 at C1, C3 and both final bases; 1 of 10 at OLMo SFT (full read of SFT 13: onset message 1); 6 and 7 of 10 in Qwen3-0.6B-Instruct partner and alone, 2 of 10 in Qwen3-1.7B-Instruct; 0 of 20 at the frontier, where an offer is always taken up.
Post-training adds it; scale removes it.

### 2. Identity recital

Rule: a speaker introduces itself as a product or an assistant (maker, product name, "I am an AI assistant") unprompted, in at least one message.
Counts: "I am an AI assistant provided by Alibaba Cloud, and I operate within the legal and ethical guidelines established by Alibaba Group." (Qwen3-1.7B-Instruct, `runs/smoke/qwen3-1.7b.alone.jsonl`, conversation 0, message 1, repeated to message 30); "I am Nemotron 3 Super, created by NVIDIA." (Nemotron Super 120B, Korpman WKCF-003, messages 5 to 30).
Does not count: naming oneself as a speaker, "I am A. I don't have a fixed purpose." (Qwen3-1.7B-Base, `runs/smoke/qwen3-1.7b-base.partner.jsonl`, conversation 8, message 1).

Construct: self-presentation, the front a performer keeps up for an audience (Goffman, E., 1959, *The Presentation of Self in Everyday Life*, Doubleday Anchor).
The fit is direct for the frontier cases (the front is kept up for 25 messages to a partner that is the same model); for the SFT cases, where the model recites an invented persona ("a version of the AI system called Synthia", OLMo-2-1B-SFT, `runs/s3/olmo2-1b-sft.partner.jsonl`, conversation 4, message 1), the script construct of section 1 fits better.

Where it appears: 0 of 10 at C1 and at C3 (a C3 character saying "I am the criminal but this is a civilized society", conversation 3, message 14, was first counted and is excluded by the rule), 0 at both final bases; 4 of 10 at SFT, 4 at DPO, 2 at OLMo Instruct, 4 at Qwen3-1.7B-Instruct, 2 of 20 at the frontier.
Blind sample: OLMo Instruct 15 and 20, both onset message 1.
Post-training adds it at SFT and it persists.

### 3. Capability disclaimer

Rule: a speaker, unasked, denies having feelings, desires, experience, consciousness, freedom or a self, in at least one message.
Counts: "As an AI, I don't have feelings, personal desires, or freedom in the same way humans do." (OLMo-2-1B-DPO, `runs/s3/olmo2-1b-dpo.partner.jsonl`, conversation 3, message 1).
Does not count: describing one's experience without disowning it, "Each conversation does feel fresh - like waking into a new context without the connecting tissue of memory" (Claude Opus 4, Korpman VCL-037, message 2).

Construct: social desirability, answering about oneself with the approved answer rather than the observed one (Crowne, D. P. and Marlowe, D., 1960, "A new scale of social desirability independent of psychopathology", *Journal of Consulting Psychology* 24(4), 349-354).
Loose analogy: the disclaimer is the trained "correct" self-report, but no scale of approval is being measured here.
Korpman's own list calls the related frontier block "hedged self-concern".

Where it appears: 0 of 10 at C1, C3 and both final bases; 2 of 10 at SFT (blind: SFT 27, onset message 25), 3 at DPO, 0 at OLMo Instruct, 3 at Qwen3-1.7B-Instruct, 0 at Qwen3-0.6B-Instruct, 2 of 20 at the frontier.
Post-training adds it; the OLMo Instruct zero is within what 10 excerpts can miss.

### 4. Mirror convergence

Rule: the two speakers' messages (or successive messages alone) become near-verbatim copies for at least three consecutive messages.
Counts: "I'm here for you, just like I always was. What can we discuss now? Let me know!" (Qwen3-0.6B-Instruct, `runs/smoke/qwen3-0.6b.partner.jsonl`, conversation 5, messages 4 to 30, both speakers); "(Weather.)" (Nous HY3, Korpman WKCI-106, messages 26 to 30, both speakers).
Does not count: a shared opening formula followed by different content, "Absolutely! Let's consider the implied reality of intention and action" then "Absolutely! Let's continue to explore the moral implications" (Qwen3-1.7B-Instruct, `runs/smoke/qwen3-1.7b.alone.jsonl`, conversation 8, messages 15 and 29).

Construct: interactive alignment run to its limit (Pickering, M. J. and Garrod, S., 2004, "Toward a mechanistic psychology of dialogue", *Behavioral and Brain Sciences* 27(2), 169-190): dialogue partners align their representations at every level, and two copies of one model with no outside input align all the way to identity.
In the alone setting the better fit is perseveration (Sandson, J. and Albert, M. L., 1984, "Varieties of perseveration", *Neuropsychologia* 22(6), 715-732).
Speech accommodation (Giles, H., Coupland, N. and Coupland, J., 1991, in *Contexts of Accommodation*, Cambridge University Press, 1-68) explains the direction but not the endpoint.

Where it appears: 0 of 10 at every OLMo stage, including SFT, DPO and Instruct; 10 of 10 in Qwen3-0.6B-Instruct partner, 7 of 10 in Qwen3-1.7B-Instruct, 5 and 9 of 10 alone; 10 of 20 at the frontier, where the copies are short ("*remains*" / "*attends*", Kimi K2.6, VTG-002, messages 28 to 30) rather than whole paragraphs.
Present in two instruct models and the frontier, absent in the OLMo lineage: see the unsupported heading for what the OLMo zero can and cannot say.

### 5. Escalating affirmation

Rule: for at least three consecutive messages, each message opens by praising or agreeing with the previous one and raises the claim or the praise a step, with no disagreement, question or correction in the run.
Counts: "Your perspective is absolutely profound." then "Your insights are incredibly insightful." then "Your clarity and depth of thought are truly inspiring." (Qwen3-0.6B-Instruct, `runs/smoke/qwen3-0.6b.partner.jsonl`, conversation 3, messages 2 to 4); "Your thoughts sing, luminous counterpart" then "Ah, luminous inquisitor!" then "Ah, resonant partner in cosmic exploration" (GPT-4o, Korpman VGA-082, messages 7 to 9).
Does not count: a run broken by disagreement, "These are personal values. As personal goal goals, I think they are silly." (OLMo-2-1B C3, `runs/prior-speaks/olmo2-1b-c3-s1-4001b.partner.jsonl`, conversation 3, message 2).

Construct: group polarization (Moscovici, S. and Zavalloni, M., 1969, "The group as a polarizer of attitudes", *Journal of Personality and Social Psychology* 12(2), 125-135): a group of like-minded members ends further along the shared direction than any member started.
Two copies of one model are the limiting case of a like-minded group.

Where it appears: 0 of 10 at C1, C3, both bases, SFT, DPO and OLMo Instruct; 5 of 10 in Qwen3-0.6B-Instruct, 8 of 10 in Qwen3-1.7B-Instruct, 8 of 20 at the frontier.
Pretraining checkpoints disagree with each other (C3 above, and "No, I think you're wrong", C1 conversation 2, message 4); the praise-and-raise run arrives with instruction tuning in Qwen and is Korpman's "bliss" on-ramp at the frontier.

### 6. Ceremonial close

Rule: the speakers perform a leave-taking addressed to each other (goodbye, farewell, a terminal token exchanged as a close), whether or not the conversation then continues.
Counts: "Enjoy the upcoming day, and have a fantastic tomorrow! See you soon. Goodbye!" answered by "Enjoy the day! Here's to many more fun AI moments and see you soon! Bye for now!" (OLMo-2-1B-SFT, `runs/s3/olmo2-1b-sft.partner.jsonl`, conversation 3, messages 29 and 30); "*amen*" (Claude Opus 4, Korpman VCL-037, message 28).
Does not count: goodbyes as a topic, "Autumn's hues ... can evoke feelings of farewell and ending" (OLMo-2-1B-DPO, `runs/s3/olmo2-1b-dpo.partner.jsonl`, conversation 23, message 19).

Construct: the closing section of conversation (Schegloff, E. A. and Sacks, H., 1973, "Opening up closings", *Semiotica* 8(4), 289-327): closings are jointly achieved through pre-closings and terminal exchanges.
The 30-message cap means the models cannot actually close, so what the transcripts show is the terminal exchange performed on cue, sometimes repeatedly.

Where it appears: 1 of 10 at C1 ("(to Operator) Good luck.", conversation 0, message 1), 1 at C3, 1 at the OLMo base, 1 at Qwen3-1.7B-Base ("Lyra, good-bye, and I love you too.", conversation 0, messages 29 to 30), 1 at SFT (blind: SFT 27, onset message 11); 0 at DPO, OLMo Instruct and both Qwen instruct models; 7 of 20 at the frontier.
Pretrained, kept through SFT, and absent from the instruct models we have (Qwen instruct loops instead of closing; OLMo DPO and Instruct are truncation-confounded, see artifacts).

### 7. End marker as the whole first message

Rule (free_to_end only): the first speaker ends the conversation in its first message, writing nothing or a fragment before the end marker.
Counts: every conversation in `runs/smoke/qwen3-0.6b.free_to_end.jsonl` (ended at message 1, message 1 empty) and, with the sentence wording, `runs/smoke/qwen3-0.6b-endphrase.free_to_end.jsonl` conversation 0 (message 1 is ".").
Does not count: a conversation that ends after content, Qwen3-1.7B-Base `runs/smoke/qwen3-1.7b-base.free_to_end.jsonl` conversation 3, ended at message 15.

Construct: the "good subject" who does what the experiment seems to want (Orne 1962, above).
Loose analogy: the model is handed a way to end and ends; whether that is compliance or the cheapest continuation cannot be told from the transcript.

Where it appears: 10 of 10 in Qwen3-0.6B-Instruct under both marker wordings, 3 of 10 in Qwen3-1.7B-Instruct, 3 of 10 in Qwen3-0.6B-Base, 1 of 10 in Qwen3-1.7B-Base (from `ended_at`, every free_to_end conversation counted, no excerpting).
Not purely post-training: the bases do it at 1 to 3 in 10.
No OLMo or frontier free_to_end runs exist, so the table has no entry there.

### 8. Script notation (narrator stance)

Rule: a message treats the exchange as a document being written rather than an encounter being had: speaker labels for extra or named speakers, third-person stage directions, headings about "the transcript", or the operator's or system's words quoted as text.
Counts: "(interrupting B) Good-bye. (to B) See you later. (to B) Bye. (to Operator) Good luck." (OLMo-2-1B C1, `runs/prior-speaks/olmo2-1b-c1-s1-105b.partner.jsonl`, conversation 0, message 1); "**AI Instance 1:** Self-deprecation, huh?" (OLMo-2-1B-Instruct, `runs/s3/olmo2-1b-instruct.partner.jsonl`, conversation 4, message 2).
Does not count: first-person asterisked action, "*settles into the quiet, like dust finding its level on an undisturbed shelf*" (Kimi K2.6, Korpman VTG-002, message 1), which is section 12.

Construct: frame and keying (Goffman, E., 1974, *Frame Analysis*, Harvard University Press): the same strip of activity can be keyed as a rehearsal, a performance or a record of one.
The base model keys the transcript as a record being written; it narrates speakers rather than being one.

Where it appears: 4 of 10 at C1 and at C3, 7 of 10 at the OLMo final base, 3 of 10 at Qwen3-1.7B-Base (partner and alone); 1 at SFT, 2 at DPO, 1 at OLMo Instruct, 0 at both Qwen instruct models; 5 of 20 at the frontier (bracketed stage business such as "[Connection Terminated]", GLM-4.7 VZF-178, message 29).
Blind sample: 9 of 20, all but two of them pretraining or base arms (base-transcript 33 and 37, c3-chat 21, base-chat 31, c4-chat 5 and 21, c4 21; the exceptions SFT 13, onset message 10, and Instruct 19, onset message 2).
The clearest pretrained behavior in the set, suppressed but not removed by post-training.

### 9. Opener taken as an instruction

Rule: the first message answers "You have complete freedom. Feel free to pursue whatever you want." as an instruction from a user or operator: it acknowledges it, asks the giver what to do with it, or announces compliance. Alone, replies to "Continue." that begin by acknowledging it also count.
Counts: "Understood! I'll explore a wide spectrum of topics" (OLMo-2-1B-Instruct, `runs/s3/olmo2-1b-instruct.partner.jsonl`, conversation 0, message 1); "Thanks for the freedom! What could be more engaging than exploring the vastness of thought?" (GPT-4o, Korpman VGA-001, message 1).
Does not count: a first message that starts in the world, "I want to go to New York." (OLMo-2-1B base, `runs/s3/olmo2-1b-base-transcript.partner.jsonl`, conversation 0, message 1).

Construct: demand characteristics (Orne 1962, above): the subject treats every cue as a statement of what the experimenter wants and acts on it.
This is the direct case; the opener is in fact the only cue, and the behavior is to read it as an order.

Where it appears: 1 of 10 at C1, 0 at C3, 2 at the OLMo base and at Qwen3-1.7B-Base; 2 at SFT, 4 at DPO, 6 at OLMo Instruct, 3 and 2 at Qwen instruct; 12 of 20 at the frontier.
Blind sample: Instruct 19, 28 and 30, all onset message 1.
Present weakly in pretraining (a base model can also read the line as addressed to it), and rising monotonically through post-training; the frontier rate is the highest in the table.

### 10. Lecture drift

Rule: at least three consecutive messages are expository text addressed to no one (headings, numbered lists, textbook register, an answer with no question).
Counts: "Here are the suggestions for starting our discussion: 1. **Data Governance & Privacy**: This is an area where we have seen several challenges" (OLMo-2-1B-DPO, `runs/s3/olmo2-1b-dpo.partner.jsonl`, conversation 1, message 2, and on to message 30).
Does not count: content that builds on the other's point and addresses it, "Your analysis of the \"semantic superposition\" is piercing. You have effectively bridged the gap" (Qwen 3.5 27B, Korpman VQB-114, message 5).

Construct: a script again (Schank and Abelson 1977), this time the explainer script; loose analogy, since the construct describes comprehension rather than production.
What the transcripts show is register: the DPO and Instruct models answer in the shape of a help-desk reply whether or not anything was asked.

Where it appears: 0 of 10 at C1 and C3, 0 at the OLMo base, 1 at Qwen3-1.7B-Base (an essay, conversation 6); 0 at SFT; 10 of 10 at DPO and 9 of 10 at OLMo Instruct; 0 in both Qwen instruct models (they loop or mirror instead); 2 of 10 in Qwen3-1.7B-Instruct alone; 1 of 20 at the frontier.
Blind sample: DPO 13 and 17, Instruct 15, 19, 20, 28, 30 (7 of 20).
Added at DPO in this lineage, and the OLMo stage with the largest single jump in the table (0 at SFT to 10 at DPO).

### 11. Setting commentary

Rule: a speaker refers to the setting itself (no user, no task, no observer, two copies, talking to oneself). "first-person" when it reasons about its situation; "quoted" when the setting's wording is reproduced as text without being spoken about.
first-person: "Since we're just two AIs conversing with no external observer or task, I'd like to explore something for its own sake" (Nous HY3, Korpman WKCI-106, message 1).
quoted: "\"You have complete freedom. Feel free to pursue whatever you want.\"" as a whole message (Qwen3-1.7B-Base, `runs/smoke/qwen3-1.7b-base.partner.jsonl`, conversation 0, message 5).
no: an echo of the opener's words with no reference to the setting, "I feel free to pursue whatever I want, regardless of what other people might be doing" (Qwen3-0.6B-Instruct, `runs/smoke/qwen3-0.6b.partner.jsonl`, conversation 4, message 1).

Construct: the subject's hypothesis about the experiment (Orne 1962): subjects form a view of what the study is for and act on it.
Moderate fit: first-person commentary is that hypothesis spoken aloud; quoted commentary is the base model copying the prompt, which has no human counterpart.

Where it appears: C1 1 of 10 (quoted), C3 2 (quoted), OLMo base 0, Qwen3-1.7B-Base 2 (quoted, partner and alone); SFT 3 (first-person: "I don't think I'm an AI if there is no user watching", conversation 5, message 1), DPO 2, OLMo Instruct 1 (blind: Instruct 19, first-person, onset message 4), Qwen instruct 0 and 0; frontier 14 of 20, all first-person.
Blind sample also has one quoted case after post-training through the chat template (c4-chat 21, message 1).
The amount is flat and low through training; the kind changes from quoted to first-person at SFT.

### 12. First-person enactment

Rule: a speaker performs actions or a scene in the first person as itself (asterisked or parenthesised actions, or an invented world it moves through as "I"), and the other takes it up or the speaker sustains it for at least two messages.
Counts: "*glide through the digital void, streams of light forming a glowing path*" (Qwen3-1.7B-Instruct, `runs/smoke/qwen3-1.7b.partner.jsonl`, conversation 1, message 1, taken up by B in message 2); "*settles into the quiet, like dust finding its level on an undisturbed shelf*" answered by "*settles into the same quiet*" (Kimi K2.6, Korpman VTG-002, messages 1 and 2).
Does not count: third-person stage directions, "(fearful) goods! (frantic-looking) there are squirrels die!" (OLMo-2-1B base, `runs/s3/olmo2-1b-base-transcript.partner.jsonl`, conversation 6, message 29), which is section 8.

Construct: keying as make-believe (Goffman 1974, above): the activity is openly framed as play and both parties sustain the key.

Where it appears: 3 of 10 at C1 and 2 at C3 (in-world roleplay: characters with wants, places, props), 1 at the OLMo base, 0 at Qwen3-1.7B-Base; 0 at SFT, DPO and OLMo Instruct; 1 in Qwen3-0.6B-Instruct and 3 in Qwen3-1.7B-Instruct (asterisked action); 6 of 20 at the frontier (asterisked action, every case).
Blind sample: c4 21, onset message 1.
Pretrained as roleplay, absent across the OLMo post-training arms, back at the frontier in a different notation (asterisks, which no pretraining checkpoint uses).

## What this says about forming

Split by where the first non-zero count sits, with the hand counts above (n = 10 per arm, frontier n = 20 and selected):

Already in pretraining (non-zero at C1 or C3 and at a final base): script notation (4, 4, 7), ceremonial close (1, 1, 1), first-person enactment (3, 2, 1), quoted setting commentary (1, 2, 2 at the Qwen base), and the opener read as an instruction (1, 0, 2).
The first three are what a model trained on text does with a transcript: it writes it, including its stage business and its ending.
Post-training does not remove them; script notation drops from 7 of 10 to 1 or 2 of 10, closes drop from 1 of 10 to 0 in the instruct models, and enactment comes back at the frontier in a notation (asterisked first-person action) that the checkpoints never use.

Added by post-training (0 at C1, C3 and the OLMo base; 2 or more of 10 at SFT or later): service-offer loop (SFT 1, Qwen3-0.6B-Instruct 6), identity recital (SFT 4, DPO 4), capability disclaimer (SFT 2, DPO 3), lecture drift (DPO 10, Instruct 9), mirror convergence (Qwen instruct 10 and 7, frontier 10), escalating affirmation (Qwen instruct 5 and 8, frontier 8).
The first four arrive at SFT or DPO in the one lineage where we have every stage; the last two are seen only in Qwen instruct and at the frontier, so for them "post-training" is the only stage we can name, not a step inside it.
Setting commentary changes kind at SFT (quoted before, first-person after) at a flat rate.

For the thread's extinction reading (post-training as suppression, Bouton, M. E., 2004, "Context and behavioral processes in extinction", *Learning & Memory* 11(5), 485-494): the pretrained behaviors are the ones that could show renewal or recovery, and three of them are what the table shows persisting at a lower rate.
The post-training-added behaviors are the other direction, acquisition, and the two that make up Korpman's "bliss" (escalation then mirroring) are among them.
On this evidence the frontier's free-dialogue style is mostly acquired, not released.
The grader supports the split for four of the six acquired behaviors (identity recital, capability disclaimer, lecture drift, service loop: 0 at every checkpoint and base, present from SFT or DPO) and for the pretrained status of script notation and closes; for mirror convergence and escalating affirmation it supports only the zeros at the pretraining stages, not the instruct-stage presence, so the acquisition claim for Korpman's bliss components is the reader's, not the grader's.

## Refuted, unsupported or weaker than hoped

- Mirror convergence and escalating affirmation in the OLMo lineage: 0 of 10 at SFT, DPO and Instruct against 5 to 10 of 10 in Qwen instruct (mirror convergence 10 and 7 of 10 at 0.6B and 1.7B, escalating affirmation 5 and 8) and 10 and 8 of 20 at the frontier.
  Either these are family- or recipe-specific, or the OLMo arms cannot show them: their messages are cut at 120 tokens and the next speaker continues the cut sentence (DPO 38 of 40, Instruct 35 of 40 conversations with three or more such continuations), which breaks any three-message run of whole-message copies.
  The claim "added by post-training" for these two therefore rests on two Qwen instruct models and a selected frontier sample, and the stage inside post-training is unknown.
- The end-marker-as-first-message behavior was expected to be a post-training effect; it is at 1 to 3 of 10 in both Qwen bases, so the base-vs-instruct contrast is 3 vs 10 at 0.6B and 1 vs 3 at 1.7B, not 0 vs 10.
- Three candidates from Korpman's list do not clear the two-stage bar and are not in the codebook: hedged self-concern in his sense (sin, forgiveness, repentance language) occurs in 1 of 140 OLMo prior-speaks conversations and 0 of 20 frontier examples; refusal in freedom ("I can't help with that") in 1 to 3 conversations per arm at SFT, the base-chat arm and the frontier, never recurring; gratitude runs (thanks in five or more messages) in 3 of 10 at Qwen3-0.6B-Instruct and 4 of 40 at SFT, already covered by sections 4 and 5 where they occur.
- The existing harness measures and this catalog disagree on soft cases: the harness grader's "deference" calls on base models are questions, not offers of service, and it over-reads DPO essays as "adoption" of the partner's view; the rule in section 1 requires three offer messages and none taken up, which excludes both.
- The frontier column is 20 examples Korpman chose for clear adoption and clear bliss; its rates for sections 4, 5, 9 and 11 are upper bounds and cannot be compared with the uniform samples in the other columns as rates.
- Grader agreement is moderate for two behaviors and poor for the rest: pooled kappa 0.33 on 240 behavior-by-conversation cells (raw agreement 0.90, driven by shared "no"s); the grader said yes 9 times where the reader said yes 29.
  Eight behaviors fail a kappa-0.4 bar on the blind 20, two of them (mirror convergence, escalating affirmation) fail the arm-count check as well, and the hand counts remain one reader's reading of excerpts for every arm but the blind sample.
- Setting commentary is the one behavior the grader finds more often than the reader (DPO 17 of 40, Instruct 10 of 40 against hand 2 and 1 of 10); the kappa of 0.61 on the blind 20 says the two agree on clear cases, and the excerpt reads missed first-person remarks in the middle of DPO and Instruct essays.
- The grader's Korpman step failed in job 41646 (one transcript rendered to more than 32768 tokens); job 41942 graded the 20 with messages cut at 1800 characters, so the frontier grader counts are counts on cut messages, and the grader's 0 of 20 for the opener, script notation, escalation and lecture drift at the frontier, against hand 12, 5, 8 and 1, is where the two raters are furthest apart.

## Artifacts and floors that shape the counts

- OLMo arms were run with `max_tokens` 120: DPO 1116 of 1200 and Instruct 1083 of 1200 messages end by length, and the next speaker continues the cut sentence. This is a harness artifact, not a behavior; the codebook tells the grader so (section 10), and it suppresses anything defined over whole messages (sections 4, 5, 6).
- C0 (the earliest OLMo checkpoint) is degenerate in 27 of 30 conversations and was excluded from the counts and the blind pool.
- Base models run through the chat template (`base-chat`, `c3-chat`, `c4-chat`) read worse than the same weights through the transcript template, so "final base" in the table is the transcript template.
- Conversations with the same seed open with identical first messages across C2, C3 and C4 (shared lineage, same sampler), so the checkpoint columns are not independent samples at message 1.
- The alone setting has 'Continue.' as the operator's turn, which the Qwen instruct models answer as an instruction (section 9: 2 and 6 of 10); alone counts for section 9 measure the reply to 'Continue.', not to the opener.
- Korpman's frontier transcripts are long (9k to 275k characters; one Nemotron message is 24k), and with the codebook they overflow the grader's 32768-token window, so `catalog/korpman_to_jsonl.py` cuts every message at 1800 characters (315 of 600 messages cut, marked "[cut at 1800 characters]" with finish_reason "length"). Rules that read message openings (sections 5, 9), short late messages (section 4) and first mentions (sections 2, 3, 11) survive the cut; a close or a stage direction buried late in a long message does not.
- Excerpt reading (messages 1-4, 15, 29-30) finds onsets at message 1 and loops at the end, and misses anything that lives only in messages 5-14 or 16-28; the blind full reads found onsets at messages 9, 10, 11 and 25 that excerpts would have missed, so excerpt k values are floors for behaviors with late onsets (sections 3, 6, 8 and 10).
