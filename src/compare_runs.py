"""Rank every scored run by strict F1 (the README results table comes from this)."""
import glob

import pandas as pd

rows = []
for f in glob.glob("results/*/scores_overall.csv"):
    run = f.split("/")[1]
    d = pd.read_csv(f).set_index("level")
    rows.append({
        "run": run,
        "strict_P": d.loc["strict", "precision"],
        "strict_R": d.loc["strict", "recall"],
        "strict_F1": d.loc["strict", "f1"],
        "parent_F1": d.loc["parent", "f1"],
        "answers": int(d.loc["strict", "tp"] + d.loc["strict", "fp"]),
    })

table = pd.DataFrame(rows).sort_values("strict_F1", ascending=False)
print(table.to_string(index=False))
