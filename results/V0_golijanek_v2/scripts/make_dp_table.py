"""Write 05_solve/dp_table.json: one row per Workbench design point.
DP0 is the project's current point (S3_4, parabolic inlet). Extra rows: uniform-inlet comparisons."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import cases as K  # noqa: E402

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = []
for c in K.cfd_cases():
    rows.append(dict(id=c["id"], rho=round(c["rho"], 4), mu=round(c["mu"], 8), U=round(c["U"], 7), profile=1))
# DP0 must be S3_4 parabolic (already in the project) -> put it first
rows.sort(key=lambda r: r["id"] != "S3_4")
for cid in ("S3_4", "S1_9"):   # uniform-inlet comparisons (low and high entrance-length demand)
    r = dict([x for x in rows if x["id"] == cid][0])
    r.update(id=cid + "_uniform", profile=0)
    rows.append(r)
json.dump(rows, open(os.path.join(W, "05_solve", "dp_table.json"), "w"), indent=1)
for i, r in enumerate(rows):
    print(i, r)
