"""mechanical/C-6201 — Driven pile in sand: Nordlund method (FHWA)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import fhwa_soils, positive

CALC_ID = "mechanical/C-6201"
SCOPE = "Follows the FHWA manual NHI-06-089. Confirm the pile by load tests or driving records on site."
CUBIC_FOOT_PER_FOOT = 0.3048**2  # m³/m
KSF = 47.880259  # kPa
VOLUMES = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.8, 1.9)
# δ/φ over the displaced volume in ft³/ft, read from Figure 9-7. None: outside the curve.
FRICTION = {
    "closed_pipe": (
        None,
        None,
        0.342,
        0.41,
        0.466,
        0.516,
        0.559,
        0.595,
        0.627,
        0.652,
        0.675,
        0.697,
        0.717,
        0.734,
        0.75,
        0.763,
        0.789,
        0.799,
    ),
    "timber": (
        None,
        None,
        0.404,
        0.466,
        0.519,
        0.562,
        0.602,
        0.637,
        0.665,
        0.692,
        0.713,
        0.735,
        0.752,
        0.767,
        0.782,
        0.794,
        0.817,
        0.826,
    ),
    "precast_concrete": (
        None,
        None,
        0.466,
        0.525,
        0.581,
        0.63,
        0.671,
        0.708,
        0.739,
        0.766,
        0.789,
        0.813,
        0.833,
        0.848,
        0.865,
        0.878,
        0.905,
        0.915,
    ),
    "h_pile": (0.747, 0.827, 0.887, 0.933, 0.972),
}
ANGLES_K = (25.0, 30.0, 35.0, 40.0)
K_VALUES = ((0.70, 0.85, 1.00), (0.85, 1.15, 1.45), (1.15, 1.75, 2.35), (1.70, 3.00, 4.30))  # V = 0.1, 1 and 10 ft³/ft
RATIOS = (0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4)
ANGLES_C = (14.0, 18.0, 22.0, 26.0, 30.0, 34.0, 38.0, 42.0, 45.0)
CORRECTION = (  # C_F, read from Figure 9-12, one row for each δ/φ
    (0.829, 0.771, 0.71, 0.65, 0.579, 0.505, 0.42, 0.321, 0.24),
    (0.9, 0.85, 0.801, 0.751, 0.69, 0.63, 0.561, 0.49, 0.43),
    (0.95, 0.921, 0.89, 0.857, 0.818, 0.771, 0.719, 0.66, 0.62),
    (0.991, 0.98, 0.97, 0.955, 0.941, 0.921, 0.901, 0.87, 0.84),
    (1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0),
    (1.011, 1.015, 1.015, 1.021, 1.031, 1.041, 1.06, 1.09, 1.12),
    (1.021, 1.025, 1.031, 1.045, 1.06, 1.076, 1.1, 1.13, 1.16),
)
ANGLES_T = (20.0, 22.5, 25.0, 27.5, 30.0, 32.5, 35.0, 36.5, 40.0, 42.5, 45.0)
ALPHA = (  # α_t, read from Figure 9-13(a), for D/b = 20, 30 and 45
    (0.365, 0.416, 0.469, 0.524, 0.58, 0.636, 0.679, 0.7, 0.75, 0.78, 0.798),
    (0.255, 0.319, 0.389, 0.459, 0.52, 0.605, 0.669, 0.7, 0.75, 0.78, 0.798),
    (0.177, 0.242, 0.317, 0.399, 0.49, 0.577, 0.66, 0.7, 0.75, 0.78, 0.798),
)
ANGLES_N = (30.0, 32.5, 35.0, 37.5, 40.0, 42.5, 45.0)
N_Q = (30.0, 43.2, 64.2, 98.1, 160.0, 265.9, 474.9)
ANGLES_L = (
    30.0,
    31.25,
    31.88,
    32.5,
    33.75,
    34.38,
    35.0,
    35.63,
    36.25,
    36.88,
    37.5,
    38.13,
    38.75,
    40.0,
    41.25,
    42.5,
    43.75,
)
LIMIT = (
    10.0,
    22.0,
    30.0,
    39.4,
    65.0,
    85.7,
    107.3,
    132.0,
    162.8,
    197.2,
    235.2,
    275.7,
    319.2,
    417.3,
    524.5,
    637.5,
    751.9,
)  # ksf, Figure 9-14; 30° from Example 9-2


def _line(xs, ys, x):
    """Straight lines between points; the end values outside them."""
    if x <= xs[0]:
        return ys[0]
    for i in range(1, len(xs)):
        if x <= xs[i]:
            return ys[i - 1] + (ys[i] - ys[i - 1]) * (x - xs[i - 1]) / (xs[i] - xs[i - 1])
    return ys[-1]


def earth_factor(angle: float, volume: float) -> float:
    """K_δ of a pile of constant section, linear in φ and in the logarithm of the volume (Table 9-6)."""
    logs = (-1.0, 0.0, 1.0)
    return _line(ANGLES_K, [_line(logs, row, math.log10(volume)) for row in K_VALUES], angle)


def correction_factor(angle: float, ratio: float) -> float:
    """C_F for a friction angle δ that differs from φ (Figure 9-12)."""
    return _line(RATIOS, [_line(ANGLES_C, row, angle) for row in CORRECTION], ratio)


def _formula(v, ctx):
    volume = v["displaced_area"] / CUBIC_FOOT_PER_FOOT
    if not 0.1 * (1.0 - 1e-9) <= volume <= 10.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the pile displaces {v['displaced_area']:.4g} m³ per metre; the curves cover 0.0093 to 0.93.",
            hint="Check displaced_area: it is an area in m².",
        )
    ratio = v["friction_ratio"]
    if ratio is None:
        curve = FRICTION[v["pile_type"]]
        points = [(x, y) for x, y in zip(VOLUMES, curve, strict=False) if y is not None]
        if not points[0][0] * (1.0 - 1e-6) <= volume <= points[-1][0] * (1.0 + 1e-6):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: Figure 9-7 has no value for this pile at {volume:.3g} ft³/ft.",
                hint="Give friction_ratio yourself.",
            )
        ratio = _line([x for x, _ in points], [y for _, y in points], volume)
    pressure = shaft = depth = 0.0
    for i, r in enumerate(v["layers"], 1):
        middle = pressure + r["unit_weight"] * r["thickness"] / 2.0
        angle = r["friction_angle"]
        if angle > 0.0:
            if not 25.0 - 1e-9 <= angle <= 40.0 + 1e-9:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: layer {i} has a friction angle of {angle:g} deg; the curves cover 25 to 40.",
                    hint="Enter 0 for a layer that must not count, such as clay. For hard angular gravel the manual uses at most 36.",
                )
            k, c = earth_factor(angle, volume), correction_factor(angle, ratio)
            shaft += k * c * middle * math.sin(math.radians(ratio * angle)) * v["perimeter"] * r["thickness"]
        pressure += r["unit_weight"] * r["thickness"]
        depth += r["thickness"]
    if shaft <= 0.0:
        ctx.warn("no_shaft", "No layer has a friction angle, so the shaft carries nothing.")
    result = {
        "friction_ratio_used": ratio,
        "displaced_volume": v["displaced_area"],
        "pile_length": depth,
        "shaft_capacity": shaft,
        "toe_pressure": pressure,
    }
    total = shaft
    if v["toe_angle"] is not None:
        if v["toe_area"] is None or v["width"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the toe needs toe_area and width.",
                hint="Leave toe_angle out to get the shaft alone.",
            )
        angle, slender = v["toe_angle"], depth / v["width"]
        alpha = _line((20.0, 30.0, 45.0), [_line(ANGLES_T, row, angle) for row in ALPHA], slender)
        n_q = math.exp(_line(ANGLES_N, [math.log(n) for n in N_Q], angle))
        free = alpha * n_q * v["toe_area"] * min(pressure, 3.0 * KSF)
        cap = _line(ANGLES_L, LIMIT, angle) * KSF * v["toe_area"]
        result |= {
            "alpha_t": alpha,
            "bearing_factor": n_q,
            "toe_formula": free,
            "toe_limit": cap,
            "toe_capacity": min(free, cap),
        }
        total += min(free, cap)
        if slender > 45.0 * (1.0 + 1e-9):
            ctx.warn(
                "slender_pile",
                "The pile is longer than 45 widths. The curve for 45 widths is used, which can be too high for loose sand.",
            )
        if v["width"] > 0.61:
            ctx.warn("wide_pile", "The manual says that the method gives too much for piles wider than 600 mm.")
    result["capacity"] = total
    if v["safety_factor"] is not None:
        result["allowable_load"] = total / v["safety_factor"]
        if v["load"] is not None:
            use = 100.0 * v["load"] / result["allowable_load"] if total > 0.0 else math.inf
            if total <= 0.0:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: the pile has no capacity.",
                    hint="Give friction angles for the sand layers.",
                )
            result["utilization"] = use
            if use > 100.0 * (1.0 + 1e-9):
                ctx.warn("overloaded", f"The pile is used to {use:.4g} %.")
    elif v["load"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a check of the load needs safety_factor.",
            hint="The manual uses 2.00 with a static load test, 2.25 with dynamic testing, 2.75 with a wave equation analysis alone and 3.50 with the Gates formula.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Driven pile in sand: Nordlund method (FHWA)",
        version="1.0.0",
        summary="Ultimate capacity of a driven pile of constant section in cohesionless soil from the shaft resistance of each layer and the toe resistance, by the Nordlund method of FHWA NHI-06-089, 9.5.1.1.",
        keywords=(
            "打进砂土的桩",
            "pile driven into sand",
            "砂土打入桩能承受多大荷载",
            "nordlund",
            "driven pile",
            "pile capacity",
            "cohesionless soil",
            "sand",
            "shaft resistance",
            "toe resistance",
            "displacement volume",
            "FHWA",
            "打入桩",
            "诺德伦德法",
            "砂土",
            "单桩承载力",
            "侧阻力",
            "端阻力",
        ),
        inputs=(
            Param(
                "layers",
                "Soil layers from the ground down to the toe. Start a new layer at the water table.",
                kind="table",
                min_rows=1,
                max_rows=40,
                fields=(
                    Param(
                        "thickness",
                        "Length of the pile in this layer.",
                        unit="m",
                        symbol="Δd_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "unit_weight",
                        "Unit weight of the soil, the buoyant one below the water table.",
                        unit="kN/m**3",
                        symbol="γ_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "friction_angle",
                        "Friction angle, 25 to 40 degrees. Enter 0 for clay or for soil that may be washed away.",
                        unit="deg",
                        symbol="φ_i",
                        hard_min=0.0,
                    ),
                ),
            ),
            Param(
                "pile_type",
                "Kind of pile, for the friction between pile and soil.",
                kind="choice",
                choices=("closed_pipe", "timber", "precast_concrete", "h_pile"),
            ),
            positive(
                "perimeter", "Perimeter of the pile. For an H-pile the perimeter of the box around it.", "m", "C_d"
            ),
            positive(
                "displaced_area",
                "Area of soil that the pile pushes aside: the whole section, or the steel area alone for an H-pile.",
                "m**2",
                "A_v",
            ),
            Param(
                "friction_ratio",
                "Own value of δ/φ, 0.2 to 1.4. Comes before pile_type.",
                unit="1",
                symbol="ψ",
                required=False,
                hard_min=0.2,
                hard_max=1.4,
            ),
            Param(
                "toe_angle",
                "Friction angle of the soil at the toe. Left out: no toe resistance.",
                unit="deg",
                symbol="φ_t",
                required=False,
                hard_min=30.0,
                hard_max=43.75,
            ),
            positive("toe_area", "Area of the toe. For an H-pile the area of the box.", "m**2", "A_t", False),
            positive("width", "Width or diameter of the pile.", "m", "b", False),
            positive("safety_factor", "Safety factor on the capacity.", "1", "F_S", False),
            positive("load", "Load on the pile, without load factors.", "kN", "N", False),
        ),
        outputs=(
            Output("capacity", "Ultimate capacity.", "kN", "Q_u"),
            Output("shaft_capacity", "Ultimate shaft resistance.", "kN", "R_s"),
            Output("toe_capacity", "Ultimate toe resistance.", "kN", "R_t"),
            Output("allowable_load", "Capacity over the safety factor.", "kN", "Q_a"),
            Output("utilization", "Load over the allowable load.", "percent", "η"),
            Output("friction_ratio_used", "Friction angle between pile and soil over that of the soil.", "1", "r_δ"),
            Output("toe_formula", "Toe resistance before the limit.", "kN", "R_t1"),
            Output("toe_limit", "Upper limit of the toe resistance.", "kN", "R_t2"),
            Output("alpha_t", "Factor for the slenderness.", "1", "α_t"),
            Output("bearing_factor", "Bearing capacity factor.", "1", "N'_q"),
            Output("toe_pressure", "Effective soil pressure at the toe.", "kPa", "p_t"),
            Output("displaced_volume", "Volume of soil pushed aside per metre.", "m**3/m", "V"),
            Output("pile_length", "Length of the pile in the soil.", "m", "D"),
        ),
        formulas=(
            "R_s = Σ K_δ·C_F·p_d·sin δ·C_d·Δd_i, δ = r_δ·φ_i",
            "p_d = effective soil pressure at the middle of the layer",
            "R_t1 = α_t·N'_q·A_t·p_t, p_t ≤ 3 ksf",
            "R_t2 = q_L·A_t, R_t = min(R_t1, R_t2)",
            "Q_u = R_s + R_t, Q_a = Q_u/F_S",
            "η = N/Q_a",
        ),
        assumptions=(
            "The pile has the same section over its whole length, so the taper angle is zero.",
            "The curves of the manual were read from its figures, to about 2 %. K_δ follows straight lines between its curves for 25, 30, 35 and 40 degrees and over the logarithm of the volume.",
            "The limit of the toe has no curve below 31 degrees. The value of 10 ksf at 30 degrees comes from Example 9-2 of the manual.",
        ),
        limitations=(
            SCOPE,
            "Only for sand and gravel. Clay layers need C-6202.",
            "The method gives too much for piles wider than 600 mm and for open pipes.",
            "Tapered piles, such as timber piles, carry more than this. They count here with a straight shaft.",
            "A group of piles needs its own check.",
            "Settlement is not part of this calculation.",
        ),
        sources=(
            fhwa_soils(
                "9.5.1.1, Figures 9-7 to 9-14, Table 9-6 and Example 9-2",
                "Shaft and toe resistance of driven piles in cohesionless soil.",
            ),
        ),
        related=(
            "mechanical/C-6202",
            "mechanical/C-6205",
            "mechanical/C-6003",
        ),
        formula=_formula,
    )
)
