"""mechanical/C-2304 — Net bearing capacity of a footing (IS 6403)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import SAFETY, WATER, WATER_DEPTH, capacity_factors, is6403, refuse_no_strength
from ._gb import not_negative, positive, zero

CALC_ID = "mechanical/C-2304"
SCOPE = "Follows IS 6403:1981 with Amendment 1. A newer edition may differ."
_SHAPES = {"strip": (1.0, 1.0, 1.0), "square": (1.3, 1.2, 0.8), "circle": (1.3, 1.2, 0.6)}


def _formula(v, ctx):
    c, angle, tilt = v["cohesion"], v["friction_angle"], v["load_angle"]
    refuse_no_strength(c, angle, CALC_ID)
    b, length, depth, water = v["width"], v["length"], v["depth"], v["water_depth"]
    shape = v["shape"]
    if shape == "rectangle":
        if length is None or length < b:
            raise CalcError(
                "missing_input" if length is None else "invalid_value",
                f"{CALC_ID}: a rectangle needs length, and it must not be below width.",
                hint="width is the shorter side. With an eccentric load compare the effective sides.",
            )
        sc = sq = 1.0 + 0.2 * b / length
        sg = 1.0 - 0.4 * b / length
    else:
        sc, sq, sg = _SHAPES[shape]
    above = v["unit_weight_above"]
    surcharge = above * depth
    if water is not None and water < depth:
        if above <= WATER:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: soil below water must weigh more than water.",
                hint="unit_weight_above is the total unit weight, with the water in the voids.",
            )
        surcharge -= WATER * (depth - water)
    if water is None or water >= depth + b:
        wg = 1.0
    else:
        wg = 0.5 + 0.5 * max(water - depth, 0.0) / b
    dc = dq = 1.0
    if v["backfill"] == "compacted":
        root = math.tan(math.pi / 4.0 + math.radians(angle) / 2.0) * depth / b
        dc = 1.0 + 0.2 * root
        dq = 1.0 + 0.1 * root if angle > 10.0 else 1.0
    ic = (1.0 - tilt / 90.0) ** 2
    ig = max(1.0 - tilt / angle, 0.0) ** 2 if angle > 0.0 else 0.0 if tilt > 0.0 else 1.0

    def capacity(strength: float, phi: float) -> tuple[float, ...]:
        nc, nq = capacity_factors(phi)
        ng = 2.0 * (nq + 1.0) * math.tan(math.radians(phi))
        parts = (
            strength * nc * sc * dc * ic,
            surcharge * (nq - 1.0) * sq * dq * ic,
            0.5 * b * v["unit_weight_below"] * ng * sg * dq * ig * wg,
        )
        return (sum(parts), nc, nq, ng, *parts)

    general = capacity(c, angle)
    local = capacity(2.0 * c / 3.0, math.degrees(math.atan(0.67 * math.tan(math.radians(angle)))))
    density = v["density_index"]
    if v["failure"] == "by_density":
        if density is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: failure by_density also needs density_index.",
                hint="Or choose general or local.",
            )
        share = min(max((density - 20.0) / 50.0, 0.0), 1.0)
    else:
        share = 1.0 if v["failure"] == "general" else 0.0
    mixed = [share * g + (1.0 - share) * p for g, p in zip(general, local, strict=True)]
    return {
        "net_ultimate_capacity": mixed[0],
        "net_safe_capacity": mixed[0] / v["safety_factor"],
        "general_shear_capacity": general[0],
        "local_shear_capacity": local[0],
        "general_share": 100.0 * share,
        "cohesion_part": mixed[4],
        "surcharge_part": mixed[5],
        "weight_part": mixed[6],
        "surcharge": surcharge,
        "n_c": general[1],
        "n_q": general[2],
        "n_gamma": general[3],
        "shape_c": sc,
        "shape_q": sq,
        "shape_gamma": sg,
        "depth_c": dc,
        "depth_q": dq,
        "incline_c": ic,
        "incline_gamma": ig,
        "water_factor": wg,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Net bearing capacity of a footing (IS 6403)",
        version="1.0.0",
        summary="Net ultimate and net safe bearing capacity to IS 6403:1981 for general shear, local shear or a density between them, with shape, depth, inclination and water table factors.",
        keywords=(
            "IS 6403",
            "net ultimate bearing capacity",
            "net safe bearing capacity",
            "SBC",
            "local shear failure",
            "density index",
            "印度规范承载力",
            "净极限承载力",
            "局部剪切",
            "地基承载力",
            "相对密度",
        ),
        inputs=(
            Param(
                "friction_angle",
                "Friction angle of the soil. Clay under quick loading has 0.",
                unit="deg",
                symbol="φ",
                hard_min=0.0,
                hard_max=50.0,
            ),
            zero(
                "cohesion",
                "Cohesion, or the undrained strength with a friction angle of 0.",
                "kPa",
                "c",
                "sand has none",
            ),
            Param("shape", "Shape of the base.", kind="choice", choices=("strip", "rectangle", "square", "circle")),
            positive(
                "width", "Shorter side or diameter of the base; for an eccentric load the effective width.", "m", "B"
            ),
            positive("length", "Longer side of a rectangle; for an eccentric load the effective one.", "m", "L", False),
            not_negative("depth", "Depth of the base below the ground.", "m", "D_f"),
            positive(
                "unit_weight_above", "Total unit weight of the soil above the base.", "kN/m**3", "γ_a", hard_max=30.0
            ),
            positive(
                "unit_weight_below", "Bulk unit weight of the soil below the base.", "kN/m**3", "γ", hard_max=30.0
            ),
            WATER_DEPTH,
            Param(
                "failure",
                "Kind of failure. by_density: from the density index of sand, local up to 20 %, general from 70 %.",
                kind="choice",
                choices=("general", "local", "by_density"),
                default="general",
                default_reason="firm ground",
            ),
            Param(
                "density_index",
                "Relative density of the sand, for failure by_density.",
                unit="percent",
                symbol="I_D",
                required=False,
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "backfill",
                "compacted: soil beside the footing put back with proper compaction, so that the depth factors count.",
                kind="choice",
                choices=("loose", "compacted"),
                default="loose",
                default_reason="depth factors left out, on the safe side (5.1.2.2, note)",
            ),
            zero("load_angle", "Angle between the load and the vertical.", "deg", "α", "vertical load", hard_max=45.0),
            SAFETY,
        ),
        outputs=(
            Output("net_ultimate_capacity", "Pressure above the soil weight at which the ground fails.", "kPa", "q_d"),
            Output("net_safe_capacity", "Net ultimate capacity over the safety factor.", "kPa", "q_ns"),
            Output("general_shear_capacity", "Net ultimate capacity for general shear.", "kPa", "q_dg"),
            Output("local_shear_capacity", "Net ultimate capacity for local shear.", "kPa", "q_dl"),
            Output("general_share", "Weight of general shear in the result.", "percent", "t"),
            Output("cohesion_part", "Part from the cohesion.", "kPa", "q_1"),
            Output("surcharge_part", "Part from the soil beside the footing.", "kPa", "q_2"),
            Output("weight_part", "Part from the soil below the footing.", "kPa", "q_3"),
            Output("surcharge", "Effective soil pressure beside the base.", "kPa", "q"),
            Output("n_c", "Bearing capacity factor for cohesion, general shear.", "1", "N_c"),
            Output("n_q", "Bearing capacity factor for the soil beside, general shear.", "1", "N_q"),
            Output("n_gamma", "Bearing capacity factor for the soil below, general shear.", "1", "N_γ"),
            Output("shape_c", "Shape factor for cohesion.", "1", "s_c"),
            Output("shape_q", "Shape factor for the soil beside.", "1", "s_q"),
            Output("shape_gamma", "Shape factor for the soil below.", "1", "s_γ"),
            Output("depth_c", "Depth factor for cohesion.", "1", "d_c"),
            Output("depth_q", "Depth factor for the other two parts.", "1", "d_q"),
            Output("incline_c", "Inclination factor for cohesion and the soil beside.", "1", "i_c"),
            Output("incline_gamma", "Inclination factor for the soil below.", "1", "i_γ"),
            Output("water_factor", "Factor for the water table.", "1", "W'"),
        ),
        formulas=(
            "q_dg = c·N_c·s_c·d_c·i_c + q·(N_q − 1)·s_q·d_q·i_c + 0.5·B·γ·N_γ·s_γ·d_q·i_γ·W'",
            "q_dl: the same with 2/3·c and the factors for arctan(0.67·tan φ)",
            "q_d = t·q_dg + (1 − t)·q_dl, t = (I_D − 20 %)/50 %, q_ns = q_d/F_S",
            "N_q = tan²(45° + φ/2)·e^(π·tan φ), N_c = (N_q − 1)/tan φ",
            "N_γ = 2·(N_q + 1)·tan φ; φ = 0: N_c = 2 + π",
            "rectangle: s_c = s_q = 1 + 0.2·B/L, s_γ = 1 − 0.4·B/L",
            "d_c = 1 + 0.2·D_f/B·tan(45° + φ/2), φ > 10°: d_q = 1 + 0.1·D_f/B·tan(45° + φ/2)",
            "i_c = (1 − α/90°)², i_γ = (1 − α/φ)²",
            "W' = 0.5 with water at the base, 1 from D_f + B on",
        ),
        assumptions=(
            "N_c, N_q and N_γ come from the formulas behind Table 1. They agree with the table within its rounding.",
            "Water above the base lowers q by 9.81 kN/m³ for each metre.",
            "Local shear uses the depth and inclination factors of the full friction angle.",
        ),
        limitations=(
            SCOPE,
            "The code gives a square more than a rectangle with equal sides: choose square for it.",
            "The code leaves the safety factor to the designer.",
            "Layered clay and clay that loses strength with depth need the charts of 5.3.2 and 5.3.3.",
            "The allowable pressure also depends on settlement, see mechanical/C-2305.",
        ),
        sources=(
            is6403(
                "5.0.1, 5.1.1, 5.1.2, 5.2.1, 5.3.1 and 6.1, Tables 1 to 3, with Amendment 1",
                "Net ultimate bearing capacity with its factors.",
            ),
        ),
        related=(
            "mechanical/C-2305",
            "mechanical/C-2201",
            "mechanical/C-2007",
            "mechanical/C-2202",
        ),
        formula=_formula,
    )
)
