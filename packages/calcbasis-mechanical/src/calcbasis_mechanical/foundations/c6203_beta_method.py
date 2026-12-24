"""mechanical/C-6203 — Driven pile, effective stress beta method (FHWA GEC 12)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import fhwa_soils, gec12, not_negative, positive, zero
from ._piles import FACTOR, FS, LOAD, UNIT_WEIGHT, overburden, profile, solid, usable

CALC_ID = "mechanical/C-6203"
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
    means, tip_stress = overburden(rows, v["ground_pressure"])
    shaft = perimeter * sum(r["beta"] * s * r["thickness"] for r, s in zip(rows, means, strict=True))
    unit = v["toe_factor"] * tip_stress
    toe = unit * area
    total = shaft + toe
    if total <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: all factors are zero.",
            hint="Give beta for the layers or toe_factor for the toe.",
        )
    if max(r["beta"] for r in rows) > 1.0:
        ctx.warn("beta_above_one", "A beta above 1.0 is seldom found (GEC 12, 7.2.1.3.4).")
    return {
        "nominal_resistance": total,
        **usable(v, total, ctx, CALC_ID),
        "shaft_resistance": shaft,
        "toe_resistance": toe,
        "unit_toe": unit,
        "length": sum(r["thickness"] for r in rows),
        "perimeter": perimeter,
        "toe_area": area,
        "toe_stress": tip_stress,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Driven pile, effective stress beta method (FHWA GEC 12)",
        version="1.0.0",
        summary="Nominal resistance of a driven pile in clay, silt, sand or gravel from the effective vertical stress, with beta and the toe factor N_t, to FHWA GEC 12, 7.2.1.3.4.",
        keywords=(
            "beta method",
            "effective stress",
            "driven pile",
            "sand",
            "layered soil",
            "Fellenius",
            "Bjerrum-Burland",
            "toe coefficient",
            "β 法",
            "有效应力法",
            "打入桩",
            "砂土",
            "桩侧阻力",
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
                UNIT_WEIGHT,
                not_negative(
                    "beta",
                    "Factor of the shaft friction, from local experience or Table 7-9. Zero for layers that do not count.",
                    "1",
                    "β_i",
                ),
            ),
            not_negative(
                "toe_factor",
                "Factor of the toe, from local experience or Table 7-9. Zero leaves the toe out.",
                "1",
                "N_t",
            ),
            zero(
                "ground_pressure",
                "Lasting pressure on the ground over a wide area, such as fill.",
                "kPa",
                "p_0",
                "no fill on the ground",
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
            Output("toe_stress", "Effective vertical stress at the toe.", "kPa", "σ_p"),
        ),
        formulas=(
            "R_n = R_s + R_p",
            "R_s = C_d·Σ β_i·σ_vi·l_i",
            "R_p = q_p·A_p, q_p = N_t·σ_p",
            "σ_vi = p_0 + Σ γ_j·l_j + γ_i·l_i/2, j above i",
            "σ_p = p_0 + Σ γ_i·l_i",
            "LRFD: R_a = φ·R_n; safety factor: R_a = R_n/F_S",
            "η = N/R_a",
        ),
        assumptions=(
            "The soil has drained, so this is the long-term resistance.",
            "An H-pile is held along the box around its section.",
        ),
        limitations=(
            SCOPE,
            "Table 7-9 gives for β: clay 0.15 to 0.35, silt 0.25 to 0.50, sand 0.30 to 0.90, gravel 0.35 to 0.80.",
            "Table 7-9 gives for N_t: clay 3 to 30, silt 20 to 40, sand 30 to 150, gravel 60 to 300. In clay stay low.",
            "The method sets no upper limit for the friction or the toe pressure. Compare long piles with load tests.",
            "An open pipe or an H-pile only gets the toe resistance of the full area when soil plugs it. This is not checked here.",
            "AASHTO sets no resistance factor for this method. GEC 12 then takes the one of the field test.",
        ),
        sources=(
            gec12("7.2.1.3.4, Eq. 7-19 and 7-20, Table 7-9", "Shaft and toe resistance from the effective stress."),
            fhwa_soils("9.5.2.2", "The same method with a safety factor and older ranges."),
        ),
        related=(
            "mechanical/C-6202",
            "mechanical/C-6207",
            "mechanical/C-6302",
            "mechanical/C-6101",
        ),
        formula=_formula,
    )
)
