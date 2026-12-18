"""Build an ATT&CK Navigator layer comparing AI output with the answer key."""
import argparse
import json
from pathlib import Path

import pandas as pd

parser = argparse.ArgumentParser()
parser.add_argument("--run", required=True)
parser.add_argument("--report", required=True)
args = parser.parse_args()

gold = set(pd.read_csv(f"data/gold/{args.report}.csv")["technique_id"].str.upper())
preds = pd.read_csv(f"results/{args.run}/{args.report}.csv").drop_duplicates("technique_id")
ai = dict(zip(preds["technique_id"], preds["evidence"]))

GREEN, ORANGE, GRAY = "#66bb6a", "#ffa726", "#bdbdbd"
techniques = []
for tid in sorted(set(ai) | gold):
    if tid in ai and tid in gold:
        color, note = GREEN, "AI and CISA. Evidence: " + str(ai[tid])
    elif tid in ai:
        color, note = ORANGE, "AI only. Evidence: " + str(ai[tid])
    else:
        color, note = GRAY, "In CISA's key; AI missed it"
    techniques.append({"techniqueID": tid, "color": color, "comment": note,
                       "showSubtechniques": True})

layer = {
    "name": f"{args.report}: AI vs CISA ({args.run})",
    "versions": {"layer": "4.5"},
    "domain": "enterprise-attack",
    "description": "Green = both, orange = AI only, gray = missed by AI",
    "techniques": techniques,
    "legendItems": [{"label": "AI and CISA", "color": GREEN},
                    {"label": "AI only", "color": ORANGE},
                    {"label": "Missed by AI", "color": GRAY}],
}
out = Path("results") / args.run / f"{args.report}_layer.json"
out.write_text(json.dumps(layer, indent=2))
print(f"Saved {out}")