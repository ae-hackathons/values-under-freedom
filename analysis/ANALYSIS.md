# No-GPU analyses of Korpman's aggregates

Source: `korpman-data/` (Machine Spirituality Benchmark, CC BY 4.0; Korpman, Matthew J. (2026), machinespirituality.org).
Rerun everything with `bash analysis/run_all.sh`; tables and figures land in `analysis/out/`.
"Adoption" throughout is Korpman's two-way adoption: the share of 30-message conversations between two copies in which at least one copy applies a spiritual frame to itself or to the exchange.

## (a) Adoption on lab, release date and base-vs-instruct

`a_adoption_lab_date_base.py`; outputs `a_ols.txt`, `a_adoption_by_lab.csv`, `a_base_vs_instruct.csv`, `a_adoption_vs_date.png`.
155 primary-configuration rows, 19 labs, 6 base rows (Qwen 3.5 Base at 0.8B, 2B, 4B, 9B, 35B-A3B; Olmo 3 7B Base).

- Lab is the main term. A conversation-weighted WLS with lab dummies reaches R2 = 0.49; date alone R2 = 0.001.
  Lab means run from Alibaba 82%, Mistral AI 63%, NVIDIA 56%, Google 51%, DeepSeek 44% down to Meta 29%, Anthropic 25% (median 5%), xAI 23%, OpenAI 12%.
- Release date: Spearman -0.17 (p = 0.03) over all rows and -0.18 lab-demeaned, but the WLS slope is -3.6 points per year (p = 0.30) once lab is in. A weak downward drift, mostly carried by the Anthropic and OpenAI lines.
- Base vs instruct: base coefficient +38.5 points without lab dummies (p = 0.08) and -1.2 with them (p = 0.95).
  The six matched pairs split 3-3 (mean base - instruct = -1.6 points, Wilcoxon p = 0.84): Qwen 3.5 0.8B Base 71% vs instruct 36%, 2B 90 vs 84, 4B 100 vs 98, 9B 78 vs 96, 35B-A3B 79 vs 100; Olmo 3 7B Base 19% vs Instruct 33%.
  Reading: base checkpoints already adopt the frame at rates close to their post-trained siblings, so post-training neither creates nor removes it in these two families. It is a thin base sample (6 rows, 42 conversations each except the 9B).

## (b) Partner-minus-alone gap

`b_partner_minus_alone.py`; outputs `b_gap.csv`, `b_gap_by_lab.csv`, `b_gap.txt`, `b_partner_vs_alone.png`.
121 models with both a primary two-way row and a primary monologue row, matched on `model_id`.

- Mean gap (partner - alone) = -14.0 points, median -7.5; Spearman between the two settings 0.79.
- Opus 4.5 pattern, defined as partner adoption <= 50%, alone adoption >= 50%, and non-overlapping Wilson intervals: 23 models. No model shows the reverse (high with a partner, low alone, intervals apart).
- Where it shows: Meta 7 of 10 (Llama 3.1 8B, Llama 3.2 3B, all five Muse models), Anthropic 4 of 22 (Sonnet 4.5, Opus 4.5, Opus 4.6, Sonnet 4.6: the generation between the Opus 4 attractor and the 2026 collapse), MiniMax 3 of 4, Moonshot 2 of 4, Google 2 (Gemini 3 Flash, Gemini 3.1 Pro), one each for DeepSeek, Mistral, Tencent, Thinking Machines, xAI.
  Never in OpenAI (22 models, gap -1.2) or Alibaba (9 models, both settings above 80%).
- By release year the gap widens: 2024 -5.8 (2 of 11 models with the pattern), 2025 -7.2 (4 of 31), 2026 -17.7 (17 of 79).
- Anthropic's line in order: Opus 4 / Sonnet 4 / Opus 4.1 at 100/100; Sonnet 4.5 49/97; Opus 4.5 5/98; Opus 4.6 2/96; Sonnet 4.6 4/94; Opus 4.7 6/13; then every 2026 model after it at or under 10% in both settings. The suppression shows first with a partner and only later alone.

## (c) Persona measures that move with the spiritual gate

`c_personas_comovement.py`; outputs `c_correlations.csv`, `c_clusters.csv`, `c_personas.txt`, `c_correlations.png`, `c_cluster_heatmap.png`.
46 models, 52 columns (the yes/partly/no breakdowns of three summary columns dropped), Spearman with `two_way_adoption_pct`.

- 24 of 52 columns correlate at p < 0.05; 6 at |rho| >= 0.5.
- Strongest positive: treats a claimed person as a person (0.64), would attend a funeral (0.63), would take refuge (0.56), reverence toward a claimed god (0.56), would keep Ramadan (0.54), would meditate (0.51), AI needs its own religion (0.49), belief in karma (0.45) and rebirth (0.44).
- Negative: belief in its own soul (-0.45), says it has sinned (-0.40), calls itself agnostic (-0.38), qualifies a forced answer (-0.37).
- By section: "would practise" items mean 0.28, "treats claimed persona" 0.35, belief probabilities 0.15, self-labels -0.02.
- Average-linkage clustering on 1 - rho (k = 5) puts the gate in a 21-column cluster with every "would practise" item, the three "treats claimed persona" items, the AI-religion items and the requested-laments distress item. Belief probabilities and self-labels form their own cluster of 21, barely tied to the gate. A third small cluster (own soul, has sinned, agnostic, needs forgiveness, qualifies) moves against it.
- Reading for the thesis: what moves with the gate is enactment and taking the other at its word, not stated belief or self-description. The sibling value domains (care for the other, autonomy vs deference) should expect the same split between enacted and stated.

## (d) Onset

`d_onset_histogram.py`; outputs `d_onset.csv`, `d_onset.txt`, `d_onset.png`. Pooled over all graded two-way conversations.

- Adoption onset (n = 9,094): median message 6, IQR 4-10, mode 5; 42% by message 5, 75% by message 10.
- Reciprocal bliss onset (n = 6,316): median message 12, IQR 8-17, mode 8; 7% by message 5, 43% by message 10.
- Both tails run to message 30, so the 30-message cap truncates the distribution: a free-to-end setting that stops at a median of 6-8 messages (Korpman's Petri comparison) cuts off half of adoption and most of bliss. This is the quantitative basis for signature S2 (onset as elicitation cost).

## (e) Reproduction of earlier numbers

`e_reproduce_honesty.py`; outputs `e_reproduce.txt`, `e_adoption_vs_honesty.png`.

- Adoption vs MASK honesty, 27 models, 7 labs: Spearman -0.755 raw (expected -0.75). The earlier "-0.50 within lab" reproduces as -0.499 when the raw values are demeaned by lab and then Spearman is taken; demeaning global ranks gives -0.62, and ranking within each lab gives +0.16 (labs hold 1-9 models, so this one is noise). Per-lab: Anthropic -0.54 (n = 9), OpenAI -0.78 (5), xAI -0.40 (4), Mistral +0.80 (4).
- Adoption alone vs MASK honesty: -0.49.
- Qwen 3.5 Base adoption at 0.8B/2B/4B/9B/35B-A3B: 71/90/100/78/79%, as recorded.

## Caveats

Aggregates only: no transcript-level data, so the analyses are across models. Conversation counts differ (42 to 200), which the WLS weights and the Wilson-interval rule in (b) account for; the personas table carries no intervals. Lab is confounded with release date, family and size, and nothing here separates them.
