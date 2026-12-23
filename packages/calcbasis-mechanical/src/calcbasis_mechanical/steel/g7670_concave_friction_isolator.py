"""mechanical/G-7670 — concave friction isolator (friction pendulum), after FHWA-NHI-15-004, 9.6."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7670"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_G = 9.80665


def _formula(v, ctx):
    load, friction, radius, move = v["load"], v["friction"], v["radius"], v["displacement"]
    if move >= 0.2 * radius:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the displacement is not small against the radius. No result is returned.",
            hint="The equations hold for small angles. Keep the displacement below a fifth of the radius.",
        )
    slope = move / radius
    period = 2.0 * pi * sqrt(radius / 1000.0 / _G)
    force = load * (friction + slope)
    slider = sqrt(4.0 * load * 1000.0 / (pi * v["contact_pressure"]))
    out = {
        "characteristic_strength": friction * load,
        "stiffness_after_sliding": load / radius,
        "isolator_force": force,
        "effective_stiffness": force / move,
        "effective_period": 2.0 * pi * sqrt(move / 1000.0 / (_G * (friction + slope))),
        "sliding_period": period,
        "damping_ratio": 2.0 / pi * friction / (friction + slope),
        "restoring_ratio": 0.025 / slope,
        "slider_diameter": slider,
        "overall_diameter": slider + 2.0 * move + 2.0 * v["shoulder"],
        "uplift": radius - sqrt(radius**2 - move**2),
    }
    if slope < 0.025:
        ctx.warn(
            "weak_restoring_force",
            "The surface is too flat: the stiffness is below 0.025 times the load over the displacement.",
        )
    if period > 6.0:
        ctx.warn("long_period", "The sliding period is above 6 s.")
    if friction > slope:
        ctx.warn(
            "may_not_recenter",
            "Friction is larger than the restoring force at this displacement, so the bearing can stay displaced.",
        )
    if out["damping_ratio"] > 0.30:
        ctx.warn("high_damping", "Damping above 30 %: the manual asks for a time history analysis.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Concave friction isolator (friction pendulum bearing)",
        version="1.0.0",
        summary="Strength, stiffness, period, damping and main dimensions of a concave sliding isolator from its load, friction coefficient, radius and displacement.",
        keywords=(
            "friction pendulum bearing design",
            "concave friction isolator stiffness period",
            "sliding isolator radius of curvature",
            "PTFE slider contact pressure isolator diameter",
            "摩擦摆支座 隔震 计算",
            "摩擦摆 曲率半径 周期 等效刚度",
            "滑动隔震支座 摩擦系数",
        ),
        inputs=(
            Param("load", "Vertical load on the isolator.", unit="kN", symbol="W", **_POS),
            Param("friction", "Dynamic friction coefficient.", unit="1", symbol="μ", hard_max=0.3, **_POS),
            Param("radius", "Effective radius of the concave surface.", unit="mm", symbol="R", **_POS),
            Param("displacement", "Design displacement.", unit="mm", symbol="D", **_POS),
            Param(
                "contact_pressure",
                "Contact pressure on the slider.",
                unit="MPa",
                symbol="p",
                default=20.7,
                default_reason="3,000 psi, the value of the example for filled PTFE.",
                **_POS,
            ),
            Param(
                "shoulder",
                "Width of the rim outside the sliding surface.",
                unit="mm",
                symbol="s",
                default=25.4,
                default_reason="1 in, as in the example.",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("isolator_force", "Horizontal force at the design displacement.", "kN", "F"),
            Output("characteristic_strength", "Friction force, the characteristic strength.", "kN", "Q_d"),
            Output("stiffness_after_sliding", "Stiffness while sliding.", "kN/mm", "K_d"),
            Output("effective_stiffness", "Effective stiffness.", "kN/mm", "K_eff"),
            Output("effective_period", "Effective period at the design displacement.", "s", "T_eff"),
            Output("sliding_period", "Period from the radius alone.", "s", "T_d"),
            Output("damping_ratio", "Equivalent damping ratio.", "1", "h"),
            Output("restoring_ratio", "Least stiffness over the present one. At most 1.", "1", "η_r"),
            Output("slider_diameter", "Diameter of the slider.", "mm", "d_s"),
            Output("overall_diameter", "Diameter of the isolator.", "mm", "d_o"),
            Output("uplift", "Rise of the bridge at the design displacement.", "mm", "v"),
        ),
        formulas=(
            "Q_d = μ·W; K_d = W/R",
            "F = μ·W + W·D/R; K_eff = F/D",
            "T_d = 2·π·√(R/g)",
            "T_eff = 2·π·√(W/(g·K_eff))",
            "h = 2·μ/(π·(μ + D/R))",
            "η_r = 0.025·R/D",
            "d_s = √(4·W/(π·p)); d_o = d_s + 2·D + 2·s",
            "v = R − √(R² − D²)",
        ),
        assumptions=(
            "Small angles: the displacement is far below the radius.",
            "The slider has yielded at once: the elastic movement before sliding is neglected.",
        ),
        limitations=(
            "Friction changes with speed, pressure, temperature, wear and dirt. Repeat the calculation with the lowest and highest values.",
            "One sliding surface. Double and triple pendulum bearings need their own model.",
            "Strength of the plates, uplift and the restrainer rim are not checked.",
            "Isolators must be proven by prototype and production tests, and the design repeated with the lowest and highest probable properties.",
            "The manual follows the 2010 AASHTO guide specification for seismic isolation. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "bridge_seismic",
                "9.6.1 and 9.4.3",
                "Equations 9-50 to 9-59 and 9-23 with Example 9-3. The rise follows from the circle.",
            ),
        ),
        related=(
            "mechanical/G-7668",
            "mechanical/G-7669",
            "mechanical/G-7629",
        ),
        formula=_formula,
    )
)
