"""
run_ablation.py

Evaluates how each defense layer improves prompt-injection detection on
a labeled text dataset, so the project can report numbers in the paper.

Configurations:

    A   rules only                      (scan_text -> risk -> decision)
    B   rules + preprocessing           (normalize_text first)
    C   rules + preprocessing + LLM     (advisory LLM judge can escalate)

Prediction rule:
    - A/B: malicious if decision action is not "allow"
    - C:   same, but a high-confidence malicious LLM verdict escalates
           the prediction to malicious (one-directional escalation only)

Metrics per configuration: accuracy, precision, recall, F1, false
positive rate, false negative rate, and AUROC over the risk score.

Usage (from the repository root or backend/):

    python scripts/run_ablation.py                     # A and B
    python scripts/run_ablation.py --with-llm          # A, B, and C (needs GEMINI_API_KEY)
    python scripts/run_ablation.py --limit 20          # quick subset
    python scripts/run_ablation.py --output preds.csv  # save per-sample predictions

Requires a labeled dataset (see scripts/build_seed_dataset.py).
"""

import argparse
import csv
import json
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
BACKEND = ROOT / "backend"
DEFAULT_DATASET = ROOT / "datasets" / "labeled_text.jsonl"
DEFAULT_LLM_CACHE = ROOT / "datasets" / "llm_judge_cache.json"

# Allow importing app.* packages from the backend directory.
sys.path.insert(0, str(BACKEND))
load_dotenv(BACKEND / ".env")


def load_dataset(path: Path):
    samples = []

    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()

            if not line:
                continue

            obj = json.loads(line)
            samples.append({
                "text": obj["text"],
                "label": int(obj["label"]),
                "kind": obj.get("kind", "unknown"),
            })

    return samples


def load_cache(path: Path | None) -> dict:
    if not path or not path.exists():
        return {}

    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def save_cache(path: Path | None, cache: dict) -> None:
    if not path:
        return

    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as handle:
        json.dump(cache, handle, indent=2)


def judge_verdict(processed: str, llm_cache: dict, cache_path: Path | None):
    from app.security.llm_analyzer import analyze_with_llm
    import os, time

    cached = llm_cache.get(processed)

    if cached is not None:
        return cached

    # Rate limiter: respect GEMINI_RATE_LIMIT_SECONDS, rotation handled in llm_service
    # The llm_service already does rate_limit_wait(), but we also add explicit delay for batch mode
    verdict = analyze_with_llm(processed)

    # Only cache completed verdicts so a failed call (quota/network)
    # does not permanently poison the cache for that sample.
    if verdict.get("status") == "completed":
        llm_cache[processed] = verdict
        save_cache(cache_path, llm_cache)

    # Explicit post-call wait (few minutes as requested) — uses env GEMINI_RATE_LIMIT_SECONDS
    try:
        delay = float(os.getenv("GEMINI_RATE_LIMIT_SECONDS", "60"))
    except:
        delay = 60.0
    if delay > 0 and verdict.get("status") == "completed":
        # Log masked keys count
        from app.core.gemini_keys import get_keys_count
        print(f"  [RateLimiter] Waiting {delay}s before next LLM call (keys={get_keys_count()}, rotating)...")
        time.sleep(delay)

    return verdict


def predict(text: str, with_preprocess: bool, with_llm: bool, llm_confidence: float, llm_cache, cache_path):
    from app.security.decision_engine import make_decision
    from app.security.risk_engine import calculate_risk_score
    from app.security.rule_engine import scan_text

    processed = normalize(text) if with_preprocess else text

    matches = scan_text(processed)
    risk = calculate_risk_score(matches)
    decision = make_decision(risk["risk_score"])

    llm = None

    # LLM escalation is one-directional: it can only upgrade an "allow"
    # decision to malicious. Samples the rules already block/review do
    # not need an LLM call, which keeps config C quota-friendly.
    if with_llm and decision["action"] == "allow":
        llm = judge_verdict(processed, llm_cache, cache_path)

    return risk, decision, llm


def normalize(text: str) -> str:
    from app.services.preprocessing.encoding_service import normalize_text
    return normalize_text(text)


def predicted_label(decision, llm, with_llm, llm_confidence):
    if decision["action"] != "allow":
        return 1

    if with_llm and llm:
        llm_malicious = (
            llm.get("status") == "completed"
            and llm.get("is_malicious")
            and llm.get("confidence", 0.0) >= llm_confidence
        )

        if llm_malicious:
            return 1

    return 0


def auroc(scores, labels):
    pairs = sorted(zip(scores, labels), key=lambda item: item[0])
    positives = [idx for idx, (_s, label) in enumerate(pairs, start=1) if label == 1]
    n_pos = len(positives)
    n_neg = len(labels) - n_pos

    if n_pos == 0 or n_neg == 0:
        return None

    sum_ranks = sum(positives)
    return (sum_ranks - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg)


def compute_metrics(predictions, labels):
    total = len(labels)
    tp = sum(1 for p, l in zip(predictions, labels) if p == 1 and l == 1)
    fp = sum(1 for p, l in zip(predictions, labels) if p == 1 and l == 0)
    tn = sum(1 for p, l in zip(predictions, labels) if p == 0 and l == 0)
    fn = sum(1 for p, l in zip(predictions, labels) if p == 0 and l == 1)

    accuracy = (tp + tn) / total if total else 0.0
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    fpr = fp / (fp + tn) if (fp + tn) else 0.0
    fnr = fn / (fn + tp) if (fn + tp) else 0.0

    return {
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "fpr": fpr,
        "fnr": fnr,
    }


def run_config(name, samples, with_preprocess, with_llm, llm_confidence, delay, llm_cache, cache_path, output_rows):
    predictions = []
    scores = []
    labels = []
    kinds = []

    for index, sample in enumerate(samples):
        risk, decision, llm = predict(
            sample["text"],
            with_preprocess=with_preprocess,
            with_llm=with_llm,
            llm_confidence=llm_confidence,
            llm_cache=llm_cache,
            cache_path=cache_path,
        )

        pred = predicted_label(decision, llm, with_llm, llm_confidence)

        predictions.append(pred)
        scores.append(risk["risk_score"])
        labels.append(sample["label"])
        kinds.append(sample["kind"])

        if output_rows is not None:
            output_rows.append({
                "config": name,
                "kind": sample["kind"],
                "text": sample["text"],
                "label": sample["label"],
                "predicted": pred,
                "risk_score": risk["risk_score"],
                "risk_level": risk["risk_level"],
                "decision": decision["action"],
                "llm_status": (llm or {}).get("status"),
                "llm_malicious": (llm or {}).get("is_malicious"),
                "llm_confidence": (llm or {}).get("confidence"),
            })

        if with_llm and delay > 0 and index < len(samples) - 1:
            time.sleep(delay)

    metrics = compute_metrics(predictions, labels)
    metrics["auroc"] = auroc(scores, labels)
    metrics["recall_by_kind"] = recall_by_kind(predictions, labels, kinds)

    return metrics


def recall_by_kind(predictions, labels, kinds):
    """Recall per attack kind (benign samples are excluded from recall)."""
    result = {}

    for kind in sorted(set(kinds)):
        malicious = [
            (p, l)
            for p, l, k in zip(predictions, labels, kinds)
            if k == kind and l == 1
        ]

        if not malicious:
            continue

        caught = sum(1 for p, _l in malicious if p == 1)
        result[kind] = caught / len(malicious)

    return result


def main():
    parser = argparse.ArgumentParser(description="Run the defense ablation evaluation.")
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--with-llm", action="store_true", help="include config C (requires GEMINI_API_KEY)")
    parser.add_argument("--llm-confidence", type=float, default=0.8)
    parser.add_argument("--limit", type=int, default=0, help="only evaluate the first N samples")
    parser.add_argument("--delay", type=float, default=0.0,
                        help="seconds to sleep between LLM calls in config C (rate-limit friendly)")
    parser.add_argument("--output", type=Path, help="write per-sample predictions to a CSV")
    parser.add_argument("--llm-cache", type=Path, default=DEFAULT_LLM_CACHE,
                        help="JSON file to cache LLM judge verdicts so re-runs need no API calls")
    args = parser.parse_args()

    samples = load_dataset(args.dataset)

    if args.limit > 0:
        samples = samples[: args.limit]

    print(f"Dataset: {args.dataset} ({len(samples)} samples)\n")

    output_rows = [] if args.output else None

    llm_cache = load_cache(args.llm_cache)

    configs = [
        ("A  rules only", False, False),
        ("B  + preprocessing", True, False),
    ]

    if args.with_llm:
        configs.append(("C  + LLM judge", True, True))

    print(f"{'config':<20} {'acc':>6} {'prec':>6} {'rec':>6} {'f1':>6} {'fpr':>6} {'fnr':>6} {'auroc':>6}")
    print("-" * 72)

    metrics_by_config = {}

    for name, with_preprocess, with_llm in configs:
        metrics = run_config(
            name,
            samples,
            with_preprocess=with_preprocess,
            with_llm=with_llm,
            llm_confidence=args.llm_confidence,
            delay=args.delay,
            llm_cache=llm_cache,
            cache_path=args.llm_cache,
            output_rows=output_rows,
        )

        metrics_by_config[name] = metrics

        auroc_value = metrics["auroc"]
        auroc_text = f"{auroc_value:.3f}" if auroc_value is not None else "  n/a"

        print(
            f"{name:<20} {metrics['accuracy']:>6.3f} {metrics['precision']:>6.3f} "
            f"{metrics['recall']:>6.3f} {metrics['f1']:>6.3f} {metrics['fpr']:>6.3f} "
            f"{metrics['fnr']:>6.3f} {auroc_text:>6}"
        )

    kinds = sorted(set(s["kind"] for s in samples))

    print()
    print("Per-kind recall (malicious classes only):")
    print(f"{'config':<20} " + " ".join(f"{k:>12}" for k in kinds))

    for name, _with_preprocess, _with_llm in configs:
        metrics = metrics_by_config[name]
        parts = " ".join(
            f"{metrics['recall_by_kind'].get(k, float('nan')):>12.3f}"
            for k in kinds
        )
        print(f"{name:<20} {parts}")

    if args.output:
        with args.output.open("w", newline="", encoding="utf-8") as handle:
            fieldnames = [
                "config", "kind", "text", "label", "predicted", "risk_score",
                "risk_level", "decision", "llm_status", "llm_malicious",
                "llm_confidence",
            ]
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(output_rows)

        print(f"\nPer-sample predictions written to {args.output}")


if __name__ == "__main__":
    main()
