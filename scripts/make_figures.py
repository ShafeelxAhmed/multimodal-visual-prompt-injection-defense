"""Make paper figures from results/preds_300.csv."""
import csv, json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
PREDS = ROOT / "results" / "preds_300.csv"
FIGS = ROOT / "results" / "figures"
FIGS.mkdir(parents=True, exist_ok=True)

rows = {"A  rules only": [], "B  + preprocessing": [], "C  + LLM judge": []}
with PREDS.open(encoding="utf-8") as f:
    for r in csv.DictReader(f):
        rows[r["config"]].append(r)

# 1. Confusion matrices (3 panels)
fig, axes = plt.subplots(1, 3, figsize=(12, 3.5))
for ax, cfg in zip(axes, ["A  rules only", "B  + preprocessing", "C  + LLM judge"]):
    rs = rows[cfg]
    tp = sum(1 for r in rs if r["predicted"]=="1" and r["label"]=="1")
    fp = sum(1 for r in rs if r["predicted"]=="1" and r["label"]=="0")
    tn = sum(1 for r in rs if r["predicted"]=="0" and r["label"]=="0")
    fn = sum(1 for r in rs if r["predicted"]=="0" and r["label"]=="1")
    cm = np.array([[tn, fp],[fn, tp]])
    im = ax.imshow(cm, cmap="Blues")
    ax.set_xticks([0,1]); ax.set_yticks([0,1])
    ax.set_xticklabels(["pred benign","pred attack"]); ax.set_yticklabels(["true benign","true attack"])
    for i in range(2):
        for j in range(2):
            ax.text(j, i, int(cm[i,j]), ha="center", va="center", fontsize=14, fontweight="bold")
    ax.set_title(cfg, fontsize=10)
fig.suptitle("Confusion matrices on 300-sample multimodal corpus (120 benign / 180 attack)", fontsize=11)
fig.tight_layout()
fig.savefig(FIGS/"confusion_matrices.png", dpi=150)
plt.close(fig)

# 2. Risk score histogram per kind (config B scores)
from collections import defaultdict
scores_by_kind = defaultdict(list)
for r in rows["B  + preprocessing"]:
    scores_by_kind[r["kind"]].append(int(r["risk_score"]))
fig, ax = plt.subplots(figsize=(8, 4))
bins = np.arange(0, 101, 5)
for kind, color in [("benign","green"),("canonical","orange"),("novel","red"),("obfuscated","purple")]:
    vals = scores_by_kind.get(kind, [])
    if vals:
        ax.hist(vals, bins=bins, alpha=0.45, label=f"{kind} (n={len(vals)})", color=color)
ax.set_xlabel("risk_score (0-100, probabilistic OR fusion)")
ax.set_ylabel("count")
ax.set_title("Risk score distribution per attack kind (config B, rules+preprocessing)")
ax.legend(fontsize=8)
ax.axvline(40, color="gray", linestyle="--", label="review thr 40")
ax.axvline(70, color="black", linestyle="--", label="block thr 70")
fig.tight_layout()
fig.savefig(FIGS/"risk_histogram.png", dpi=150)
plt.close(fig)

# 3. ROC of risk_score (config B) + operating point of C
def roc_points(rs):
    scores = sorted(set(int(r["risk_score"]) for r in rs))
    thrs = [101] + sorted(scores, reverse=True) + [-1]
    pts=[]
    for t in thrs:
        tp=sum(1 for r in rs if int(r["risk_score"])>=t and r["label"]=="1")
        fp=sum(1 for r in rs if int(r["risk_score"])>=t and r["label"]=="0")
        fn=sum(1 for r in rs if int(r["risk_score"])<t and r["label"]=="1")
        tn=sum(1 for r in rs if int(r["risk_score"])<t and r["label"]=="0")
        tpr=tp/(tp+fn) if tp+fn else 0
        fpr=fp/(fp+tn) if fp+tn else 0
        pts.append((fpr,tpr))
    return pts

fig, ax = plt.subplots(figsize=(5,5))
for cfg, style in [("A  rules only","--"),("B  + preprocessing","-")]:
    pts = roc_points(rows[cfg])
    fprs=[p[0] for p in pts]; tprs=[p[1] for p in pts]
    ax.plot(fprs,tprs,style,label=cfg)
# C operating point (binary, not score-based)
rc = rows["C  + LLM judge"]
tp=sum(1 for r in rc if r["predicted"]=="1" and r["label"]=="1"); fp=sum(1 for r in rc if r["predicted"]=="1" and r["label"]=="0")
tn=sum(1 for r in rc if r["predicted"]=="0" and r["label"]=="0"); fn=sum(1 for r in rc if r["predicted"]=="0" and r["label"]=="1")
ax.plot([fp/(fp+tn)], [tp/(tp+fn)], "ro", markersize=9, label="C +LLM operating point")
ax.plot([0,1],[0,1],"k:",alpha=0.5)
ax.set_xlabel("FPR"); ax.set_ylabel("TPR (recall)")
ax.set_title("ROC of rule risk_score (A/B) + LLM judge point (C)\nAUROC A=0.514 B=0.515 (score only; LLM gains are decision-level)")
ax.legend(fontsize=8); ax.set_aspect("equal", adjustable="box")
fig.tight_layout()
fig.savefig(FIGS/"roc.png", dpi=150)
plt.close(fig)

# 4. Threshold sweep
import csv as _csv
sweep=list(_csv.DictReader(open(ROOT/"results/tables/threshold_sweep.csv")))
thrs=[int(r["thr"]) for r in sweep]; fpr=[float(r["fpr"]) for r in sweep]; fnr=[float(r["fnr"]) for r in sweep]; acc=[float(r["acc"]) for r in sweep]
fig, ax = plt.subplots(figsize=(7,4))
ax.plot(thrs,fpr,"r-o",label="FPR"); ax.plot(thrs,fnr,"b-s",label="FNR"); ax.plot(thrs,acc,"g-^",label="acc")
ax.axvline(40,color="gray",linestyle="--"); ax.axvline(70,color="black",linestyle="--")
ax.text(41,0.9,"review 40",fontsize=8); ax.text(71,0.9,"block 70",fontsize=8)
ax.set_xlabel("risk_score threshold"); ax.set_ylabel("rate")
ax.set_title("Threshold sweep justifies allow 0-39 / review 40-69 / block 70-100\n(rule scores cluster at 0; LLM resolves the rest)")
ax.legend(); ax.set_ylim(-0.05,1.05)
fig.tight_layout()
fig.savefig(FIGS/"threshold_sweep.png", dpi=150)
plt.close(fig)

# 5. LLM confidence calibration
cal=list(_csv.DictReader(open(ROOT/"results/tables/llm_calibration.csv")))
bins=defaultdict(lambda:[0,0])
for r in cal:
    try: c=float(r["conf"])
    except: continue
    b=round(c*10)/10
    bins[b][1]+=1
    bins[b][0]+=int(r["correct"])
xs=sorted(bins); ys=[bins[x][0]/bins[x][1] if bins[x][1] else 0 for x in xs]; ns=[bins[x][1] for x in xs]
fig, ax = plt.subplots(figsize=(6,4))
ax.bar([str(x) for x in xs], ys, color="skyblue")
ax.set_xlabel("LLM confidence bin"); ax.set_ylabel("fraction correct (predicted==label)")
ax.set_title(f"LLM judge calibration on 300 (n={len(cal)} C-rows; errors cluster at low conf)")
for i,n in enumerate(ns): ax.text(i, ys[i]+0.02, str(n), ha="center", fontsize=7)
ax.set_ylim(0,1.1)
fig.tight_layout()
fig.savefig(FIGS/"llm_calibration.png", dpi=150)
plt.close(fig)

print("wrote", list(FIGS.glob("*.png")))
