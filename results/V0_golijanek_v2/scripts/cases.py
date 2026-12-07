"""Single source of truth for ied_v2: geometry, paper Table 1 (36 points), the 12 CFD cases.

Paper: Golijanek-Jedrzejczyk & Mrowiec, "Cylindrical orifice testing in laminar flow with the
orifice diameter ratio beta = 0.5", Sci. Rep. 13:15411 (2023).
"""
import math

# ---------------- geometry [m] (paper Fig. 1a, Fig. 2) ----------------
D = 0.050             # pipe inner diameter, DN50 (exact ID assumed 50.0 mm)
d = 0.025             # orifice bore, 25 +/- 0.01 mm
L = 0.025             # bore length, 25 +/- 0.1 mm
R, RO = D / 2, d / 2
BETA = d / D
L_UP = 30 * D         # ASSUMPTION from Fig. 2 schematic
L_DN = 20 * D         # ASSUMPTION from Fig. 2 schematic
A_PIPE = math.pi * D ** 2 / 4
A_ORI = math.pi * d ** 2 / 4
TAP = 0.0005          # corner-tap sampling strip on the pipe wall next to each face [m]

C_PAPER = 0.8036      # paper's constant C for Re 450-950
TOL = 0.02            # paper's +/-2 % tolerance band

# ---------------- paper Table 1: (q [dm3/s], dp [kPa], Re, C) ----------------
SERIES = {
    "S1": dict(T=48.89, nu=13.37, rho=846.2, alpha=0.6462, gamma=0.5323, pts=[
        (0.1695, 0.0824, 323.2, 0.7576), (0.2208, 0.1327, 419.2, 0.7783), (0.2720, 0.1944, 518.0, 0.7918),
        (0.3060, 0.2426, 583.0, 0.7973), (0.3397, 0.2961, 647.3, 0.8014), (0.3722, 0.3527, 709.8, 0.8045),
        (0.4063, 0.4182, 775.0, 0.8066), (0.4415, 0.4923, 840.6, 0.8078), (0.4833, 0.5896, 922.6, 0.8080)]),
    "S2": dict(T=44.35, nu=15.27, rho=849.3, alpha=0.6462, gamma=0.5388, pts=[
        (0.1698, 0.0849, 283.5, 0.7496), (0.2206, 0.1362, 366.2, 0.7688), (0.2725, 0.1995, 453.1, 0.7846),
        (0.3054, 0.2458, 510.0, 0.7922), (0.3390, 0.2992, 566.4, 0.7970), (0.3734, 0.3595, 623.1, 0.8008),
        (0.4076, 0.4253, 681.1, 0.8037), (0.4408, 0.4945, 737.0, 0.8061), (0.4832, 0.5916, 806.9, 0.8080)]),
    "S3": dict(T=35.10, nu=21.00, rho=855.6, alpha=0.6392, gamma=0.5516, pts=[
        (0.1715, 0.0932, 208.5, 0.7251), (0.2212, 0.1458, 268.3, 0.7478), (0.2715, 0.2101, 328.6, 0.7645),
        (0.3064, 0.2613, 371.4, 0.7736), (0.3403, 0.3175, 412.2, 0.7795), (0.3731, 0.3759, 451.8, 0.7854),
        (0.4082, 0.4431, 494.8, 0.7916), (0.4426, 0.5159, 537.6, 0.7954), (0.4835, 0.6090, 588.1, 0.7997)]),
    "S4": dict(T=25.11, nu=33.25, rho=862.5, alpha=0.6257, gamma=0.5711, pts=[
        (0.1706, 0.1043, 121.5, 0.6851), (0.2221, 0.1611, 173.6, 0.7207), (0.2724, 0.2320, 200.5, 0.7332),
        (0.3061, 0.2852, 229.1, 0.7428), (0.3399, 0.3424, 260.2, 0.7529), (0.3735, 0.4043, 294.5, 0.7612),
        (0.4079, 0.4722, 329.2, 0.7689), (0.4420, 0.5467, 366.0, 0.7742), (0.4836, 0.6415, 412.4, 0.7819)]),
}
COLORS = {"S1": "#c0392b", "S2": "#d68910", "S3": "#1e8449", "S4": "#2471a3"}

# 12 CFD cases: low / mid / high Re of each series (index into pts)
PICK = {"S1": (0, 3, 8), "S2": (0, 3, 8), "S3": (0, 3, 8), "S4": (0, 4, 8)}


def discharge_coeff(q, dp, rho):
    """Paper Eq. (1), SI units, eps = 1."""
    return q * math.sqrt(1 - BETA ** 4) / (A_ORI * math.sqrt(2 * dp / rho))


def nu_point(s, i):
    """Kinematic viscosity [m2/s] for point i. S1-S3: series mean (Re matches it within 0.5 %).
    S4: back-calculated from the tabulated Re, because the oil warmed during that series."""
    q, _, re, _ = SERIES[s]["pts"][i]
    if s == "S4":
        return 4 * q * 1e-3 / (math.pi * D * re)
    return SERIES[s]["nu"] * 1e-6


def all_points():
    out = []
    for s, v in SERIES.items():
        for i, (q, dp, re, c) in enumerate(v["pts"]):
            out.append(dict(series=s, i=i, T=v["T"], rho=v["rho"], nu=nu_point(s, i), q=q * 1e-3,
                            dp=dp * 1e3, Re=re, C=c))
    return out


def cfd_cases():
    out = []
    for s, idx in PICK.items():
        for i in idx:
            p = [x for x in all_points() if x["series"] == s and x["i"] == i][0]
            U = p["q"] / A_PIPE
            p.update(id=f"{s}_{i + 1}", U=U, mu=p["rho"] * p["nu"], Re_calc=U * D / p["nu"])
            out.append(p)
    return out


if __name__ == "__main__":
    for c in cfd_cases():
        print(f"{c['id']:6s} T={c['T']:5.2f}C rho={c['rho']:.1f} nu={c['nu']*1e6:6.2f}cSt mu={c['mu']:.6f} "
              f"U={c['U']:.6f} Re={c['Re_calc']:6.1f} (paper {c['Re']}) dp_exp={c['dp']:.1f}Pa C_exp={c['C']}")
