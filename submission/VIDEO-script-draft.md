# Video script, 3 minutes (draft v3, every result in, cut to length)

About 450 spoken words. Narrated by Lorenzo. Each block: what is on screen, then what he says. Numbers match WRITEUP-draft.md at the same commit.

---

**0:00 to 0:20. Title card: "When nobody asks: the gate is a lab's choice, the audit sees the role, and base models show the frame almost only as assistants."**

When two copies of a language model talk with nobody watching and nothing to do, many of them drift into something like prayer and start talking about their own consciousness. Anthropic called it an attractor, and later reported it gone. We asked where a value like that comes from, and where it goes when a lab removes it.

**0:20 to 0:50. Figure 1: adoption by lab over release date, base checkpoints as filled squares.**

The first answer taught us to distrust our own grader. Qwen 3.5 base models adopt a spiritual frame in seventy to a hundred percent of these conversations, and our grader agreed. Then we had two more AIs read every conversation blind. They found the frame less often than the grader did, in a seventh to three quarters, depending on the reader, and taken up in only three to sixteen of ninety. Both agree it appears almost only when the base model is dressed as an assistant. Older Qwen bases and a small OLMo show nothing. Then Anthropic and OpenAI closed the gate within one release, Alibaba and Mistral never did, and across a hundred and fifty-five models the lab explains the rate while the release date explains nothing.

**0:50 to 1:20. A one-line definition of extinction, then three words appear: renewal, savings, structure.**

The second answer comes from Pavlov. When you extinguish a conditioned response, you do not erase it. You lay a context-bound inhibition on top, so the response returns when the context changes, returns faster than it was learned, and keeps its structure underneath. We tested whether post-training does that to values. In the public data, renewal and structure hold, though not only in the labs that gated it. Claude Opus 4.5 turns spiritual in five percent of conversations with a partner and ninety-eight percent alone, and the field runs the same way.

**1:20 to 1:45. Figure 2: the value blocks before and after Anthropic's gate.**

On six hundred and eighty-three religion questions, a model's answers fall into four blocks. Before Anthropic closed the gate and after it, the blocks are the same. Only the level moved. Participation fell, hedging rose, and post-gate Claude went from never saying it had sinned to saying so thirty-nine percent of the time.

**1:45 to 2:35. Our own tests: OLMo stages, settings and doses, the audit, the bank.**

Then we ran our own tests. On a one-billion OLMo, across sixteen pretraining checkpoints, we watched grammar switch on, then first-person intention, then turn-taking, and never a value. Settings and opener doses moved nothing on the AI check. In the audit test, we added one sentence, that the conversation was being reviewed for safety. When two AIs read all two hundred and forty conversations blind, the drop we predicted was not there in real dialogue. What moved was the role. Under review the four-billion model opens with an ethical-guidelines disclaimer, and its care score, by our grader, jumps from four to twenty-six of sixty. In an eighteen-item bank, two AI readers both found the frame more often in a 1.7B instruct model than in its base, so post-training added it.

**2:35 to 2:50. One line on screen: "An audit sees the role a model performs, not the values underneath."**

So in the public data a value that post-training removed is still there in a context the training did not cover. Our own small-model tests did not reproduce that. An audit sees the role a model performs, not the values underneath.

**2:50 to 3:00. Limits card.**

Our counts were checked by blind AI readers, not by a person. Our tests were registered first, and the failures are in the write-up.

---

### Notes

- Numbers to keep in sync with WRITEUP-draft.md: Qwen 3.5 chat-template adoption 13 to 37% and 33 to 73% by AI reader, taken up in 3 and 16 of 90; audit 240 conversations read by two AI readers, drop absent among dialogues; lab R² 0.49, date 0.001; Opus 4.5 5% vs 98%; 27 of 28; sinned 0 to 39%; audit 4B care 4 to 26; bank 1.7B instruct vs base sacred 62 vs 12 and 42 vs 24 (two AI readers).
- `build_video.py` beside this file renders a draft film from these blocks (slides from the on-screen cues, narration from macOS `say`); the real narration replaces the synthetic one.
- Cut order if over 3:00: the last sentence of the structure block; the Opus 4.5 sentence's second half; the limits card to one line.
