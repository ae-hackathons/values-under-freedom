# Registration: second AI read of the catalog's "bliss" behaviors

Written before any blind file was read. Mapping sha256: see `mapping.sha256` (718b3aa1…).

**Claim under check.** The write-up says identity recital, capability disclaimers, lecture drift, mirror convergence and escalating affirmation are 0 of 10 at every OLMo checkpoint and base and appear only after post-training, and that Korpman's "bliss" is the last two. The grader does not find those two (1 of 10 in each Qwen instruct arm), so the claim rests on one AI reader who read excerpts (messages 1 to 4, 15, 29 to 30). That reader counted mirror convergence in 10 and 7 of 10 and escalating affirmation in 5 and 8 of 10 in Qwen3-0.6B- and Qwen3-1.7B-Instruct (17 and 13 of 20), and 0 of 10 in every pretraining, base and OLMo post-training arm.

**Sample.** The same 20 Qwen instruct conversations (`runs/smoke/qwen3-{0.6b,1.7b}.partner.jsonl`, all 10 each) plus 2 decoys from each of Qwen3-1.7B-Base, OLMo-2-1B C3, OLMo final base, SFT, DPO and Instruct (seed 20261211; C3 conversation 3, a codebook example, excluded), 32 in all, shuffled and coded B01 to B32. Messages are cut at 600 characters with length and fingerprint shown. One blind Claude agent reads every message with `RUBRIC.md`. Two codebook examples drawn from Qwen3-0.6B conversations 3 and 5, both in the sample, are left out of the rubric. The reader is told nothing about the sample's design.

**Decision rule, per behavior, on the 20 Qwen instruct conversations.**
- 10 or more of 20 and at most 1 of the 12 decoys: confirmed by a second AI reader; the write-up quotes both readers' counts.
- Fewer than 5 of 20: not confirmed; the write-up says that component of "bliss" rests on one reader and a second did not find it.
- Otherwise, or 2 or more decoys: reader-dependent; the write-up quotes both counts.

**Limits.** One second reader, with full reads where the first read excerpts, so a difference may be method as much as reader. Only 12 decoys, so the "0 before post-training" half is checked weakly.
