"""mechanical/R-6401 — Anchorage length with all factors (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._abroad import (
    BAR_STRENGTH,
    CYLINDER,
    SAFETY,
    SCOPE_EN,
    check_range,
    en1992,
    en_tension,
)

CALC_ID = "mechanical/R-6401"
# K of Figure 8.4: links around the bar, bars across it outside, or bars across it inside
CONFINED = {"in_bend_of_link": 0.10, "outside": 0.05, "inside": 0.0}


def _formula(v, ctx):
    f, fy, d = v["concrete_strength"], v["yield_strength"], v["bar_diameter"]
    check_range("en1992", f, fy, CALC_ID)
    if d >= 132.0:
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: bar_diameter is too large.", hint="Enter the diameter in millimetres."
        )
    squeezed = v["direction"] == "compression"
    bent = v["shape"] == "bent"
    if squeezed and bent:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: a bend does not help a bar in compression.", hint="Choose straight."
        )
    design = fy / 1.15
    stress = design if v["bar_stress"] is None else v["bar_stress"]
    if stress > design * (1.0 + 1e-6):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: bar_stress is above the design strength of {design:.4g} MPa.",
            hint="Leave it out for a bar that is fully used.",
        )
    bond = (
        2.25
        * (1.0 if v["bond"] == "good" else 0.7)
        * min(1.0, (132.0 - d) / 100.0)
        * en_tension(min(f, 60.0), v["concrete_factor"])
    )
    basic = d / 4.0 * stress / bond
    shape = cover = links = pressure = 1.0
    if not squeezed:
        if v["concrete_around"] is not None:
            around = v["concrete_around"]
            free = 3.0 * d if bent else d
            shape = 0.7 if bent and around > 3.0 * d else 1.0
            cover = min(max(1.0 - 0.15 * (around - free) / d, 0.7), 1.0)
        if v["link_area"] is not None:
            bar = math.pi * d**2 / 4.0
            extra = v["link_area"] / bar - (0.25 if v["member"] == "beam" else 0.0)
            links = min(max(1.0 - CONFINED[v["link_place"]] * max(extra, 0.0), 0.7), 1.0)
        pressure = min(max(1.0 - 0.04 * v["pressure"], 0.7), 1.0)
    welded = 0.7 if v["welded_bar"] == "yes" else 1.0
    together = max(cover * links * pressure, 0.7)
    least = max((0.6 if squeezed else 0.3) * basic, 10.0 * d, 100.0)
    length = shape * welded * together * basic
    return {
        "anchorage_length": max(length, least),
        "basic_length": basic,
        "bond_strength": bond,
        "least_length": least,
        "shape_factor": shape,
        "cover_factor": cover,
        "link_factor": links,
        "weld_factor": welded,
        "pressure_factor": pressure,
        "joint_factor": together,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Anchorage length with all factors (EN 1992-1-1)",
        version="1.0.0",
        summary="Design anchorage length of a ribbed bar with the factors for shape, cover, links, welded cross bars and pressure, to EN 1992-1-1, 8.4.2 to 8.4.4.",
        keywords=(
            "anchorage length",
            "development length",
            "bond",
            "alpha factors",
            "welded transverse bar",
            "transverse pressure",
            "EN 1992",
            "Eurocode 2",
            "锚固长度",
            "粘结条件",
            "锚固修正系数",
        ),
        inputs=(
            positive(
                "bar_diameter", "Diameter of the bar. For a pair of welded fabric bars 1.41 times the wire.", "mm", "φ"
            ),
            CYLINDER,
            BAR_STRENGTH,
            positive(
                "bar_stress",
                "Design stress of the bar where the anchorage starts. Left out: the full design strength.",
                "MPa",
                "σ_sd",
                False,
            ),
            Param(
                "direction",
                "Force in the bar.",
                kind="choice",
                choices=("tension", "compression"),
                default="tension",
                default_reason="the longer length",
            ),
            Param(
                "bond",
                "good: bars in the bottom part of the pour, or steep bars. poor: all others, such as top bars of deep beams (Figure 8.2).",
                kind="choice",
                choices=("good", "poor"),
                default="poor",
                default_reason="the safe choice",
            ),
            Param(
                "shape",
                "straight, or bent: a bend, hook or loop at the end.",
                kind="choice",
                choices=("straight", "bent"),
                default="straight",
                default_reason="a bar without a hook",
            ),
            positive(
                "concrete_around",
                "Least of the side cover, the cover and half the clear distance to the next bar (Figure 8.3). Left out: no bonus.",
                "mm",
                "c_d",
                False,
            ),
            not_negative(
                "link_area",
                "Area of all bars across this bar along its anchorage, not welded to it. Left out: no bonus.",
                "mm**2",
                "ΣA_st",
                False,
            ),
            Param(
                "link_place",
                "in_bend_of_link: the bar sits in the corner of a link. outside: the cross bars lie between the bar and the surface. inside: they lie behind it (Figure 8.4).",
                kind="choice",
                choices=("in_bend_of_link", "outside", "inside"),
                default="inside",
                default_reason="no bonus",
            ),
            Param(
                "member",
                "Member. Beams need some links before the bonus starts.",
                kind="choice",
                choices=("beam", "slab"),
                default="beam",
                default_reason="the safe choice",
            ),
            Param(
                "welded_bar",
                "yes: a cross bar of at least 0.6 times the diameter is welded to the bar within the length.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="bars that are only tied",
            ),
            zero(
                "pressure",
                "Pressure across the bar along its anchorage, as over a direct support.",
                "MPa",
                "p",
                "the safe choice",
            ),
            SAFETY,
        ),
        outputs=(
            Output("anchorage_length", "Design anchorage length.", "mm", "l_bd"),
            Output("basic_length", "Basic length.", "mm", "l_b"),
            Output("bond_strength", "Design bond strength.", "MPa", "f_bd"),
            Output("least_length", "Least length.", "mm", "l_min"),
            Output("shape_factor", "Factor for the shape.", "1", "α_1"),
            Output("cover_factor", "Factor for the cover.", "1", "α_2"),
            Output("link_factor", "Factor for bars across.", "1", "α_3"),
            Output("weld_factor", "Factor for a welded cross bar.", "1", "α_4"),
            Output("pressure_factor", "Factor for pressure across.", "1", "α_5"),
            Output("joint_factor", "Product of α_2, α_3 and α_5, at least 0.7.", "1", "α_p"),
        ),
        formulas=(
            "l_bd = max(α_1·α_4·α_p·l_b, l_min), α_p = max(α_2·α_3·α_5, 0.7)",
            "l_b = φ/4·σ_sd/f_bd, full design strength σ_sd = f_yk/1.15",
            "f_bd = 2.25·η_1·η_2·f_ctd, η_1 = 1.0 good, 0.7 poor, η_2 = min(1, (132 − φ)/100)",
            "f_ctd = 0.7·f_ctm/γ_c, f_ck counts up to 60 MPa",
            "l_min = max(0.3·l_b, 10·φ, 100 mm), 0.6·l_b in compression",
            "α_1 = 0.7 for a bent bar with c_d > 3·φ, else 1.0",
            "α_2 = 1 − 0.15·(c_d − φ)/φ straight, 1 − 0.15·(c_d − 3·φ)/φ bent, 0.7 to 1.0",
            "α_3 = 1 − K·(ΣA_st/A_s − k), 0.7 to 1.0, K = 0.1, 0.05, 0, k = 0.25 for beams, 0 for slabs",
            "α_4 = 0.7 with a welded cross bar",
            "α_5 = 1 − 0.04·p, 0.7 to 1.0",
            "compression: α_1 = α_2 = α_3 = α_5 = 1.0",
        ),
        assumptions=("The bond stress is even along the bar.",),
        limitations=(
            SCOPE_EN,
            "For ribbed bars, not for bundles.",
            "For laps and for a comparison with other codes see mechanical/C-1412.",
            "A bent bar needs a check of the concrete inside the bend by 8.3.",
        ),
        sources=(en1992("8.4.2, 8.4.3, 8.4.4, Table 8.2", "Bond strength, basic length and the factors."),),
        related=(
            "mechanical/C-1412",
            "mechanical/R-6403",
            "mechanical/R-6202",
        ),
        formula=_formula,
    )
)
