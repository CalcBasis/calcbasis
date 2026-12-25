"""mechanical/C-6209 — Open pipe pile: plugged or not, and gain with time (FHWA GEC 12)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gec12, not_negative, positive
from ._piles import inner_diameter

CALC_ID = "mechanical/C-6209"
SCOPE = "Follows FHWA GEC 12, Equations 7-88 and 7-89 for the plug and 7-42 for the time after driving."
SETUP = {"sand": (0.2, 0.5), "clay": (0.6, 1.0)}  # factor A_1, first day that counts
TIP_LIMIT = 105.0 * 47.88026  # Tomlinson, 105 ksf in kPa


def _formula(v, ctx):
    outer, wall, length = v["outer_diameter"], v["wall_thickness"] / 1000.0, v["length"]
    inner = inner_diameter(outer, wall, CALC_ID)
    core = v["plug_length"] if v["plug_length"] is not None else length
    if core > length * (1.0 + 1e-9):
        ctx.warn("long_plug", "The soil inside is longer than the pile in the ground. Check plug_length.")
    sand = v["soil"] == "sand"
    unit = v["unit_tip"]
    if sand and unit > TIP_LIMIT:
        unit = TIP_LIMIT
        ctx.warn("tip_limited", "The tip resistance of an open pipe in sand is limited to 105 ksf (5027 kPa).")
    side = v["unit_side"] * math.pi * outer * length
    gross = math.pi * outer**2 / 4.0
    hollow = math.pi * inner**2 / 4.0
    inside = v["inner_side_ratio"] * v["unit_side"] * math.pi * inner * core
    plugged = side + unit * gross
    free = side + inside + unit * (gross - hollow) - v["plug_unit_weight"] * hollow * core
    if free <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the weight of the soil core is more than the unplugged resistance. No result is returned.",
            hint="Check the diameters, the core length and plug_unit_weight.",
        )
    ratio = length / outer
    result = {
        "nominal_resistance": min(plugged, free),
        "plugged_resistance": plugged,
        "unplugged_resistance": free,
        "outer_side": side,
        "inner_side": inside,
        "depth_ratio": ratio,
        "unit_tip_used": unit,
    }
    if plugged < free and ratio < 20.0 * (1.0 - 1e-9):
        ctx.warn(
            "plug_uncertain",
            f"The plugged case governs, but the pile is only {ratio:.3g} diameters long. Plugs form at 20 diameters or more.",
        )
    if outer > 0.9144 * (1.0 + 1e-9):
        ctx.warn(
            "large_pipe",
            "Above 36 in (0.91 m) it is not certain that a plug forms. Look at both cases and test the pile.",
        )
    first, day = v["measured_resistance"], v["days_after_driving"]
    if (first is None) != (day is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the change with time needs measured_resistance and days_after_driving.",
            hint="Give both, or neither.",
        )
    if first is not None:
        factor, start = SETUP[v["soil"]]
        if day < start * (1.0 - 1e-9):
            raise CalcError(
                "out_of_scope", f"{CALC_ID}: the formula starts {start:g} days after driving.", hint="Give a later day."
            )
        gain = 1.0 + factor * math.log10(day / start)
        result |= {"setup_factor": gain, "later_resistance": first * gain}
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Open pipe pile: plugged or not, and gain with time (FHWA GEC 12)",
        version="1.0.1",
        summary="Nominal resistance of an open steel pipe pile as the smaller one of the plugged and the unplugged case, and the change of a measured resistance with the time after driving, to FHWA GEC 12, 7.10.7 and 7.2.4.",
        keywords=(
            "钢管桩里面的土",
            "soil inside an open pipe pile",
            "open pipe pile",
            "soil plug",
            "plugging",
            "unplugged",
            "inner shaft friction",
            "soil setup",
            "restrike",
            "time effect",
            "Skov and Denver",
            "relaxation",
            "开口钢管桩",
            "土塞效应",
            "闭塞效应",
            "时间效应",
            "承载力恢复",
            "复打",
            "GEC 12",
        ),
        inputs=(
            positive("outer_diameter", "Outer diameter of the pipe.", "m", "D"),
            positive("wall_thickness", "Thickness of the wall.", "mm", "t"),
            positive("length", "Length of the pile in the soil.", "m", "L"),
            positive(
                "plug_length",
                "Length of the soil inside. Without it the full length of the pile is used.",
                "m",
                "L_p",
                False,
            ),
            Param("soil", "Main soil along the pile.", kind="choice", choices=("sand", "clay")),
            not_negative("unit_side", "Mean unit side resistance on the outside.", "kPa", "f_so"),
            Param(
                "inner_side_ratio",
                "Inside over outside unit side resistance.",
                unit="1",
                symbol="r_i",
                hard_min=0.0,
                hard_max=1.0,
                default=0.3333333333333333,
                default_reason="lower end of the usual range of 1/3 to 1/2, on the safe side",
            ),
            positive("unit_tip", "Unit tip resistance for an open pile.", "kPa", "q_p"),
            not_negative(
                "plug_unit_weight", "Unit weight of the soil inside, buoyant below the water table.", "kN/m**3", "γ_p"
            ),
            positive(
                "measured_resistance",
                "Resistance that was measured 0.5 days (sand) or 1 day (clay) after driving, for the change with time.",
                "kN",
                "R_0",
                False,
            ),
            positive("days_after_driving", "Time after driving.", "day", "t_d", False),
        ),
        outputs=(
            Output("nominal_resistance", "Nominal resistance, the smaller case.", "kN", "R_n"),
            Output("plugged_resistance", "Resistance with a plug.", "kN", "R_pl"),
            Output("unplugged_resistance", "Resistance without a plug.", "kN", "R_un"),
            Output("outer_side", "Side resistance outside.", "kN", "R_so"),
            Output("inner_side", "Side resistance inside.", "kN", "R_si"),
            Output("depth_ratio", "Length over diameter.", "1", "r_L"),
            Output("unit_tip_used", "Unit tip resistance that is used.", "kPa", "q_p"),
            Output("setup_factor", "Gain since the measurement.", "1", "k_t"),
            Output("later_resistance", "Measured resistance at the later time.", "kN", "R_t"),
        ),
        formulas=(
            "R_so = f_so·π·D·L, R_si = r_i·f_so·π·d_i·L_p, d_i = D − 2·t",
            "R_pl = R_so + q_p·π·D²/4",
            "R_un = R_so + R_si + q_p·π·(D² − d_i²)/4 − γ_p·π·d_i²/4·L_p",
            "R_n = min(R_pl, R_un)",
            "k_t = 1 + A_1·log(t_d/t_0), sand: A_1 = 0.2, t_0 = 0.5 days, clay: A_1 = 0.6, t_0 = 1 day",
            "R_t = k_t·R_0",
        ),
        assumptions=(
            "Without a plug the full length of soil inside rubs on the wall.",
            "In sand q_p is limited to 105 ksf (5027 kPa) after Tomlinson.",
        ),
        limitations=(
            SCOPE,
            "The unit resistances must be found first, for example with C-6201 or C-6202, and with lower tip values than for a closed pile.",
            "The gain with time is a mean of tests. A restrike or a load test on the site is much better.",
            "Piles in dense silt, in dense fine sand or in shale can lose resistance after driving.",
            "For open pipes below 24 in (0.61 m) in stiff clay the manual gives a formula of its own (Equation 7-90).",
        ),
        sources=(
            gec12(
                "7.10.7, Equations 7-88 and 7-89; 7.2.4.2, Equation 7-42",
                "Plug in an open pipe pile, change of the resistance with time.",
            ),
        ),
        related=(
            "mechanical/C-6201",
            "mechanical/C-6202",
            "mechanical/C-6211",
        ),
        formula=_formula,
    )
)
