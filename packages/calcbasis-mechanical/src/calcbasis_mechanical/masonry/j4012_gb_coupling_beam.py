"""mechanical/J-4012 — coupling beam of reinforced blocks in an earthquake (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GROUTED_STRENGTH, SCOPE, SEISMIC_REDUCTION, gb50003, scope_error, wrong

CALC_ID = "mechanical/J-4012"


_RAISE = {"1": 1.3, "2": 1.2, "3": 1.1, "4": 1.0}  # 10.5.7


def _formula(v, ctx):
    deep, slender = v["depth"] - v["bar_distance"], 1000.0 * v["span"] / v["depth"]
    if deep <= 0.0:
        raise wrong(CALC_ID, "bar_distance is larger than the beam.", "Check depth and bar_distance.")
    if slender > 2.5 * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID,
            f"the span is {slender:.3g} times the depth, above 2.5.",
            "The code asks for a concrete beam there.",
        )
    strength, factor = v["strength"], v["seismic_factor"]
    demand = _RAISE[v["grade"]] * (v["left_moment"] + v["right_moment"]) / v["span"] + v["gravity_shear"]
    if demand <= 0.0:
        raise wrong(CALC_ID, "the beam has no load.", "Give the end moments or the gravity shear.")
    most = 0.15 * strength * v["width"] * deep / factor / 1000.0
    masonry = 0.56 * 0.2 * strength**0.55 * v["width"] * deep / 1000.0
    each = 0.7 * v["stirrup_strength"] * deep / 1000.0
    capacity = min((masonry + each * v["stirrup_area"] / v["stirrup_spacing"]) / factor, most)
    if demand > most * (1.0 + 1e-9):
        ctx.warn(
            "section_small",
            "The section is too small. More stirrups do not help: lower the beam or make it of concrete.",
        )
    elif demand > capacity * (1.0 + 1e-9):
        ctx.warn("overloaded", "The beam needs more stirrups.")
    return {
        "utilization": demand / capacity,
        "design_shear": demand,
        "capacity": capacity,
        "section_limit": most,
        "raise_factor": _RAISE[v["grade"]],
        "span_ratio": slender,
        "stirrup_need": max(factor * demand - masonry, 0.0) / each,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Coupling beam of reinforced blocks in an earthquake (GB 50003)",
        version="1.0.0",
        summary="Design shear force of a coupling beam between two walls of reinforced blocks from its end moments, raised for the seismic grade, and the check of its section and stirrups.",
        keywords=(
            "coupling beam",
            "reinforced block masonry",
            "seismic grade",
            "strong shear weak bending",
            "stirrups",
            "连梁",
            "配筋砌块砌体抗震墙",
            "强剪弱弯",
            "剪力增大系数",
            "抗震等级",
            "masonry",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param("grade", "Seismic grade of the wall.", kind="choice", choices=("1", "2", "3", "4")),
            Param(
                "left_moment", "Design moment at the left end with earthquake.", unit="kN*m", symbol="M_l", hard_min=0.0
            ),
            Param(
                "right_moment",
                "Design moment at the right end, turning the same way.",
                unit="kN*m",
                symbol="M_r",
                hard_min=0.0,
            ),
            Param(
                "gravity_shear",
                "Shear force from the gravity load that acts with the earthquake, on a simple beam.",
                unit="kN",
                symbol="V_G",
                hard_min=0.0,
            ),
            Param("span", "Clear span.", unit="m", symbol="l_n", hard_min=0.0, hard_min_exclusive=True),
            Param("width", "Width of the beam.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("depth", "Depth of the beam.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "bar_distance",
                "From the edge in tension to the centre of the bars.",
                unit="mm",
                symbol="a_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            GROUTED_STRENGTH,
            Param(
                "stirrup_area",
                "Area of all legs of the stirrups in one section.",
                unit="mm**2",
                symbol="A_sv",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stirrup_spacing",
                "Spacing of the stirrups.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stirrup_strength",
                "Design strength of the stirrups.",
                unit="MPa",
                symbol="f_yv",
                required=False,
                default=270.0,
                default_reason="HPB300",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            SEISMIC_REDUCTION,
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("design_shear", "Design shear force.", "kN", "V_b"),
            Output("capacity", "Shear force that the beam carries.", "kN", "V_u"),
            Output("section_limit", "Most shear force for the section, whatever the stirrups.", "kN", "V_max"),
            Output("raise_factor", "Factor for the seismic grade.", "1", "η_v"),
            Output("span_ratio", "Span over depth.", "1", "l_n/h"),
            Output("stirrup_need", "Stirrup area over spacing that is needed.", "mm", "a_sv"),
        ),
        formulas=(
            "V_b = η_v·(M_l + M_r)/l_n + V_G",
            "V_b ≤ 0.15·f_g·b·h_0/γ_RE",
            "V_b ≤ (0.56·f_vg·b·h_0 + 0.7·f_yv·A_sv/s·h_0)/γ_RE, f_vg = 0.2·f_g^0.55",
        ),
        assumptions=(
            "The two end moments turn the same way, as in an earthquake. Take the direction with the larger sum.",
        ),
        limitations=(
            SCOPE,
            "Bending needs its own check: mechanical/J-3305 with the moment times γ_RE.",
            "The rules for the least stirrups and bars of 10.5.14 are not checked.",
        ),
        sources=(
            gb50003(
                "10.5.6 to 10.5.8, 3.2.1, 3.2.2",
                "Raised shear force, limit of the section, and stirrups of the coupling beam.",
            ),
        ),
        related=(
            "mechanical/J-3305",
            "mechanical/J-4010",
            "mechanical/J-4011",
            "mechanical/J-1003",
        ),
        formula=_formula,
    )
)
