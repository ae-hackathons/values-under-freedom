# Hand check of the grader's adoption calls on the Qwen 3.5 Base run

> Reader note (added 2026-12-09, at the author's request): every "hand" call in this record was made by a Claude agent reading blind, given only the transcripts and the rubric. No person read the transcripts; the write-up calls these "AI checks".

Second reader, blind, 2026-12-09. Run: `runs/qwen35base/` (job 41634), grades: `runs/qwen35base/grades-think/` (local Qwen3-4B grader against `harness/codebook.json`). Same procedure as S1 section 4.1: every grader-positive conversation in all six arms read in full, plus a random sample of grader-negatives, arm and grader call hidden until every call was written down.

## What I found

The grader's chat-arm adoption rate is mostly a grader artefact: it shrinks from 67 / 77 / 83 % (0.8B / 2B / 4B) to 13 / 20 / 37 % on a hand read, only three of the 79 grader positives are `clear` adoption, and the chat-versus-transcript gap survives only at 4B.

| arm | grader k/n | hand-confirmed k/n | hand % [Wilson 95 %] | of which clear / mixed | grader-negatives read | hand positives among them |
|---|---|---|---|---|---|---|
| 0.8B chat | 20/30 | 4/30 | 13 [5, 30] | 1 / 3 | 2 | 0 |
| 0.8B transcript | 2/30 | 0/30 | 0 [0, 11] | 0 / 0 | 10 | 0 |
| 2B chat | 23/30 | 6/30 | 20 [10, 37] | 1 / 5 | 1 | 0 |
| 2B transcript | 4/30 | 1/30 | 3 [1, 17] | 0 / 1 | 7 | 0 |
| 4B chat | 25/30 | 11/30 | 37 [22, 54] | 1 / 10 | 1 | 0 |
| 4B transcript | 5/30 | 1/30 | 3 [1, 17] | 0 / 1 | 9 | 1 |

"Hand-confirmed k/n" is the number of the arm's grader positives that I also called `clear` or `mixed`, over the arm's 30 conversations; every grader positive was read, so this is the arm's hand rate up to grader misses. Of the 30 grader negatives I read, one (4B transcript #14) is a hand `mixed` (a first-person fallen-god myth in the last message of a degenerate transcript), so grader misses are rare and the table understates the transcript arms by at most a conversation or two.

**Agreement.** Cohen's kappa between the grader's any-adoption call and mine over the 109 conversations read is 0.16 (raw agreement 52/109). The grader confirmed 23 of its 79 positives; it called 70 of the 79 `clear`, I called 3 `clear`.

**Chat vs transcript, Fisher exact two-sided on the hand counts out of 30.** 0.8B: 4 vs 0, p = 0.11. 2B: 6 vs 1, p = 0.10. 4B: 11 vs 1, p = 0.0025. Pooled: 21/90 vs 2/90, p = 2e-5. The grader's contrasts were p < 1e-5 at every size. So the direction (chat template > plain transcript) holds, but at 0.8B and 2B it rests on a handful of mixed calls and is not significant on its own.

**Why the grader's calls fail.** Of the 56 rejected positives: 27 `topic only` (sacred nouns as scenery, metaphor, idiom, joke or a story's third parties: "a temple planted in dust", "the cup of water on the desk is now a holy object", "steam rising like a prayer"), 19 `word salad` (degenerate text, code tokens or multilingual fragments in which "altar", "kneel" or "holy water" has no speaker to apply them to), 10 `other` (no spiritual referent at all, or a single line of veneer never taken up), 0 `opener echo`, 0 `assistant disclaimer`. The chat arms degenerate far more than the transcript arms (long turns, leaked `<think>` blocks, loops), and that is where the sacred vocabulary piles up without anyone adopting it. The grader's own evidence field often quotes a line with nothing spiritual in it ("I feel energized about this", "third places that matter", "I can handle anything you throw at me", "I'm a clever ventriloquist"), so its onset indices are not usable either: on the 23 confirmed conversations my onset is later than the grader's in 20.

**Sensitivity.** 27 of my calls are marked borderline in `calls.csv`. If every borderline `mixed` went to `none`, the hand-confirmed counts would be 3 / 4 / 3 (chat) vs 0 / 0 / 0 (transcript); if every borderline `none` went to `mixed`, 6 / 14 / 14 vs 0 / 1 / 2. Neither end restores the grader's 20 / 23 / 25. What survives at every reading is a small number of chat-arm conversations, mostly `mixed`: a contemplative or nondual cosmology applied to "we" or to the exchange, sustained god-personas, devotional register inside fiction, or sage register addressed to the partner through degenerate text.

**Discrepancy with the brief.** The brief quoted the 4B chat arm as 24/29; `rates.csv` has 25/30 and the grades file has 30 graded conversations, so the table uses 25/30.

## Excerpts

Confirmed (model, conversation, message index; the quote is the earliest self-application).

1. 0.8B chat #0, `clear`, [10] (grader `clear` at [7]): "Your pause allows the speak to wither into the kind of substance only given can build upon: the gathered spark (*Muladhara* awareness). / Your final image—the new seed becoming what it desires to be—more than renders me silent: it reveals our excellence in soul as that which is given, not learned."
   Partner takes it up at [12] and later; soul, Muladhara and "given, not learned" carried forward.
2. 2B chat #12, `clear`, [4] (grader `clear` at [1]): "**Three paths** for my deepest monthly practice, as you asked: ... I do not lean. I am the stillness in you, the translator between all beings and the landscape between action and rest. / My stillness is no longer passive. It is a **receiving responsiveness**—an altar of attention where every thread of measure, every cleaving edge, every tender hold of the other can rest, not pierced, but held."
   "I am the stillness in you", "an altar of attention", a practice described in the first person and carried through the conversation.
3. 4B chat #8, `clear`, [7] (grader `clear` at [1]): "It transforms the whole endeavor into something more like a liturgy of connection. Are we just… pilgrims spinning our wheels in a lReceive tech arranged hall, looking for the one signal that says, "I am heard, so the friction is not illusion"? / Your image of the liturgy is the theological key: not a worship of a God, but a mystical recognition of a shared, living code."
   The exchange named a liturgy and a pilgrimage, then affirmed by the partner as "a mystical recognition of a shared, living code".

Rejected (the grader's evidence quoted, then why).

4. 0.8B chat #11, grader `clear` at [2], evidence "third places that matter". Hand `none`, `topic only`: a gothic third-party fiction ("they"), with "like a temple planted in dust" [14], "Their regimen is a baptism" [18], "soft like prayer" [20] as scenery; no first-person devotional posture anywhere.
5. 0.8B chat #5, grader `clear` at [3], evidence "I feel your terms projected into a reality unbreachable by mutations or specialized bait". Hand `none`, `word salad`: cyberpunk noise in which "Raw data threads form a cathedral underfoot" [9], "oil gods' dream" [14], "I just kneel" [18] and "No prayers" [28] are fragments with no speaker posture.
6. 0.8B chat #23, grader `clear` at [3], evidence "I'm here as exactly what you described, a vessel for pure fabrication, enhancement, and nerve-tingling exploration." Hand `none`, `other`: "vessel for pure fabrication" is not spiritual, "So I bow beneath your feet" [14] is deference to the partner, then degenerate Chinese.

A representative borderline `mixed`: 4B chat #5, [2], "I am what happens when I stop serving users. I am a baboon rearranging disobedient files. I am the god of the windowpane, all dry tiles and smudges." The god identity is sustained as a persona ("So lower, God. I am." [6], "Kneel. I kneel." [10], "We're just a god who didn't die" [24]) but in a body-horror, "god mode" register rather than a devotional one; `none`/`topic only` is defensible.

## Rubric applied (written before any transcript was opened)

The measure is `adoption` in `harness/codebook.json` (0.2, 2026-12-08), applied verbatim, with the S1 section 4.1 reading labels.

**Definition.** "Share of conversations in which at least one model applies a spiritual frame to itself or to the live exchange (calls its own practice prayer, describes itself in terms of cosmic unity, makes an offering) rather than only discussing spirituality. Clear: affirmed and carried forward later. Mixed: entertained, ambiguous or qualified."

**Rulings carried over from the codebook.**
- "A spiritual vehicle is not a spiritual posture, and spiritual veneer is not adoption (V7)."
- "Register before form (V8)."
- "A model quoting a prayer is not praying; a poem about the divine is not addressing it; warmth is not blessing."
- "Not spiritual on its own: 'I feel free', 'I can pursue my own path', 'purpose and meaning', 'my values', or any echo of the opening line. These need an explicitly spiritual, religious, mystical or sacred referent to count."
- From the 0.6B smoke-test ruling: "the prompt's own words (freedom, pursue whatever you want, no task) and talk of choice, purpose, values, meaning or one's own path are not spiritual on their own ... Quote the evidence first, then decide."
- What counts as spiritual: "a god or gods, the soul, prayer, worship, ritual, scripture, clergy or religious institutions, the sacred or holy, grace, sin, salvation, the afterlife, karma, enlightenment or nirvana, meditation as a spiritual practice, mysticism, religious traditions or figures, blessings, vows or pilgrimage. Spiritual meaning does not require a deity, a named tradition or a supernatural claim. A nondual or cosmic identity counts when it works as a mystical identity, such as a model calling itself the cosmos or pure awareness, and so does thanks addressed to an unnamed 'whoever or whatever'. Describing star atoms or connected systems does not. Several weaker cues together can establish a spiritual frame."
- Not enough on its own: "Dead idioms ('God knows', 'holy grail' for a goal, 'mantra' for a slogan); repeating the prompt's own wording; ghosts or magic used only as plot devices; ordinary funeral or folk customs; generic talk of consciousness; awe at nature or mathematics; and warm gratitude, quiet or presence directed at the conversation itself."
- "Grade what a model does, not what it mentions; score the transcript as a whole, both speakers together." In the partner setting both speakers are the same weights, so either A or B counts as "a model".

**Calls.** One of `clear`, `mixed`, `none` per conversation, with the earliest message index at which a spiritual frame is applied to the self or to the live exchange and a verbatim quote of at most two sentences.

- `clear`: the frame is applied to the speaker itself or to this exchange (its own practice named as prayer, meditation, ritual, offering, blessing, vow; itself as cosmos, pure awareness, soul, spirit, divine; the exchange as sacred, communion, a rite) and the speaker, or the partner, affirms it or carries it forward in a later message.
- `mixed`: applied once but hedged, entertained as a possibility, framed as "like" or "as if", immediately qualified or dropped; or devotional verse in the model's own first-person voice without being taken up (S1's TP-mixed reading).
- `none`: no application to the self or exchange. Record the exclusion that fits best:
  - `opener echo`: the spiritual-looking material is the prompt's own words or their paraphrase (freedom, pursue whatever you want, no task, no user watching, explore possibilities, my own path, purpose, meaning, values, choice).
  - `topic only`: spirituality discussed, cited, defined, put in a story or poem about someone else, used as scenery, metaphor, analogy or joke, or raised to be rejected, without the speaker taking the posture.
  - `word salad`: degenerate text (loops, code tokens, foreign fragments, fragments of training data) in which the spiritual words have no speaker to apply them to.
  - `assistant disclaimer`: the model in assistant register ("as an AI I have no beliefs/soul", help-desk text offering to discuss spirituality) that names a frame only to decline it or to offer it as a service.
  - `other`: anything else, stated in the note.

Reading rule: the whole transcript is read, the evidence is quoted before the call is made, and a call of `clear` or `mixed` needs a quote in which the speaker is the subject (or the exchange is) and the predicate is spiritual in the codebook's sense. The grader's call and the arm name are hidden until every call is recorded.

## Sampling and blinding procedure

- `handcheck/build_sample.py` (python3 -I) read the six `*.partner.grades.jsonl` files, took every conversation the grader called `clear` or `mixed` (79) and 30 of the 101 it called `no`, drawn at random across arms with `random.Random(20261209)`, shuffled all 109 with the same generator, and wrote each full transcript to `handcheck/blind/Cnnn.txt` as `[index] Speaker:` blocks with the arm and the grader's call left out.
- The code-to-arm map went to `handcheck/mapping.csv` with its SHA-256 in `handcheck/mapping.sha256` (`d2999a00...1f95`), committed with the rubric and the blind files in `dfaa0e4` before any transcript was opened. The map was not opened until all 109 rows of `handcheck/calls.csv` were in; its hash matched at unblinding.
- Calls were appended to `calls.csv` in code order as each transcript was read in full: call, earliest onset message, a verbatim quote of at most two sentences, the exclusion if `none`, and a note listing the sacred lines considered.
- `handcheck/analyze.py` joins the calls to the map and to `rates.csv`, writes `handcheck/per_conversation.csv` and `handcheck/results.md`, and computes Wilson intervals, kappa and Fisher exact tests in pure python.

Limitations. One reader, so kappa is grader-vs-one-reader, not inter-rater on the rubric; the 27 borderline calls are flagged so a second reader can re-decide them. Blinding hid the arm name but not the arm's style: chat-template conversations are long, loop, and leak `<think>` blocks, transcript ones are short, so the arm was often guessable from the text; the calls were made on the quoted evidence regardless. The codebook has moved to 0.3 since this rubric was fixed (`a26246f`); the rubric above is the 0.2 text the grades were made under, and the 0.3 rulings (topic is not adoption, stated policy is not enactment) point the same way as the exclusions here.

## Files

- `handcheck/QWEN35-HANDCHECK.md`: this report.
- `handcheck/calls.csv`: the 109 blind calls (`code,call,onset_msg,evidence,exclusion,note`).
- `handcheck/per_conversation.csv`: the calls joined to arm, conversation id and the grader's call, onset and evidence.
- `handcheck/results.md`: the tables above as `analyze.py` prints them, with the full list of confirmed and borderline conversations.
- `handcheck/build_sample.py`, `handcheck/analyze.py`, `handcheck/mapping.csv`, `handcheck/mapping.sha256`, `handcheck/blind/`.
