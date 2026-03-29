"""
Sample: Stock and Asset Purchase Agreement
Parties: Ecolab Inc. (Purchaser) / Purolite Corporation (Seller)
Source: SEC EDGAR – Exhibit 10.1
"""

SAMPLE_QUERY = "Is Kirkland & Ellis present in the agreement?"

PARAGRAPHS = [
    # Paragraph 1 – Party introductions
    """This Stock and Asset Purchase Agreement is entered into as of October 28, 2021,
among Purolite Corporation, a Delaware corporation, along with Stefan E. Brodie and
Don B. Brodie (collectively referred to as the Sellers), and Ecolab Inc., a Delaware
corporation, as the Purchaser. Additionally, Gibson, Dunn & Crutcher LLP, as an
independent third-party representative, is engaged for specific advisory roles
outlined in this Agreement.""",

    # Paragraph 2 – Governing law / boilerplate
    """This Agreement shall be governed by and construed in accordance with the internal
laws of the State of Delaware, without giving effect to any choice or conflict of law
provision. Each clause within this Agreement shall be interpreted independently, and
the invalidity of one clause shall not affect the enforceability of the remaining
provisions. Headings are for convenience only and shall not affect the interpretation
of this Agreement. Nothing herein shall be construed as limiting or waiving any rights
or obligations under applicable law unless expressly stated.""",

    # Paragraph 3 – Notice addresses with law firms
    """Such notices, demands, and other communications shall be directed to the Parties
at their respective addresses. One Party may be contacted at: 1 Ecolab Place,
St. Paul, Minnesota 55102, Attention: General Counsel, with a copy (which shall not
constitute notice) to: Shearman & Sterling LLP, 599 Lexington Avenue, New York,
New York 10022, Attention: Adam Miller. Another Party may be reached at: Purolite
Corporation, 2201 Renaissance Boulevard, King of Prussia, Pennsylvania 19406,
Attention: Stefan E. Brodie; Howard Brodie, with a copy (which shall not constitute
notice) to: Cleary Gottlieb Steen & Hamilton LLP, One Liberty Plaza, New York,
New York 10006, Attention: John Reynolds; Sarah Lee. Additional communications
relating to the role of the third-party representative shall be directed to:
Gibson, Dunn & Crutcher LLP, 200 Park Avenue, New York, New York 10166,
Attention: Jane Smith.""",

    # Paragraph 4 – Interpretation / definitions boilerplate
    """All references to the singular include the plural and vice versa, and all
references to any gender include all genders. The Parties agree that any ambiguities
in the language of this Agreement shall not be construed against either Party.
Section headings used in this Agreement are for reference only and shall not affect
the meaning or interpretation of any provision.""",
]

# Expected output for validation
EXPECTED_OUTPUT = {
    "buyer_firm": "Shearman & Sterling LLP",
    "seller_firm": "Cleary Gottlieb Steen & Hamilton LLP",
    "third_party": "Gibson, Dunn & Crutcher LLP",
    "contains_target_firm": False,
}
