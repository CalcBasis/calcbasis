"""mechanical/C-6502 — Drag force and neutral plane of a pile (FHWA, Hong Kong)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gec12, hk_foundations, not_negative, positive, zero
from ._piles import UNIT_WEIGHT, overburden

CALC_ID = "mechanical/C-6502"
SCOPE = "The method input picks FHWA GEC 12 or the Code of Practice for Foundations 2017 of Hong Kong."


def _formula(v, ctx):
    rows, rim = v["layers"], v["perimeter"]
    means, _ = overburden(rows, v["surcharge"])
    units = [
        r["side_resistance"] if r["side_resistance"] > 0.0 else v["shaft_factor"] * m
        for r, m in zip(rows, means, strict=True)
    ]
    length = sum(r["thickness"] for r in rows)
    dead, live, wind = v["permanent_load"], v["live_load"], v["wind_load"]
    if v["method"] == "fhwa":
        shaft = sum(rim * r["thickness"] * u for r, u in zip(rows, units, strict=True))
        if v["toe_resistance"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the neutral plane needs toe_resistance.",
                hint="Nominal toe resistance of the pile. Zero is allowed.",
            )
        toe = v["toe_share"] * v["toe_resistance"]
        if dead > shaft + toe:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the permanent load is larger than the resistance of {shaft + toe:.4g} kN.",
                hint="Such a pile fails. Make it longer or lower the load.",
            )
        # Load from above meets resistance from below where the drag is half of what is left.
        drag = min((shaft + toe - dead) / 2.0, shaft)
        left, depth = drag, 0.0
        for r, u in zip(rows, units, strict=True):
            layer = rim * r["thickness"] * u
            if left <= layer or r is rows[-1]:
                depth += r["thickness"] * (min(left / layer, 1.0) if layer > 0.0 else 0.0)
                break
            left, depth = left - layer, depth + r["thickness"]
        most = dead + drag
        result = {
            "largest_load": most,
            "drag_force": drag,
            "neutral_depth": depth,
            "neutral_ratio": 100.0 * depth / length,
            "shaft_resistance": shaft,
            "toe_used": toe,
            "factored_load": 1.25 * dead + v["drag_factor"] * drag,
        }
        if v["structural_capacity"] is not None:
            result["utilization"] = use = 100.0 * result["factored_load"] / v["structural_capacity"]
            if use > 100.0 * (1.0 + 1e-9):
                ctx.warn("overloaded", f"The load is {use:.4g} % of the resistance.")
        return result
    if v["settling_depth"] is None or v["ground_capacity"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the Hong Kong check needs settling_depth and ground_capacity.",
            hint="settling_depth is the depth of the layers that consolidate.",
        )
    if v["settling_depth"] > length * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the settling layers reach below the pile.",
            hint="The pile must end in ground that does not settle.",
        )
    top = drag = stress = 0.0
    stress = v["surcharge"]
    for r in rows:
        t = min(r["thickness"], max(v["settling_depth"] - top, 0.0))
        unit = (
            r["side_resistance"]
            if r["side_resistance"] > 0.0
            else v["shaft_factor"] * (stress + r["unit_weight"] * t / 2.0)
        )
        drag += rim * t * unit
        top, stress = top + r["thickness"], stress + r["unit_weight"] * r["thickness"]
    drag *= v["group_factor"]
    result = {"largest_load": dead + live + wind + drag, "drag_force": drag}
    ground, body = v["ground_capacity"], v["structural_capacity"]
    with_wind = v["wind_ground_capacity"] if v["wind_ground_capacity"] is not None else ground
    if v["method"] == "hk_conventional":
        uses = [(dead + live + drag) / ground, (dead + live + wind + drag) / with_wind]
    else:
        if body is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the alternative approach needs structural_capacity.",
                hint="Allowable load of the pile body.",
            )
        strong = v["wind_structural_capacity"] if v["wind_structural_capacity"] is not None else body
        uses = [
            (dead + live) / ground,
            (dead + live + wind) / with_wind,
            (dead + live + drag) / body,
            (dead + live + wind + drag) / strong,
        ]
        result["test_load"] = 2.0 * ground + drag
    result |= {"utilization": 100.0 * max(uses), "governed_by": float(uses.index(max(uses)) + 1)}
    use = result["utilization"]
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("overloaded", f"The load is {use:.4g} % of the resistance.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Drag force and neutral plane of a pile (FHWA, Hong Kong)",
        version="1.0.0",
        summary="Depth of the neutral plane, drag force and largest load in a pile when the ground settles, by the FHWA neutral plane method, or the checks with negative skin friction of the Hong Kong code.",
        keywords=(
            "neutral plane",
            "drag force",
            "downdrag",
            "negative skin friction",
            "settling ground",
            "Fellenius",
            "beta method",
            "Hong Kong",
            "中性点",
            "中性面法",
            "负摩阻力",
            "下拉荷载",
            "桩基沉降",
            "香港地基守则",
        ),
        inputs=(
            Param(
                "method",
                "fhwa: neutral plane method; hk_conventional: the drag is a load on ground and pile; hk_alternative: ground without the drag, pile body with it.",
                kind="choice",
                choices=("fhwa", "hk_conventional", "hk_alternative"),
            ),
            positive("perimeter", "Perimeter of the pile; for an H-pile the box around it.", "m", "p"),
            Param(
                "layers",
                "Soil layers from the pile head down to the toe. Start a new layer at the water table.",
                kind="table",
                min_rows=1,
                max_rows=40,
                fields=(
                    positive("thickness", "Length of the pile in this layer.", "m", "l_i"),
                    not_negative(
                        "side_resistance",
                        "Nominal side resistance. Zero takes shaft_factor times the effective stress.",
                        "kPa",
                        "q_si",
                    ),
                    UNIT_WEIGHT,
                ),
            ),
            positive(
                "shaft_factor",
                "Factor on the effective stress for the side resistance.",
                "1",
                "β",
                default=0.25,
                default_reason="Code of Practice for Foundations 2017, 5.2.2",
            ),
            zero(
                "surcharge",
                "Effective stress at the pile head, for example from fill.",
                "kPa",
                "q_0",
                "no load on the ground",
            ),
            not_negative("permanent_load", "Permanent load on the pile, unfactored.", "kN", "G"),
            zero("live_load", "Hong Kong: imposed load.", "kN", "Q", "no imposed load"),
            zero("wind_load", "Hong Kong: wind load.", "kN", "W", "no wind load"),
            not_negative("toe_resistance", "FHWA: nominal toe resistance.", "kN", "R_t", False),
            Param(
                "toe_share",
                "FHWA: share of the toe resistance that is mobilized.",
                unit="1",
                symbol="m_t",
                default=1.0,
                default_reason="it gives the largest drag force",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive(
                "drag_factor",
                "FHWA: load factor on the drag force.",
                "1",
                "γ_p",
                default=1.1,
                default_reason="Minnesota DOT value that GEC 12 quotes",
            ),
            positive(
                "settling_depth",
                "Hong Kong: depth of the layers that consolidate, from the pile head.",
                "m",
                "l_c",
                False,
            ),
            Param(
                "group_factor",
                "Hong Kong: group reduction factor, when one was used for the capacity.",
                unit="1",
                symbol="η_n",
                default=1.0,
                default_reason="no reduction",
                hard_min=0.1,
                hard_max=1.0,
            ),
            positive(
                "ground_capacity",
                "Hong Kong: allowable load of the pile by the ground, without wind.",
                "kN",
                "P_c",
                False,
            ),
            positive(
                "wind_ground_capacity",
                "Hong Kong: the same with wind. Without it, the value without wind.",
                "kN",
                "P_cw",
                False,
            ),
            positive(
                "structural_capacity",
                "FHWA: factored compression resistance of the pile body. Hong Kong: its allowable load without wind.",
                "kN",
                "P_s",
                False,
            ),
            positive(
                "wind_structural_capacity",
                "Hong Kong: allowable load of the pile body with wind. Without it, the value without wind.",
                "kN",
                "P_sw",
                False,
            ),
        ),
        outputs=(
            Output("largest_load", "Largest load in the pile, unfactored.", "kN", "N_m"),
            Output("drag_force", "Drag force, or negative skin friction.", "kN", "F_n"),
            Output("utilization", "Largest use of the capacities.", "percent", "η"),
            Output("neutral_depth", "FHWA: depth of the neutral plane below the pile head.", "m", "z_n"),
            Output("neutral_ratio", "FHWA: that depth over the pile length.", "percent", "z_n/L"),
            Output("shaft_resistance", "FHWA: nominal shaft resistance.", "kN", "R_s"),
            Output("toe_used", "FHWA: toe resistance that is mobilized.", "kN", "R_1"),
            Output("factored_load", "FHWA: factored load on the pile body.", "kN", "N_u"),
            Output("test_load", "Alternative approach: least load of a static test.", "kN", "P_t"),
            Output("governed_by", "Hong Kong: check that governs, counted as in the formulas.", "1", "i_g"),
        ),
        formulas=(
            "fhwa: G + F_n(z) = R_s − F_n(z) + R_1 at z = z_n",
            "F_n = p·Σ q_si·l_i above z_n (Hong Kong: above l_c, times η_n)",
            "q_si = β·σ_v where no value is given, R_1 = m_t·R_t",
            "N_m = G + F_n; Hong Kong: G + Q + W + F_n",
            "N_u = 1.25·G + γ_p·F_n, η = N_u/P_s",
            "hk_conventional: G + Q + F_n ≤ P_c; G + Q + W + F_n ≤ P_cw",
            "hk_alternative: G + Q ≤ P_c; G + Q + W ≤ P_cw; G + Q + F_n ≤ P_s; with W ≤ P_sw",
            "P_t = 2·P_c + F_n",
        ),
        assumptions=(
            "The side resistance is the same up and down, and is fully mobilized above and below the neutral plane.",
            "fhwa: imposed load is left out, because it and the drag force do not act together for long.",
            "Within a layer the side resistance is even, with the stress at its middle.",
        ),
        limitations=(
            SCOPE,
            "The settlement of the pile equals the settlement of the ground at the neutral plane. Find it with a settlement calculation and compare it with the limit.",
            "GEC 12 has no calibrated load factor for the drag force. The value of 1.1 is from Minnesota.",
            "Coatings and sleeves lower the drag force; enter the lower side resistance.",
        ),
        sources=(
            gec12("7.3.5.7, 7.3.6.1, equation 7-70", "Neutral plane method and check of the pile body."),
            hk_foundations("5.2.1 to 5.2.3", "Conventional and alternative approach, factor of 0.25."),
        ),
        related=(
            "mechanical/C-6501",
            "mechanical/C-6202",
            "mechanical/C-6203",
            "mechanical/C-3101",
        ),
        formula=_formula,
    )
)
