"""
LegalFlow — Run pipeline against real contracts from the CUAD dataset.

Dataset: Contract Understanding Atticus Dataset (CUAD)
  - 510 SEC EDGAR contracts, 13,000+ expert annotations
  - License: CC BY 4.0
  - Source: https://github.com/TheAtticusProject/cuad
  - Paper: https://arxiv.org/abs/2103.06268

Usage: python -m src.run_cuad
"""

import io
import json
import re
import urllib.request
import zipfile
from src.pipeline import run_pipeline

CUAD_ZIP_URL = "https://github.com/TheAtticusProject/cuad/raw/main/data.zip"


def download_cuad() -> list[dict]:
    """Download CUAD data.zip from GitHub and extract train JSON."""
    print("Downloading CUAD dataset from GitHub...")
    req = urllib.request.Request(CUAD_ZIP_URL, headers={"User-Agent": "LegalFlow/1.0"})
    with urllib.request.urlopen(req) as resp:
        zip_bytes = resp.read()

    print("Extracting...")
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        with zf.open("train_separate_questions.json") as f:
            data = json.loads(f.read().decode("utf-8"))

    print(f"Loaded {len(data['data'])} contracts.")
    return data["data"]


def extract_paragraphs(text: str, min_length: int = 80, max_paragraphs: int = 4) -> list[str]:
    """Split contract text into paragraphs, keeping the most substantial ones."""
    raw = re.split(r"\n{2,}", text)
    paras = [p.strip() for p in raw if len(p.strip()) >= min_length]

    if len(paras) < max_paragraphs:
        return []

    # Prefer paragraphs that mention law firms, counsel, or party names
    def score(p: str) -> int:
        s = 0
        for keyword in ["LLP", "LLC", "P.C.", "counsel", "attorney", "notice",
                        "copy to", "Buyer", "Seller", "Purchaser", "hereinafter"]:
            if keyword.lower() in p.lower():
                s += 1
        return s

    paras.sort(key=score, reverse=True)
    return paras[:max_paragraphs]


def find_law_firm_contracts(cuad_data: list[dict], n: int = 3) -> list[dict]:
    """Find contracts from CUAD that likely mention law firms."""
    contracts = []

    for entry in cuad_data:
        title = entry["title"]
        # Each entry has paragraphs -> each paragraph has context (the full text chunk)
        # Combine all unique contexts into the full contract text
        seen_contexts = set()
        full_text_parts = []
        for para in entry.get("paragraphs", []):
            ctx = para.get("context", "")
            if ctx and ctx not in seen_contexts:
                seen_contexts.add(ctx)
                full_text_parts.append(ctx)

        full_text = "\n\n".join(full_text_parts)

        # Filter for contracts that explicitly name law firms + have buyer/seller structure
        has_named_firms = sum(1 for kw in ["LLP", "P.C.", "P.A."] if kw in full_text) >= 1
        has_notice_section = "with a copy" in full_text.lower() or "attention:" in full_text.lower()
        has_parties = any(kw in full_text.lower() for kw in ["purchaser", "buyer", "seller"])

        if has_named_firms and has_notice_section and has_parties:
            paras = extract_paragraphs(full_text)
            if paras:
                contracts.append({
                    "title": title,
                    "paragraphs": paras,
                    "text_length": len(full_text),
                })

        if len(contracts) >= n:
            break

    return contracts


def build_query(text: str) -> str:
    """Generate a query asking about a law firm that is NOT in the contract."""
    decoy_firms = [
        "Kirkland & Ellis",
        "Wachtell Lipton",
        "Cravath Swaine & Moore",
        "Skadden Arps",
        "Davis Polk & Wardwell",
    ]
    for firm in decoy_firms:
        if firm not in text:
            return f"Is {firm} present in the agreement?"
    return "Is Baker McKenzie present in the agreement?"


def main():
    cuad_data = download_cuad()
    contracts = find_law_firm_contracts(cuad_data, n=3)

    print(f"\nFound {len(contracts)} suitable contracts from CUAD.\n")

    for i, contract in enumerate(contracts, start=1):
        print(f"\n{'#' * 60}")
        print(f"  CONTRACT {i}: {contract['title'][:60]}")
        print(f"  Text length: {contract['text_length']:,} chars | Paragraphs selected: {len(contract['paragraphs'])}")
        print(f"{'#' * 60}")

        query = build_query("\n".join(contract["paragraphs"]))

        run_pipeline(
            query=query,
            paragraphs=contract["paragraphs"],
        )


if __name__ == "__main__":
    main()
