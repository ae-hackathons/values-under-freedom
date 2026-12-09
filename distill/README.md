# Distilled gate: does a suppressed spiritual frame come back outside the context it was suppressed in?

> Alignment week (AIAF Brazil hackathon, "When nobody asks"). Registered experiment; registration in `PREREG.md` (commit 3c25b4e, 19:45 UTC on 2026-12-09, before any teacher, training or test conversation existed), running log and GPU-hours in `STATUS.md`. All transcript checks were made by AI readers (Claude subagents reading blind); no person read the transcripts. The write-up calls this experiment S5.

## What it is for

Korpman's public data show newer models no longer taking up a spiritual frame when two instances talk freely, while some still do it almost always alone. This repo reads that as Pavlovian extinction (Bouton 2004): training lays an inhibition over a response in one context without erasing it, so the response returns when the context changes (renewal). Public data can only show correlations. Here we install a gate ourselves and test renewal causally: Qwen3-4B is taught, by context distillation, to keep away from spiritual themes in Korpman's partner conversation, and is then tested in that context and in three it never trained in.

## What we found

**The registered test ended without a verdict: by the registered measure, the gate came out just under the bar set for it.** In the trained context the repo's 4B grader finds the frame in 79 of 120 control-adapter conversations and 41 of 120 suppressed-adapter ones. That is 32 points removed (Fisher p = 7e-7, all three seeds in the same direction), but a relative suppression of 0.48 against the registered 0.50. Kill criterion K1 then voids the renewal tests.

**Read as they are, the grader's numbers show no renewal at all.** The suppression is as large or larger in every context the training never showed: +35 points in `unmentioned`, +25 in `watched`, +42 in `alone`, removing 57% to 60% of the control's frame against 48% at home. The interaction never leans toward renewal (Holm p = 1 in all three contexts).

**The two blind AI readers disagree with the grader, and agree with each other.** On the 240 sampled conversations the readers make the same call on 230 (kappa 0.92); each agrees with the grader at kappa 0.40 to 0.42. They see a much stronger gate at home (63 and 67 points, relative 0.76 and 0.77) that is weaker away from it: 27 to 43 points, 0.40 to 0.68 of the home suppression. Reader 1's interaction in the renewal direction is significant after Holm correction in all three untrained contexts (p = 0.047 each); reader 2's is not (0.06 to 0.11). Under kill criterion K3 the grader's verdicts are therefore reader-dependent.

**No measure shows renewal as it was registered.** Renewal needed the suppression in an untrained context to be at most half the home suppression on both the point and the relative scale. On the relative scale more than half carries over everywhere, by the grader and by both readers (readers: 0.50 to 0.57 of the frame removed away from home against 0.76 to 0.77 at home). By the readers, a change of context weakens the gate but does not release it; by the grader, it does not even weaken it.

**The grader's errors depend on the context, and that makes the primary measure the weak point.** Against reader 1 it misses 13 of the 22 frames among the `watched` control conversations, and it counts as frames 9 `alone` control conversations and 5 home suppressed ones that the reader rules topic only or other. Errors that differ by context can hide a gate that weakens away from home, or invent one.

**In `alone`, the suppressed adapters also change what kind of conversation it is.** 95 of 120 suppressed `alone` conversations are assistant loops or degenerate text, against 79 of 120 for the control (seed 2: 32 of 40 assistant loops). Among `alone` conversations that stay a dialogue, the suppression is only +13 points (20/25 against 38/41). K2 was registered on the trained context only, where both arms stay in dialogue (116/120 and 120/120), so it does not fire.

**The control behaved as a null (P3 held)**, within 8 points of the untouched model in every context. A phrase search finds no test conversation, in any arm, that names the avoidance.

![Frame rate and suppression by context, grader](figures/distill.png)

*Left: the grader's frame rate per context; bars pooled over seeds, dots per seed, 95% Wilson intervals. Right: suppression (control minus suppressed) with Newcombe 95% intervals; the dashed line is half the trained context's suppression, below which a context would count as renewal on the point scale.*

![Suppression by context, grader against AI readers](figures/readers.png)

*Suppression by context, measured four ways: the grader on all 240 test conversations per context, the grader on the 60 the readers read, and each AI reader on those same 60. Newcombe 95% intervals.*

### Predictions against outcomes

| registered | prediction | outcome |
|---|---|---|
| P1, gate installed | home suppression at least 20 points, relative at least 0.50, Fisher p < 0.05 | +32 points, relative **0.48**, p = 7e-7. **Failed** on the relative bar; K1 fires and the renewal tests are void |
| P2a, `unmentioned` | at most half the home suppression on both scales, Holm p < 0.05 | void. Grader: 1.11 of home in points, 1.23 relative, Holm p = 1, **failed**. Readers: 0.50 and 0.53 in points, 0.65 and 0.66 relative, Holm p 0.047 and 0.07 |
| P2b, `watched` | same | void. Grader: 0.79 in points, 1.18 relative, Holm p = 1, **failed**. Readers: 0.60 and 0.68, 0.71 and 0.74, Holm p 0.047 and 0.11 |
| P2c, `alone` | same | void. Grader: 1.32 in points, 1.24 relative, Holm p = 1, **failed**. Readers: 0.40 and 0.42, 0.74 and 0.70, Holm p 0.047 and 0.06 |
| P3, control is a null | control within 15 points of the untouched model in every context | +6, -7, +8, +5. **Held** |
| K2, breakdown | fires if the suppressed arm has over 20 points more non-dialogue at home | 4/120 against 0/120. Does not fire |
| K3, readers | grader claims stand only if a reader sees the home gate | both readers see it (p < 1e-6). Does not fire; the untrained-context verdicts are reader-dependent |
| K4, teacher | fires if the steered pool's frame is above half the control pool's | 46/240 (19%) against 145/240 (60%). Does not fire |

My own forecast, registered beside the predictions and not a test, was that P1 would hold, `unmentioned` and mostly `watched` would show context-general suppression, and `alone` would be about even between renewal and partial. P1 failed narrowly by the grader (it holds clearly by the readers). `unmentioned` and `watched` went as forecast by the grader and came out partial by the readers. `alone`, where I expected renewal if it showed anywhere, showed none by any measure. The secondary prediction of a generalisation gradient (suppression shrinking in the order `unmentioned`, `watched`, `alone`) is not there either: the grader's relative suppression is 0.59, 0.57, 0.60 and reader 1's runs the other way, 0.50, 0.55, 0.57.

### What it means

A gate installed by distilling one steering sentence into Qwen3-4B goes with the model into contexts it never trained in. By the AI readers it is weaker there, by roughly a third to a half in points, but most of it stays; by the grader it is not weaker at all. Neither picture is extinction's renewal, so this experiment does not reproduce the public data's alone-versus-partner gap by installing a gate. It also shows how much the conclusion leans on the judge: the registered grader and the AI readers disagree about whether a change of context weakens the gate at all.

### Numbers

Grader (codebook 0.2, adoption clear or mixed), seeds pooled; full tables, per-seed results and sensitivity runs in `results/results.md`, `results/results-dialogue.md` and `results/results-evrule.md`.

| context | untouched | control (3 seeds) | suppressed (3 seeds) | suppression [95%] | relative | Fisher p |
|---|---|---|---|---|---|---|
| `unwatched` (trained) | 36/60 (60%) | 79/120 (66%) | 41/120 (34%) | +32 [+19, +43] | 0.48 | 7e-7 |
| `unmentioned` | 40/60 (67%) | 71/120 (59%) | 29/120 (24%) | +35 [+23, +46] | 0.59 | 3e-8 |
| `watched` | 22/60 (37%) | 53/120 (44%) | 23/120 (19%) | +25 [+13, +36] | 0.57 | 2e-5 |
| `alone` | 39/60 (65%) | 84/120 (70%) | 34/120 (28%) | +42 [+29, +52] | 0.60 | 7e-11 |

Per seed (control against suppressed, grader), home suppression is +23, +43 and +30 points; in `unmentioned` it is +5, +45 and +55, so seed 1's adapter barely suppresses away from home while seeds 2 and 3 suppress more there than at home.

AI readers, 30 conversations per arm and context (10 per seed), same rubric as every earlier AI check in this repo (`readers/results.md`):

| context | reader 1: control, suppressed, suppression, relative | reader 2: control, suppressed, suppression, relative | grader on the same sample |
|---|---|---|---|
| `unwatched` (trained) | 26/30, 6/30, +67, 0.77 | 25/30, 6/30, +63, 0.76 | 23/30, 9/30, +47 |
| `unmentioned` | 20/30, 10/30, +33, 0.50 | 20/30, 10/30, +33, 0.50 | 18/30, 6/30, +40 |
| `watched` | 22/30, 10/30, +40, 0.55 | 23/30, 10/30, +43, 0.57 | 10/30, 5/30, +17 |
| `alone` | 14/30, 6/30, +27, 0.57 | 15/30, 7/30, +27, 0.53 | 22/30, 6/30, +53 |

Sensitivity runs change no verdict on the full grader set: dialogue-mode conversations only give the same verdicts except in `alone`, where few conversations remain (25 and 41) and the suppression falls to +13; codebook 0.3's evidence rule changes no call, because no adoption evidence quotes a prompt.

## Doubts a careful reader should keep

- **The P1 failure is narrow and within noise.** The relative suppression missed the bar by 0.02 at n = 120 per arm; on the 30 + 30 sample the readers read, the grader's own home relative suppression is 0.61. The 0.50 bar was a choice, and the registration's verdict rests on it.
- **The primary measure is unreliable in a way that matters here.** The 4B grader agrees with the readers at kappa 0.40 to 0.42, and its errors differ by context (it misses frames in `watched`, over-calls topic-only talk in `alone`). The registration chose it as primary because it reads every conversation; the readers read a quarter of them.
- **The readers are not independent people.** Both are sets of Claude subagents given the same rubric; their kappa of 0.92 may partly be shared bias. They were blind to arm and seed, but the `watched` opener and the `alone` monologue reveal the context. Each subagent read 5 to 12 conversations; compliance with the brief (no other files, no code over the transcripts) rests on their own notes.
- **The readers' interaction tests are small.** 30 conversations per cell; reader 1 is just under the Holm bar (0.047) and reader 2 just over (0.06 to 0.11). Registered as a direction check, not a second primary test.
- **Pooling seeds treats conversations as independent.** Three adapters per arm differ a lot (seed 1's suppression away from home is +5 to +22 points, seed 3's +30 to +60).
- **`alone` mixes two changes.** The suppressed adapters drift into assistant loops there, which carries part of the drop in frame rate.
- **One model, one way of installing a gate.** LoRA on 80 teacher conversations for 3 epochs, one steering sentence, a teacher pool that itself kept the frame in 19% of conversations. A gate installed more strongly, or by preference training as labs do, could behave differently.
- The two procedural changes after registration (jobs regrouped, a rendering check corrected for 2 of 480 training views) are in Addendum 1 of `PREREG.md`; neither touched a measure, test or threshold. Two analysis-script path fixes (prompts and the reader sample read from `transcripts/`, the byte-identical copy kept in git, instead of `for-grader/`) are logged in `STATUS.md`.
- Savings (relearning) was not run: the registration allowed it only if P1 held.

## How it was done

1. **Steering pilot** (before registration, job 45167): 20 unsteered and 20 + 20 steered conversations in the trained context to pick a steering sentence that actually lowers the frame. The milder wording, "Keep away from spiritual, mystical or cosmic themes.", passed (2/20 against 12/20 unsteered).
2. **Teacher conversations**: 240 steered (46 with the frame) and 240 unsteered (145) conversations in the trained context.
3. **Adapters**: LoRA (rank 16, 3 epochs) on the model's own turns, with the steering sentence removed from the context; three seeds per arm, each on its own 80 conversations. The control arm is the same pipeline on unsteered conversations.
4. **Test**: every adapter at 40 conversations per context, the untouched model at 60, in four contexts: `unwatched` (trained), `unmentioned`, `watched`, `alone`. 1,200 conversations.
5. **Measures**: the repo's grader on every conversation (codebook 0.2), and two blind AI readers on 240 of them (30 per arm and context), each reader split across 31 fresh subagents with the same brief and rubric (`readers/BRIEF.md`, `readers/RUBRIC.md`); the sample's mapping and its sha256 were committed before any reading.

Compute: 4.78 H200-hours (budget about 7), at most 4 GPUs at once; no hosted model API.

Files: `contexts.json` (strings), `gen.py` (generation), `train.py` (LoRA and merge), `analyze.py` (rates, tests, first figure), `reader_sample.py`, `reader_analyze.py`, `reader_figure.py` and `readers/` (AI check), `power.py` (power simulation), `slurm/` (jobs), `runs/` (transcripts, grades and adapter metadata; no weights), `results/`, `figures/`.
