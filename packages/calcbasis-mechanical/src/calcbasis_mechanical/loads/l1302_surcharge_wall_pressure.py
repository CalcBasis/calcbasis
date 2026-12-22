"""mechanical/L-1302 — lateral pressure on a wall from a surcharge."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-1302"


def _force(a: float, b: float, h: float) -> float:
    """∫σ_h dz over the height for a strip from a to b, divided by q."""
    return h / math.pi * (math.atan(b / h) - math.atan(a / h))


def _moment(x: float, h: float) -> float:
    """First moment about the surface of the pressure of a strip from 0 to x, times π/q."""
    if x == 0.0:
        return 0.0
    return 0.5 * x * x * math.atan(h / x) - 0.5 * h * (x - h * math.atan(x / h))


def _formula(v, ctx):
    q, h = v["surcharge"], v["wall_height"]
    if v["load"] == "uniform":
        k = v["earth_pressure_coefficient"]
        if k is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a uniform surcharge needs earth_pressure_coefficient.",
                hint="K_a for a wall that can move, K_0 for a rigid wall.",
            )
        out = {"wall_force": k * q * h, "force_depth": 0.5 * h, "largest_pressure": k * q}
        if v["depth"] is not None:
            out["pressure_at_depth"] = k * q
        return {**out, "base_moment": 0.5 * k * q * h * h}
    a, width = v["strip_distance"], v["strip_width"]
    if a is None or width is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a strip needs strip_distance and strip_width.",
            hint="Clear distance from the wall to the near edge, and the width.",
        )
    m = 2.0 if v["wall"] == "rigid" else 1.0
    b = a + width

    def pressure(z: float) -> float:
        if z == 0.0:
            return 0.5 * m * q if a == 0.0 else 0.0
        near, far = math.atan(a / z), math.atan(b / z)
        beta = far - near
        return m * q / math.pi * (beta - math.sin(beta) * math.cos(far + near))

    force = m * q * _force(a, b, h)
    first = m * q / math.pi * (_moment(b, h) - _moment(a, h))
    # dσ/dz = 0 where x³/(x² + z²)² is the same at both edges
    deepest = math.sqrt((a * b) ** 1.5 * (math.sqrt(b) - math.sqrt(a)) / (b**1.5 - a**1.5))
    out = {
        "wall_force": force,
        "force_depth": first / force,
        "largest_pressure": pressure(min(deepest, h)),
        "base_moment": force * h - first,
    }
    if v["depth"] is not None:
        if v["depth"] > h:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: depth is below the foot of the wall.", hint="0 to the wall height."
            )
        out["pressure_at_depth"] = pressure(v["depth"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lateral pressure on a wall from a surcharge",
        version="1.0.0",
        summary="Horizontal pressure, force and moment on a retaining or basement wall from a uniform surcharge (K q) or from a strip load parallel to the wall in an elastic half-space.",
        keywords=(
            "surcharge",
            "lateral earth pressure",
            "strip load",
            "Boussinesq",
            "basement wall",
            "retaining wall",
            "traffic surcharge",
            "地面超载",
            "超载侧压力",
            "条形荷载土压力",
            "地下室外墙",
            "挡土墙",
        ),
        inputs=(
            Param(
                "load",
                "uniform: over the whole surface; strip: parallel to the wall and long.",
                kind="choice",
                choices=("uniform", "strip"),
            ),
            Param(
                "surcharge", "Load on the surface.", unit="kN/m^2", symbol="q", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "wall_height",
                "Height of the wall below the surface.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "earth_pressure_coefficient",
                "Coefficient of lateral earth pressure, for the uniform load.",
                symbol="K",
                required=False,
                hard_max=5.0,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strip_distance",
                "Distance from the wall to the near edge of the strip.",
                unit="m",
                symbol="a",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "strip_width",
                "Width of the strip.",
                unit="m",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall",
                "For a strip. rigid: the wall does not move, pressure doubled; flexible: the wall moves with the ground.",
                kind="choice",
                choices=("rigid", "flexible"),
                default="rigid",
                default_reason="On the safe side.",
            ),
            Param(
                "depth",
                "Depth below the surface at which the pressure is wanted.",
                unit="m",
                symbol="z",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("wall_force", "Horizontal force for each metre of wall.", "kN/m", "P_q"),
            Output("base_moment", "Moment about the foot for each metre of wall.", "kN*m/m", "M_q"),
            Output("force_depth", "Depth of the force below the surface.", "m", "z_P"),
            Output("largest_pressure", "Largest pressure on the wall.", "kN/m^2", "σ_max"),
            Output("pressure_at_depth", "Pressure at the chosen depth.", "kN/m^2", "σ_h"),
        ),
        formulas=(
            "uniform: σ_h = K q, P_q = K q H",
            "strip: σ_h = m (q/π) [β − sin β cos(θ_1 + θ_2)], β = θ_2 − θ_1, tan θ_1 = a/z, tan θ_2 = (a + b)/z",
            "strip: P_q = m (q H/π) [arctan((a + b)/H) − arctan(a/H)]",
            "m = 2 for a rigid wall, 1 for a flexible wall",
            "M_q = P_q (H − z_P)",
        ),
        assumptions=(
            "Strip: weightless, elastic, homogeneous ground; the wall is smooth and vertical.",
            "A smooth wall that does not move has the same effect as a mirror image of the load behind it, so the pressure doubles.",
        ),
        limitations=(
            "The strip load is long compared with the height of the wall; loads of limited length give less.",
            "The earth pressure of the soil itself is not included.",
        ),
        sources=(
            Source(
                title="Lateral pressure from surface loads",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Flamant line load integrated over a strip",
                note="Own derivation: the line load solution of the elastic half-plane, σ_x = 2 Q x² z/[π (x² + z²)²], integrated over the strip and over the height; the unit tests repeat both integrals numerically.",
            ),
        ),
        related=(
            "mechanical/L-1301",
            "mechanical/L-1309",
        ),
        formula=_formula,
    )
)
