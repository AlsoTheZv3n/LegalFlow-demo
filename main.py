"""
LegalFlow — Run all samples with validation, or real CUAD contracts.

Usage:
  python main.py                  Run built-in samples with validation
  python main.py --cuad           Run against real CUAD contracts from GitHub
  python main.py --cuad -n 5      Analyze 5 CUAD contracts
"""

import argparse

from src.pipeline import run_pipeline, SAMPLES
from src.run_cuad import main as run_cuad


def run_samples():
    print("=" * 60)
    print("  LegalFlow — Running all samples")
    print("=" * 60)

    results = {}

    for name, (query, paragraphs, expected) in SAMPLES.items():
        print(f"\n\n{'*' * 60}")
        print(f"  Sample: {name.upper()}")
        print(f"{'*' * 60}")

        result = run_pipeline(
            query=query,
            paragraphs=paragraphs,
            validate=True,
            expected=expected,
        )
        results[name] = result

    # Summary
    print(f"\n\n{'#' * 60}")
    print("  SUMMARY")
    print(f"{'#' * 60}")
    for name, result in results.items():
        status = "OK" if result else "FAILED"
        print(f"  {name}: {status}")


def main():
    parser = argparse.ArgumentParser(description="LegalFlow — AI Document Analysis Pipeline")
    parser.add_argument("--cuad", action="store_true", help="Run against real CUAD contracts instead of samples")
    parser.add_argument("-n", type=int, default=3, help="Number of CUAD contracts to analyze (default: 3)")
    args = parser.parse_args()

    if args.cuad:
        run_cuad()
    else:
        run_samples()


if __name__ == "__main__":
    main()
