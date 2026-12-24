"""mechanical/C-9601 — Enlarged footing of an existing building: soil pressure (JGJ 123)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import base_pressure, jgj123, not_negative, positive

CALC_ID = "mechanical/C-9601"
SCOPE = "Follows JGJ 123-2012 with GB 50007. GB 55021-2021 and GB 55003-2021 override them where they differ."


def _formula(v, ctx):
    old_l, old_b = v["old_length"], v["old_width"]
    front, back, side = v["widening_front"], v["widening_back"], v["widening_side"]
    length, width = old_l + front + back, old_b + 2.0 * side
    if front + back + side <= 0.0:
        ctx.warn("not_enlarged", "The base keeps its size.")
    shift = (front - back) / 2.0
    total = v["load"] + v["footing_weight"]
    moment = v["moment"] - v["load"] * shift
    ground = base_pressure(total, moment, length, width, CALC_ID)
    fa = v["soil_capacity"]
    use = 100.0 * max(ground["mean"] / fa, ground["max"] / (1.2 * fa))
    result = {
        "utilization": use,
        "mean_pressure": ground["mean"],
        "max_pressure": ground["max"],
        "min_pressure": ground["min"],
        "new_length": length,
        "new_width": width,
        "new_area": length * width,
        "centre_shift": shift,
        "new_moment": moment,
        "best_shift": v["moment"] / v["load"],
    }
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("overloaded", f"The soil is used to {use:.4g} %.")
    if ground["contact"] < length * (1.0 - 1e-9):
        ctx.warn("gap", f"Only {ground['contact']:.4g} m of the length stays on the soil.")
    if v["old_load"] is not None:
        more = 100.0 * (v["load"] - v["old_load"]) / v["old_load"]
        result["load_increase"] = more
        old_area = old_l * old_b
        result["old_base_pressure"] = v["load"] / old_area
        if 0.0 < more < 42.8:
            ctx.warn(
                "old_base_carries",
                "In the model tests of the commentary the old base carried almost all of a load increase below 42.8 %. Check its pressure and its strength for the full load.",
            )
    if v["collar_height"] is not None and v["allowed_step_ratio"] is not None:
        out = max(front, back, side)
        result["step_ratio"] = out / v["collar_height"]
        if result["step_ratio"] > v["allowed_step_ratio"] * (1.0 + 1e-9):
            ctx.warn(
                "collar_too_flat",
                "The collar sticks out too far for plain concrete. Make it higher or put steel in it.",
            )
    elif (v["collar_height"] is None) != (v["allowed_step_ratio"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the check of a plain concrete collar needs collar_height and allowed_step_ratio.",
            hint="C-4001 gives the ratio of GB 50007.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Enlarged footing of an existing building: soil pressure (JGJ 123)",
        version="1.0.0",
        summary="Soil pressure below a footing after its base is made larger, against the capacity of the soil, with the shift of the middle for a one-sided collar and the slope of a plain concrete collar, to JGJ 123-2012, 5.2 and 11.3.",
        keywords=(
            "enlarged footing",
            "existing building",
            "strengthening",
            "underpinning",
            "soil pressure",
            "collar",
            "one-sided widening",
            "added storey",
            "加大基础底面积",
            "既有建筑",
            "基础加固",
            "地基承载力",
            "扩大基础",
            "加层",
            "不对称加宽",
            "JGJ 123",
        ),
        inputs=(
            positive("load", "Characteristic load at the top of the footing after the change.", "kN", "F_k"),
            positive(
                "footing_weight", "Characteristic weight of the enlarged footing and of the soil on it.", "kN", "G_k"
            ),
            Param(
                "moment",
                "Characteristic moment at the underside about the middle of the old base, along its length. Positive presses the front.",
                unit="kN*m",
                symbol="M_k",
                default=0.0,
                default_reason="no moment",
            ),
            positive("old_length", "Length of the old base, in the direction of the moment.", "m", "l_0"),
            positive("old_width", "Width of the old base.", "m", "b_0"),
            not_negative("widening_front", "New strip at the front, the pressed side.", "m", "a_1"),
            not_negative("widening_back", "New strip at the back.", "m", "a_2"),
            not_negative("widening_side", "New strip on each of the two other sides.", "m", "a_3"),
            positive(
                "soil_capacity",
                "Capacity f_a of the soil for the enlarged base. Use the value of the natural ground, not one raised by the long load (5.2.3).",
                "kPa",
                "f_a",
            ),
            positive("old_load", "Characteristic load before the change.", "kN", "F_0", False),
            positive("collar_height", "Height of a collar of plain concrete.", "m", "h_c", False),
            positive(
                "allowed_step_ratio",
                "Allowed width over height of plain concrete, for example 1/1.0 = 1.",
                "1",
                "r_a",
                False,
            ),
        ),
        outputs=(
            Output("utilization", "Largest of mean pressure over f_a and edge pressure over 1.2·f_a.", "percent", "η"),
            Output("mean_pressure", "Mean pressure.", "kPa", "p_k"),
            Output("max_pressure", "Largest pressure at the edge.", "kPa", "p_kmax"),
            Output("min_pressure", "Smallest pressure at the edge.", "kPa", "p_kmin"),
            Output("new_length", "Length of the new base.", "m", "l"),
            Output("new_width", "Width of the new base.", "m", "b"),
            Output("new_area", "Area of the new base.", "m**2", "A"),
            Output("centre_shift", "Shift of the middle of the base to the front.", "m", "s_c"),
            Output("new_moment", "Moment about the new middle.", "kN*m", "M_n"),
            Output("best_shift", "Shift that makes the pressure even.", "m", "s_b"),
            Output("load_increase", "Added load over the old load.", "percent", "Δ"),
            Output(
                "old_base_pressure",
                "Pressure if the old base alone carried the whole new load, without its weight.",
                "kPa",
                "p_0",
            ),
            Output("step_ratio", "Largest strip over the height of the collar.", "1", "r_c"),
        ),
        formulas=(
            "l = l_0 + a_1 + a_2, b = b_0 + 2·a_3, A = l·b",
            "s_c = (a_1 − a_2)/2, M_n = M_k − F_k·s_c",
            "p_k = (F_k + G_k)/A, p_kmax, p_kmin = p_k ± 6·M_n/(b·l²)",
            "p_kmax = 2·(F_k + G_k)/(3·b·(l/2 − e)), e = |M_n|/(F_k + G_k) > l/6",
            "η = max(p_k/f_a, p_kmax/(1.2·f_a))",
            "s_b = M_k/F_k",
            "r_c = max(a_1, a_2, a_3)/h_c",
        ),
        assumptions=(
            "The old and the new part act as one stiff footing.",
            "The weight of the enlarged footing acts in its middle.",
        ),
        limitations=(
            SCOPE,
            "At first the old base carries the old load alone. The new strips take a share only as the footing settles further.",
            "The collar needs its own check for bending and shear, and the joint to the old concrete too (C-9606).",
            "Settlement from the new load needs its own check.",
            "Build the collar of a strip footing in sections of 1.5 to 2.0 m, never along the whole length at once (11.3.3).",
            "GB 55021-2021 asks for an appraisal of the building before the work.",
        ),
        sources=(jgj123("5.2.1 to 5.2.3 and 11.3.3", "Pressure and capacity after the change; rules for collars."),),
        related=(
            "mechanical/C-9606",
            "mechanical/C-2101",
            "mechanical/C-9603",
            "mechanical/C-4001",
        ),
        formula=_formula,
    )
)
