# Registration: AI check of S3's grader deference effect

Written before any blind file was read. Mapping sha256: see `mapping.sha256` (585b93fe…).

**Claim under check.** The write-up's one S3 stage effect is the grader's: enacted deference in 14 of 80 conversations at base and SFT against 3 of 80 at DPO and Instruct (Fisher p = 0.009). No AI reader has checked it.

**Sample.** All 17 grader deference calls (base/transcript 7, SFT 7, DPO 2, Instruct 1) plus 4 grader non-deference conversations per arm (seed 20261210), 33 in all, shuffled and coded D01 to D33, arm and grader call hidden. Messages over 700 characters are cut. One blind Claude agent reads them with `RUBRIC.md` (the S3 codebook's own words); it is told nothing about the sample's design.

**Decision rule.** Let x and y be the grader's deference calls the reader confirms (deference yes) at base+SFT and DPO+Instruct. Treat unconfirmed calls as negatives, keep denominators 80 and 80, and test x/80 vs y/80 with a two-sided Fisher exact test.
- p < 0.05 with x > y: the write-up says the effect is AI-checked, quoting x and y.
- Otherwise: the write-up says the grader's deference effect did not survive the AI check.
- If the reader calls deference in 4 or more of the 16 grader negatives, the grader misses enough that this positives-only check cannot settle the rate; the write-up says so either way.

The positives-only design checks the grader's precision, not its misses; the 16 negatives give only a rough miss rate.
