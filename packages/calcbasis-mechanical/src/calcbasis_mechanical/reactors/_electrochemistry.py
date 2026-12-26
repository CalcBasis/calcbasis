"""Constant and source shared by the electrochemical calculations."""

from __future__ import annotations

from calcbasis import Source

FARADAY = 1.602176634e-19 * 6.02214076e23  # C/mol, exact in the SI of 2019

REACTOR_PAPER = Source(
    title="Electrochemical reactors, International Journal of Engineering Education 14 (1998) no. 6",
    publisher="International Journal of Engineering Education",
    license_status="method_cited",
    url="https://www.ijee.ie/articles/Vol14-6/ijee1045.pdf",
    note="Read as extracted text for the conversion of the batch, plug flow and stirred reactor under control by mass "
    "transfer.",
)
