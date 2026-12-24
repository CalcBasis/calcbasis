"""mechanical/C-9101 — Uplift of a tower footing: shear method (GB 50135)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50135, not_negative, positive, zero
from .c2407_uplift_soil_weight import horizontal_factor

CALC_ID = "mechanical/C-9101"
SCOPE = "Follows GB 50135-2019. The loads come from the analysis of the tower."
A1_DEPTHS = (0.8, 0.9, 1.1, 1.3, 1.5, 1.7, 2.1, 2.5, 2.9, 3.3, 3.7, 4.1)
A1_ANGLES = (6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0)
A1 = (  # Figure J.0.4-1, one row for each h/d
    (4.6, 4.43, 4.28, 4.18, 3.95, 3.69, 3.46, 3.04),
    (4.336, 4.216, 4.072, 3.928, 3.667, 3.426, 3.21, 2.819),
    (3.843, 3.718, 3.593, 3.446, 3.21, 2.962, 2.736, 2.382),
    (3.43, 3.307, 3.183, 3.052, 2.84, 2.588, 2.368, 2.009),
    (3.112, 3.013, 2.886, 2.748, 2.533, 2.269, 2.055, 1.699),
    (2.83, 2.728, 2.604, 2.461, 2.261, 2.04, 1.785, 1.447),
    (2.437, 2.305, 2.194, 2.064, 1.847, 1.631, 1.376, 1.075),
    (2.157, 2.035, 1.924, 1.788, 1.59, 1.365, 1.093, 0.794),
    (1.954, 1.845, 1.713, 1.576, 1.395, 1.158, 0.913, 0.6),
    (1.798, 1.68, 1.559, 1.437, 1.233, 1.015, 0.761, 0.461),
    (1.667, 1.55, 1.439, 1.294, 1.12, 0.896, 0.643, 0.356),
    (1.574, 1.469, 1.349, 1.217, 1.022, 0.81, 0.553, 0.286),
)
LOW_DEPTHS = (0.7, 0.9, 1.1, 1.3, 1.5, 1.7, 1.9, 2.3, 2.7, 3.1, 3.5, 3.9)
LOW_ANGLES = (2.0, 4.0, 6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0)
A2_LOW = (  # Figure J.0.4-2
    (0.103, 0.188, 0.243, 0.358, 0.454, 0.54, 0.621, 0.714, 0.815, 0.928),
    (0.075, 0.161, 0.217, 0.31, 0.389, 0.468, 0.532, 0.603, 0.679, 0.77),
    (0.062, 0.144, 0.199, 0.265, 0.337, 0.402, 0.454, 0.514, 0.575, 0.65),
    (0.056, 0.129, 0.182, 0.228, 0.291, 0.341, 0.389, 0.445, 0.494, 0.552),
    (0.052, 0.12, 0.167, 0.201, 0.254, 0.295, 0.337, 0.387, 0.434, 0.492),
    (0.052, 0.109, 0.152, 0.18, 0.221, 0.256, 0.298, 0.337, 0.382, 0.439),
    (0.051, 0.104, 0.136, 0.164, 0.196, 0.228, 0.265, 0.294, 0.342, 0.388),
    (0.048, 0.088, 0.115, 0.134, 0.16, 0.192, 0.215, 0.244, 0.284, 0.328),
    (0.046, 0.08, 0.096, 0.109, 0.133, 0.158, 0.181, 0.205, 0.244, 0.281),
    (0.044, 0.073, 0.083, 0.094, 0.115, 0.133, 0.16, 0.179, 0.216, 0.253),
    (0.042, 0.067, 0.076, 0.086, 0.102, 0.118, 0.143, 0.162, 0.197, 0.231),
    (0.039, 0.061, 0.07, 0.08, 0.096, 0.109, 0.124, 0.152, 0.184, 0.218),
)
HIGH_ANGLES = (22.0, 26.0, 30.0, 32.0, 34.0, 36.0, 38.0, 40.0, 42.0, 44.0, 46.0, 48.0)
A2_HIGH = (  # Figure J.0.4-3, for the same h/d from 0.9 on
    (0.824, 1.237, 1.626, 1.99, 2.318, 2.833, 3.593, 4.313, 4.881, 5.54, 6.306, 7.248),
    (0.699, 1.054, 1.395, 1.72, 2.02, 2.476, 3.032, 3.601, 4.163, 4.785, 5.417, 6.261),
    (0.596, 0.897, 1.217, 1.536, 1.805, 2.191, 2.666, 3.11, 3.66, 4.28, 4.823, 5.505),
    (0.503, 0.771, 1.091, 1.389, 1.63, 1.984, 2.344, 2.771, 3.257, 3.797, 4.318, 4.942),
    (0.43, 0.693, 0.995, 1.247, 1.495, 1.779, 2.138, 2.529, 2.989, 3.478, 3.937, 4.499),
    (0.382, 0.643, 0.934, 1.17, 1.389, 1.661, 1.984, 2.372, 2.775, 3.215, 3.667, 4.223),
    (0.334, 0.552, 0.827, 1.047, 1.21, 1.506, 1.777, 2.155, 2.522, 2.921, 3.329, 3.865),
    (0.283, 0.512, 0.762, 0.982, 1.122, 1.405, 1.684, 2.018, 2.401, 2.767, 3.15, 3.683),
    (0.256, 0.491, 0.727, 0.913, 1.07, 1.359, 1.594, 1.961, 2.315, 2.704, 3.042, 3.584),
    (0.254, 0.466, 0.695, 0.877, 1.054, 1.332, 1.535, 1.894, 2.266, 2.675, 3.027, 3.496),
    (0.254, 0.461, 0.683, 0.826, 1.013, 1.33, 1.533, 1.859, 2.231, 2.675, 2.996, 3.449),
)
# Critical depth over the width (lower end of Table 7.4.5) and largest depth over the width.
SOILS = {
    "sand_gravel_rock": (3.0, 4.0),
    "fine_silty_sand": (2.5, 4.0),
    "stiff_clay": (2.5, 3.5),
    "plastic_clay": (1.5, 3.5),
    "soft_clay": (1.5, 3.5),
}


def _line(xs, ys, x):
    if x <= xs[0]:
        return ys[0]
    for i in range(1, len(xs)):
        if x <= xs[i]:
            return ys[i - 1] + (ys[i] - ys[i - 1]) * (x - xs[i - 1]) / (xs[i] - xs[i - 1])
    return ys[-1]


def factors(angle: float, depth: float) -> tuple[float, float]:
    """A_1 and A_2 for the friction angle and h/d. A_1 is zero above 20 degrees, where the standard has no curve."""
    first = _line(A1_DEPTHS, [_line(A1_ANGLES, row, angle) for row in A1], depth) if angle <= 20.0 else 0.0
    if angle <= 2.0:
        second = _line(LOW_DEPTHS, [row[0] for row in A2_LOW], depth) * angle / 2.0
    elif angle <= 20.0:
        second = _line(LOW_DEPTHS, [_line(LOW_ANGLES, row, angle) for row in A2_LOW], depth)
    else:
        angles = (20.0, *HIGH_ANGLES)
        rows = [(low[-1], *high) for low, high in zip(A2_LOW[1:], A2_HIGH, strict=True)]
        second = _line(LOW_DEPTHS[1:], [_line(angles, row, angle) for row in rows], depth)
    return first, second


def _formula(v, ctx):
    d, depth, pull = v["width"], v["uplift_depth"], v["uplift"]
    critical_ratio, limit = SOILS[v["soil"]]
    if depth > limit * d * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the depth is {depth / d:.3g} times the width; the formula holds up to {limit:g}.",
            hint="Make the base wider, or treat it as a pile.",
        )
    factor = horizontal_factor(v["horizontal_force"] / pull)
    result = {"reduction": factor}
    cohesion, weight = v["cohesion"], v["soil_unit_weight"]
    if v["soil"] == "soft_clay":
        if cohesion <= 0.0:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: soft clay needs its cohesion.",
                hint="Give the value for the saturated soil.",
            )
        soil = 8.0 * d**2 * cohesion
        result |= {"shear_resistance": soil}
    else:
        if v["critical_depth"] is not None:
            critical = v["critical_depth"]
            if critical > 4.0 * d * (1.0 + 1e-9):
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the largest critical depth of Table 7.4.5 is four widths.",
                    hint="Leave critical_depth out to use the lower end of the table.",
                )
        else:
            critical = critical_ratio * d
        used = min(depth, critical)
        angle = v["friction_angle"]
        least = 0.9 if angle > 20.0 else 0.8
        if used / d < least * (1.0 - 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the curves start at a depth of {least:g} widths.",
                hint="C-2407 (soil weight method) holds for shallow footings.",
            )
        first, second = factors(angle, used / d)
        if angle > 20.0 and cohesion > 0.0:
            ctx.warn(
                "cohesion_left_out",
                "The standard has no curve for the cohesion above 20 degrees. The cohesion is left out, which is on the safe side.",
            )
        shear = 0.4 * first * cohesion * used**2 + 0.8 * second * weight * used**3
        if v["slab_angle"] is not None and v["slab_angle"] > 45.0:
            shear *= 1.2
        above = max(math.pi / 4.0 * d**2 * (depth - used) - v["footing_volume"], 0.0) * weight if depth > used else 0.0
        soil = shear + above
        result |= {
            "critical_depth": critical,
            "cohesion_factor": first,
            "friction_factor": second,
            "shear_resistance": shear,
            "soil_weight": above,
        }
    capacity = factor * soil / v["soil_safety"] + v["footing_weight"] / v["footing_safety"]
    use = 100.0 * pull / capacity
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("overloaded", f"The uplift is {use:.4g} % of the allowed force.")
    return {"capacity": capacity, "utilization": use, **result}


register(
    Calculation(
        id=CALC_ID,
        name="Uplift of a tower footing: shear method (GB 50135)",
        version="1.0.0",
        summary="Allowed uplift force of a footing cut into undisturbed soil, from the shear along the slip surface, to GB 50135-2019, 7.4.5 and Appendix J.",
        keywords=(
            "uplift",
            "shear method",
            "tower footing",
            "transmission tower",
            "undisturbed soil",
            "slip surface",
            "critical depth",
            "belled footing",
            "抗拔",
            "剪切法",
            "输电塔基础",
            "铁塔基础",
            "原状土",
            "掏挖基础",
            "上拔",
            "GB 50135",
        ),
        inputs=(
            positive("uplift", "Uplift force on the footing, without load factors.", "kN", "F"),
            positive("width", "Diameter of the base. For a square base its side.", "m", "d"),
            positive(
                "uplift_depth",
                "Depth of the base below the ground, from the ground to the top edge of the slab.",
                "m",
                "h_t",
            ),
            Param(
                "soil",
                "Soil around the footing, for the critical depth. Soft clay uses its own formula.",
                kind="choice",
                choices=("sand_gravel_rock", "fine_silty_sand", "stiff_clay", "plastic_clay", "soft_clay"),
            ),
            Param("friction_angle", "Friction angle of the soil.", unit="deg", symbol="φ", hard_min=0.0, hard_max=48.0),
            zero("cohesion", "Cohesion of the saturated soil.", "kPa", "c", "no cohesion, on the safe side"),
            positive(
                "soil_unit_weight",
                "Unit weight of the undisturbed soil, the buoyant one below water.",
                "kN/m**3",
                "γ_t",
            ),
            not_negative("footing_weight", "Weight of the footing, less its uplift in water.", "kN", "G_f"),
            zero(
                "footing_volume",
                "Volume of the footing above the critical depth measured from the base. Counts only when the footing is deeper than the critical depth.",
                "m**3",
                "ΔV_0",
                "the shaft is thin",
            ),
            positive(
                "critical_depth", "Own critical depth. Left out: the lower end of Table 7.4.5.", "m", "h_cr1", False
            ),
            zero("horizontal_force", "Horizontal force that acts with the uplift.", "kN", "H", "no horizontal force"),
            positive(
                "slab_angle",
                "Angle at which the base widens (α in Figure 7.4.5). Above 45 degrees the shear counts 1.2 times.",
                "deg",
                "α",
                False,
            ),
            positive(
                "soil_safety",
                "Safety factor on the soil.",
                "1",
                "γ_R1",
                default=2.0,
                default_reason="GB 50135-2019, 7.4.3",
            ),
            positive(
                "footing_safety",
                "Safety factor on the weight of the footing.",
                "1",
                "γ_R2",
                default=1.4,
                default_reason="GB 50135-2019, 7.4.3",
            ),
        ),
        outputs=(
            Output("utilization", "Uplift over the allowed force.", "percent", "η"),
            Output("capacity", "Allowed uplift force.", "kN", "F_a"),
            Output("shear_resistance", "Vertical part of the shear along the slip surface.", "kN", "V_e"),
            Output("soil_weight", "Weight of the soil above the critical depth.", "kN", "G_e"),
            Output("critical_depth", "Critical depth.", "m", "h_cr"),
            Output("cohesion_factor", "Factor for the cohesion.", "1", "A_1"),
            Output("friction_factor", "Factor for the friction.", "1", "A_2"),
            Output("reduction", "Factor for the horizontal force.", "1", "ψ"),
        ),
        formulas=(
            "V_e = 0.4·A_1·c·h² + 0.8·A_2·γ_t·h³, h = min(h_t, h_cr)",
            "G_e = (π/4·d²·(h_t − h_cr) − ΔV_0)·γ_t, for h_t > h_cr",
            "F_a = ψ·(V_e + G_e)/γ_R1 + G_f/γ_R2",
            "F_a = ψ·8·d²·c/γ_R1 + G_f/γ_R2, soft clay",
            "η = F/F_a",
        ),
        assumptions=(
            "The soil above the base is undisturbed: the hole is cut to the shape of the footing.",
            "The factors A_1 and A_2 were read from the figures of the standard, to about 2 %.",
            "The factor for the horizontal force also reduces the weight G_e, which is on the safe side.",
        ),
        limitations=(
            SCOPE,
            "For footings in backfill use the soil weight method (C-2407).",
            "For a square base the diameter is taken as its side, so the corners are left out.",
            "Loose sand is not covered.",
            "The bending of the slab and the bars in the shaft need their own checks.",
            "The deformation is not checked.",
        ),
        sources=(gb50135("7.4.5, J.0.1 and J.0.4", "Shear method for the uplift of footings in undisturbed soil."),),
        related=(
            "mechanical/C-2407",
            "mechanical/C-2211",
            "mechanical/C-9002",
        ),
        formula=_formula,
    )
)
