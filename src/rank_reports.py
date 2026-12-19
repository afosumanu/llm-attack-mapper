"""Rank the reports within one run by strict F1, to pick the best and worst for heatmaps.

Usage: python3 src/rank_reports.py --run grounded
Only reports whose answer key has at least --min-key techniques are ranked (default 10),
because a score on 3-5 techniques is too small to mean much.
"""
import argparse

import pandas as pd

parser = argparse.ArgumentParser()
parser.add_argument("--run", required=True)
parser.add_argument("--min-key", type=int, default=10)
args = parser.parse_args()

d = pd.read_csv(f"results/{args.run}/scores_by_report.csv")
d = d[d.level == "strict"].copy()
d["key_size"] = d.tp + d.fn
d = d[d.key_size >= args.min_key].sort_values("f1")

print(d[["report_id", "f1", "precision", "recall", "tp", "fp", "fn", "key_size"]].to_string(index=False))
print(f"\nWorst: {d.iloc[0].report_id}   Best: {d.iloc[-1].report_id}")
