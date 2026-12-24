"""mechanical/C-9407 — Pressure on a wall from point and line loads behind it (FHWA)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import fhwa_soils, not_negative, positive

CALC_ID = "mechanical/C-9407"
SCOPE = "Follows FHWA NHI-06-089. The formulas come from tests on stiff walls."
_STEPS = 400


def _shape(m: float, n: float, point: bool) -> float:
    if point:
        return 0.28 * n**2 / (0.16 + n**2) ** 3 if m <= 0.4 else 1.77 * m**2 * n**2 / (m**2 + n**2) ** 3
    return 0.20 * n / (0.16 + n**2) ** 2 if m <= 0.4 else 1.28 * m**2 * n / (m**2 + n**2) ** 2


def _formula(v, ctx):
    height, depth = v["wall_height"], v["depth"]
    if depth > height * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: depth is below the foot of the wall.",
            hint="Depth counts from the ground surface.",
        )
    if not v["point_loads"] and not v["line_loads"]:
        raise CalcError("missing_input", f"{CALC_ID}: there is no load.", hint="Give point_loads, line_loads or both.")
    parts: list[tuple[float, float, bool]] = []
    for r in v["point_loads"] or []:
        turn = math.cos(1.1 * math.atan2(abs(r["offset"]), r["distance"]))
        parts.append((r["load"] * max(turn, 0.0) ** 2 / height**2, r["distance"] / height, True))
    for r in v["line_loads"] or []:
        parts.append((r["load"] / height, r["distance"] / height, False))

    def pressure(n: float) -> float:
        return sum(q * _shape(m, n, point) for q, m, point in parts)

    values = [pressure(i / _STEPS) for i in range(_STEPS + 1)]
    weights = [1.0 if i in (0, _STEPS) else 4.0 if i % 2 else 2.0 for i in range(_STEPS + 1)]
    thrust = height * sum(w * p for w, p in zip(weights, values, strict=True)) / (3.0 * _STEPS)
    moment = height**2 * sum(w * p * (1.0 - i / _STEPS) for i, (w, p) in enumerate(zip(weights, values, strict=True)))
    moment /= 3.0 * _STEPS
    top = max(range(_STEPS + 1), key=values.__getitem__)
    return {
        "pressure": pressure(depth / height),
        "thrust": thrust,
        "thrust_height": moment / thrust,
        "moment": moment,
        "largest_pressure": values[top],
        "largest_pressure_depth": top * height / _STEPS,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pressure on a wall from point and line loads behind it (FHWA)",
        version="1.0.0",
        summary="Sideways pressure at a depth, and thrust and moment on a stiff wall from point loads and line loads on the ground behind it, by the adjusted Boussinesq formulas of FHWA NHI-06-089, Figure 10-14.",
        keywords=(
            "crane wheel behind a retaining wall",
            "wheel presses on a retaining wall",
            "吊车停在挡土墙后面",
            "车辆停在挡土墙后面",
            "增加的墙背压力",
            "lateral pressure",
            "point load",
            "line load",
            "surcharge behind wall",
            "retaining wall",
            "Boussinesq",
            "unyielding wall",
            "wall thrust",
            "FHWA",
            "墙背侧压力",
            "点荷载",
            "线荷载",
            "集中荷载",
            "挡土墙附加侧压力",
            "地面荷载",
            "车轮荷载",
        ),
        inputs=(
            positive("wall_height", "Height of the wall from the foot to the ground surface.", "m", "H"),
            not_negative("depth", "Depth below the ground for the pressure.", "m", "z"),
            Param(
                "point_loads",
                "Point loads on the ground behind the wall.",
                kind="table",
                min_rows=1,
                max_rows=40,
                required=False,
                fields=(
                    Param("load", "Load.", unit="kN", symbol="Q_p", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "distance",
                        "Distance from the wall, square to it.",
                        unit="m",
                        symbol="x_p",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("offset", "Distance along the wall from the section that you check.", unit="m", symbol="y_p"),
                ),
            ),
            Param(
                "line_loads",
                "Line loads parallel to the wall.",
                kind="table",
                min_rows=1,
                max_rows=40,
                required=False,
                fields=(
                    Param("load", "Load per metre.", unit="kN/m", symbol="Q_l", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "distance",
                        "Distance from the wall.",
                        unit="m",
                        symbol="x_l",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
        ),
        outputs=(
            Output("pressure", "Pressure on the wall at the depth.", "kPa", "p_h"),
            Output("thrust", "Thrust per metre of wall in this section.", "kN/m", "P_h"),
            Output("thrust_height", "Height of the thrust above the foot of the wall.", "m", "z_h"),
            Output("moment", "Moment of the thrust about the foot of the wall per metre.", "kN*m/m", "M_h"),
            Output("largest_pressure", "Largest pressure in this section.", "kPa", "p_max"),
            Output("largest_pressure_depth", "Depth of the largest pressure.", "m", "z_max"),
        ),
        formulas=(
            "m = x/H, n = z/H",
            "point load, m ≤ 0.4: p = 0.28·Q_p/H²·n²/(0.16 + n²)³",
            "point load, m > 0.4: p = 1.77·Q_p/H²·m²·n²/(m² + n²)³",
            "beside a point load: p·cos²(1.1·θ), tan(θ) = y_p/x_p",
            "line load, m ≤ 0.4: p = 0.20·Q_l/H·n/(0.16 + n²)²",
            "line load, m > 0.4: p = 1.28·Q_l/H·m²·n/(m² + n²)²",
            "P_h = ∫p dz, M_h = ∫p·(H − z) dz, z_h = M_h/P_h",
        ),
        assumptions=(
            "The wall does not move, so the pressure is about twice that in open ground.",
            "Pressures of several loads add up.",
            "The thrust is summed in 400 steps over the height. For line loads the manual gives 0.55·Q_l for m ≤ 0.4 and 0.64·Q_l/(m² + 1) beyond.",
        ),
        limitations=(
            SCOPE,
            "Walls that can move away get less pressure. Then the result is on the safe side.",
            "The thrust from point loads holds for one metre of wall in the section, not for the whole wall.",
            "Earth pressure, water and even surcharge come on top. Even and strip loads are in L-1302.",
            "Loads very near the wall or stiff pavements need a closer study.",
            "The formulas for points and lines come from different tests. A long row of point loads can give about a quarter more than a line load of equal weight.",
        ),
        sources=(
            fhwa_soils(
                "10.4.3, Figure 10-14", "Pressure from point loads and line loads. Example 10-2 was used as a check."
            ),
        ),
        related=(
            "mechanical/L-1302",
            "mechanical/C-9401",
            "mechanical/C-9404",
            "mechanical/L-1301",
        ),
        formula=_formula,
    )
)
