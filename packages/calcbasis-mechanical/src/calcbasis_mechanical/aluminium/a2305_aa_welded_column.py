"""mechanical/A-2305 — columns with welds away from the ends (Specifications for Aluminum Structures, 1967)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._aa1967 import AA_NOTE, COMPRESSIVE_YIELD, KSI, MODULUS, STRESS, STRUCTURE, TEMPER, aa1967, allowable, compare
from ._en1999 import EPS, bad, positive

CALC_ID = "mechanical/A-2305"


def _formula(v, ctx):
    if v["weld_length"] > v["length"] * (1.0 + EPS):
        raise bad("The part next to welds is longer than the column.", "Check weld_length.")
    if v["haz_area"] is not None and v["area"] is None:
        raise bad("haz_area needs the area of the column.", "Enter area as well.")
    slender = v["length"] / v["radius_gyration"]
    share, soft = v["weld_length"] / v["length"], v["welded_yield"] / KSI
    longer = slender
    if slender <= sqrt(250000.0 / soft):
        longer = slender * sqrt((1.0 + 100.0 * share) / (1.0 + share * slender**2 * soft / 2500.0))
    longer = max(longer, slender)
    parent = allowable("7", slender, v)[0]
    weld = allowable("7", longer, v, welded=v["welded_yield"])[0]
    part = 1.0 if v["haz_area"] is None else v["haz_area"] / v["area"]
    if part > 1.0 + EPS:
        raise bad("The area next to the weld is larger than the whole area.", "Check the two areas.")
    stress = parent if part < 0.15 * (1.0 - EPS) else parent - part * (parent - weld)
    out = {
        "allowable_stress": stress,
        "stress_parent": parent,
        "stress_weld": weld,
        "slenderness": slender,
        "increased_slenderness": longer,
    }
    if v["area"] is not None:
        out["allowable_force"] = stress * v["area"] / 1.0e3
    compare(ctx, out, v["stress"], stress)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium columns with welds away from the ends (US 1967 edition)",
        version="1.0.0",
        summary=(
            "Allowable stress of an aluminium column with cross welds in its length, long welds along it, "
            "or a weld at the base of a cantilever, by the 1967 US specification."
        ),
        keywords=(
            "welded aluminum column allowable stress",
            "aluminum column transverse weld midheight",
            "increased slenderness ratio Lw/r weld",
            "铝合金 美标 焊接柱 许用应力",
            "铝合金 柱 横向焊缝 长细比 增大",
        ),
        inputs=(
            positive("length", "Length between points of side support; for a cantilever twice its length.", "mm", "L"),
            positive("radius_gyration", "Least radius of gyration.", "mm", "r"),
            positive(
                "weld_length",
                (
                    "Total length of the column within 1 inch (25.4 mm) of welds, without welds at supported ends. "
                    "One cross weld gives 50.8 mm; a long weld gives the whole length."
                ),
                "mm",
                "L_h",
            ),
            positive("welded_yield", "Compressive yield strength across a butt weld.", "MPa", "F_cyw"),
            positive("area", "Gross area.", "mm**2", "A", required=False),
            positive(
                "haz_area",
                (
                    "Area within 1 inch of a weld, if a weld softens only part of the section. Without a value the "
                    "whole section counts."
                ),
                "mm**2",
                "A_w",
                required=False,
            ),
            COMPRESSIVE_YIELD,
            TEMPER,
            MODULUS,
            STRUCTURE,
            STRESS,
        ),
        outputs=(
            Output("allowable_stress", "Allowable stress.", "MPa", "F"),
            Output("utilization", "Stress over allowable stress; at most 1.", "1", "U"),
            Output("allowable_force", "Allowable force.", "kN", "P_a"),
            Output("stress_parent", "Allowable stress without welds.", "MPa", "F_n"),
            Output("stress_weld", "Allowable stress if the whole section is next to the welds.", "MPa", "F_w"),
            Output("slenderness", "Slenderness ratio.", "1", "L/r"),
            Output("increased_slenderness", "Increased slenderness ratio.", "1", "L_w/r"),
        ),
        formulas=(
            "L/r > √(250000/F_cyw): L_w/r = L/r, with F_cyw in ksi",
            "otherwise: L_w/r = (L/r)·√((1 + 100·L_h/L)/(1 + (L_h/L)·(L/r)²·F_cyw/2500))",
            "F_w: column formula with L_w/r, at most F_cyw/n_y",
            "A_w/A ≥ 0.15: F = F_n − (A_w/A)·(F_n − F_w), otherwise F = F_n",
            "P_a = F·A",
        ),
        assumptions=("Stresses are elastic and come from working loads without load factors.",),
        limitations=(
            AA_NOTE,
            "Welds at supported ends, within 0.05·L, need no longer length: use A-2301.",
            "The parts of the section also need their local check with the weld strength (A-1607).",
            "The strengths are minimum values of the alloy and temper; enter them yourself.",
        ),
        sources=(aa1967("Sections 7.1.4 and 7.1.5", "Columns with welds at places other than the ends."),),
        related=(
            "mechanical/A-2301",
            "mechanical/A-1205",
            "mechanical/A-6408",
        ),
        formula=_formula,
    )
)
