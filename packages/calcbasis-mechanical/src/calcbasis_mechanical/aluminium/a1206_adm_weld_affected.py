"""mechanical/A-1206 — strength of a plate element with welds along its length (Aluminum Design Manual 2020)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._adm2020 import (
    ADM_NOTE,
    COMPRESSIVE_YIELD,
    CONSTANTS_NOTE,
    METHOD,
    MODULUS,
    TEMPER,
    available,
    element_stress,
    errata_2015,
    errata_may,
)
from ._en1999 import EPS, bad, choice, positive

CALC_ID = "mechanical/A-1206"


def _formula(v, ctx):
    if v["welded_yield"] > v["compressive_yield"] * (1.0 + EPS):
        raise bad("The welded strength is above the strength of the parent metal.", "Check the two strengths.")
    kind, ratio = v["element"], v["width"] / v["thickness"]
    compressed = v["width"] / 2.0 if kind == "web_bending" else v["width"]
    share = min(1.0, v["zone_width"] / compressed)
    if v["zone_width"] > compressed * (1.0 + EPS):
        ctx.warn("zone_wider_than_plate", "The softened zone is wider than the plate: all of it counts as welded.")
    web = 0.65 if kind == "web_bending" else None
    parent = element_stress(kind, ratio, v["temper"], v["compressive_yield"], v["modulus"], web)[0]
    soft = element_stress(kind, ratio, "other", v["welded_yield"], v["modulus"], web)[0]
    nominal = parent * (1.0 - share) + soft * share
    return {
        "available_stress": available(nominal, "buckling", v["method"]),
        "nominal_stress": nominal,
        "parent_stress": parent,
        "welded_stress": soft,
        "loss": 1.0 - nominal / parent,
        "zone_share": share,
        "slenderness": ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Strength of an aluminium plate element with lengthwise welds (US manual 2020)",
        version="1.0.0",
        summary=(
            "Compressive strength of a flange or web that a lengthwise weld has softened in part, as the average of parent "
            "and welded metal weighted by area, by the Aluminum Design Manual 2020."
        ),
        keywords=(
            "weld-affected zone aluminum weighted strength Awz",
            "welded aluminum element strength ADM",
            "longitudinal weld aluminum flange strength reduction",
            "铝合金 美标 焊接影响区 加权强度",
            "铝合金 纵向焊缝 板件强度折减",
        ),
        inputs=(
            choice(
                "element",
                "Plate: one_edge (flange held along one edge), both_edges (web in compression) or web_bending (web of a "
                "beam bent about its middle).",
                "one_edge",
                "both_edges",
                "web_bending",
            ),
            positive("width", "Clear width of the plate.", "mm", "b"),
            positive("thickness", "Thickness of the plate.", "mm", "t"),
            positive(
                "zone_width",
                "Width of the softened metal in this plate: 25 mm on each side of the centre line of each weld. For a web "
                "in bending count only the part in compression.",
                "mm",
                "b_wz",
            ),
            TEMPER,
            COMPRESSIVE_YIELD,
            positive("welded_yield", "Compressive yield strength of the welded metal.", "MPa", "F_cyw"),
            MODULUS,
            METHOD,
        ),
        outputs=(
            Output("available_stress", "Stress that may be used.", "MPa", "F_a"),
            Output("nominal_stress", "Nominal strength of the plate with welds.", "MPa", "F_c"),
            Output("parent_stress", "Strength if no metal were welded.", "MPa", "F_co"),
            Output("welded_stress", "Strength if all metal were welded.", "MPa", "F_cw"),
            Output("loss", "Part of the strength that the welds take away.", "1", "ΔF"),
            Output("zone_share", "Softened part of the area in compression.", "1", "a", intermediate=True),
            Output("slenderness", "Width over thickness.", "1", "λ", intermediate=True),
        ),
        formulas=(
            "a = b_wz/b (compression), b_wz/(b/2) (web in bending), λ = b/t",
            "F_c = F_co·(1 − a) + F_cw·a",
            "F_a = F_c/1.65 (asd), 0.90·F_c (lrfd)",
            "ΔF = 1 − F_c/F_co",
        ),
        assumptions=(
            ADM_NOTE,
            CONSTANTS_NOTE,
            "F_co and F_cw come from the same rules as in A-1609. The constants for the welded metal are those of tempers O, H "
            "and T1 to T4.",
        ),
        limitations=(
            "For welds along the plate. A plate welded right across has the welded strength, unless it is too stocky to buckle.",
            "A web in bending is taken as bent about its middle, so that half of it is in compression.",
            "Take the welded strengths from the table of the manual for your alloy.",
        ),
        sources=(
            errata_2015("B.5.4, equation (B.5-4)", "Weighted strength of a welded plate, uniform compression."),
            errata_may("B.5.5, equation (B.5-13)", "Weighted strength in bending."),
        ),
        related=("mechanical/A-1205", "mechanical/A-1609", "mechanical/A-6409"),
        formula=_formula,
    )
)
