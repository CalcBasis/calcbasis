"""Shared inputs and relations of the polymerization calculations. Times in s, concentrations in mol/L."""

from __future__ import annotations

import math

from calcbasis import Param, Source

from ._common import own, positive

RADICAL_BALANCE = own(
    "Balance of the radicals in a steady state",
    "Radicals form at 2·f·k_d·[I] and vanish at 2·k_t·[M·]², both rates counted in radicals. No empirical constant is "
    "used.",
)
CARBON_LECTURE = Source(
    title="CHEMENG 160, Polymer Science and Engineering, lecture 6",
    publisher="Stanford University",
    license_status="method_cited",
    url="https://web.stanford.edu/class/cheme160/lectures/lecture6.pdf",
    note="Read as extracted text for the scheme of the radical polymerization and for the way in which the rates of "
    "initiation and termination are counted.",
)
COPOLYMER_LECTURE = Source(
    title="MATSE 202, Introduction to Polymer Materials, lesson 8",
    publisher="Pennsylvania State University",
    license_status="method_cited",
    section="Equations 8.7 to 8.9",
    url="https://courses.ems.psu.edu/matse202/book/export/html/694",
    note="Read for the copolymer composition equation, the azeotrope and the worked example, which is used as a "
    "verification case.",
)
INITIATOR = (
    positive("monomer", "Concentration of the monomer at the start.", "mol/L", "M_0"),
    positive("initiator", "Concentration of the initiator at the start.", "mol/L", "I_0"),
    positive("decomposition_constant", "Rate constant of the decomposition of the initiator.", "1/s", "k_d"),
    Param(
        "efficiency",
        "Share of the radicals from the initiator that start a chain.",
        unit="1",
        symbol="f",
        hard_min=0.0,
        hard_min_exclusive=True,
        hard_max=1.0,
        required=False,
        default=0.5,
        default_reason="typical value of the lecture",
    ),
    positive("propagation_constant", "Rate constant of the propagation.", "L/(mol*s)", "k_p"),
    positive(
        "termination_constant",
        "Rate constant of the termination, with radicals vanishing at 2·k_t·[M·]².",
        "L/(mol*s)",
        "k_t",
    ),
)


def radicals(v) -> tuple[float, float]:
    """Rate of initiation in mol/(L·s) and concentration of the growing chains in mol/L, at the start."""
    start = 2.0 * v["efficiency"] * v["decomposition_constant"] * v["initiator"]
    return start, math.sqrt(start / (2.0 * v["termination_constant"]))


STEP_LECTURE = Source(
    title="MATSE 202, Introduction to Polymer Materials, lesson 3",
    publisher="Pennsylvania State University",
    license_status="method_cited",
    url="https://courses.ems.psu.edu/matse202/book/export/html/517",
    note="Read for the Carothers equation with unequal amounts of the end groups and for the distribution of the "
    "chain lengths.",
)
