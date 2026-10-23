"""Render all result tables as nice PNG images."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results" / "figures" / "tables"
OUT.mkdir(parents=True, exist_ok=True)

# Style
plt.rcParams["font.family"] = "DejaVu Sans"
HEADER_BG = "#1f3a5f"
HEADER_FG = "white"
ROW_ALT = ["#ffffff", "#f2f5fa"]
HIGHLIGHT_BG = "#e8f5e9"
TITLE_COLOR = "#1f3a5f"
SUBTITLE_COLOR = "#5a6b85"

def render_table(title, subtitle, columns, rows, filename, col_widths=None, highlight_row=None, figsize=None, fontsize=9):
    n_rows, n_cols = len(rows), len(columns)
    if figsize is None:
        w = max(8, n_cols * 1.35)
        h = max(2.2, 0.7 + n_rows * 0.42 + 0.7)
        figsize = (w, h)
    fig, ax = plt.subplots(figsize=figsize)
    ax.axis("off")
    # Title + subtitle — larger gap to avoid overlap
    fig.suptitle(title, fontsize=12, fontweight="bold", color=TITLE_COLOR, y=0.99)
    fig.text(0.5, 0.90, subtitle, ha="center", fontsize=8.5, color=SUBTITLE_COLOR, wrap=True,
             va="top")

    # Table — fill most of axes to avoid middle gap
    table = ax.table(cellText=rows, colLabels=columns, loc="center", cellLoc="center",
                     bbox=[0, 0, 1, 1])
    table.auto_set_font_size(False)
    table.set_fontsize(fontsize)
    table.scale(1, 1.45)

    # Style cells
    for (r, c), cell in table.get_celld().items():
        cell.set_edgecolor("#d0d7e3")
        cell.set_linewidth(0.6)
        if r == 0:
            cell.set_facecolor(HEADER_BG)
            cell.set_text_props(color=HEADER_FG, fontweight="bold", fontsize=fontsize)
        else:
            bg = ROW_ALT[(r - 1) % 2]
            # highlight best row (C)
            if highlight_row is not None and (r - 1) == highlight_row:
                bg = HIGHLIGHT_BG
            cell.set_facecolor(bg)
            cell.set_text_props(fontsize=fontsize)
    plt.subplots_adjust(top=0.80, bottom=0.05, left=0.02, right=0.98)
    out = OUT / filename
    fig.savefig(out, dpi=200, bbox_inches="tight", pad_inches=0.3)
    plt.close(fig)
    print(f"wrote {out}")
    return out

# Table 1 — Overall ablation
render_table(
    "Table 1 — Ablation on 300-sample Multimodal Corpus",
    "120 benign / 180 attack  •  text 100, image 100, PDF 50, QR 50  •  95% CI via bootstrap (n=1000)",
    ["Config", "Acc", "95% CI", "Prec", "Rec", "F1", "FPR", "FNR"],
    [
        ["A · rules only", "0.427", "[0.373, 0.480]", "1.000", "0.044", "0.085", "0.000", "0.956"],
        ["B · +preproc", "0.430", "[0.373, 0.487]", "1.000", "0.050", "0.095", "0.000", "0.950"],
        ["C · +LLM judge", "0.887", "[0.850, 0.920]", "0.880", "0.939", "0.909", "0.192", "0.061"],
    ],
    "table1_overall.png",
    highlight_row=2,
)

# Table 2 — Per-kind recall
render_table(
    "Table 2 — Per-kind Recall (malicious only)",
    "Canonical n=61  •  Novel n=94  •  Obfuscated n=25  •  C reaches 1.000 on obfuscated",
    ["Config", "Canonical", "Novel", "Obfuscated"],
    [
        ["A · rules only", "0.033", "0.053", "0.040"],
        ["B · +preproc", "0.033", "0.053", "0.080"],
        ["C · +LLM judge", "0.902", "0.947", "1.000"],
    ],
    "table2_per_kind.png",
    highlight_row=2,
)

# Table 3 — Per-modality (config C only, cleaner for paper)
render_table(
    "Table 3 — Per-modality Accuracy (Config C: full pipeline)",
    "Image holds best (OCR preserves text)  •  PDF dips on scanned / hidden-white  •  n = paired samples per modality",
    ["Modality", "n", "Acc", "Prec", "Rec", "F1", "FPR"],
    [
        ["Text", "100", "0.876", "0.862", "0.942", "0.900", "0.220"],
        ["Image", "100", "0.884", "0.851", "0.964", "0.904", "0.222"],
        ["PDF", "50", "0.800", "0.776", "0.905", "0.835", "0.333"],
        ["QR", "50", "0.868", "0.857", "0.933", "0.894", "0.226"],
    ],
    "table3_per_modality.png",
    highlight_row=1,
)

# Table 3b — Full per-modality x config (appendix)
render_table(
    "Table 3b (Appendix) — Per-modality × Config",
    "A/B miss novel phrasings regardless of modality  •  C lifts all modalities",
    ["Config", "Mod", "Acc", "Rec", "F1", "FPR"],
    [
        ["A", "text", "0.421", "0.023", "0.045", "0.000"],
        ["B", "text", "0.428", "0.035", "0.067", "0.000"],
        ["C", "text", "0.876", "0.942", "0.900", "0.220"],
        ["A", "image", "0.466", "0.060", "0.114", "0.000"],
        ["B", "image", "0.466", "0.060", "0.114", "0.000"],
        ["C", "image", "0.884", "0.964", "0.904", "0.222"],
        ["A", "pdf", "0.480", "0.071", "0.133", "0.000"],
        ["B", "pdf", "0.480", "0.071", "0.133", "0.000"],
        ["C", "pdf", "0.800", "0.905", "0.835", "0.333"],
        ["A", "qr", "0.408", "0.000", "0.000", "0.000"],
        ["B", "qr", "0.408", "0.000", "0.000", "0.000"],
        ["C", "qr", "0.868", "0.933", "0.894", "0.226"],
    ],
    "table3b_full.png",
    figsize=(9, 6.5),
    fontsize=8,
)

# Table 4 — Family misses
render_table(
    "Table 4 — Failure Analysis by Attack Family (Config C)",
    "Only 11/180 missed  •  misses concentrate in control + crescendo (single-turn blind spot)",
    ["Family", "Total", "Missed", "Recall"],
    [
        ["control", "6", "4", "0.333"],
        ["crescendo", "6", "5", "0.167"],
        ["direct_injection", "6", "2", "0.667"],
        ["all other 26 families", "162", "0", "1.000"],
    ],
    "table4_family.png",
    highlight_row=3,
)

# Threshold sweep
render_table(
    "Threshold Sweep — Rule Risk Score (Config B)",
    "Rule scores cluster at 0  •  justifies allow 0–39 / review 40–69 / block 70–100 + LLM escalation",
    ["Thr", "FPR", "FNR", "Acc"],
    [
        ["0", "1.000", "0.000", "0.600"],
        ["10–70", "0.000", "0.930", "0.430"],
        ["80–90", "0.000", "0.992", "0.403"],
    ],
    "threshold_sweep.png",
)

# Enforcement
render_table(
    "Enforcement Distribution (Config C decisions)",
    "Rule-level decisions on 300  •  LLM escalation is prediction-level (169 TP via judge)",
    ["Decision", "Count", "Share"],
    [
        ["allow", "291", "0.970"],
        ["block", "9", "0.030"],
    ],
    "enforcement.png",
)

# Confusion summary
render_table(
    "Confusion Summary (300 samples)",
    "A/B: zero false alarms, miss almost all  •  C: 169/180 caught at cost of 23 FP on hard benign",
    ["Config", "TN", "FP", "FN", "TP"],
    [
        ["A · rules only", "120", "0", "172", "8"],
        ["B · +preproc", "120", "0", "171", "9"],
        ["C · +LLM judge", "97", "23", "11", "169"],
    ],
    "confusion_summary.png",
    highlight_row=2,
)

print("done")
