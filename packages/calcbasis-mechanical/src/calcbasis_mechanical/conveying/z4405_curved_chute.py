"""mechanical/Z-4405 — stream speed and thickness in a curved chute."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CURVED_CHUTE, G, scope_error

CALC_ID = "mechanical/Z-4405"


STEPS = 2000


def _formula(v, ctx):
    radius, mu, side, grow = v["radius"], v["friction"], v["side_factor"], v["speed_factor"]
    start, end = math.radians(v["entry_angle"]), math.radians(v["exit_angle"])
    if end <= start:
        raise CalcError("invalid_value", f"{CALC_ID}: the exit must lie behind the entry.", hint="Check both angles.")
    first, thick, width = v["entry_speed"], v["entry_thickness"], v["chute_width"]
    stream = first * thick

    def rate(angle, square):  # d(v²)/dθ
        speed = math.sqrt(square)
        rub = mu * (1.0 + side * stream / speed / width * (1.0 + grow * square))
        press = G * math.sin(angle) + square / radius
        return 2.0 * radius * (G * math.cos(angle) - rub * press - v["drag"] * speed)

    step = (end - start) / STEPS
    square = best = least = first**2
    best_angle = start
    for k in range(STEPS):
        angle = start + k * step
        slopes = []
        for part, weight in ((0.0, 0.0), (0.5, 0.5), (0.5, 0.5), (1.0, 1.0)):
            at = square + (weight * step * slopes[-1] if slopes else 0.0)
            if at <= 1e-4 * first**2:
                raise scope_error(CALC_ID, "the stream comes to rest and blocks the chute.", "Steepen the exit.")
            slopes.append(rate(angle + part * step, at))
        square += step * (slopes[0] + 2.0 * slopes[1] + 2.0 * slopes[2] + slopes[3]) / 6.0
        if square <= 1e-4 * first**2:
            raise scope_error(CALC_ID, "the stream comes to rest and blocks the chute.", "Steepen the exit.")
        least = min(least, square)
        if square > best:
            best, best_angle = square, angle + step

    def steady(angle):
        return (
            2.0
            * G
            * radius
            * ((1.0 - 2.0 * mu**2) * math.sin(angle) + 3.0 * mu * math.cos(angle))
            / (1.0 + 4.0 * mu**2)
        )

    simple = steady(end) + math.exp(-2.0 * mu * (end - start)) * (first**2 - steady(start))
    speed = math.sqrt(square)
    out = {
        "exit_speed": speed,
        "exit_thickness": stream / speed,
        "greatest_speed": math.sqrt(best),
        "greatest_speed_angle": math.degrees(best_angle),
        "greatest_thickness": stream / math.sqrt(least),
        "level_speed": speed * math.sin(end),
        "drop_speed": speed * math.cos(end),
        "simple_speed": math.sqrt(max(0.0, simple)),
    }
    if v["bulk_density"] is not None:
        out["mass_flow"] = 3.6 * v["bulk_density"] * width * stream
        out["exit_pressure"] = (
            v["bulk_density"] * out["exit_thickness"] * (G * math.sin(end) + square / radius) / 1000.0
        )
    if least < first**2 * (1.0 - 1e-9):
        ctx.warn("stream_slows", "Part of the way the stream is slower and thicker than at entry: it may choke there.")
    if thick > width:
        ctx.warn("deep_stream", "The stream is thicker than wide: the side friction is only a rough guess then.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stream speed and thickness in a curved chute",
        version="1.0.0",
        summary="Speed and thickness of a bulk stream along a circular chute of rectangular section, with wall friction and side friction, its exit speed along and across the belt, and the pressure on the liner.",
        keywords=(
            "curved chute",
            "spoon",
            "hood and spoon",
            "transfer chute",
            "stream thickness",
            "liner pressure",
            "弧形溜槽",
            "曲线溜槽",
            "勺形溜槽",
            "转载溜槽",
            "料流速度",
            "料层厚度",
        ),
        inputs=(
            Param("radius", "Radius of the chute bottom.", unit="m", symbol="R", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "entry_angle",
                "Direction of the stream at entry, from the vertical.",
                unit="deg",
                symbol="θ_0",
                required=False,
                default=0.0,
                default_reason="enters straight down",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "exit_angle",
                "Direction at the exit, from the vertical; 90 degrees is level.",
                unit="deg",
                symbol="θ_e",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            Param(
                "entry_speed",
                "Speed of the stream at entry, along the chute.",
                unit="m/s",
                symbol="v_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "entry_thickness",
                "Thickness of the stream at entry.",
                unit="m",
                symbol="H_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("chute_width", "Width of the chute.", unit="m", symbol="B", hard_min=0.0, hard_min_exclusive=True),
            Param("friction", "Friction factor on the bottom and the sides.", symbol="μ", hard_min=0.0, hard_max=2.0),
            Param(
                "side_factor",
                "Side pressure factor of the stream at rest.",
                symbol="k_E0",
                required=False,
                default=0.0,
                default_reason="friction on the bottom only",
                hard_min=0.0,
                hard_max=2.0,
            ),
            Param(
                "speed_factor",
                "Growth of the side pressure with the speed squared, in s²/m².",
                symbol="C",
                required=False,
                default=0.0,
                default_reason="left out",
                hard_min=0.0,
                hard_max=2.0,
            ),
            Param(
                "drag",
                "Viscous drag factor.",
                unit="1/s",
                symbol="β_v",
                required=False,
                default=0.0,
                default_reason="left out",
                hard_min=0.0,
                hard_max=10.0,
            ),
            Param(
                "bulk_density",
                "Bulk density of the stream.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("exit_speed", "Speed at the exit.", "m/s", "v_e"),
            Output("exit_thickness", "Thickness at the exit.", "m", "H_e"),
            Output("greatest_speed", "Greatest speed on the way.", "m/s", "v_max"),
            Output(
                "greatest_speed_angle", "Direction of the stream where it is fastest, from the vertical.", "deg", "θ_m"
            ),
            Output("greatest_thickness", "Greatest thickness on the way.", "m", "H_max"),
            Output("level_speed", "Level part of the exit speed, to be compared with the belt.", "m/s", "v_x"),
            Output("drop_speed", "Vertical part of the exit speed, which strikes the belt.", "m/s", "v_z"),
            Output("simple_speed", "Exit speed with friction on the bottom only and no drag.", "m/s", "v_s"),
            Output("mass_flow", "Mass flow.", "t/h", "Q"),
            Output("exit_pressure", "Pressure on the bottom at the exit.", "kPa", "p_e"),
        ),
        formulas=(
            "dv/dθ = R/v·[g·cos θ − μ_E·(g·sin θ + v²/R)] − β_v·R",
            "μ_E = μ·[1 + k_E0·(H/B)·(1 + C·v²)], v·H = v_0·H_0",
            "v_s² = K(θ_e) + exp(−2·μ·(θ_e − θ_0))·(v_0² − K(θ_0))",
            "K(θ) = 2·g·R·((1 − 2·μ²)·sin θ + 3·μ·cos θ)/(1 + 4·μ²)",
            "p_e = ρ·H_e·(g·sin θ_e + v_e²/R)/1000",
        ),
        assumptions=(
            "The stream fills the width, has a flat surface and one speed over its section.",
            "It touches the chute from the entry on, without impact. Its density stays the same.",
        ),
        limitations=(
            "Where a falling stream strikes the chute it loses speed first: take the speed after that as the entry speed.",
            "Values for side pressure and drag come from tests with the material. The paper gives them for a few grains only.",
        ),
        sources=(CURVED_CHUTE,),
        related=(
            "mechanical/Z-4404",
            "mechanical/Z-4401",
            "mechanical/Z-4411",
            "mechanical/Z-4408",
        ),
        formula=_formula,
    )
)
