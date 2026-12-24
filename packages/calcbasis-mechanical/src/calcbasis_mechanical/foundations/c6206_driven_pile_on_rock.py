"""mechanical/C-6206 — Driven pile on rock: tip resistance (FHWA GEC 12)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gec12, not_negative, positive, zero

CALC_ID = "mechanical/C-6206"
SCOPE = "Follows FHWA GEC 12, 7.2.1.4.2. The manual gives no resistance factor for these methods."


def _formula(v, ctx):
    area = v["toe_area"]
    result = {}
    core, rqd = v["core_strength"], v["rqd"]
    if core is not None or rqd is not None:
        if core is None or rqd is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the first method needs core_strength and rqd.",
                hint="Give both, or neither.",
            )
        share = 0.33 if rqd <= 70.0 else 0.33 + 0.47 * (rqd - 70.0) / 30.0
        result |= {"share_of_core_strength": share, "unit_from_core": share * core}
    su = v["undrained_strength"]
    if su is not None:
        nc, nq, ng = v["factor_c"], v["factor_q"], v["factor_gamma"]
        if None in (nc, nq, ng, v["rock_unit_weight"], v["pile_width"]):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the second method needs factor_c, factor_q, factor_gamma, rock_unit_weight and pile_width.",
                hint="Read the factors from Figure 7-22 of the manual at the friction angle of the rock.",
            )
        square = v["pile_shape"] == "square"
        gamma = v["rock_unit_weight"]
        kpa = (
            (1.25 if square else 1.2) * su * nc
            + gamma * v["rock_penetration"] * nq
            + (0.8 if square else 0.7) * v["pile_width"] * ng * gamma / 2.0
        )
        result["unit_from_mass"] = kpa / 1000.0
    if not result:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: no strength of the rock is given.",
            hint="Give core_strength and rqd, or undrained_strength with the bearing capacity factors.",
        )
    unit = min(result[k] for k in ("unit_from_core", "unit_from_mass") if k in result)
    tip = 1000.0 * unit * area
    result |= {"unit_tip": unit, "tip_resistance": tip}
    steel = v["pile_strength"]
    if steel is not None:
        body = 1000.0 * steel * area
        result |= {"structural_resistance": body, "nominal_resistance": min(tip, body)}
        if body < tip:
            ctx.warn("pile_governs", "The pile itself fails before the rock. This is usual on hard rock.")
    if v["rock"] == "shale_or_other_laminated":
        ctx.warn(
            "relaxation",
            "Shale and other thin layered weak rock can lose resistance after driving: tests showed 0.5 to 0.9 of the first value. Test again after 10 to 14 days.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Driven pile on rock: tip resistance (FHWA GEC 12)",
        version="1.0.0",
        summary="Nominal tip resistance of a pile driven to rock from the core strength and the rock quality designation, or from the strength of the rock mass with bearing capacity factors, to FHWA GEC 12, 7.2.1.4.",
        keywords=(
            "桩打到岩石上",
            "桩打到岩石",
            "driven pile hits rock",
            "driven pile",
            "pile on rock",
            "H-pile",
            "tip resistance",
            "RQD",
            "unconfined compression strength",
            "rock socket",
            "end bearing",
            "打入桩",
            "桩端岩石",
            "嵌岩",
            "H型钢桩",
            "岩石质量指标",
            "单轴抗压强度",
            "桩端阻力",
            "GEC 12",
        ),
        inputs=(
            positive(
                "toe_area",
                "Area of the pile at the tip that stands on the rock. For an H-pile the area of the steel.",
                "m**2",
                "A_p",
            ),
            positive("core_strength", "Uniaxial compressive strength of the rock cores.", "MPa", "q_u", False),
            Param(
                "rqd",
                "Rock quality designation of the rock below the tip.",
                unit="percent",
                symbol="RQD",
                hard_min=0.0,
                hard_max=100.0,
                required=False,
            ),
            positive(
                "undrained_strength",
                "Undrained shear strength of the rock, for the second method.",
                "kPa",
                "s_u",
                False,
            ),
            positive("factor_c", "Bearing capacity factor N_c from Figure 7-22.", "1", "N_c", False),
            not_negative("factor_q", "Bearing capacity factor N_q from Figure 7-22.", "1", "N_q", False),
            not_negative("factor_gamma", "Bearing capacity factor N_γ from Figure 7-22.", "1", "N_γ", False),
            positive("rock_unit_weight", "Effective unit weight of the rock mass.", "kN/m**3", "γ", False),
            zero(
                "rock_penetration",
                "Depth of the tip below the top of the rock.",
                "m",
                "D",
                "tip on the top of the rock",
            ),
            positive("pile_width", "Width or diameter of the pile.", "m", "b", False),
            Param(
                "pile_shape",
                "Shape of the tip.",
                kind="choice",
                choices=("round", "square"),
                default="round",
                default_reason="smaller shape factors, on the safe side",
            ),
            positive(
                "pile_strength",
                "Largest stress in the pile for the check of the pile itself, such as the yield strength of steel.",
                "MPa",
                "F_y",
                False,
            ),
            Param("rock", "Kind of rock.", kind="choice", choices=("other", "shale_or_other_laminated")),
        ),
        outputs=(
            Output("tip_resistance", "Nominal tip resistance.", "kN", "R_p"),
            Output("unit_tip", "Unit tip resistance, the smaller value if both methods are used.", "MPa", "q_p"),
            Output("unit_from_core", "Unit tip resistance from the cores.", "MPa", "q_p1"),
            Output("unit_from_mass", "Unit tip resistance from the strength of the rock mass.", "MPa", "q_p2"),
            Output("share_of_core_strength", "Share of the core strength.", "1", "k_r"),
            Output("structural_resistance", "Resistance of the pile itself.", "kN", "P_n"),
            Output("nominal_resistance", "Smaller one of rock and pile.", "kN", "R_n"),
        ),
        formulas=(
            "RQD ≤ 70 %: k_r = 0.33",
            "RQD from 70 to 100 %: k_r = 0.33 + 0.47·(RQD − 70)/30",
            "q_p1 = k_r·q_u",
            "q_p2 = P_s·s_u·N_c + γ·D·N_q + P_t·b·N_γ·γ/2",
            "round: P_s = 1.2, P_t = 0.7; square: P_s = 1.25, P_t = 0.8",
            "R_p = q_p·A_p, P_n = F_y·A_p",
        ),
        assumptions=(
            "The whole tip stands on rock without open or steep joints.",
            "If both methods are used, the smaller result counts.",
        ),
        limitations=(
            SCOPE,
            "No side resistance is counted. Driving can break weak rock along the pile.",
            "The manual asks to confirm the resistance by a load test or by measurements while driving.",
            "The drawing for the bearing capacity factors is not part of this calculation.",
            "P_n is the plain yield load, without buckling, corrosion or limits of the stress from driving; see C-6210 for the stress.",
        ),
        sources=(
            gec12(
                "7.2.1.4, Equation 7-34 and the text for the RQD",
                "Tip resistance on rock; 7.2.4.1 for the loss after driving.",
            ),
        ),
        related=(
            "mechanical/C-6303",
            "mechanical/C-6209",
            "mechanical/C-1210",
        ),
        formula=_formula,
    )
)
