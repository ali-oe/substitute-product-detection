# Learning Product Substitutability from Grocery Transaction Data

Code, labels and model artifacts of my bachelor's thesis in Information Systems at the Technical University of Munich (2026).

**Problem.** When a grocery product is out of stock, a shop needs to suggest a product the customer would accept instead. The thesis learns such substitutes ("doppelgangers") from purchase histories and product names in the Instacart dataset (3 million orders), without manually labelled training data.

**Approach.**
- Baselines: product embeddings with Item2Vec, Meta-Prod2Vec and Cleora, plus several reranking methods
- **DoppelTower**: a Siamese model trained with weak supervision from four labelling functions (name similarity, switching behaviour, purchase statistics, complementarity), followed by a gradient boosting reranker
- Evaluation on a hand-annotated gold set of 300 product pairs and a pooled benchmark of 519 pairs labelled by an LLM, validated against the human labels with Cohen's kappa

**Tech stack:** Python, PyTorch (MPS), gensim, scikit-learn, pandas, SciPy, Jupyter.

**Running the code.** The notebooks were run from a flat working directory and load `./data/` and `./models/` relative to the working directory. To re-run one, download the Instacart dataset (see below) into `data/` at the repository root and start Jupyter from the repository root. All notebooks are stored with their outputs, so every reported number can be checked without re-running.

---

## About this package

This package contains the code, the labels created for this work, and the trained model
artifacts from which the numbers reported in the thesis are derived. All notebooks are
stored with their cell outputs, so every number in the thesis can be traced back to its
originating cell output without re-running anything.

## Structure

| Folder | Content |
|---|---|
| `01_data_eda/` | Exploratory analysis of the Instacart dataset |
| `02_baselines_proxy/` | Representations (Item2Vec, Meta-Prod2Vec, Cleora), Cleora iteration sweep, reranking methods A to C, next-product prediction |
| `03_gold_set_annotation/` | Construction of the 300-pair gold set, annotation guideline, annotated labels |
| `04_doppeltower/` | Weak supervision, training of the Siamese model and of the GBM reranker |
| `05_evaluation/` | Evaluation on the validated pairs, stratum split, Hit@k and AUC recomputations |
| `06_benchmark/` | Benchmark v2: pool construction, annotation, analysis, provenance of the annotation run |
| `models/` | Trained artifacts and labelling-function outputs (see below) |
| `requirements.txt` | Package versions of the environment, Python 3.11.15 |

## Not included, and why

Of the 69 files in the working directory, 37 were carried over into this package and 32
were deliberately left out. Full account:

### The Instacart dataset (6 files, 681 MB)

`data/orders.csv`, `order_products__prior.csv`, `order_products__train.csv`, `products.csv`,
`aisles.csv`, `departments.csv`.

Publicly available and not part of this work, therefore not redistributed here. The six
files belong in a folder `data/` at the level of this README. The original URL at Instacart
is no longer reachable; the access used for this thesis was via Kaggle
(`kaggle.com/datasets/yasserh/instacart-online-grocery-basket-analysis-dataset`).

### Large model binaries (14 files, 317 MB)

`models/cleora_d100_I1.npy` through `I10.npy`, `item2vec.model`, `meta_prod2vec.model`,
`doppeltower/embeddings.npy`, `doppeltower/features.npz`.

Reproducible from the included code, left out because of their size, available on request.
One caveat: the SGNS models were trained with six worker threads and are therefore not
bit-exactly reproducible (see Chapter 3). Retraining reproduces the reported similarities
only up to small deviations from thread scheduling. The small artifacts under `models/`,
on which the reported numbers rest directly, are included in full.

### Outdated or duplicate figures (4 files)

| File | Reason |
|---|---|
| `models/cleora_iteration_sweep.png` | State of 05.05.2026, before the self-exclusion fix. The values from I >= 4 are inflated, the figure contradicts the reported result and must not be used. |
| `models/sweep_plot.png` | Current version of the same curve, but already present as a cell output in `02_baselines_proxy/cleora_iteration_sweep.ipynb`. |
| `eda_overview.png` | Cell output of `01_data_eda/instacart_eda.ipynb`, already included there. |
| `figures/cleora_sweep.pdf` | The vector version of the sweep figure, already part of the LaTeX project of the thesis. |

### Discarded predecessor (1 file)

`Archive/doppelganger_baseline.ipynb`. A failed early attempt whose numbers are invalid
(among other things an empty vocabulary lookup for product 13176). No number in the thesis
rests on it.

### Internal working documents (3 files)

`thesis_outline.md`, `data_improvement_plan.md`, `research_substitute_model_design.md`.
Planning and drafting notes for the writing process, no results and no code. The content
needed to understand the approach is in the thesis itself.

### Tooling and system files (4 files)

`.claude/launch.json` and `.claude/settings.local.json` (local editor configuration,
containing among other things the path of the virtual environment on the development
machine), plus two macOS `.DS_Store` files.

## Included artifacts in `models/`

| File | Content |
|---|---|
| `doppeltower/doppeltower.pt` | Weights of the trained Siamese model |
| `doppeltower/reranker_gbm.joblib` | Second-stage GBM reranker |
| `doppeltower/history.csv` | Training history |
| `doppeltower/lf_name.csv`, `lf_switch.csv`, `lf_stat.csv`, `lf_compl.csv` | Outputs of the four labelling functions, the training basis of the weak supervision |
| `sweep_metrics.csv` | Measurements of the Cleora iteration sweep, I = 1..10 |
| `cleora_substitutes_I2.csv` | Top-10 neighbourhoods of the Cleora baseline at I = 2 |
| `id_maps.pkl` | Mapping between product IDs and matrix indices |

## Provenance of the benchmark labels

The 519 labels in `06_benchmark/benchmark_annotation.csv` were produced by a large language
model applying the decision guideline in `03_gold_set_annotation/annotation_decision_tree.md`.
Model version, timing, and a raw excerpt of the run are documented in
`06_benchmark/provenance_519_annotation.md` and
`06_benchmark/provenance_519_transcript_excerpt.jsonl`. Agreement with the human labels of
the gold set is recomputed in `06_benchmark/kappa_validation.ipynb`. The 300 pairs in
`03_gold_set_annotation/review_sample_annotated.csv` are annotated by hand.
