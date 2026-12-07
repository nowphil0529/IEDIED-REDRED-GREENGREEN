"""Write 05_solve/jobs.json from dp_table.json. Base case = the Workbench Fluent Setup output (identical setup)."""
import json
import os
import sys

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "C:/cfdwork/ied_v2/05_solve/base_medium.cas.h5"
rows = json.load(open(os.path.join(W, "05_solve", "dp_table.json")))
which = sys.argv[1] if len(sys.argv) > 1 else "all"
jobs = []
for r in rows:
    if which == "all" or r["id"] in which.split(","):
        jobs.append(dict(r, base=BASE, mesh="medium", iters=int(os.environ.get("ITERS", "12000"))))
json.dump(jobs, open(os.path.join(W, "05_solve", "jobs.json"), "w"), indent=1)
print(len(jobs), "jobs:", [j["id"] for j in jobs])

