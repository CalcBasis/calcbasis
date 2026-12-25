"""mechanical/H-2105 — moving point and line source of heat."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own, positive, scope_error, temperature

CALC_ID = "mechanical/H-2105"


MOVING = own(
    "Steady temperature field in the frame of a moving source",
    "Derived from the equation of conduction with a drift term, for a point source on a half space and a line source "
    "in a plate; the solutions are named after D. Rosenthal. The Bessel function is computed from its integral.",
)


def log_k0(z: float) -> float:
    """Natural logarithm of the modified Bessel function K_0(z), from ∫ exp(−z·cosh u) du by the trapezoidal rule."""
    end = math.acosh(1.0 + 40.0 / z)
    step = end / 200.0
    total = 0.5 + sum(math.exp(-z * (math.cosh(i * step) - 1.0)) for i in range(1, 201))
    return math.log(step * total) - z


def _formula(v, ctx):
    thin = v["body"] == "thin"
    if thin != (v["plate_thickness"] is not None):
        raise CalcError(
            "missing_input" if thin else "invalid_value",
            f"{CALC_ID}: plate_thickness belongs to a thin plate, and a thin plate needs it.",
            hint="Give it with body = thin only.",
        )
    k = v["conductivity"]
    a = k / (v["density"] * v["specific_heat"])
    speed, power, start = v["speed"] / 1000.0, v["power"], v["initial_temperature"]
    drift = speed / (2.0 * a)
    if thin:
        d = v["plate_thickness"] / 1000.0
        reach = math.hypot(drift, math.sqrt(v["surface_loss"] / (k * d)))

    def rise(x, r):
        distance = math.hypot(x, r)
        if thin:
            return power / (2.0 * math.pi * k * d) * math.exp(max(-drift * x + log_k0(distance * reach), -700.0))
        return power / (2.0 * math.pi * k * distance) * math.exp(max(-drift * (x + distance), -700.0))

    def peak(r):
        """Greatest rise at this offset and the distance behind the source where it occurs."""
        low, high = 0.0, r
        while rise(-high, r) > rise(-low, r) or rise(-2.0 * high, r) > rise(-high, r):
            low, high = high / 2.0, 2.0 * high
        low, high, g = 0.0, 2.0 * high, (math.sqrt(5.0) - 1.0) / 2.0
        for _ in range(90):
            p, q = high - g * (high - low), low + g * (high - low)
            if rise(-p, r) > rise(-q, r):
                high = q
            else:
                low = p
        lag = (low + high) / 2.0
        return rise(-lag, r), lag

    def reach_of(function, target):
        """Distance at which a falling function takes this value."""
        low, high = 1e-7, 1e-3
        if function(low) <= target:
            raise scope_error(CALC_ID, "the isotherm lies within 0.1 µm of the source.", "Check power and temperature.")
        while function(high) > target:
            low, high = high, 2.0 * high
            if high > 1e4:
                raise scope_error(CALC_ID, "the isotherm reaches further than 10 km.", "Give a higher temperature.")
        for _ in range(60):
            middle = (low + high) / 2.0
            low, high = (middle, high) if function(middle) > target else (low, middle)
        return (low + high) / 2.0

    offset = v["offset"] / 1000.0
    if not 1e-6 <= drift * offset <= 1e4:
        raise scope_error(CALC_ID, "v·r/(2·a) lies outside 1e-6 to 1e4.", "Check speed, offset and diffusivity.")
    top, lag = peak(offset)
    out = {
        "peak_temperature": start + top,
        "peak_lag": 1000.0 * lag,
        "diffusivity": 1e6 * a,
        "peclet": drift * offset,
    }
    if v["position"] is not None:
        out["point_temperature"] = start + rise(v["position"] / 1000.0, offset)
    if v["isotherm"] is not None:
        target = v["isotherm"] - start
        if target <= 0.0:
            raise scope_error(CALC_ID, "the isotherm must be hotter than the body before.", "Check the temperatures.")
        out["isotherm_half_width"] = 1000.0 * reach_of(lambda r: peak(r)[0], target)
        tail = reach_of(lambda x: rise(-x, 0.0), target)
        out |= {"isotherm_tail": 1000.0 * tail, "time_above": tail / speed}
    if out["peak_temperature"] > 3000.0:
        ctx.warn("too_close", "The point lies so close to the source that the result has no physical meaning.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Temperature field of a moving heat source",
        version="1.0.0",
        summary=(
            "Temperature near a small source of heat that moves in a straight line over a thick body or through a "
            "thin plate, the peak temperature beside the path, and the width and length of the zone hotter than a "
            "temperature: welding, laser and flame cutting, grinding, friction."
        ),
        keywords=(
            "Rosenthal equation",
            "moving point source",
            "moving line source thin plate",
            "heat affected zone width",
            "laser heating moving spot",
            "peak temperature weld",
            "移动热源",
            "罗森塔尔公式",
            "焊接温度场",
            "热影响区宽度",
            "激光扫描温度",
            "峰值温度",
        ),
        inputs=(
            Param(
                "body",
                "Thick body heated on its surface, or thin plate heated through its whole thickness.",
                kind="choice",
                choices=("thick", "thin"),
            ),
            positive("power", "Heat that enters the body, after losses.", "W", "Q"),
            positive("speed", "Speed of the source.", "mm/s", "v"),
            positive("plate_thickness", "Thickness of the thin plate.", "mm", "d", required=False),
            positive("conductivity", "Thermal conductivity.", "W/(m*K)", "k"),
            positive("density", "Density.", "kg/m**3", "ρ"),
            positive("specific_heat", "Specific heat.", "J/(kg*K)", "c"),
            temperature("initial_temperature", "Temperature of the body before.", "t_0"),
            Param(
                "surface_loss",
                "Sum of the surface coefficients on both faces of the thin plate.",
                unit="W/(m**2*K)",
                symbol="h",
                hard_min=0.0,
                default=0.0,
                default_reason="losses are small during the passage",
            ),
            positive("offset", "Distance of the point from the path, sideways or downwards.", "mm", "r"),
            Param(
                "position",
                "Position of the point along the path, positive ahead of the source, negative behind it.",
                unit="mm",
                symbol="x",
                required=False,
            ),
            temperature(
                "isotherm",
                "Temperature whose zone is wanted, such as the melting or a transformation temperature.",
                "t_i",
                required=False,
            ),
        ),
        outputs=(
            Output("peak_temperature", "Highest temperature that the point at the offset sees.", "degC", "t_p"),
            Output("peak_lag", "Distance behind the source at which that peak occurs.", "mm", "x_p"),
            Output("point_temperature", "Temperature at the position given.", "degC", "t"),
            Output("isotherm_half_width", "Greatest distance from the path that reaches the temperature.", "mm", "r_i"),
            Output(
                "isotherm_tail",
                "Length behind the source, on the path, that is hotter than the temperature.",
                "mm",
                "x_i",
            ),
            Output("time_above", "Time a point on the path stays above it after the source has passed.", "s", "τ_i"),
            Output("diffusivity", "Thermal diffusivity.", "mm**2/s", "a"),
            Output("peclet", "Speed times offset over twice the diffusivity.", "1", "Pe"),
        ),
        formulas=(
            "a = k/(ρ·c), Pe = v·r/(2·a), R = √(x² + r²)",
            "thick: t = t_0 + Q/(2·π·k·R)·exp(−v·(x + R)/(2·a))",
            "thin: t = t_0 + Q/(2·π·k·d)·exp(−v·x/(2·a))·K_0(R·√((v/(2·a))² + h/(k·d)))",
            "t_p = max over x of t(x, r), x_p = −x at the maximum",
            "r_i: t_p(r_i) = t_i; x_i: t(−x_i, 0) = t_i, τ_i = x_i/v",
        ),
        assumptions=(
            (
                "The source is a point on a thick body, or a line through a thin plate, and has moved long enough for "
                "a steady picture."
            ),
            "Properties are constant; melting and the heat of transformation are left out.",
        ),
        limitations=(
            "Next to the source the temperature is far too high: use it outside the molten zone.",
            "Cooling times of steel welds between 800 and 500 °C are in mechanical/W-14.",
            "A plate between thin and thick lies between the two results.",
        ),
        sources=(MOVING,),
        related=(
            "mechanical/H-2101",
            "mechanical/W-14",
            "mechanical/H-1306",
        ),
        formula=_formula,
    )
)
