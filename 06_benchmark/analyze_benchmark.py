"""Analyze the filled benchmark: per-system precision, novel-prediction precision, base rate."""
import re
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = str(Path(__file__).resolve().parent) + "/"
ann = pd.read_csv(ROOT + "benchmark_annotation.csv")
prov = pd.read_csv(ROOT + "benchmark_provenance.csv")
df = prov.merge(ann[["pair_id", "is_substitute"]], on="pair_id")
df["y"] = df["is_substitute"].astype(str).str.strip()

def wilson(k, n, z=1.96):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    d = 1 + z**2/n
    c = (p + z**2/(2*n)) / d
    h = z*np.sqrt(p*(1-p)/n + z**2/(4*n**2)) / d
    return (max(0, c-h), min(1, c+h))

def prec(sub, label="1"):
    dec = sub[sub["y"].isin(["0", "1"])]
    k = (dec["y"] == label).sum(); n = len(dec)
    lo, hi = wilson(k, n)
    return f"{k}/{n} = {k/n:.0%}  [95% CI {lo:.0%}-{hi:.0%}]" if n else "n/a"

SYSTEMS = ["doppeltower", "two_stage", "item2vec", "lexical", "popularity"]
pool = df[df["stratum"] == "pool"]

print("=== Per-system precision@5 on the pool (any pair the system ranked top-5) ===")
for s in SYSTEMS:
    print(f"  {s:12s}: {prec(pool[pool['systems'].str.contains(s, na=False)])}")

print("\n=== NOVEL-prediction precision (system's pool pairs flagged by NO labeling function) ===")
for s in SYSTEMS:
    sub = pool[pool["systems"].str.contains(s, na=False) & (pool["lf_flags"] == "none")]
    print(f"  {s:12s}: {prec(sub)}")

print("\n=== Audit strata ===")
print(f"  S3 LF-SWITCH re-measure : {prec(df[df['stratum']=='S3_lf_switch'])}")
print(f"  S4 base rate (rand aisle): {prec(df[df['stratum']=='S4_random_same_aisle'])}")
print(f"  '?' share overall        : {(df['y']=='?').mean():.1%}")
