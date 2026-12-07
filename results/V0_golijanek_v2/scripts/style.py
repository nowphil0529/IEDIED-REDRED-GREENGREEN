"""Common matplotlib style for every ied_v2 figure (Korean text + math symbols)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

plt.rcParams.update({
    "font.family": ["Malgun Gothic", "DejaVu Sans"],   # DejaVu fills symbols Malgun lacks (−, ≈)
    "axes.unicode_minus": False,
    "mathtext.fontset": "dejavusans",
    "figure.dpi": 150,
    "savefig.dpi": 150,
    "axes.grid": True,
    "grid.alpha": 0.3,
})
