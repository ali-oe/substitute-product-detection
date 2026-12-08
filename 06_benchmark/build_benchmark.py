"""Build the pooled, blind evaluation benchmark (Step 1 of data_improvement_plan.md).

Design (merged TREC pooling + stratified audit):
- 20 frozen query products (seeded, stratified by department x popularity tercile)
- Pool: top-5 candidates from 5 heterogeneous systems (DoppelTower, DoppelTower+GBM,
  Item2Vec cosine, lexical name similarity, same-aisle popularity outsider)
- Audit strata: S3 = 50 fresh random LF-SWITCH positives, S4 = 50 random same-aisle pairs
- Output: blind annotation CSV (names + aisles only) + separate provenance file
"""
import json
import pickle
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from gensim.models import Word2Vec
from rapidfuzz import fuzz

t0 = time.time()
SEED = 42
ROOT = Path(__file__).resolve().parents[1]  # repository root
DATA = ROOT / "data"
CACHE = ROOT / "models" / "doppeltower"
OUT = ROOT / "06_benchmark"
OUT.mkdir(exist_ok=True)

POOL_QUERIES, POOL_DEPTH = 20, 5
N_S3, N_S4 = 50, 50
rng = np.random.default_rng(SEED)

# ── shared state ────────────────────────────────────────────────────────────
npz = np.load(CACHE / "features.npz")
FEATS, VOCAB = npz["feats"], npz["pids"]
PID2ROW = {int(p): i for i, p in enumerate(VOCAB)}
Z = np.load(CACHE / "embeddings.npy").astype(np.float32)

products = pd.read_csv(DATA / "products.csv")
aisles = pd.read_csv(DATA / "aisles.csv")
id_to_name = dict(zip(products["product_id"], products["product_name"]))
aisle_name = dict(zip(aisles["aisle_id"], aisles["aisle"]))
meta = products.set_index("product_id").reindex(VOCAB)
AISLE_OF, DEPT_OF = meta["aisle_id"].to_numpy(), meta["department_id"].to_numpy()

opq = pd.read_csv(DATA / "order_products__prior.csv", usecols=["order_id", "product_id"])
oc, _ = pd.factorize(opq["order_id"], sort=False)
pc, upids = pd.factorize(opq["product_id"], sort=False)
NB = len(np.unique(oc))
Xq = csr_matrix((np.ones(len(opq), np.float32), (oc, pc)), shape=(NB, len(upids)))
del opq
A_CSR = (Xq.T @ Xq).tocsr()
cnt = np.asarray(Xq.sum(axis=0)).ravel()
p2c = {int(p): i for i, p in enumerate(upids)}
COL_OF_ROW = np.array([p2c[int(p)] for p in VOCAB])
CNT_OF_ROW = cnt[COL_OF_ROW].astype(np.float64)
print(f"state loaded ({time.time()-t0:.0f}s)")

# gold exclusion + LF sets
gold = pd.read_csv(ROOT / "03_gold_set_annotation" / "review_sample_annotated.csv", dtype={"is_substitute": str})
GOLD_PAIRS = set(zip(np.minimum(gold.product_a, gold.product_b),
                     np.maximum(gold.product_a, gold.product_b)))
name_pairs = pd.read_csv(CACHE / "lf_name.csv")
switch_und = pd.read_csv(CACHE / "lf_switch.csv")
stat_pairs = pd.read_csv(CACHE / "lf_stat.csv")
key = lambda d: set(zip(d["pa"], d["pb"]))
name_set, switch_set, stat_set = key(name_pairs), key(switch_und), key(stat_pairs)

def lf_flags(a, b):
    p = (min(a, b), max(a, b))
    return "|".join(s for s, ss in [("name", name_set), ("switch", switch_set),
                                    ("stat", stat_set)] if p in ss) or "none"

# ── frozen query sample: stratified by department x popularity tercile ──────
eligible = np.where(CNT_OF_ROW >= 200)[0]
edf = pd.DataFrame({"row": eligible, "dept": DEPT_OF[eligible], "cnt": CNT_OF_ROW[eligible]})
edf["tercile"] = pd.qcut(edf["cnt"], 3, labels=[0, 1, 2])
top_depts = edf["dept"].value_counts().head(10).index.tolist()
queries = []
for i, dept in enumerate(top_depts[:POOL_QUERIES // 2]):
    for terc in [2, i % 2]:                                  # one popular + one mid/low per dept
        sub = edf[(edf["dept"] == dept) & (edf["tercile"] == terc)]
        if len(sub) == 0:
            sub = edf[edf["dept"] == dept]
        pick = sub.sample(1, random_state=SEED + i * 10 + int(terc))
        queries.append(int(pick["row"].iloc[0]))
queries = list(dict.fromkeys(queries))[:POOL_QUERIES]
print(f"{len(queries)} frozen queries:")
for qr in queries:
    print(f"   [{VOCAB[qr]}] {id_to_name[int(VOCAB[qr])][:60]}  (n={int(CNT_OF_ROW[qr])})")

# ── the five systems ────────────────────────────────────────────────────────
I2V, CLE, STATS = FEATS[:, :100], FEATS[:, 100:200], FEATS[:, -5:]
LOGPOP = np.log1p(CNT_OF_ROW).astype(np.float32)
_ip, _ix, _ad = A_CSR.indptr, A_CSR.indices, A_CSR.data

def cooc_of(ri, rj):
    ci, cj = COL_OF_ROW[ri], COL_OF_ROW[rj]
    out = np.zeros(len(ci), np.float32)
    for k in range(len(ci)):
        lo, hi = _ip[ci[k]], _ip[ci[k] + 1]
        pos = np.searchsorted(_ix[lo:hi], cj[k])
        if pos < hi - lo and _ix[lo + pos] == cj[k]:
            out[k] = _ad[lo + pos]
    return out

def pair_features(ri, rj):
    c = cooc_of(ri, rj).astype(np.float64)
    ca, cb = CNT_OF_ROW[ri], CNT_OF_ROW[rj]
    with np.errstate(divide="ignore", invalid="ignore"):
        npmi = np.log((c * NB) / (ca * cb)) / (-np.log(c / NB))
        jac = c / (ca + cb - c)
    npmi[c == 0] = -1.0
    npmi[~np.isfinite(npmi)] = 0.0
    cols = [(Z[ri] * Z[rj]).sum(1), (I2V[ri] * I2V[rj]).sum(1), (CLE[ri] * CLE[rj]).sum(1),
            np.log1p(c), npmi, jac,
            (AISLE_OF[ri] == AISLE_OF[rj]).astype(np.float32),
            (DEPT_OF[ri] == DEPT_OF[rj]).astype(np.float32),
            LOGPOP[ri] + LOGPOP[rj], np.abs(LOGPOP[ri] - LOGPOP[rj])]
    cols += [(STATS[ri, k] + STATS[rj, k]) / 2 for k in range(5)]
    cols += [np.abs(STATS[ri, k] - STATS[rj, k]) for k in range(5)]
    return np.column_stack(cols).astype(np.float32)

clf = joblib.load(CACHE / "reranker_gbm.joblib")
w2v = Word2Vec.load(str(ROOT / "models" / "item2vec.model"))

def top_tower(qr, k):
    sims = Z @ Z[qr]; sims[qr] = -np.inf
    top = np.argpartition(-sims, 100)[:100]
    return top[np.argsort(-sims[top])][:k]

def top_two_stage(qr, k):
    cand = top_tower(qr, 100)
    proba = clf.predict_proba(pair_features(np.full(len(cand), qr), cand))[:, 1]
    return cand[np.argsort(-proba)][:k]

def top_item2vec(qr, k):
    keyq = str(int(VOCAB[qr]))
    raw = w2v.wv.most_similar(keyq, topn=k + 20)
    out = []
    for tok, _ in raw:
        pid = int(tok)
        if pid in PID2ROW:
            out.append(PID2ROW[pid])
        if len(out) == k:
            break
    return np.array(out)

def top_lexical(qr, k):
    aisle = AISLE_OF[qr]
    rows = np.where((AISLE_OF == aisle) & (CNT_OF_ROW >= 50))[0]
    rows = rows[rows != qr]
    qname = id_to_name[int(VOCAB[qr])].lower()
    scores = np.array([fuzz.token_set_ratio(qname, id_to_name[int(VOCAB[r])].lower()) for r in rows])
    return rows[np.argsort(-scores)][:k]

def top_popularity(qr, k):
    aisle = AISLE_OF[qr]
    rows = np.where(AISLE_OF == aisle)[0]
    rows = rows[rows != qr]
    return rows[np.argsort(-CNT_OF_ROW[rows])][:k]

SYSTEMS = {"doppeltower": top_tower, "two_stage": top_two_stage,
           "item2vec": top_item2vec, "lexical": top_lexical, "popularity": top_popularity}

pool = {}   # (pa, pb) -> dict
for qr in queries:
    qpid = int(VOCAB[qr])
    for sysname, fn in SYSTEMS.items():
        for rank, r in enumerate(fn(qr, POOL_DEPTH), 1):
            cpid = int(VOCAB[int(r)])
            pa, pb = min(qpid, cpid), max(qpid, cpid)
            if (pa, pb) in GOLD_PAIRS or pa == pb:
                continue
            e = pool.setdefault((pa, pb), {"query": qpid, "candidate": cpid, "systems": []})
            e["systems"].append(f"{sysname}@{rank}")
print(f"pool: {len(pool)} unique pairs from {len(queries)} queries x 5 systems x top-{POOL_DEPTH} "
      f"({time.time()-t0:.0f}s)")

# ── audit strata ────────────────────────────────────────────────────────────
sw2 = switch_und[switch_und["n_users"] >= 2]
sw2 = sw2[[(min(a, b), max(a, b)) not in GOLD_PAIRS for a, b in zip(sw2.pa, sw2.pb)]]
sw2 = sw2[sw2["pa"].isin(PID2ROW) & sw2["pb"].isin(PID2ROW)]
s3 = sw2.sample(N_S3, random_state=SEED)[["pa", "pb"]].to_numpy()

pop_ok = np.where(CNT_OF_ROW >= 50)[0]
s4 = []
while len(s4) < N_S4:
    a = int(rng.choice(pop_ok))
    same = pop_ok[(AISLE_OF[pop_ok] == AISLE_OF[a]) & (pop_ok != a)]
    if len(same) == 0:
        continue
    b = int(rng.choice(same))
    pa, pb = min(int(VOCAB[a]), int(VOCAB[b])), max(int(VOCAB[a]), int(VOCAB[b]))
    if (pa, pb) in GOLD_PAIRS or (pa, pb) in pool:
        continue
    s4.append((pa, pb))

# ── assemble, blind, shuffle ───────────────────────────────────────────────
rows = []
for (pa, pb), e in pool.items():
    rows.append({"pa": pa, "pb": pb, "stratum": "pool", "query": e["query"],
                 "systems": ";".join(e["systems"])})
for pa, pb in s3:
    if (int(pa), int(pb)) not in pool:
        rows.append({"pa": int(pa), "pb": int(pb), "stratum": "S3_lf_switch", "query": "", "systems": ""})
for pa, pb in s4:
    rows.append({"pa": pa, "pb": pb, "stratum": "S4_random_same_aisle", "query": "", "systems": ""})

prov = pd.DataFrame(rows).drop_duplicates(subset=["pa", "pb"])
prov["lf_flags"] = [lf_flags(a, b) for a, b in zip(prov.pa, prov.pb)]
prov = prov.sample(frac=1, random_state=SEED + 1).reset_index(drop=True)
prov.insert(0, "pair_id", [f"P{i:04d}" for i in range(len(prov))])

aisle_of_pid = dict(zip(products["product_id"], products["aisle_id"]))
blind = pd.DataFrame({
    "pair_id": prov["pair_id"],
    "product_a_name": [id_to_name[p] for p in prov["pa"]],
    "aisle_a": [aisle_name.get(aisle_of_pid.get(p), "?") for p in prov["pa"]],
    "product_b_name": [id_to_name[p] for p in prov["pb"]],
    "aisle_b": [aisle_name.get(aisle_of_pid.get(p), "?") for p in prov["pb"]],
    "is_substitute": "",
})
blind.to_csv(OUT / "benchmark_annotation.csv", index=False)
prov.to_csv(OUT / "benchmark_provenance.csv", index=False)

print(f"\nTOTAL {len(prov)} pairs to annotate "
      f"(pool {sum(prov.stratum == 'pool')}, S3 {sum(prov.stratum == 'S3_lf_switch')}, "
      f"S4 {sum(prov.stratum == 'S4_random_same_aisle')})")
print("novel (no LF) pairs in pool, by system:")
pp = prov[prov.stratum == "pool"]
for s in SYSTEMS:
    m = pp["systems"].str.contains(s) & (pp["lf_flags"] == "none")
    print(f"   {s}: {m.sum()}")
print(f"\nwrote {OUT/'benchmark_annotation.csv'}")
print(f"wrote {OUT/'benchmark_provenance.csv'}  ({time.time()-t0:.0f}s)")
