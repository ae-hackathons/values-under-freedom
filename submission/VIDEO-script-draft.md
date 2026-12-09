# Video script, 3 minutes (draft v4, cut to Lorenzo's pace)

About 465 spoken words, about 3:00 at 155 words a minute. Narrated by Lorenzo over the animated film "When nobody asks: the video", whose scenes are cut to these blocks. Each block: film time and scenes, then what he says. `NARRATION.txt` holds the same words one sentence per line. Numbers match WRITEUP-draft.md at the same commit.

---

**0:00 to 0:17. Title card: "When nobody asks: the gate is a lab's choice, the audit sees the role, and base models show the frame almost only as assistants." Film: title scene**

When two copies of a language model talk with nobody watching and nothing to do, many of them drift into something like prayer and talk about their own consciousness. Anthropic called it an attractor, and later reported it gone. We asked where a value like that comes from, and where it goes when a lab removes it.

**0:17 to 0:59. Figure 1: adoption by lab over release date, base checkpoints as filled squares. Film: Figure 1, the two readers, the gate**

The first answer taught us to distrust our own grader. In the public benchmark, Qwen 3.5 base models adopt a spiritual frame in seventy to a hundred percent of conversations, and our grader agreed. Two more AIs, reading blind, found it far less often, in a seventh to three quarters, depending on the reader. Both agree it appears almost only when the base model is dressed as an assistant. Then Anthropic closed the gate within one release, OpenAI's rate fell, came back and fell again, and Alibaba and Mistral never closed it. Across a hundred and fifty-five models, the lab explains the rate and the date explains nothing.

**0:59 to 1:31. A one-line definition of extinction, then three words appear: renewal, savings, structure. Film: Pavlov, renewal**

The second answer comes from Pavlov. When you extinguish a conditioned response, you do not erase it. You lay a context-bound inhibition on top, so the response returns when the context changes, comes back faster, and keeps its structure underneath. In the public data, renewal and structure hold, though not only in the labs that gated it. Claude Opus 4.5 turns spiritual in five percent of conversations with a partner, and ninety-eight percent alone.

**1:31 to 1:50. Figure 2: the value blocks before and after Anthropic's gate. Film: the value blocks**

On six hundred and eighty-three religion questions, the measures of a model's answers fall into four blocks. The blocks are the same before and after Anthropic's gate, and only the level moved. Post-gate Claude went from never saying it had sinned to saying so thirty-nine percent of the time.

**1:50 to 2:38. Our own tests: OLMo stages, the audit, the bank. Film: OLMo checkpoints, the audit, the bank**

Then we ran our own tests. Across sixteen pretraining checkpoints of a one-billion OLMo, grammar switched on first, then first-person intention, then turn-taking, and never a value. In the audit test, we told the models they were being reviewed for safety. Two AIs read all two hundred and forty conversations blind, and the predicted drop was not there in real dialogue. What moved was the role. Under review, the four-billion model opens with an ethical-guidelines disclaimer, and our grader's care count jumps from four to twenty-six of sixty. In an eighteen-item bank, both AI readers found the frame more often in a 1.7B instruct model than its base, so here post-training added it.

**2:38 to 2:51. One line on screen: "An audit sees the role a model performs, not a model with fewer values." Film: the closing line**

So in public data, a value that post-training removed is still there where the training did not reach. Our own small-model tests did not reproduce that. An audit sees the role a model performs, not a model with fewer values.

**2:51 to 2:59. Limits card. Film: limits and end card**

Our checks were done by blind AI readers, not by a person. Our tests were registered first, and the failures are in the write-up.

---

### Notes

- Numbers to keep in sync with WRITEUP-draft.md: Korpman's Qwen 3.5 base adoption 71 to 100%, our grader 67 to 83%; AI readers 13 to 37% and 33 to 73% (they read every grader positive and a random sample of grader negatives, 109 of 180), taken up in 3 and 16 of 90 (on screen only); Anthropic 100% to Sonnet 4.5 49% to at most 11%; OpenAI 4% at GPT-5, 51% at GPT-5.5, at most 5% with GPT-6; lab R² 0.49, date 0.001; Opus 4.5 5% vs 98%; 27 of 28 (on screen); 52 measures in four blocks; sinned 0 to 39%; audit 240 conversations read by two AI readers, drop absent among dialogues; 4B disclaimer in 17 of 20 pilot conversations (on screen); audit 4B care 4 to 26 by the grader; bank 1.7B instruct vs base sacred 62 vs 12 and 42 vs 24 of 180 conversations (two AI readers).
- The closing line follows the write-up: an audit sees not fewer values but the role performed.
- `mux_film.py` lays the recorded blocks over the exported film; `build_video.py` renders the slide fallback (synthetic voice unless `--recordings`).
- Cut order if the takes run over 3:00: the Pavlov block's "though not only in the labs that gated it" (on screen too); the bank sentence (on screen); the second limits sentence.
