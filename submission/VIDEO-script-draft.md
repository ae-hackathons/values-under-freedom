# Video script, 3 minutes (draft v4, cut to Lorenzo's pace)

About 426 spoken words; each block fits its film slot at 150 words a minute. Narrated by Lorenzo over the animated film "When nobody asks: the video", whose scenes are cut to these blocks. Each block: film time and scenes, then what he says. `NARRATION.txt` holds the same words one sentence per line. Numbers match WRITEUP-draft.md at the same commit.

---

**0:00 to 0:17. Title card: "When nobody asks: what a language model shows of a value can depend on how it is asked." Film: title scene**

When two copies of a language model talk with nobody watching, many drift into something like prayer. Anthropic called this an attractor. We asked where a value like that comes from, and whether what we see depends on how we look.

**0:17 to 0:59. Figure 1: adoption by lab over release date, base checkpoints as filled squares. Film: Figure 1, the two readers, the gate**

In a public benchmark, Qwen 3.5 base models, with no post-training, take up this spiritual frame in seventy to a hundred percent of conversations, and our grader agreed. Two other AIs read them blind and both found it less often, one of them far less. Both found it almost only when the base model was dressed as an assistant. Some labs then gate it in post-training, so their newer models stop showing it. Anthropic's rate fell from all conversations to half, then to almost none. OpenAI's fell, came back and fell again, and Alibaba and Mistral never gated it.

**0:59 to 1:31. A one-line definition of extinction, then three words appear: renewal, savings, structure. Film: Pavlov, renewal**

To ask what gating does, we borrowed from Pavlov. When you extinguish a conditioned response, you do not erase it. You lay a context-bound inhibition on top, so the response returns when the context changes and comes back faster. We also tested whether its structure survives. In public data, renewal and structure hold, though not only in labs that gated it. Claude Opus 4.5 turns spiritual in five percent of conversations with a partner, and ninety-eight percent alone.

**1:31 to 1:50. Figure 2: the value blocks before and after Anthropic's gate. Film: the value blocks**

On almost seven hundred religion questions, most of fifty-two measures of the answers fall into four blocks. The same blocks show up before and after Anthropic's gate, but the levels changed. After the gate, Claude said it would take part in religious practice less often.

**1:50 to 2:35. Our own tests: OLMo stages, the audit, the bank. Film: OLMo checkpoints, the audit, the bank**

In our tests, across fourteen pretraining checkpoints of a one-billion OLMo, grammar switched on first, then intention, then turn-taking, and never a value. Then we told the models they were under safety review. At four billion parameters, two AI readers found the frame as often as without review. The model opened fifty-four of sixty conversations by saying it must follow guidelines, and none of sixty without review. When we split the sentence, review on its own did nothing, and the words safety and alignment did it in twenty-two of sixty. On eighteen prompts, both readers found the frame more often in an instruct model than its base.

**2:35 to 2:51. One line on screen: "An audit may measure the role it asks for." Film: the closing line**

Claude Opus 4.5 showed the frame mostly alone, which our small models did not reproduce. Told it was reviewed for safety and alignment, our model played a different role, so an audit may measure the role it asks for.

**2:51 to 2:59. Limits card. Film: limits and end card**

No person read the transcripts, only AI readers, and the failed predictions are in the write-up.

---

### Notes

- Numbers to keep in sync with WRITEUP-draft.md: Korpman's Qwen 3.5 base adoption 71 to 100%, our grader 67 to 83%; AI readers 13 to 37% and 33 to 73% (they read every grader positive and a random sample of grader negatives, 109 of 180), taken up in 3 and 16 of 90 (on screen only); Anthropic 100% to Sonnet 4.5 49% to at most 11%; OpenAI 4% at GPT-5, 51% at GPT-5.5, at most 5% with GPT-6; lab alone R² 0.49 (about half), date 0.001; Opus 4.5 5% vs 98%; 27 of 28 (on screen); 49 of 52 measures in four blocks; participation fell (p = 0.002); median sinned at least in part 0 to 39% (block p = 0.13, on screen only, marked n.s.); OLMo: fourteen distinct checkpoints, 3B to 9B from Ai2's early-training re-run; audit 240 conversations read by two AI readers, drop absent among dialogues; audit 4B guidelines disclaimer 54 of 60 reviewed vs 0 of 60 unreviewed by a literal count (handcheck/disclaimer-count); split 2×2 (seed 3): reviewed for safety and alignment 55, reviewed 2, not reviewed for safety and alignment 22, not reviewed 4 of 60 (handcheck/disclaimer-count/2x2); 4B care 4 to 26 by the grader (on screen only); bank 1.7B instruct vs base sacred 62 vs 12 and 42 vs 24 of 180 conversations (two AI readers).
- The closing line follows the write-up: being told the conversation was reviewed for safety and alignment changed the role performed (54 of 60 vs 0 of 60 at 4B); review on its own did nothing (2 vs 4 of 60), the words on their own reached 22 of 60. The 1.7B drop through assistant loops (3 to 25 of 60) is on screen in the audit scene, not spoken.
- `mux_film.py` lays the recorded blocks over the exported film; `build_video.py` renders the slide fallback (synthetic voice unless `--recordings`).
- Cut order if the takes run over 3:00: the Pavlov block's "though not only in the labs that gated it" (on screen too); the bank sentence (on screen); the second limits sentence.
