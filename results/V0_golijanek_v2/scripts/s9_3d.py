"""3D pictures made by revolving the axisymmetric 2D result about the x axis (matplotlib).
Outputs: 06_results/fig9_3d_velocity_<id>.png, fig9_3d_pressure_<id>.png, fig9_3d_mesh.png"""
import csv
import os
import sys

import numpy as np
from scipy.interpolate import griddata

sys.path.insert(0, os.path.dirname(__file__))
import style  # noqa: E402,F401
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import cm, colors  # noqa: E402
import cases as K  # noqa: E402

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV, OUT = os.path.join(W, "06_results", "csv"), os.path.join(W, "06_results")
R, RO = 25.0, 12.5
CS = {c["id"]: c for c in K.cfd_cases()}


def read_csv(path):
    with open(path) as f:
        rd = csv.reader(f)
        head = [h.strip() for h in next(rd)]
        data = np.array([[float(v) for v in row] for row in rd if row])
    return {h: data[:, i] for i, h in enumerate(head)}


def field(cid, xlim=(-40, 140)):
    d = read_csv(os.path.join(CSV, f"{cid}_field.csv"))
    x, y = d["x-coordinate"] * 1000, d["y-coordinate"] * 1000
    k = (x > xlim[0] - 3) & (x < xlim[1] + 3)
    gx, gr = np.meshgrid(np.linspace(*xlim, 360), np.linspace(0, R, 70))
    out = {}
    for key, col in (("v", "velocity-magnitude"), ("p", "pressure")):
        g = griddata((x[k], y[k]), d[col][k], (gx, gr), method="linear")
        g[(gx > 0) & (gx < 25) & (gr > RO)] = np.nan
        out[key] = g
    return gx, gr, out


def plate(ax, alpha=0.9):
    th = np.linspace(np.pi * 0.5, np.pi * 2.0, 60)            # 270 deg cut-away
    rr = np.linspace(RO, R, 6)
    for xf in (0.0, 25.0):
        T, Rr = np.meshgrid(th, rr)
        ax.plot_surface(np.full_like(T, xf), Rr * np.cos(T), Rr * np.sin(T), color="#9aa1a8", alpha=alpha, linewidth=0, shade=True)
    xx = np.linspace(0, 25, 6)
    X, T = np.meshgrid(xx, th)
    ax.plot_surface(X, RO * np.cos(T), RO * np.sin(T), color="#7d848b", alpha=alpha, linewidth=0, shade=True)
    ax.plot_surface(X, R * np.cos(T), R * np.sin(T), color="#9aa1a8", alpha=alpha, linewidth=0, shade=True)


def pipe(ax, xlim):
    th = np.linspace(np.pi * 0.5, np.pi * 2.0, 60)
    xx = np.linspace(*xlim, 30)
    X, T = np.meshgrid(xx, th)
    ax.plot_wireframe(X, R * np.cos(T), R * np.sin(T), rstride=6, cstride=3, color="#8a96a3", linewidth=0.3, alpha=0.5)


def setup(ax, xlim):
    ax.set_box_aspect((xlim[1] - xlim[0], 2 * R, 2 * R))
    ax.set_xlim(*xlim)
    ax.set_ylim(-R, R)
    ax.set_zlim(-R, R)
    ax.view_init(elev=22, azim=-58)
    ax.set_axis_off()


def velocity3d(cid, key="v", label="속도 크기 / U", cmap="viridis", name="velocity"):
    xlim = (-40, 140)
    gx, gr, F = field(cid, xlim)
    U = CS[cid]["U"]
    data = F["v"] / U if key == "v" else F["p"]
    vals = data[np.isfinite(data)]
    norm = colors.Normalize(np.percentile(vals, 1), np.percentile(vals, 99))
    cmp = plt.get_cmap(cmap)
    fig = plt.figure(figsize=(12, 6.2))
    ax = fig.add_subplot(111, projection="3d")
    # meridional plane z = 0, both halves (y = +r and y = -r)
    for sgn in (1, -1):
        fc = cmp(norm(np.nan_to_num(data, nan=np.nanmin(vals))))
        fc[np.isnan(data)] = (0, 0, 0, 0)
        ax.plot_surface(gx, sgn * gr, np.zeros_like(gx), facecolors=fc, rstride=1, cstride=2, linewidth=0, shade=False)
    # circular cross-sections (axisymmetric -> colour depends on r only), quarter left open
    for xs in (-25.0, 12.5, 50.0, 110.0):
        j = np.argmin(np.abs(gx[0] - xs))
        prof = data[:, j]
        th = np.linspace(np.pi * 0.5, np.pi * 2.0, 80)
        rr = gr[:, 0]
        Rr, T = np.meshgrid(rr, th, indexing="ij")
        fc = cmp(norm(np.nan_to_num(np.repeat(prof[:, None], len(th), 1), nan=np.nanmin(vals))))
        fc[np.isnan(np.repeat(prof[:, None], len(th), 1))] = (0, 0, 0, 0)
        ax.plot_surface(np.full_like(Rr, xs), Rr * np.cos(T), Rr * np.sin(T), facecolors=fc, linewidth=0, shade=False)
    plate(ax)
    pipe(ax, xlim)
    setup(ax, xlim)
    m = cm.ScalarMappable(norm=norm, cmap=cmp)
    fig.colorbar(m, ax=ax, shrink=0.55, pad=0.0, label=label)
    ax.set_title(f"{cid} (Re {CS[cid]['Re_calc']:.0f}) 3D: 중앙 단면 + 원형 단면 4개 (x = −25, 12.5, 50, 110 mm), 회색 = 오리피스 판",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, f"fig9_3d_{name}_{cid}.png"), dpi=150, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


def mesh3d():
    """Medium-mesh lines near the orifice, revolved: axial lines at a few angles + rings at every few x stations."""
    import math
    def stations(L, n, h0, start):        # geometric spacing like the Meshing bias
        lo, hi = 1 + 1e-12, 2.0
        for _ in range(200):
            q = 0.5 * (lo + hi)
            lo, hi = (q, hi) if h0 * (q ** n - 1) / (q - 1) < L else (lo, q)
        d = h0 * q ** np.arange(n)
        return start + np.concatenate([[0], np.cumsum(d)])
    xu = -stations(1499.5, 300, 0.1, 0)[::-1] - 0.5
    xd = 25.5 + stations(999.5, 500, 0.1, 0)
    xb = np.concatenate([stations(12.5, 25, 0.1, 0), 25 - stations(12.5, 25, 0.1, 0)[::-1][1:]])
    xs = np.concatenate([xu, np.linspace(-0.5, 0, 6)[1:], xb[1:], np.linspace(25, 25.5, 6)[1:], xd[1:]])
    rc = RO - stations(12.5, 40, 0.1, 0)[::-1]
    ra = np.concatenate([RO + stations(6.25, 20, 0.1, 0), R - stations(6.25, 20, 0.1, 0)[::-1][1:]])
    rs = np.unique(np.concatenate([rc, ra]))
    xlim = (-30, 60)
    xs = xs[(xs >= xlim[0]) & (xs <= xlim[1])]
    fig = plt.figure(figsize=(12, 6.2))
    ax = fig.add_subplot(111, projection="3d")
    # meridional mesh on the cut faces (theta = 90 and 360 deg) -> lines in the y-z planes
    for th in (np.pi * 0.5, np.pi * 2.0):
        c, s = math.cos(th), math.sin(th)
        for x in xs[::2]:
            r = rs if (x <= 0 or x >= 25) else rs[rs <= RO + 1e-9]
            ax.plot([x, x], [r[0] * c, r[-1] * c], [r[0] * s, r[-1] * s], color="#1b5f8c", lw=0.25)
        for r in rs[::2]:
            if r <= RO + 1e-9:
                ax.plot([xlim[0], xlim[1]], [r * c, r * c], [r * s, r * s], color="#1b5f8c", lw=0.25)
            else:
                for a, b in ((xlim[0], 0), (25, xlim[1])):
                    ax.plot([a, b], [r * c, r * c], [r * s, r * s], color="#1b5f8c", lw=0.25)
    # revolved rings on the pipe wall at every 4th axial station
    th = np.linspace(np.pi * 0.5, np.pi * 2.0, 60)
    for x in xs[::4]:
        r = R if (x <= 0 or x >= 25) else RO
        ax.plot(np.full_like(th, x), r * np.cos(th), r * np.sin(th), color="#8a96a3", lw=0.3)
    plate(ax, alpha=0.55)
    setup(ax, xlim)
    ax.set_title("medium 메시를 축 둘레로 돌려 본 모습 (계산은 2D 단면 한 장, 3D 는 축대칭으로 대신함)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig9_3d_mesh.png"), dpi=150, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


for cid in ("S3_4", "S1_9"):
    velocity3d(cid)
    velocity3d(cid, key="p", label="정압 [Pa]", cmap="RdYlBu_r", name="pressure")
mesh3d()
print("ok")
