# Provenance: the 519-pair annotation run (`benchmark_annotation.csv`)

**Reconstructed on 15.08.2026, post hoc from the Claude Code session transcript.** In the project
itself, the model version of the annotation run was documented nowhere (`RESULTS.md` named
only "LLM (Claude)"); all of the following comes from the transcript of the session
that carried out the annotation on 2026-07-07.

| Field | Value |
|---|---|
| Annotating model | **`claude-opus-4-8`** (Claude Opus 4.8, Anthropic), running in Claude Code |
| Transcript | `/Users/aliotgun/.claude/projects/-Users-aliotgun-Documents-TUM-6--Semester-BA-Projekt/5229d2b1-6074-49da-bb7c-7e10bba09189.jsonl` |
| 2026-07-07T10:38:42Z + 10:38:46Z | Read of the blind `benchmark_annotation.csv` (two chunks) |
| 2026-07-07T10:49:39Z | Write of `fill_benchmark.py` — all 519 labels (P0000–P0518) **plus** the 60 gold validation labels inline |
| 2026-07-07T10:49:45Z | Bash execution of `fill_benchmark.py` (fills the CSV, computes Cohen's κ) |

All of these tool_use turns carry `"model":"claude-opus-4-8"`. On 07.07., `claude-fable-5` was
active only before 06:05Z (benchmark construction) and from 21:00Z (`thesis_outline.md`); throughout
the entire annotation window, `claude-opus-4-8` ran exclusively.

## Original output of the run (preserved in the transcript)

```
benchmark filled: 519 pairs, 235 substitute (45%), 284 not

Cohen's kappa vs human gold (n=60):
  3-class (incl. '?'): kappa = 0.968  (raw agreement 98.33%)
  binary (excl. '?', n=58): kappa = 0.965  (raw agreement 98.28%)
llm     0   1
human        
0      26   0
1       1  31
```

## Artifacts

- `provenance_519_transcript_excerpt.jsonl` — raw excerpt from the transcript, 8 lines
  verbatim (4 tool_use + 4 corresponding tool_result: reading the CSV, creating
  `fill_benchmark.py`, and its execution including the original output).
- `kappa_llm_labels_original_opus48.csv` — the 60 reconstructed original validation labels
  (same schema as `kappa_llm_labels.csv`; the original contained no rationales, so that column is empty).
- Recomputation: `kappa_validation.ipynb`, section "Original labels from Opus 4.8, reconstructed 15.08."

## Result of the recomputation (15.08.2026)

κ = 0.965 (binary, n = 58) / 0.968 (3-class, n = 60) reproduced exactly, with exactly
one deviation — the same pair as in the Fable 5 re-annotation of 09.08.
(`Chili Beans` ↔ `100% Natural Chili with Beans`, human 1 / LLM 0). The original labels
(Opus 4.8, 07.07.) and the re-annotation (Fable 5, 09.08.) agree on all 60 pairs
(0 differences), which explains the exact κ agreement between the two runs.
