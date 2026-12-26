"""mechanical/J-9202 — vibration of a residential timber floor (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, en1995, on_line, scope_error

CALC_ID = "mechanical/J-9202"


def _formula(v, ctx):
    along, across, span = 1e6 * v["stiffness_along"], 1e6 * v["stiffness_across"], v["span"]
    if across >= along:
        raise scope_error(
            CALC_ID, "the floor must be stiffer along the joists than across.", "Swap the two stiffnesses or the span."
        )
    frequency = math.pi / (2.0 * span**2) * math.sqrt(along / v["mass"])
    if frequency <= 8.0:
        ctx.warn("low_frequency", "At 8 Hz and below the standard asks for a special investigation.")
    modes = 0.0
    if frequency < 40.0:
        modes = (((40.0 / frequency) ** 2 - 1.0) * (v["width"] / span) ** 4 * along / across) ** 0.25
    velocity = 4.0 * (0.4 + 0.6 * modes) / (v["mass"] * v["width"] * span + 200.0)
    base = on_line(v["deflection_limit"], (0.5, 1.0, 2.0, 4.0), (150.0, 120.0, 80.0, 50.0))
    limit = base ** (frequency * v["damping"] - 1.0)
    use = 0.0 if v["point_deflection"] is None else v["point_deflection"] / v["deflection_limit"]
    if velocity > limit * (1.0 + 1e-9):
        ctx.warn("velocity", "The floor answers an impulse too fast.")
    if use > 1.0 + 1e-9:
        ctx.warn("too_soft", "The floor deflects too much under a point load.")
    return {
        "frequency": frequency,
        "impulse_velocity": velocity,
        "velocity_limit": limit,
        "velocity_utilization": velocity / limit,
        "deflection_utilization": use,
        "modes": modes,
        "velocity_base": base,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Vibration of a residential timber floor (Eurocode 5)",
        version="1.0.0",
        summary="Natural frequency, unit impulse velocity and point load deflection of a timber floor in a dwelling against the limits for comfort.",
        keywords=(
            "vibration",
            "floor vibration",
            "natural frequency",
            "unit impulse",
            "comfort",
            "振动",
            "自振频率",
            "楼盖振动",
            "舒适度",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "木结构",
        ),
        inputs=(
            Param("span", "Span of the floor.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True),
            Param("width", "Width of the floor.", unit="m", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "mass",
                "Mass of the floor and other permanent loads per area.",
                unit="kg/m**2",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stiffness_along",
                "Bending stiffness of the floor in the direction of the joists per width.",
                unit="MN*m**2/m",
                symbol="EI_l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stiffness_across",
                "Bending stiffness of the floor across the joists per width.",
                unit="MN*m**2/m",
                symbol="EI_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "damping",
                "Modal damping ratio.",
                symbol="ζ",
                hard_min=0.0,
                hard_max=0.1,
                required=False,
                default=0.01,
                default_reason="value of the standard",
            ),
            Param(
                "deflection_limit",
                "Largest deflection allowed under 1 kN. The figure of the standard runs from 0.5 to 4, a smaller value is a better floor.",
                unit="mm/kN",
                symbol="a",
                hard_min=0.5,
                hard_max=4.0,
            ),
            Param(
                "point_deflection",
                "Deflection of the floor under a point load of 1 kN, with the load spread over the joists. Brings its check.",
                unit="mm/kN",
                symbol="w_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("frequency", "Lowest natural frequency.", "Hz", "f_1"),
            Output("impulse_velocity", "Velocity after a unit impulse, in m/(N·s²).", "1", "v_u"),
            Output("velocity_limit", "Largest velocity allowed, in m/(N·s²).", "1", "v_d"),
            Output("velocity_utilization", "Velocity over its limit.", "1", "U"),
            Output("deflection_utilization", "Deflection over its limit, 0 without a deflection.", "1", "U_w"),
            Output("modes", "Number of modes below 40 Hz.", "1", "n_40"),
            Output("velocity_base", "Value b that belongs to the limit of the deflection.", "1", "b_0"),
        ),
        formulas=(
            "f_1 = π/(2·l²)·√(EI_l/m)",
            "v_u = 4·(0.4 + 0.6·n_40)/(m·b·l + 200)",
            "n_40 = (((40/f_1)² - 1)·(b/l)⁴·EI_l/EI_b)^0.25",
            "v_u ≤ v_d = b_0^(f_1·ζ - 1), w_1 ≤ a",
            "b_0 = 150, 120, 80, 50 for a = 0.5, 1, 2, 4 mm/kN",
        ),
        assumptions=(
            "The floor is rectangular, simply supported on all four sides, and carries only its permanent load.",
        ),
        limitations=(
            EC5_SCOPE,
            "National Annexes often change this check, above all the limit of the deflection and the damping.",
            "For residential floors only. Offices, gyms and machines need other limits.",
        ),
        sources=(en1995("7.3.1, 7.3.3, Figure 7.2", "Equations 7.3 to 7.7."),),
        related=(
            "mechanical/J-6411",
            "mechanical/J-6503",
            "mechanical/J-5103",
        ),
        formula=_formula,
    )
)
