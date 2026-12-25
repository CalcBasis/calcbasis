"""mechanical/C-6202 — Driven pile in clay, alpha method (FHWA GEC 12)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import fhwa_soils, gec12, not_negative, positive
from ._piles import FACTOR, FS, LOAD, UNIT_WEIGHT, overburden, profile, solid, usable

CALC_ID = "mechanical/C-6202"
SCOPE = "Follows FHWA GEC 12 (2016). The AASHTO specifications decide for a project in the United States."


def _section(v):
    """Perimeter and gross area; an H-pile counts as the box around it."""
    size, height = v["pile_size"], v.get("section_height")
    if (v["shape"] == "h_pile") != (height is not None):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: section_height belongs to H-piles, and they need it.",
            hint="Leave it out for round and square piles.",
        )
    return (2.0 * (size + height), size * height) if height is not None else solid(v["shape"], size)


def _formula(v, ctx):
    perimeter, area = _section(v)
    rows = v["layers"]
    means, _ = overburden(rows)
    shaft = 0.0
    lowest, highest = 1.0, 0.0
    for r, stress in zip(rows, means, strict=True):
        su, alpha = r["undrained_strength"], r["adhesion_factor"]
        if su <= 0.0:
            continue
        if alpha == 0.0:
            ratio = su / stress
            alpha = min(0.5 * ratio ** (-0.5 if ratio <= 1.0 else -0.25), 1.0)
        lowest, highest = min(lowest, alpha), max(highest, alpha)
        shaft += perimeter * r["thickness"] * alpha * su
    unit = v["toe_factor"] * v["toe_strength"]
    toe = unit * area
    total = shaft + toe
    if total <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: all strengths are zero.",
            hint="Give the undrained strength of the clay layers.",
        )
    return {
        "nominal_resistance": total,
        **usable(v, total, ctx, CALC_ID),
        "shaft_resistance": shaft,
        "toe_resistance": toe,
        "unit_toe": unit,
        "length": sum(r["thickness"] for r in rows),
        "perimeter": perimeter,
        "toe_area": area,
        **({"lowest_alpha": lowest, "highest_alpha": highest} if highest > 0.0 else {}),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Driven pile in clay, alpha method (FHWA GEC 12)",
        version="1.0.0",
        summary="Nominal resistance of a driven pile in clay from the undrained strength, with the adhesion factor from the charts of the manual or from the API formulas, to FHWA GEC 12, 7.2.1.3.",
        keywords=(
            "alpha method",
            "driven pile",
            "clay",
            "adhesion factor",
            "undrained shear strength",
            "total stress",
            "Tomlinson",
            "API RP 2A",
            "pile resistance",
            "α 法",
            "打入桩",
            "黏性土",
            "不排水抗剪强度",
            "黏着系数",
            "GEC 12",
        ),
        inputs=(
            Param(
                "shape",
                "Section of the pile: round, square, or h_pile, where the box around the steel section counts.",
                kind="choice",
                choices=("round", "square", "h_pile"),
                default="round",
                default_reason="most piles in the tables are round",
            ),
            positive("pile_size", "Diameter, side of a square, or flange width of an H-pile.", "m", "b"),
            positive("section_height", "Height of the section of an H-pile.", "m", "h", False),
            profile(
                not_negative(
                    "undrained_strength",
                    "Mean undrained shear strength. Zero for layers that do not count.",
                    "kPa",
                    "s_ui",
                ),
                not_negative(
                    "adhesion_factor",
                    "Adhesion factor read from Figure 7-17 or 7-18. Zero for the API formulas.",
                    "1",
                    "α_i",
                    hard_max=2.0,
                ),
                UNIT_WEIGHT,
            ),
            not_negative("toe_strength", "Undrained shear strength at the toe. Zero leaves the toe out.", "kPa", "s_u"),
            positive(
                "toe_factor",
                "Bearing capacity factor of the toe.",
                "1",
                "N_c",
                default=9.0,
                default_reason="GEC 12, 7.2.1.3.2, for deep foundations",
            ),
            FACTOR,
            FS,
            LOAD,
        ),
        outputs=(
            Output("nominal_resistance", "Nominal (ultimate) resistance of the pile.", "kN", "R_n"),
            Output("usable_resistance", "Resistance with the resistance factor or the safety factor.", "kN", "R_a"),
            Output("utilization", "Load over the resistance that may be used.", "percent", "η"),
            Output("shaft_resistance", "Resistance along the shaft.", "kN", "R_s"),
            Output("toe_resistance", "Resistance at the toe.", "kN", "R_p"),
            Output("unit_toe", "Resistance at the toe per area.", "kPa", "q_p"),
            Output("length", "Length of the pile in the soil.", "m", "D"),
            Output("perimeter", "Perimeter of the pile.", "m", "C_d"),
            Output("toe_area", "Area of the toe.", "m**2", "A_p"),
            Output("lowest_alpha", "Smallest adhesion factor in the layers.", "1", "α_min"),
            Output("highest_alpha", "Largest adhesion factor in the layers.", "1", "α_max"),
        ),
        formulas=(
            "R_n = R_s + R_p",
            "R_s = C_d·Σ α_i·s_ui·l_i",
            "R_p = q_p·A_p, q_p = N_c·s_u",
            "API: ψ_i = s_ui/σ_vi, with σ_vi in the middle of the layer",
            "ψ_i ≤ 1: α_i = 0.5·ψ_i^(−0.5) ≤ 1",
            "ψ_i > 1: α_i = 0.5·ψ_i^(−0.25)",
            "LRFD: R_a = φ·R_n; safety factor: R_a = R_n/F_S",
            "η = N/R_a",
        ),
        assumptions=(
            "The clay is loaded quickly and does not drain.",
            "An H-pile is held along the box around its section.",
        ),
        limitations=(
            SCOPE,
            "The charts for α are not filled in here, because the factor depends on the soil above, on the depth in the clay and on the pile.",
            "An open pipe or an H-pile only gets the toe resistance of the full area when soil plugs it. This is not checked here.",
            "Clay that shrinks and swells near the ground must not be counted. Set its strength to zero.",
            "AASHTO sets no resistance factor for the API formulas. GEC 12 then takes the one of the field test.",
        ),
        sources=(
            gec12("7.2.1.3.2, Eq. 7-10 and 7-11", "Shaft and toe resistance in clay."),
            gec12("7.2.1.3.3, Eq. 7-13 to 7-15", "API formulas for the adhesion factor."),
            fhwa_soils("9.5.2.1", "The same method with a safety factor."),
        ),
        related=(
            "mechanical/C-6203",
            "mechanical/C-6207",
            "mechanical/C-6301",
            "mechanical/C-6101",
        ),
        formula=_formula,
    )
)
