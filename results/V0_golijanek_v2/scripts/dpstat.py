"""One rule for the reported dp of every run (used by s6, s8, build_report).
- residuals reached 1e-9 before the iteration cap      -> final value ("converged")
- cap reached, dp still moving one way (< 20 direction  -> final value ("slowly converging")
  changes in the last 2000 iterations)
- cap reached, dp oscillating                          -> mean of the last 1000 iterations ("oscillating")
"""
import os

import numpy as np

SOL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "05_solve")


def dp_value(cid, cap):
    h = np.loadtxt(os.path.join(SOL, f"hist_{cid}.out"), skiprows=3)
    pu, pd = h[:, 1], h[:, 2]
    dp = pu - pd
    n = len(dp)
    if n < cap:
        return dict(state="converged", dp=float(dp[-1]), p_up=float(pu[-1]), p_dn=float(pd[-1]), lo=float(dp[-1]),
                    hi=float(dp[-1]), std=0.0, iterations=n)
    tail = dp[-2000:]
    s = np.sign(np.diff(tail))
    flips = int(np.sum(s[1:] != s[:-1]))
    if flips < 20:
        return dict(state="slow", dp=float(dp[-1]), p_up=float(pu[-1]), p_dn=float(pd[-1]), lo=float(tail.min()),
                    hi=float(tail.max()), std=0.0, iterations=n, drift=float(tail[-1] - tail[0]))
    t = dp[-1000:]
    return dict(state="oscillating", dp=float(t.mean()), p_up=float(pu[-1000:].mean()), p_dn=float(pd[-1000:].mean()),
                lo=float(t.min()), hi=float(t.max()), std=float(t.std()), iterations=n)
