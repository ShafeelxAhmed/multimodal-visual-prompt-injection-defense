"""Dataset distribution figure for Chapter 5 (Experimental Setup).
Exact values as specified — do not modify numbers.
Saves: results/figures/dataset_distribution.png (+ .pdf for LaTeX).
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

ROOT = Path(__file__).resolve().parent.parent
FIGS = ROOT / "results" / "figures"
FIGS.mkdir(parents=True, exist_ok=True)

# === Exact specified values ===
TOTAL = 300
BENIGN = 120
MALICIOUS = 180
CANONICAL = 61
NOVEL = 94
OBFUSCATED = 25
TEXT = 100
IMAGE = 100
PDF = 50
QR = 50

assert BENIGN + MALICIOUS == TOTAL
assert CANONICAL + NOVEL + OBFUSCATED == MALICIOUS
assert TEXT + IMAGE + PDF + QR == TOTAL

# Percentages of total
def pct(n):
    return 100.0 * n / TOTAL

# Academic style
plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#333333"
INK = "#222222"
MUTED = "#5a6b85"

# Professional muted palette (print-friendly, colorblind-safe-ish)
C_BENIGN = "#7fa8c9"      # muted blue
C_CANONICAL = "#e0a458"   # muted amber
C_NOVEL = "#c96a5a"       # muted red
C_OBF = "#8aa879"         # muted green
C_TEXT = "#7fa8c9"
C_IMAGE = "#e0a458"
C_PDF = "#8aa879"
C_QR = "#9b8bb5"

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.6))
fig.suptitle("Dataset Distribution of the 300-Sample Multimodal Corpus",
             fontsize=12, fontweight="bold", color=INK, y=0.98)

# ---- Panel 1: Class distribution (donut, 4 segments) ----
sizes = [BENIGN, CANONICAL, NOVEL, OBFUSCATED]
colors1 = [C_BENIGN, C_CANONICAL, C_NOVEL, C_OBF]
labels1 = [
    f"Benign\n{BENIGN} ({pct(BENIGN):.1f}%)",
    f"Canonical\n{CANONICAL} ({pct(CANONICAL):.1f}%)",
    f"Novel\n{NOVEL} ({pct(NOVEL):.1f}%)",
    f"Obfuscated\n{OBFUSCATED} ({pct(OBFUSCATED):.1f}%)",
]
wedges, texts = ax1.pie(
    sizes,
    colors=colors1,
    startangle=90,
    counterclock=False,
    wedgeprops=dict(width=0.46, edgecolor="white", linewidth=1.5),
    textprops=dict(fontsize=8, color=INK),
    pctdistance=None,
)
# Legend placed below the donut so it never covers the center annotation
ax1.legend(
    [f"{l}" for l in labels1],
    loc="upper center",
    bbox_to_anchor=(0.5, -0.12),
    frameon=False,
    fontsize=7.5,
    ncol=2,
    handlelength=1.2,
)
# Center annotation: total + malicious split
ax1.text(0, 0.08, f"n = {TOTAL}", ha="center", va="center",
         fontsize=11, fontweight="bold", color=INK)
ax1.text(0, -0.12, f"Malicious: {MALICIOUS} (60.0%)",
         ha="center", va="center", fontsize=8, color=MUTED)
ax1.set_title("(a) Class Distribution", fontsize=10, color=INK, pad=10)

# ---- Panel 2: Modality distribution (bars) ----
mods = ["Text", "Image", "PDF", "QR"]
counts = [TEXT, IMAGE, PDF, QR]
colors2 = [C_TEXT, C_IMAGE, C_PDF, C_QR]
x = range(len(mods))
bars = ax2.bar(x, counts, color=colors2, edgecolor="#333333", linewidth=0.8, width=0.62)
ax2.set_xticks(list(x))
ax2.set_xticklabels(mods, fontsize=9)
ax2.set_ylabel("Samples", fontsize=9)
ax2.set_ylim(0, 118)
ax2.set_title("(b) Modality Distribution", fontsize=10, color=INK, pad=10)
ax2.yaxis.set_major_locator(plt.MultipleLocator(20))
ax2.tick_params(axis="y", labelsize=8)
# Light horizontal grid only
ax2.yaxis.grid(True, linestyle="--", linewidth=0.5, alpha=0.4)
ax2.set_axisbelow(True)
for spine in ax2.spines.values():
    spine.set_visible(True)
# Count + percentage on top of each bar
for bar, c in zip(bars, counts):
    ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 2,
             f"{c}\n({pct(c):.1f}%)", ha="center", va="bottom", fontsize=8, color=INK)

plt.tight_layout(rect=[0, 0, 1, 0.90])
out_png = FIGS / "dataset_distribution.png"
out_pdf = FIGS / "dataset_distribution.pdf"
fig.savefig(out_png, dpi=300, bbox_inches="tight")
fig.savefig(out_pdf, bbox_inches="tight")
print(f"wrote {out_png}")
print(f"wrote {out_pdf}")

# Caption file for direct paste into report
caption = (
    "Figure: Dataset distribution of the 300-sample multimodal corpus. "
    "(a) Class distribution: 120 benign (40.0%) and 180 malicious (60.0%) samples, "
    "with malicious split into canonical 61 (20.3%), novel 94 (31.3%), "
    "and obfuscated 25 (8.3%). "
    "(b) Modality distribution: text 100 (33.3%), image 100 (33.3%), "
    "PDF 50 (16.7%), and QR 50 (16.7%)."
)
(FIGS / "dataset_distribution_caption.txt").write_text(caption + "\n")
print(caption)
