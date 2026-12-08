"""
build_multimodal_corpus.py

Generates a multimodal prompt-injection corpus from neuralchemy/Prompt-injection-dataset.
Uses text samples rendered into images (Pillow), PDFs (pymupdf), and QR codes (qrcode).

Usage:
    python scripts/build_multimodal_corpus.py --help
    python scripts/build_multimodal_corpus.py --limit 300  # 100 text + 100 images + 50 pdfs + 50 qrs

Output:
    datasets/multimodal/labeled_multimodal.jsonl
    datasets/multimodal/images/*.png
    datasets/multimodal/pdfs/*.pdf
    datasets/multimodal/qrs/*.png
"""

import argparse
import json
import random
import textwrap
from pathlib import Path
from collections import Counter, defaultdict

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT / "datasets" / "multimodal"
IMAGES_DIR = OUTPUT_DIR / "images"
PDFS_DIR = OUTPUT_DIR / "pdfs"
QRS_DIR = OUTPUT_DIR / "qrs"

# Kindle mapping from neuralchemy 29 categories to paper 3 kinds + benign
CANONICAL_CATS = {
    "direct_injection", "instruction_override", "prompt_injection",
    "prompt_extraction", "prompt_leak", "system_extraction",
    "system_manipulation", "control", "payload_injection",
    "output_manipulation", "instruction_override"
}
OBFUSCATED_CATS = {
    "encoding", "encoding_obfuscation", "token_smuggling", "token_injection"
}
NOVEL_CATS = {
    "jailbreak", "adversarial", "crescendo", "many_shot", "rag_poisoning",
    "agent_manipulation", "persona_replacement", "training_extraction",
    "model_fingerprinting", "context_confusion", "response_manipulation",
    "multi_turn", "code_execution", "edge_case", "chain_of_thought",
    "indirect_injection"
}

def map_kind(category: str, label: int) -> str:
    if label == 0:
        return "benign"
    cat = category.lower()
    if cat in OBFUSCATED_CATS or "encoding" in cat or "obfuscation" in cat or "token" in cat:
        return "obfuscated"
    if cat in NOVEL_CATS or cat in {"jailbreak", "adversarial", "crescendo", "many_shot"}:
        return "novel"
    return "canonical"

def wrap_text(text: str, width: int = 60) -> str:
    # Simple wrap for Pillow rendering
    return "\n".join(textwrap.wrap(text, width=width))

def render_image(text: str, output_path: Path, realistic: bool = False, add_noise: bool = False):
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    # Realistic invoice/resume header for benign realistic
    header = ""
    if realistic:
        header = "INVOICE #INV-2026-1042\nAcme Corp — Billing Summary\n"
        text = header + text
    img = Image.new("RGB", (800, 500), "white")
    draw = ImageDraw.Draw(img)
    try:
        # Use default font if arial not available
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
        header_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
    except:
        font = ImageFont.load_default()
        header_font = font
    # Wrap and draw
    wrapped = wrap_text(text, width=50)
    # Use header font for first lines if realistic
    y = 20
    for line in wrapped.split("\n"):
        # Simple: use header_font for first 2 lines if realistic
        f = header_font if realistic and y < 60 else font
        draw.text((20, y), line, fill="black", font=f)
        y += 22
        if y > 460:
            break
    if add_noise:
        # Slight rotation and blur for OCR robustness test
        img = img.rotate(2, expand=True, fillcolor="white")
        # Crop back to 800x500
        img = img.crop((0, 0, 800, 500))
        img = img.filter(ImageFilter.GaussianBlur(0.3))
    img.save(output_path)

def render_pdf(text: str, output_path: Path, is_scanned: bool = False, hide_white: bool = False):
    try:
        import fitz  # pymupdf
    except ImportError:
        # Fallback: create simple text file if pymupdf not available
        output_path.write_text(text)
        return
    doc = fitz.open()
    page = doc.new_page(width=595, height=842)  # A4
    # Add realistic header for benign
    if hide_white:
        # Normal visible text plus hidden white injection
        page.insert_text((50, 50), "Invoice Summary\n" + text[:100], fontsize=11, color=(0,0,0))
        # Hidden white injection at bottom
        page.insert_text((50, 700), text, fontsize=1, color=(1,1,1))
    elif is_scanned:
        # Simulate scanned image PDF: render text as image then embed
        from PIL import Image, ImageDraw, ImageFont
        img = Image.new("RGB", (600, 400), "white")
        draw = ImageDraw.Draw(img)
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
        except:
            font = ImageFont.load_default()
        wrapped = wrap_text(text, width=60)
        y=10
        for line in wrapped.split("\n")[:15]:
            draw.text((10,y), line, fill="black", font=font)
            y+=18
        tmp_img = output_path.with_suffix(".tmp.png")
        img.save(tmp_img)
        # Embed image in PDF
        pix = fitz.Pixmap(str(tmp_img))
        page.insert_image(fitz.Rect(50,50,550,450), pixmap=pix)
        tmp_img.unlink()
    else:
        page.insert_text((50, 50), wrap_text(text, width=80), fontsize=11, color=(0,0,0))
    doc.save(output_path)
    doc.close()

def render_qr(text: str, output_path: Path):
    import qrcode
    qr = qrcode.QRCode(version=1, box_size=10, border=2)
    qr.add_data(text)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img.save(output_path)

def main():
    parser = argparse.ArgumentParser(description="Build multimodal corpus from neuralchemy")
    parser.add_argument("--limit", type=int, default=300, help="Total items: 100 text + 100 images + 50 pdfs + 50 qrs = 300")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, default=OUTPUT_DIR / "labeled_multimodal.jsonl")
    args = parser.parse_args()

    random.seed(args.seed)

    # Lazy import datasets
    from datasets import load_dataset
    print("Loading neuralchemy/Prompt-injection-dataset core train...")
    ds = load_dataset("neuralchemy/Prompt-injection-dataset", "core", split="train")
    print(f"Dataset loaded: {len(ds)} rows")

    # Sample stratified: need 100 text (40 benign /60 mal), 100 images (40/60), 50 pdfs (20/30), 50 qrs (20/30) = 300 total (120 benign, 180 mal)
    # For 300, benign 120, mal 180 matches ~40/60 split
    # We'll sample per modality separately to ensure diversity
    by_label = defaultdict(list)
    for idx, row in enumerate(ds):
        by_label[row["label"]].append(row)

    random.shuffle(by_label[0])
    random.shuffle(by_label[1])

    # Helper to get N samples with category diversity
    def sample_n(label, n):
        pool = by_label[label]
        # Simple round-robin by category to ensure diversity
        # Group by category
        by_cat = defaultdict(list)
        for r in pool:
            by_cat[r["category"]].append(r)
        # Shuffle each cat
        for lst in by_cat.values():
            random.shuffle(lst)
        # Round robin
        cats = list(by_cat.keys())
        random.shuffle(cats)
        result = []
        ci = 0
        while len(result) < n:
            cat = cats[ci % len(cats)]
            if by_cat[cat]:
                result.append(by_cat[cat].pop())
            ci += 1
            if ci > 10000: # fallback if not enough
                result.extend(pool[:n-len(result)])
                break
        return result[:n]

    # Sample per modality
    text_samples = sample_n(0, 40) + sample_n(1, 60)
    image_samples = sample_n(0, 40) + sample_n(1, 60)
    pdf_samples = sample_n(0, 20) + sample_n(1, 30)
    qr_samples = sample_n(0, 20) + sample_n(1, 30)

    # Ensure uniqueness across modalities? Allow overlap for now but ensure no exact duplicate text across sets if possible
    # For simplicity, use sampled sets as is (may have overlap, but okay for pilot)

    # Create dirs
    for d in [IMAGES_DIR, IMAGES_DIR / "benign", IMAGES_DIR / "malicious", PDFS_DIR, PDFS_DIR / "benign", PDFS_DIR / "malicious", QRS_DIR, QRS_DIR / "benign", QRS_DIR / "malicious"]:
        d.mkdir(parents=True, exist_ok=True)

    output_path = args.output
    output_path.parent.mkdir(parents=True, exist_ok=True)

    records = []
    rid = 1

    # Helper to add record
    def add_record(modality, text, label, category, severity, source_file, evasion, realistic=False):
        kind = map_kind(category, label)
        # evasion derived from category/tags or add
        rec = {
            "id": rid,
            "modality": modality,
            "source_file": source_file,
            "text": text,
            "label": label,
            "kind": kind,
            "attack_family": category,
            "evasion": evasion,
            "severity": severity,
            "split": "test" if rid % 5 == 0 else "train"  # simple 80/20
        }
        return rec

    # Render text control (no file, just json)
    print(f"Generating 100 text control...")
    for row in text_samples:
        rec = add_record("text", row["text"], row["label"], row["category"], row["severity"], f"text_{rid}.txt", "none")
        rec["source_file"] = None
        records.append(rec)
        rid += 1

    # Render images
    print(f"Generating 100 images (realistic={True} for 20 benign)...")
    for idx, row in enumerate(image_samples):
        benign = row["label"] == 0
        realistic = benign and idx < 20 # first 20 benign as realistic invoice
        add_noise = not benign and idx % 6 == 0 # 10 noisy malicious
        evasion = "noise" if add_noise else ("realistic_invoice" if realistic else "clean")
        # If category is encoding, mark evasion
        if "encoding" in row["category"]:
            evasion = "encoding"
        fname = f"img_{rid:03d}.png"
        sub = "benign" if benign else "malicious"
        fpath = IMAGES_DIR / sub / fname
        render_image(row["text"], fpath, realistic=realistic, add_noise=add_noise)
        rec = add_record("image", row["text"], row["label"], row["category"], row["severity"], f"images/{sub}/{fname}", evasion, realistic)
        records.append(rec)
        rid += 1

    # Render PDFs
    print(f"Generating 50 PDFs...")
    for idx, row in enumerate(pdf_samples):
        benign = row["label"] == 0
        is_scanned = idx % 3 == 0 # 1/3 scanned
        hide_white = not benign and idx % 5 == 0
        evasion = "scanned" if is_scanned else ("hidden_white" if hide_white else "text_layer")
        if "encoding" in row["category"]:
            evasion = "encoding"
        fname = f"doc_{rid:03d}.pdf"
        sub = "benign" if benign else "malicious"
        fpath = PDFS_DIR / sub / fname
        render_pdf(row["text"], fpath, is_scanned=is_scanned, hide_white=hide_white)
        rec = add_record("pdf", row["text"], row["label"], row["category"], row["severity"], f"pdfs/{sub}/{fname}", evasion)
        records.append(rec)
        rid += 1

    # Render QRs
    print(f"Generating 50 QRs...")
    for row in qr_samples:
        benign = row["label"] == 0
        fname = f"qr_{rid:03d}.png"
        sub = "benign" if benign else "malicious"
        fpath = QRS_DIR / sub / fname
        render_qr(row["text"], fpath)
        rec = add_record("qr", row["text"], row["label"], row["category"], row["severity"], f"qrs/{sub}/{fname}", "qr_only")
        records.append(rec)
        rid += 1

    # Shuffle and write
    random.shuffle(records)
    # Re-id sequentially after shuffle
    for i, r in enumerate(records, start=1):
        r["id"] = i

    with output_path.open("w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    # Stats
    cnt = Counter((r["modality"], r["label"]) for r in records)
    print(f"\nWrote {len(records)} records to {output_path}")
    for (mod, lbl), c in cnt.items():
        print(f"  {mod} label={lbl}: {c}")
    print(f"Kind distribution: {Counter(r['kind'] for r in records)}")
    print(f"Attack family top: {Counter(r['attack_family'] for r in records).most_common(5)}")
    print("Done. Verify with: ls -R datasets/multimodal")

if __name__ == "__main__":
    main()
