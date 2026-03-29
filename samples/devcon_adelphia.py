"""
Sample: Asset Purchase Agreement
Parties: Devcon Security Services Corp. (Purchaser) / Starpoint LP, Cable Sentry Corp.,
         Coral Security Inc., Westview Security Inc. (Sellers), Adelphia Communications Corp.
Source: SEC EDGAR – Exhibit 10.1 (January 21, 2005)
URL: https://www.sec.gov/Archives/edgar/data/28452/000119312505012401/dex101.htm
"""

SAMPLE_QUERY = "Is Kasowitz Benson Torres present in the agreement?"

PARAGRAPHS = [
    # Paragraph 1 – Party introductions
    """This Asset Purchase Agreement is entered into as of January 21, 2005, by and among
Starpoint, Limited Partnership, a Pennsylvania limited partnership, Cable Sentry
Corporation, a Florida corporation, Coral Security, Inc., a Florida corporation,
Westview Security, Inc., a Florida corporation, as Sellers, Adelphia Communications
Corporation, a Delaware corporation, and Devcon Security Services Corp., a Florida
corporation, as Purchaser.""",

    # Paragraph 2 – Governing law / boilerplate
    """This Agreement shall be construed in accordance with, and governed in all respects
by, the laws of the State of Delaware (without giving effect to conflicts or choice of
law provisions thereof that would give rise to the application of the domestic
substantive law of any other jurisdiction). Time is of the essence for this Agreement.
The table of contents of this Agreement and the headings contained in this Agreement
are for convenience of reference only, shall not be deemed to be a part of this
Agreement and shall not be referred to in connection with the construction or
interpretation of this Agreement.""",

    # Paragraph 3 – Notice addresses with law firms
    """All notices and other communications under this Agreement shall be in writing and
shall be deemed to have been duly received if given by facsimile, certified or
registered mail, or courier, and addressed as follows: if to Purchaser: Devcon Security
Services Corp., Attention: President, c/o Devcon International Corp., 1350 E. Newport
Center Drive, Suite 201, Deerfield Beach, Florida 33443, with a copy to: Greenberg
Traurig, P.A., 1221 Brickell Avenue, Miami, FL 33131, Attention: Robert L. Grossman,
Esq., and Greenberg Traurig, LLP, 200 Park Avenue, New York, New York 10166,
Attention: Richard Miller, Esq. If to any of the Sellers: Adelphia Communications
Corporation, Attention: General Counsel, 5619 DTC Parkway, Greenwood Village, Colorado
80111, with a copy to: Holme Roberts & Owen LLP, Attention: Mashenka Lundberg, Esq.,
1700 Lincoln St., Suite 4100, Denver, Colorado 80203.""",

    # Paragraph 4 – Closing location and procedure
    """The closing of the transactions contemplated by this Agreement shall be held at the
offices of Holme Roberts & Owen LLP in Denver, Colorado at 10:00 a.m. (Colorado time)
thirty days following the date as of which the Sale Order is entered, or at such other
time and place as the parties may agree. Failure to consummate the purchase and sale
provided for in this Agreement on the date and time and at the place determined pursuant
to this Section will not result in the termination of this Agreement and will not
relieve any party of any obligation under this Agreement.""",
]

# Expected output for validation
EXPECTED_OUTPUT = {
    "buyer_firm": "Greenberg Traurig, P.A.",
    "seller_firm": "Holme Roberts & Owen LLP",
    "third_party": "Holme Roberts & Owen LLP",
    "contains_target_firm": False,
}
