# LegalFlow

A three-step LLM pipeline that extracts **law firm representations** from M&A and asset purchase agreements, and verifies whether a target company is present.

Built as a portfolio project demonstrating agentic prompt engineering and structured LLM output design — directly inspired by the kind of AI workflows used in enterprise legal intelligence platforms.

## Pipeline Architecture

```
User Query
    |
    v
+---------------------------------------------+
|  LLM1 - Query Classifier                    |
|  Identifies target company from query        |
|  -> "The target company is Kirkland..."      |
+-----------------------+---------------------+
                        |
                        v
+---------------------------------------------+
|  LLM2 - Paragraph Parser (x4)               |
|  Extracts buyer/seller/third-party           |
|  law firms per paragraph independently       |
+-----------------------+---------------------+
                        |
                        v
+---------------------------------------------+
|  LLM3 - JSON Compiler                       |
|  Aggregates results into structured          |
|  output with strict JSON format              |
+---------------------------------------------+
                        |
                        v
{
  "buyer_firm": "Shearman & Sterling LLP",
  "seller_firm": "Cleary Gottlieb Steen & Hamilton LLP",
  "third_party": "Gibson, Dunn & Crutcher LLP",
  "contains_target_firm": false
}
```

## Quickstart

### With Docker (recommended)

```bash
git clone https://github.com/your-username/legalflow.git
cd legalflow

cp .env.example .env
# Add your ANTHROPIC_API_KEY to .env

# Run built-in samples with validation
docker compose up --build

# Run against real CUAD contracts
docker compose run --rm legalflow --cuad
```

### Without Docker

```bash
pip install -r requirements.txt

cp .env.example .env
# Add your ANTHROPIC_API_KEY to .env

# Run built-in samples with validation
python main.py

# Run against real CUAD contracts
python main.py --cuad

# Run a specific sample
python -m src.pipeline --sample devcon --validate

# Custom query against a sample
python -m src.pipeline --query "Is Skadden Arps present in the agreement?"

# Your own agreement (plain text, paragraphs separated by blank lines)
python -m src.pipeline --query "Is Sullivan & Cromwell present?" --file my_agreement.txt
```

## Project Structure

```
legalflow/
├── main.py                      # Entrypoint: runs samples or CUAD contracts
├── src/
│   ├── pipeline.py              # Core three-step LLM pipeline
│   ├── run_cuad.py              # CUAD dataset loader and runner
│   └── prompts.py               # System prompts for LLM1, LLM2, LLM3
├── samples/
│   ├── ecolab_purolite.py       # Ecolab/Purolite SEC agreement sample
│   └── devcon_adelphia.py       # Devcon/Adelphia SEC agreement sample
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

## Data Sources

### Built-in Samples

Both samples are derived from real SEC EDGAR filings (public domain):

| Sample | Agreement | Parties | Source |
|--------|-----------|---------|--------|
| `ecolab` | Stock and Asset Purchase Agreement (Oct 2021) | Ecolab Inc. / Purolite Corporation | SEC EDGAR |
| `devcon` | Asset Purchase Agreement (Jan 2005) | Devcon Security Services Corp. / Adelphia Communications | [SEC EDGAR Exhibit 10.1](https://www.sec.gov/Archives/edgar/data/28452/000119312505012401/dex101.htm) |

### CUAD Dataset (real contracts)

The `--cuad` mode downloads and analyzes real contracts from the **Contract Understanding Atticus Dataset**:

- **510 contracts** from SEC EDGAR filings
- **13,000+ expert annotations** across 41 legal clause categories
- **License:** CC BY 4.0
- **Source:** [TheAtticusProject/cuad](https://github.com/TheAtticusProject/cuad)
- **Paper:** [CUAD: An Expert-Annotated NLP Dataset for Legal Contract Review](https://arxiv.org/abs/2103.06268) (Hendrycks et al., 2021)

The pipeline automatically selects contracts with buyer/seller structures and named law firms for best results.

## Sample Output

```
############################################################
  LegalFlow — AI Document Analysis Pipeline
############################################################

============================================================
STEP 1 — Query Classifier
============================================================
Input: 'Is Kirkland & Ellis present in the agreement?'
Output:
The target company is Kirkland & Ellis.

  -> Target company identified: 'Kirkland & Ellis'

============================================================
STEP 2 — Paragraph Parser
============================================================
Target company: 'Kirkland & Ellis'
Paragraphs to analyze: 4

--- Paragraph 1 ---
  * Buyer: Ecolab Inc.
  * Buyer Representative: Not stated
  * Seller: Purolite Corporation
  * Seller Representative: Not stated
  > Third-Party Representation: Advisory roles, Gibson, Dunn & Crutcher LLP
  * Target Company Mentioned: No

--- Paragraph 3 ---
  > Buyer Representative: Shearman & Sterling LLP
  > Seller Representative: Cleary Gottlieb Steen & Hamilton LLP
  > Third-Party Representation: Gibson, Dunn & Crutcher LLP
  * Target Company Mentioned: No

============================================================
STEP 3 — JSON Compiler
============================================================
{
  "buyer_firm": "Shearman & Sterling LLP",
  "seller_firm": "Cleary Gottlieb Steen & Hamilton LLP",
  "third_party": "Gibson, Dunn & Crutcher LLP",
  "contains_target_firm": false
}

============================================================
VALIDATION
============================================================
  OK buyer_firm: got='Shearman & Sterling LLP'  expected='Shearman & Sterling LLP'
  OK seller_firm: got='Cleary Gottlieb Steen & Hamilton LLP'  expected='Cleary Gottlieb Steen & Hamilton LLP'
  OK third_party: got='Gibson, Dunn & Crutcher LLP'  expected='Gibson, Dunn & Crutcher LLP'
  OK contains_target_firm: got=False  expected=False

  All checks passed
```

## Design Decisions

**Why three separate LLM calls instead of one?**

Each step has a clearly scoped task. LLM1 does intent classification, LLM2 does extraction (independently per paragraph, which avoids attention dilution over long contexts), and LLM3 does aggregation with strict output formatting. This mirrors how production-grade agentic workflows decompose complex tasks into reliable, testable steps.

**Why strict output formatting in prompts?**

Downstream parsing depends on deterministic structure. Explicit output constraints at each step dramatically reduce hallucination and JSON parsing errors.

**Why Claude Haiku 4.5?**

The pipeline is optimized for fast, cost-efficient inference. Haiku 4.5 handles the structured extraction tasks well. For maximum accuracy, swap the `MODEL` constant in `src/pipeline.py` to `claude-opus-4-6`.

## Tech Stack

- **LLM:** Claude Haiku 4.5 via [Anthropic API](https://docs.anthropic.com/)
- **Language:** Python 3.12
- **Dependencies:** `anthropic`, `python-dotenv`
- **Containerization:** Docker

## Requirements

```
anthropic>=0.40.0
python-dotenv>=1.0.0
```

## License

MIT

## Author

Sven Weidenmann
