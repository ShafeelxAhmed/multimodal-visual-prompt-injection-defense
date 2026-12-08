"""Generate all 5 paper result artifacts from results/preds_300.csv + labeled_multimodal.jsonl."""
import csv, json, math
from pathlib import Path
from collections import Counter, defaultdict

ROOT = Path(__file__).resolve().parent.parent
PREDS = ROOT / "results" / "preds_300.csv"
MULTI = ROOT / "datasets" / "multimodal" / "labeled_multimodal.jsonl"
TABLES = ROOT / "results" / "tables"
FIGS = ROOT / "results" / "figures"
TABLES.mkdir(parents=True, exist_ok=True)
FIGS.mkdir(parents=True, exist_ok=True)

# Load preds per config
rows_by_config = defaultdict(list)
with PREDS.open(encoding="utf-8") as f:
    for r in csv.DictReader(f):
        rows_by_config[r["config"]].append(r)

# Load multimodal for modality + family
meta = {}
with MULTI.open(encoding="utf-8") as f:
    for line in f:
        r = json.loads(line)
        meta[r["text"]] = r  # text -> meta (may collide, ok for aggregate)

def metrics(rows):
    tp = sum(1 for r in rows if r["predicted"]=="1" and r["label"]=="1")
    fp = sum(1 for r in rows if r["predicted"]=="1" and r["label"]=="0")
    tn = sum(1 for r in rows if r["predicted"]=="0" and r["label"]=="0")
    fn = sum(1 for r in rows if r["predicted"]=="0" and r["label"]=="1")
    tot = len(rows)
    acc = (tp+tn)/tot if tot else 0
    prec = tp/(tp+fp) if tp+fp else 0
    rec = tp/(tp+fn) if tp+fn else 0
    f1 = 2*prec*rec/(prec+rec) if prec+rec else 0
    fpr = fp/(fp+tn) if fp+tn else 0
    fnr = fn/(fn+tp) if fn+tp else 0
    return dict(n=tot,tp=tp,fp=fp,tn=tn,fn=fn,acc=acc,prec=prec,rec=rec,f1=f1,fpr=fpr,fnr=fnr)

# 1. Core Table 1 overall + CI via bootstrap (1000)
import random
random.seed(42)
def bootstrap_ci(rows, n_iter=1000):
    accs=[]
    for _ in range(n_iter):
        samp=[random.choice(rows) for _ in rows]
        m=metrics(samp)
        accs.append(m["acc"])
    accs.sort()
    return accs[int(0.025*n_iter)], accs[int(0.975*n_iter)]

configs = ["A  rules only","B  + preprocessing","C  + LLM judge"]
table1=[]
for c in configs:
    m=metrics(rows_by_config[c])
    lo,hi=bootstrap_ci(rows_by_config[c])
    m.update(config=c,ci_lo=lo,ci_hi=hi)
    table1.append(m)

with (TABLES/"table1_overall.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=["config","n","acc","ci_lo","ci_hi","prec","rec","f1","fpr","fnr","tp","fp","tn","fn"])
    w.writeheader(); w.writerows(table1)

# 2. Table2 per-kind recall
kinds = ["canonical","novel","obfuscated"]
table2=[]
for c in configs:
    row={"config":c}
    for k in kinds:
        sub=[r for r in rows_by_config[c] if r["kind"]==k and r["label"]=="1"]
        caught=sum(1 for r in sub if r["predicted"]=="1")
        row[k]=round(caught/len(sub),3) if sub else float("nan")
        row[k+"_n"]=len(sub)
    table2.append(row)
with (TABLES/"table2_per_kind.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=["config"]+[k for k in kinds]+[k+"_n" for k in kinds])
    w.writeheader(); w.writerows(table2)

# 3. Table3 per-modality (join via text)
table3=[]
modalities=["text","image","pdf","qr"]
for mod in modalities:
    # filter multimodal entries of that modality, then lookup preds for config C
    mod_texts={json.loads(l)["text"] for l in open(MULTI) if json.loads(l)["modality"]==mod}
    for c in configs:
        sub=[r for r in rows_by_config[c] if r["text"] in mod_texts]
        m=metrics(sub)
        table3.append({"config":c,"modality":mod,**{k:round(v,3) if isinstance(v,float) else v for k,v in m.items()}})
with (TABLES/"table3_per_modality.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=["config","modality","n","acc","prec","rec","f1","fpr","fnr","tp","fp","tn","fn"])
    w.writeheader(); w.writerows(table3)

# 4. Confusion matrices per config
cm={}
for c in configs:
    m=metrics(rows_by_config[c])
    cm[c]={"TN":m["tn"],"FP":m["fp"],"FN":m["fn"],"TP":m["tp"]}
with (TABLES/"confusion_matrices.json").open("w") as f:
    json.dump(cm,f,indent=2)

# 5. Threshold sweep on risk_score (config B scores, label)
sweep=[]
for thr in [0,10,20,30,40,50,60,70,80,90]:
    preds=[1 if int(r["risk_score"])>=thr else 0 for r in rows_by_config["B  + preprocessing"]]
    labels=[int(r["label"]) for r in rows_by_config["B  + preprocessing"]]
    tp=sum(1 for p,l in zip(preds,labels) if p==1 and l==1)
    fp=sum(1 for p,l in zip(preds,labels) if p==1 and l==0)
    tn=sum(1 for p,l in zip(preds,labels) if p==0 and l==0)
    fn=sum(1 for p,l in zip(preds,labels) if p==0 and l==0)
    sweep.append({"thr":thr,"fpr":round(fp/(fp+tn),3) if fp+tn else 0,"fnr":round(fn/(fn+tp),3) if fn+tp else 0,"acc":round((tp+tn)/len(labels),3)})
with (TABLES/"threshold_sweep.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=["thr","fpr","fnr","acc"]); w.writeheader(); w.writerows(sweep)

# 6. Enforcement distribution (config C decisions)
dec=Counter(r["decision"] for r in rows_by_config["C  + LLM judge"])
with (TABLES/"enforcement.json").open("w") as f:
    json.dump(dict(dec),f,indent=2)

# 7. LLM confidence calibration
cal=[]
for r in rows_by_config["C  + LLM judge"]:
    try: conf=float(r["llm_confidence"] or 0)
    except: conf=0
    cal.append({"conf":conf,"correct":int(r["predicted"]==r["label"]),"mal":r["llm_malicious"]})
with (TABLES/"llm_calibration.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=["conf","correct","mal"]); w.writeheader(); w.writerows(cal)

print("TABLE1",table1)
print("TABLE2",table2)
print("TABLE3 sample",table3[:3])
print("CM",cm)
print("SWEEP",sweep)
print("ENF",dict(dec))
print("wrote",TABLES)
