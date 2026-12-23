"""mechanical/C-2105 — check of a weak layer below the bearing layer (GB 50007, 5.2.7)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, gb55003, not_negative, positive

CALC_ID = "mechanical/C-2105"
RATIOS = (3.0, 5.0, 10.0)
AT_QUARTER = (6.0, 10.0, 20.0)
AT_HALF = (23.0, 25.0, 30.0)


def _between(x, row):
    x = min(x, RATIOS[-1])
    k = 0 if x <= RATIOS[1] else 1
    return row[k] + (row[k + 1] - row[k]) * (x - RATIOS[k]) / (RATIOS[k + 1] - RATIOS[k])


def spread_angle(stiffness_ratio: float, depth_ratio: float) -> float:
    """Angle in degrees by Table 5.2.7; 0 below z/b = 0.25, constant above 0.5."""
    if depth_ratio < 0.25:
        return 0.0
    low, high = _between(stiffness_ratio, AT_QUARTER), _between(stiffness_ratio, AT_HALF)
    return low + (high - low) * (min(depth_ratio, 0.5) - 0.25) / 0.25


def _formula(v, ctx):
    b, length, z, d = v["width"], v["length"], v["layer_distance"], v["depth"]
    if (v["stiffness_ratio"] is None) == (v["spread_angle"] is None):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give either stiffness_ratio or spread_angle.",
            hint="stiffness_ratio is the compression modulus of the upper layer over that of the weak layer.",
        )
    if length is not None and length < b:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: length is below width.",
            hint="width is the shorter side of the base.",
        )
    theta = v["spread_angle"]
    if theta is None:
        if v["stiffness_ratio"] < 3.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: Table 5.2.7 starts at a stiffness ratio of 3.",
                hint="Give spread_angle, 0 for no spreading, or use the stresses of the elastic half space.",
            )
        theta = spread_angle(v["stiffness_ratio"], z / b)
    spread = 2.0 * z * math.tan(math.radians(theta))
    extra = max(v["mean_pressure"] - v["soil_pressure_base"], 0.0)
    pz = extra * b / (b + spread)
    if length is not None:
        pz *= length / (length + spread)
    mean_weight = v["soil_pressure_layer"] / (d + z)
    capacity = v["layer_capacity"] + v["depth_factor"] * mean_weight * max(d + z - 0.5, 0.0)
    total = pz + v["soil_pressure_layer"]
    use = 100.0 * total / capacity
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("weak_layer_overloaded", f"The weak layer gets {total:.4g} kPa and may carry {capacity:.4g} kPa.")
    return {
        "utilization": use,
        "added_pressure": pz,
        "total_pressure": total,
        "corrected_capacity": capacity,
        "used_angle": theta,
        "loaded_width": b + spread,
        "mean_unit_weight": mean_weight,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Weak soil layer below a footing (GB 50007)",
        version="1.0.0",
        summary=(
            "Pressure that a strip or rectangular footing brings to the top of a weak layer below the bearing layer, spread "
            "at an angle, and its check against the bearing capacity of that layer, to GB 50007-2011, 5.2.7."
        ),
        keywords=(
            "weak layer",
            "soft layer below footing",
            "punch through",
            "load spread angle",
            "软弱下卧层",
            "压力扩散角",
            "下卧层验算",
            "附加压力",
            "GB 50007",
        ),
        inputs=(
            positive("mean_pressure", "Mean pressure under the base, characteristic combination.", "kPa", "p_k"),
            positive("width", "Width of the base, the shorter side.", "m", "b"),
            positive("length", "Length of a rectangular base. Leave it out for a strip footing.", "m", "l", False),
            not_negative("depth", "Depth of the base below ground level.", "m", "d"),
            positive("layer_distance", "Distance from the base to the top of the weak layer.", "m", "z"),
            not_negative(
                "soil_pressure_base", "Pressure of the soil's own weight at the level of the base.", "kPa", "p_c"
            ),
            positive(
                "soil_pressure_layer", "Pressure of the soil's own weight at the top of the weak layer.", "kPa", "p_cz"
            ),
            positive("layer_capacity", "Bearing capacity of the weak layer before the correction.", "kPa", "f_ak"),
            not_negative(
                "depth_factor",
                "Depth factor of the weak layer, see mechanical/C-2101.",
                "1",
                "η_d",
                default=1.0,
                default_reason="GB 50007, Table 5.2.4 for mud, man-made fill and soft clay",
            ),
            positive(
                "stiffness_ratio",
                "Compression modulus of the bearing layer over that of the weak layer.",
                "1",
                "α_E",
                False,
            ),
            Param(
                "spread_angle",
                "Own spread angle, instead of stiffness_ratio.",
                unit="deg",
                symbol="θ_0",
                required=False,
                hard_min=0.0,
                hard_max=45.0,
            ),
        ),
        outputs=(
            Output("utilization", "Total pressure over bearing capacity of the weak layer.", "percent", "η"),
            Output("added_pressure", "Pressure from the footing at the top of the weak layer.", "kPa", "p_z"),
            Output("total_pressure", "Pressure from footing and soil at the top of the weak layer.", "kPa", "p_t"),
            Output("corrected_capacity", "Bearing capacity of the weak layer with its depth.", "kPa", "f_az"),
            Output("used_angle", "Spread angle from the vertical.", "deg", "θ"),
            Output("loaded_width", "Width over which the pressure has spread.", "m", "b_z"),
            Output("mean_unit_weight", "Mean unit weight above the weak layer.", "kN/m**3", "γ_m", intermediate=True),
        ),
        formulas=(
            "p_t = p_z + p_cz, η = p_t/f_az",
            "strip: p_z = b·(p_k − p_c)/b_z, b_z = b + 2·z·tan θ",
            "rectangle: p_z = l·b·(p_k − p_c)/[b_z·(l + 2·z·tan θ)]",
            "f_az = f_ak + η_d·γ_m·(d + z − 0.5), γ_m = p_cz/(d + z)",
            "θ = 0 for z/b < 0.25, then from α_E and z/b, constant for z/b > 0.5",
        ),
        assumptions=(
            "Between the stiffness ratios 3, 5 and 10 the angle is interpolated; above 10 the value for 10 counts.",
            "Below ground water, both soil pressures are effective pressures.",
        ),
        limitations=(
            SCOPE,
            "Not for a stiffness ratio below 3 unless you give the angle yourself.",
            "The settlement of the weak layer needs a check of its own.",
        ),
        sources=(
            gb50007(
                "5.2.7, expressions (5.2.7-1) to (5.2.7-3), Table 5.2.7 with notes",
                "Spreading of the pressure and check of the weak layer.",
            ),
            gb50007("5.2.4", "Depth correction of the bearing capacity."),
            gb55003("4.2.5", "The check is mandatory where a weak layer lies within the loaded depth."),
        ),
        related=("mechanical/C-2101", "mechanical/C-2104", "mechanical/C-2001"),
        formula=_formula,
    )
)
