"""
LegalFlow – AI Document Analysis Pipeline
==========================================
A three-step LLM pipeline for extracting law firm representations
from legal agreements (e.g., M&A, asset purchase agreements).

Pipeline:
  LLM1  ->  Query Classifier (is there a target company?)
  LLM2  ->  Paragraph Parser (extract firms per paragraph)
  LLM3  ->  JSON Compiler   (aggregate into structured output)

Author: Sven Weidenmann
"""

import os
import json
import argparse
import re
from typing import Optional
import anthropic
from dotenv import load_dotenv

from src.prompts import LLM1_SYSTEM, LLM2_SYSTEM, LLM3_SYSTEM
from samples.ecolab_purolite import (
    SAMPLE_QUERY as ECOLAB_QUERY,
    PARAGRAPHS as ECOLAB_PARAGRAPHS,
    EXPECTED_OUTPUT as ECOLAB_EXPECTED,
)
from samples.devcon_adelphia import (
    SAMPLE_QUERY as DEVCON_QUERY,
    PARAGRAPHS as DEVCON_PARAGRAPHS,
    EXPECTED_OUTPUT as DEVCON_EXPECTED,
)

SAMPLES = {
    "ecolab": (ECOLAB_QUERY, ECOLAB_PARAGRAPHS, ECOLAB_EXPECTED),
    "devcon": (DEVCON_QUERY, DEVCON_PARAGRAPHS, DEVCON_EXPECTED),
}

load_dotenv()

# ─────────────────────────────────────────────
# Config
# ─────────────────────────────────────────────
MODEL = "claude-haiku-4-5-20251001"   # fast & cost-efficient; swap for claude-opus-4-6 for best results
MAX_TOKENS = 1024


def get_client() -> anthropic.Anthropic:
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "ANTHROPIC_API_KEY not found. "
            "Set it in your .env file or as an environment variable."
        )
    return anthropic.Anthropic(api_key=api_key)


def call_llm(client: anthropic.Anthropic, system: str, user_message: str) -> str:
    """Single LLM call with a system prompt and user message."""
    response = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=system,
        messages=[{"role": "user", "content": user_message}],
    )
    return response.content[0].text.strip()


# ─────────────────────────────────────────────
# Step 1 – Query Classifier
# ─────────────────────────────────────────────
def step1_classify_query(client: anthropic.Anthropic, query: str) -> tuple[bool, Optional[str]]:
    """
    Returns (is_relevant, target_company_name).
    If the query has no target company, returns (False, None).
    """
    print(f"\n{'='*60}")
    print("STEP 1 — Query Classifier")
    print(f"{'='*60}")
    print(f"Input: {query!r}")

    output = call_llm(client, LLM1_SYSTEM, query)
    print(f"Output:\n{output}")

    if "<user_message>" in output:
        return False, None

    match = re.search(r"The target company is (.+)", output, re.IGNORECASE)
    target = match.group(1).rstrip(".").strip() if match else None
    return True, target


# ─────────────────────────────────────────────
# Step 2 – Paragraph Parser
# ─────────────────────────────────────────────
def parse_step2_output(text: str) -> dict:
    """Parse the structured key:value output from LLM2."""
    result = {}
    for line in text.strip().splitlines():
        if ":" in line:
            key, _, value = line.partition(":")
            result[key.strip()] = value.strip()
    return result


def step2_parse_paragraphs(
    client: anthropic.Anthropic,
    paragraphs: list[str],
    target_company: str,
) -> list[dict]:
    """
    Process each paragraph independently.
    Returns a list of parsed dicts (one per paragraph).
    """
    print(f"\n{'='*60}")
    print("STEP 2 — Paragraph Parser")
    print(f"{'='*60}")
    print(f"Target company: {target_company!r}")
    print(f"Paragraphs to analyze: {len(paragraphs)}")

    results = []
    for i, para in enumerate(paragraphs, start=1):
        user_msg = f"Target Company: {target_company}\n\nParagraph {i}:\n{para}"
        output = call_llm(client, LLM2_SYSTEM, user_msg)
        parsed = parse_step2_output(output)
        results.append(parsed)

        print(f"\n--- Paragraph {i} ---")
        for k, v in parsed.items():
            marker = "✓" if v not in ("Not stated", "None", "No") else "·"
            print(f"  {marker} {k}: {v}")

    return results


# ─────────────────────────────────────────────
# Step 3 – JSON Compiler
# ─────────────────────────────────────────────
def step3_compile_json(
    client: anthropic.Anthropic,
    paragraph_results: list[dict],
) -> dict:
    """
    Aggregate all paragraph results into the final JSON output.
    """
    print(f"\n{'='*60}")
    print("STEP 3 — JSON Compiler")
    print(f"{'='*60}")

    combined_input = "\n\n".join(
        f"=== Paragraph {i} ===\n" + "\n".join(f"{k}: {v}" for k, v in r.items())
        for i, r in enumerate(paragraph_results, start=1)
    )

    output = call_llm(client, LLM3_SYSTEM, combined_input)
    print(f"Raw output:\n{output}")

    # Clean and parse JSON
    clean = re.sub(r"```(?:json)?", "", output).strip()
    try:
        result = json.loads(clean)
    except json.JSONDecodeError:
        # Fallback: extract JSON object with regex
        match = re.search(r"\{[\s\S]*\}", clean)
        if match:
            result = json.loads(match.group(0))
        else:
            raise ValueError(f"Could not parse JSON from LLM3 output:\n{output}")

    return result


# ─────────────────────────────────────────────
# Validation helper
# ─────────────────────────────────────────────
def validate_output(result: dict, expected: dict) -> None:
    print(f"\n{'='*60}")
    print("VALIDATION")
    print(f"{'='*60}")
    all_ok = True
    for key, exp_val in expected.items():
        got_val = result.get(key)
        ok = got_val == exp_val
        status = "✓" if ok else "✗"
        print(f"  {status} {key}: got={got_val!r}  expected={exp_val!r}")
        if not ok:
            all_ok = False
    print(f"\n  {'All checks passed ✓' if all_ok else 'Some checks failed ✗'}")


# ─────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────
def run_pipeline(
    query: str,
    paragraphs: list[str],
    validate: bool = False,
    expected: Optional[dict] = None,
) -> Optional[dict]:
    client = get_client()

    print(f"\n{'#'*60}")
    print("  LegalFlow — AI Document Analysis Pipeline")
    print(f"{'#'*60}")

    # Step 1
    is_relevant, target = step1_classify_query(client, query)
    if not is_relevant:
        print("\n⚠  Query is not relevant to the intended task. Pipeline halted.")
        return None

    print(f"\n  → Target company identified: {target!r}")

    # Step 2
    para_results = step2_parse_paragraphs(client, paragraphs, target)

    # Step 3
    final = step3_compile_json(client, para_results)

    print(f"\n{'='*60}")
    print("FINAL OUTPUT")
    print(f"{'='*60}")
    print(json.dumps(final, indent=2))

    # Optional validation
    if validate and expected:
        validate_output(final, expected)

    return final


def load_paragraphs_from_file(path: str) -> list[str]:
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    paras = [p.strip() for p in re.split(r"\n{2,}", content) if len(p.strip()) > 20]
    if len(paras) < 4:
        raise ValueError(f"Need at least 4 paragraphs, found {len(paras)} in {path}")
    return paras[:4]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="LegalFlow – AI pipeline for legal document law firm extraction"
    )
    parser.add_argument(
        "--sample",
        choices=list(SAMPLES.keys()),
        default="ecolab",
        help="Built-in sample to use (default: ecolab)",
    )
    parser.add_argument(
        "--query",
        default=None,
        help="User query mentioning the target company (default: from sample)",
    )
    parser.add_argument(
        "--file",
        default=None,
        help="Path to a .txt file with 4+ paragraphs (default: built-in sample)",
    )
    parser.add_argument(
        "--validate",
        action="store_true",
        help="Validate output against expected sample result",
    )
    args = parser.parse_args()

    sample_query, sample_paragraphs, sample_expected = SAMPLES[args.sample]

    query = args.query or sample_query
    paragraphs = (
        load_paragraphs_from_file(args.file) if args.file else sample_paragraphs
    )
    expected = sample_expected if args.validate and not args.file else None

    run_pipeline(
        query=query,
        paragraphs=paragraphs,
        validate=args.validate,
        expected=expected,
    )
