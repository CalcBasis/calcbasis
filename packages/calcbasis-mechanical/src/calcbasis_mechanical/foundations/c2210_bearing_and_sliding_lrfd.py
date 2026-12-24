"""mechanical/C-2210 — Bearing and sliding of a footing with resistance factors (FHWA LRFD)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gec6, positive, zero

CALC_ID = "mechanical/C-2210"
SCOPE = "Uses the resistance factors of AASHTO (1998) as FHWA GEC 6 prints them. Newer editions of AASHTO have other factors."
BEARING = {
    "sand_spt": 0.45,
    "sand_cpt": 0.55,
    "sand_angle_from_spt": 0.35,
    "sand_angle_from_cpt": 0.45,
    "clay_cpt": 0.50,
    "clay_laboratory": 0.60,
    "clay_vane": 0.60,
    "clay_strength_from_cpt": 0.50,
    "rock_carter_kulhawy": 0.60,
    "plate_load_test": 0.55,
}
SLIDING = {
    "precast_on_sand": 0.90,
    "cast_on_sand": 0.80,
    "clay_laboratory": 0.85,
    "clay_vane": 0.85,
    "clay_cpt": 0.80,
    "soil_on_soil": 1.00,
}


def _formula(v, ctx):
    extreme = v["limit_state"] == "extreme"
    vertical, area = v["vertical_load"], v["effective_width"] * v["effective_length"]
    factor = 1.0 if extreme else BEARING[v["bearing_method"]]
    pressure = vertical / area
    resistance = factor * v["nominal_bearing_resistance"]
    result = {
        "bearing_utilization": 100.0 * pressure / resistance,
        "pressure": pressure,
        "factored_bearing_resistance": resistance,
        "bearing_factor": factor,
    }
    if pressure > resistance * (1.0 + 1e-9):
        ctx.warn("bearing_too_high", "The factored pressure is above the factored bearing resistance.")
    if v["horizontal_load"] > 0.0:
        if v["sliding_method"] is None or v["nominal_sliding_resistance"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a horizontal load needs sliding_method and nominal_sliding_resistance.",
                hint="For sand the nominal resistance is the smallest vertical load times tan δ; for clay the undrained strength times the effective area.",
            )
        slide = 1.0 if extreme else SLIDING[v["sliding_method"]]
        passive = 1.0 if extreme else 0.50
        total = slide * v["nominal_sliding_resistance"] + passive * v["nominal_passive_resistance"]
        result.update(
            sliding_utilization=100.0 * v["horizontal_load"] / total,
            factored_sliding_resistance=total,
            sliding_factor=slide,
        )
        if v["horizontal_load"] > total * (1.0 + 1e-9):
            ctx.warn("footing_slides", "The factored horizontal load is above the factored sliding resistance.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bearing and sliding of a footing with resistance factors (FHWA LRFD)",
        version="1.0.0",
        summary="Checks the factored loads of a spread footing against its nominal bearing and sliding resistance times the resistance factors printed in FHWA GEC 6.",
        keywords=(
            "which resistance factor bridge footing",
            "bridge footing on sand",
            "LRFD spread footing",
            "resistance factor",
            "strength limit state",
            "factored bearing resistance",
            "sliding resistance factor",
            "AASHTO LRFD foundation",
            "抗力系数",
            "荷载抗力系数法",
            "浅基础 LRFD",
            "抗滑抗力系数",
            "GEC 6",
        ),
        inputs=(
            Param(
                "limit_state",
                "Limit state: strength, or extreme for earthquake, ice and collision, where the factors are 1.",
                kind="choice",
                choices=("strength", "extreme"),
                default="strength",
                default_reason="the smaller factors",
            ),
            positive("vertical_load", "Factored vertical load on the base.", "kN", "V"),
            positive("effective_width", "Effective width of the base, B − 2·e_B with the factored loads.", "m", "B'"),
            positive("effective_length", "Effective length of the base, L − 2·e_L.", "m", "L'"),
            positive(
                "nominal_bearing_resistance",
                "Nominal (ultimate) bearing resistance, for example from mechanical/C-2201 without a safety factor.",
                "kPa",
                "q_n",
            ),
            Param(
                "bearing_method",
                "How the bearing resistance was found. sand_spt, sand_cpt, clay_cpt: directly from the test; sand_angle_…: from the friction angle that the test gives; clay_laboratory, clay_vane, clay_strength_from_cpt: from the undrained strength.",
                kind="choice",
                choices=(
                    "sand_spt",
                    "sand_cpt",
                    "sand_angle_from_spt",
                    "sand_angle_from_cpt",
                    "clay_cpt",
                    "clay_laboratory",
                    "clay_vane",
                    "clay_strength_from_cpt",
                    "rock_carter_kulhawy",
                    "plate_load_test",
                ),
            ),
            zero("horizontal_load", "Factored horizontal load on the base.", "kN", "H", "no sliding check"),
            positive("nominal_sliding_resistance", "Nominal sliding resistance of the base.", "kN", "R_t", False),
            Param(
                "sliding_method",
                "Contact of the base and source of the strength.",
                kind="choice",
                choices=("precast_on_sand", "cast_on_sand", "clay_laboratory", "clay_vane", "clay_cpt", "soil_on_soil"),
                required=False,
            ),
            zero(
                "nominal_passive_resistance",
                "Nominal passive resistance of the soil in front, if it stays for the life of the structure.",
                "kN",
                "R_ep",
                "left out, on the safe side",
            ),
        ),
        outputs=(
            Output("bearing_utilization", "Factored pressure over factored bearing resistance.", "percent", "η_b"),
            Output(
                "sliding_utilization", "Factored horizontal load over factored sliding resistance.", "percent", "η_s"
            ),
            Output("pressure", "Factored pressure on the effective area.", "kPa", "q_f"),
            Output("factored_bearing_resistance", "Factored bearing resistance.", "kPa", "q_r"),
            Output("factored_sliding_resistance", "Factored sliding resistance.", "kN", "R_r"),
            Output("bearing_factor", "Resistance factor for bearing.", "1", "φ_b"),
            Output("sliding_factor", "Resistance factor for sliding.", "1", "φ_t"),
        ),
        formulas=(
            "q_f = V/(B'·L'), q_r = φ_b·q_n, η_b = q_f/q_r",
            "R_r = φ_t·R_t + φ_ep·R_ep, φ_ep = 0.50, η_s = H/R_r",
            "φ_b and φ_t: Table C-5; extreme limit state: all factors 1",
        ),
        assumptions=(
            "The pressure is even over the effective area, as for a footing on soil.",
            "The nominal resistance uses the same effective width.",
        ),
        limitations=(
            SCOPE,
            "The load factors must be those of the same edition of AASHTO.",
            "Check bearing with the largest vertical load and sliding with the smallest one.",
            "Settlement belongs to the service limit state and often decides the size, see mechanical/C-3102 and C-3103.",
            "For clay whose strength is more than half the pressure on it, the table gives 0.85 for all tests.",
        ),
        sources=(gec6("Appendix C, C.4.2, C.4.3 and Table C-5", "Resistance factors for bearing and sliding."),),
        related=(
            "mechanical/C-2201",
            "mechanical/C-2007",
            "mechanical/C-2401",
            "mechanical/C-1003",
        ),
        formula=_formula,
    )
)
