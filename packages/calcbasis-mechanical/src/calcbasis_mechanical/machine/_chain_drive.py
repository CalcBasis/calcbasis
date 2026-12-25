"""Shared sources and inputs of the roller chain selection (M-6304, M-6305, M-6309)."""

from __future__ import annotations

from calcbasis import Param, Source

ISO_10823 = Source(
    title="ISO 10823, Guidelines for the selection of roller chain drives, editions 1996 and 2004",
    publisher="ISO",
    license_status="cite_only",
    section="4 to 9 (1996), 4 to 7.2.2 (2004)",
    url="https://cdn.standards.iteh.ai/samples/31532/94e9bcec312b4eccaebe9012a88ec82e/ISO-10823-2004.pdf",
    note="Read in the free preview pages of both editions. The capacity charts are not reproduced: they stand for typical chains, "
    "and the standard itself sends the reader to the chart of the chain maker.",
)
AUTODESK = Source(
    title="Roller Chain Calculation Basics and Roller Chain Strength Check (Autodesk Inventor help)",
    publisher="Autodesk",
    license_status="cite_only",
    section="lubrication; power rating; teeth factor",
    url="https://help.autodesk.com/view/INVNTOR/2024/ENU/?guid=GUID-F7B55633-DDE2-4740-A642-8E2099E3A031",
    note="Speed limits of the kinds of lubrication, the oil by temperature, the tooth factor (19/z)^1.08 and the rating equations. "
    "Two of the printed rating equations carry misprints; they were corrected with published rating tables.",
)
RATING_TABLES = Source(
    title="Horsepower rating tables of roller chain drives: American Chain Association 2001 and Timken Drives catalogue 10910",
    publisher="American Chain Association; The Timken Company",
    license_status="cite_only",
    url="https://www.timken.com/wp-content/uploads/2016/10/10910_Drives-Product-Catalog-1.pdf",
    note="The equations reproduce the compared values of the chains 25, 35, 40, 50, 60, 80, 100, 120, 140 and 240 for 11, 17 and 25 "
    "teeth to the printed digits.",
)


def teeth(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, symbol=symbol, hard_min=9.0, hard_max=200.0)
