# Benchmark v2 — results (LLM annotation pass)

**Annotation provenance:** the 519 `is_substitute` labels were produced by an LLM (Claude) applying
`../annotation_decision_tree.md`, blind to the provenance columns. **Reliability:** on the first
60 pairs of the original human gold set (`../review_sample_annotated.csv`), the same LLM annotator
agrees with the human labels at **Cohen's κ = 0.965** (binary, n=58 decidable) / **0.968** (3-class,
n=60), raw agreement 98 % (1 disagreement in 58). This is "almost perfect" agreement (Landis-Koch),
so the numbers below are a trustworthy proxy — but for the thesis the recommended framing is
"LLM-annotated benchmark, validated at κ=0.97 against human labels", and a human pass on ≥100 of these
pairs would let you report human numbers directly.

Label balance: 235 / 519 substitute (45 %), 284 not, 0 unresolved.

## Per-system precision@5 (pool stratum, decidable pairs)

| System | precision@5 | 95 % CI |
|---|---|---|
| lexical name-similarity | **77 %** (77/100) | 68–84 % |
| DoppelTower (tower) | 59 % (59/100) | 49–68 % |
| DoppelTower + GBM (two-stage) | 53 % (53/100) | 43–62 % |
| same-aisle popularity | 41 % (41/100) | 32–51 % |
| Item2Vec cosine | **21 %** (21/100) | 14–30 % |

## Novel-prediction precision (top-5 pairs flagged by NO labeling function)

*The headline: of the substitutes a system surfaces that none of the labelling functions would have
found, how many are real? Compare against the base rate.*

| System | novel precision | 95 % CI |
|---|---|---|
| lexical name-similarity | 61 % (22/36) | 45–75 % |
| **DoppelTower + GBM (two-stage)** | **41 %** (20/49) | 28–55 % |
| same-aisle popularity | 40 % (17/42) | 27–56 % |
| DoppelTower (tower) | 35 % (16/46) | 23–49 % |
| Item2Vec cosine | **10 %** (8/78) | 5–19 % |
| — base rate (random same-aisle pair) | 34 % (17/50) | 22–48 % |

## Audit strata

- **S3 — LF-SWITCH re-measurement:** 48 % (24/50) substitute [35–61 %]. The original estimate from the
  first gold set was 37.5 %; the wider-CI re-measure is consistent (CIs overlap) and if anything a bit
  higher — the switching signal is noisy but not worthless.
- **S4 — base rate:** among random same-aisle pairs, **34 %** are substitutes [22–48 %]. This is the
  calibration point: "same aisle" alone already yields ~1/3 substitutes, which is exactly why the
  `same_aisle@k` proxy looked deceptively good in the early notebooks.

## Interpretation

1. **Item2Vec's novel predictions are almost all wrong (10 %)** — far below the 34 % base rate. Its
   top neighbours are co-purchase complements, so when it proposes a non-lexical pair it is usually a
   complement, not a substitute. This is the cleanest single number showing why plain co-occurrence
   embeddings fail at substitutes.
2. **The two-stage model is the best *behavioural* system (41 % novel), 4× Item2Vec** and above the
   base rate — though with n≈49 the CI (28–55 %) overlaps the base rate, so the honest claim is
   "clearly beats Item2Vec, and at least matches the same-aisle base rate while Item2Vec falls far
   below it." The GBM reranker helps here (41 % vs 35 % tower), consistent with §10 of the notebook
   where it was the behavioural specialist.
3. **Lexical name-matching is the strongest single signal (77 % pool / 61 % novel)** — the thesis
   should own this: most grocery substitutes are lexical variants, and a name baseline is hard to beat.
   The scientific contribution of DoppelTower is finding the *non-lexical* ones behaviourally, where the
   comparison is against Item2Vec (10 %), not against the name baseline.
4. **The construction-bias fix worked:** because the pool mixes five heterogeneous systems plus a
   random base-rate stratum, we can now state per-system precision *and* the chance level on the same
   instrument — which the old 300-pair gold set could not support.

## Caveats

- LLM annotation (κ=0.97 vs human, n=60) — strong but not a human gold pass; the two behavioural
  systems' novel-precision CIs overlap the base rate, so do not over-claim "beats chance" — claim
  "beats Item2Vec 4×".
- Pool depth 5, 20 query products: precision numbers are solid, recall-oriented reuse is limited.
- n≈40–50 per novel-stratum cell → ±12–15 pt CIs; report the CIs, not point estimates alone.
