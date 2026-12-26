"""mechanical/Z-4404 — speed and depth of material on a straight chute."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import CHUTE, G, scope_error

CALC_ID = "mechanical/Z-4404"


def _formula(v, ctx):
    slope, width, start = math.radians(v["slope"]), v["width"] / 1000.0, v["start_speed"]
    flow = v["flow"] / 3.6
    stream = flow / (v["bulk_density"] * width)  # depth times speed, m²/s
    pull = G * (math.sin(slope) - v["wall_friction"] * math.cos(slope))
    side = G * v["wall_friction"] * math.cos(slope) * v["pressure_ratio"] * stream / width
    first = pull - side / start
    if side == 0.0:
        square = start**2 + 2.0 * pull * v["length"]
        if square <= 0.0:
            raise scope_error(CALC_ID, "the material stops on the chute.", "Make it steeper or smoother.")
        end = math.sqrt(square)
        time = 2.0 * v["length"] / (start + end)
    else:
        if first <= 0.0 and pull <= side / start:
            # the slower the stream, the deeper and the more it rubs: it can only stop
            raise scope_error(CALC_ID, "the material slows down and blocks the chute.", "Make it steeper or wider.")
        steps, time, end = 2000, 0.0, start
        ds = v["length"] / steps

        def rate(u: float) -> float:
            return (pull - side / u) / u

        for _ in range(steps):
            k1 = rate(end)
            k2 = rate(end + ds * k1 / 2.0)
            k3 = rate(end + ds * k2 / 2.0)
            k4 = rate(end + ds * k3)
            new = end + ds * (k1 + 2.0 * k2 + 2.0 * k3 + k4) / 6.0
            time += ds / 6.0 * (1.0 / end + 8.0 / (end + new) + 1.0 / new)
            end = new
    out = {
        "end_speed": end,
        "start_depth": 1000.0 * stream / start,
        "end_depth": 1000.0 * stream / end,
        "time": time,
        "start_acceleration": first,
        "wear_power": flow * (G * v["length"] * math.sin(slope) - (end**2 - start**2) / 2.0),
        "material_on_chute": flow * time,
    }
    if first < 0.0:
        ctx.warn(
            "slows_down", "The material slows down on this chute: it gets deeper and may block when conditions change."
        )
    if out["start_depth"] > v["width"]:
        ctx.warn("deep_stream", "The stream is deeper than wide: this relation for a thin layer is too simple for it.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Speed and depth of material on a straight chute",
        version="1.0.0",
        summary="Speed, depth and time of bulk material that slides down a straight open chute, with friction on the bottom and on the side walls.",
        keywords=(
            "chute flow",
            "material velocity in a chute",
            "stream thickness",
            "transfer chute",
            "sliding speed",
            "溜槽",
            "料流速度",
            "料层厚度",
            "溜管",
            "转载点",
        ),
        inputs=(
            Param("flow", "Mass flow.", unit="t/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param("bulk_density", "Bulk density.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True),
            Param("width", "Width of the chute.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("length", "Length along the slope.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "slope",
                "Slope of the chute.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            Param(
                "wall_friction",
                "Friction factor between material and chute, the tangent of the wall friction angle.",
                symbol="μ",
                hard_min=0.0,
                hard_max=2.0,
            ),
            Param(
                "start_speed",
                "Speed along the chute at its upper end.",
                unit="m/s",
                symbol="v_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pressure_ratio",
                "Side pressure over pressure on the bottom, for the friction on the side walls.",
                symbol="K",
                required=False,
                default=0.0,
                default_reason="side walls not counted",
                hard_min=0.0,
                hard_max=1.5,
            ),
        ),
        outputs=(
            Output("end_speed", "Speed at the lower end.", "m/s", "v_e"),
            Output("start_depth", "Depth of the stream at the upper end.", "mm", "h_0"),
            Output("end_depth", "Depth at the lower end.", "mm", "h_e"),
            Output("time", "Time on the chute.", "s", "t"),
            Output("start_acceleration", "Acceleration at the upper end.", "m/s**2", "a_0"),
            Output("wear_power", "Power lost by friction on the chute.", "W", "P_f"),
            Output("material_on_chute", "Material on the chute.", "kg", "M"),
        ),
        formulas=(
            "h = Q/(ρ·b·v)",
            "v·dv/ds = g·(sin θ − μ·cos θ·(1 + K·h/b))",
            "M = Q·t, P_f = Q·(g·L·sin θ − (v_e² − v_0²)/2)",
        ),
        assumptions=(
            "The material slides as one layer and keeps its bulk density.",
            "The speed is the same over the depth.",
        ),
        limitations=(
            "Spreading, bouncing lumps and curved chutes are not covered.",
            "The start speed is the part along the chute that is left after the impact, not the full speed of the falling stream.",
            "Wall friction changes with moisture, pressure and wear: measure it.",
        ),
        sources=(CHUTE,),
        related=(
            "mechanical/Z-4406",
            "mechanical/Z-4408",
            "mechanical/Z-4401",
        ),
        formula=_formula,
    )
)
