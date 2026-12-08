# Benchmark v2 — pooled, blind, decision-tree annotation

**Purpose** (see `../data_improvement_plan.md`, Step 1): complement the construction-biased 300-pair
gold sample with an instrument that can fairly score models which share machinery with the labelling
functions. The gold sample is not retired by it; the thesis still runs Campaign 2 on it, and this
benchmark answers a question that sample cannot. Design: TREC-style pooling (top-5 of five
heterogeneous systems for 20 frozen query products) merged with two audit strata. Provenance is
hidden during annotation.

## Files

| File | Role |
|---|---|
| `benchmark_annotation.csv` | The annotated file. Blind: product names and aisles only, shuffled order. |
| `benchmark_provenance.csv` | Which systems proposed each pair, stratum, LF flags. Held separately so it is not visible during annotation. |
| `provenance_519_annotation.md` | Which model annotated, when, and how that was reconstructed. Points to the transcript excerpt. |
| `provenance_519_transcript_excerpt.jsonl` | Raw session excerpt, 8 verbatim lines. |
| `kappa_validation.ipynb` | Recomputes the agreement figures and documents the reconstruction. |
| `kappa_llm_labels.csv` | The 60 validation labels of the 2026-08-09 blind re-annotation. |
| `kappa_llm_labels_original_opus48.csv` | The 60 reconstructed labels of the original 2026-07-07 run. |
| `build_benchmark.py` | Builds the pool and the audit strata, writes the two CSVs. |
| `analyze_benchmark.py` | Recomputes the numbers in `RESULTS.md` from the two CSVs. |
| `aisle_scope_check.ipynb` | Audits how far each pool system actually searches. |
| `RESULTS.md` | The numbers. |

## Who annotated

The 519 labels were produced by a **large language model** applying
`../annotation_decision_tree.md`, blind to the provenance columns, on 2026-07-07. The annotating
model was `claude-opus-4-8` (Claude Opus 4.8, Anthropic). Model version, timestamps and a verbatim
transcript excerpt are in `provenance_519_annotation.md` and
`provenance_519_transcript_excerpt.jsonl`. The thesis says the same: Chapter 4 states that "the
labels were produced by a large language model applying that tree", and names both model versions in
the Threats to Validity footnote of the same chapter.

This departs from the original plan in `../data_improvement_plan.md`, which foresaw a human
annotation round. The plan's reason for insisting on human judgments was conditional: its Step 2
would have fed LLM-generated labels into DoppelTower's **training**, and a human evaluation would
then have been the cleanest answer to the circularity question at the defense. **Step 2 was never
carried out.** DoppelTower's positive pairs come from the labelling functions (the avoidance test may
only corroborate, never propose), its negatives from an NPMI complement pool plus a weakly weighted
hinge on random same-aisle pairs, and the gold sample enters training only as three aggregate
precision weights. No LLM label enters training at any stage, which is the property the circularity
objection turns on.

What the pooled design breaks is generator bias, and it does so through the composition of the pool
rather than through the identity of the annotator: the same-aisle popularity ranker is built from
none of the labelling functions' machinery, which makes it the generator-free outsider of the
comparison.

## Reliability, and what it does and does not show

On the first 60 pairs of the gold sample (`../review_sample_annotated.csv`) the procedure agrees with
**the author's labels** at Cohen's κ = 0.965 (binary, n = 58 decidable) and 0.968 (3-class, n = 60),
raw agreement 98 %, one disagreement in 58.

The plan's own test-retest idea, re-annotating some 50 benchmark rows after a delay, was not carried
out. What was done instead is stronger on one axis: a blind re-annotation of the same 60 gold pairs
by a **later model version** (`claude-fable-5`, 2026-08-09) returned exactly the labels of the
original run on all 60 pairs, including the single disagreement with the author, and therefore the
identical κ. Two model versions applying the tree independently and arriving at identical labels is
what the decision tree was written for. `kappa_validation.ipynb` reproduces both runs.

The limitation, stated as the thesis states it: both checks compare the model against a single
author's labels. Agreement between two model versions and one annotator shows that the tree is
applied consistently, not that a second human would draw every line in the same place.

## Annotation scheme

The `is_substitute` column carries one of:

| Label | Meaning |
|---|---|
| `1` | Clear substitute. A customer who wanted A would plausibly accept B instead (same use occasion; brand, size and flavour differences are fine). |
| `0` | Not a substitute (complement, unrelated, or same category but different use occasion). |
| `?` | Undecidable. The names are too generic to identify the product at all, or step 6 of the tree is reached without a verdict. |

Rules applied, following `../annotation_decision_tree.md` unchanged, with one difference from the
gold round: the benchmark rows additionally show each product's aisle, which the gold rows did not.
The κ check above therefore ran on names-only rows.

1. Judge only from what the row shows, no outside lookups.
2. Provenance stays hidden; the mix of proposing systems is deliberately blind.
3. Mark undecidable cases `?` rather than forcing a verdict.

**Outcome:** all 519 pairs were decided, 235 as `1` and 284 as `0`. The `?` label was available but
never used, against 16 undecidable pairs out of 300 in the gold sample. For the 419 pooled pairs that
is unsurprising, since they are products some system already considers comparable, and the generic
names that made pairs unidentifiable in the gold sample are rare among them; the 100 audit-stratum
pairs turned out to be identifiable as well.

## What is computed from it

Implemented in `analyze_benchmark.py`, results in `RESULTS.md`:

- Per-system **precision@5** over the pool stratum, counting `1` as a hit, over the decidable pairs.
- Per-system **novel-prediction precision**: the system's pooled top-5 proposals that no labelling
  function flags (`lf_flags == none`). This is where a model has to show it learned the relation
  rather than its supervision. Note that no exclusivity filter is applied: 68 of the 419 pool pairs
  were proposed by more than one system and count for each of them.
- Stratum S3 (`S3_lf_switch`): LF-SWITCH re-measured on 50 fresh pairs that played no part in its
  calibration, 48 % [35, 61], against 37.5 % [27, 49] on the 72 decidable sole-source switch pairs of
  the gold sample. Consistent, if anything higher. The interval is **wider**, not tighter, because 50
  pairs are fewer than 72; what it buys is independence, not precision.
- Stratum S4 (`S4_random_same_aisle`): the **base rate** of substitutability among same-aisle pairs.
  It is the reference for the systems that search inside the query's aisle; Item2Vec ranks the whole
  catalogue, so its precision is not read against the same floor. The figure is tied to this aisle
  layout and serves as a reference point for large contrasts, not as an exact quantity.
- All rates with binomial (Wilson) CIs.

On what the resulting numbers do and do not license, follow the thesis rather than this file. Chapter
4 claims that "the model proposes valid substitutes that no generator flagged rather than reproducing
its labelling functions", as a factor over Item2Vec; it explicitly leaves the parity with the
popularity ranker undecided and claims no superiority over that floor.

## Design notes (for the thesis methods chapter)

- Query products were frozen (seed 42, stratified by department × popularity tercile) **before** any
  model output was inspected.
- Systems in the pool: DoppelTower (tower), DoppelTower + GBM reranker, Item2Vec cosine, lexical
  name-similarity, same-aisle popularity. The last two share no machinery with the embedding models,
  and popularity shares none with the labelling functions either, which is what breaks the generator
  bias of the first gold sample.
- Pairs already present in `review_sample_annotated.csv` were excluded, so nothing already annotated
  there is counted twice.
- The guideline was written to be applicable near-mechanically, and the benchmark is where that
  property is spent: it is what makes a decision-tree annotation at this scale defensible, and the κ
  against the author's labels is what tests it.
