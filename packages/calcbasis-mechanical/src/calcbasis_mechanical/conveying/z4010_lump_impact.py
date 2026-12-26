"""mechanical/Z-4010 — impact of lumps and of the stream at a loading point."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import DROP, G, scope_error

CALC_ID = "mechanical/Z-4010"


def _formula(v, ctx):
    weight, height = v["lump_mass"] * G, v["drop_height"]
    speed = math.sqrt(2.0 * G * height)
    out = {"impact_speed": speed, "energy": weight * height}
    if v["stiffness"] is not None:
        stiff = 1000.0 * v["stiffness"]
        force = weight * (1.0 + math.sqrt(1.0 + 2.0 * height * stiff / weight))
        out["impact_force"] = force / 1000.0
        out["travel"] = 1000.0 * force / stiff
        out["impact_factor"] = force / weight
        if v["force_limit"] is not None and force > 1000.0 * v["force_limit"] * (1.0 + 1e-12):
            ctx.warn(
                "force_too_high", "The impact force is above the limit: softer idlers or less drop height are needed."
            )
    if v["force_limit"] is not None:
        limit = 1000.0 * v["force_limit"]
        if limit < 2.0 * weight * (1.0 - 1e-12):
            raise scope_error(
                CALC_ID,
                "even a lump that is set down without falling reaches twice its weight, above the limit.",
                "Raise the limit or take smaller lumps.",
            )
        if height > 0.0:
            soft = limit * max(0.0, limit - 2.0 * weight) / (2.0 * weight * height)
            if soft > 0.0:
                out["stiffness_limit"] = soft / 1000.0
                out["travel_at_limit"] = 1000.0 * limit / soft
    if v["flow"] is not None:
        out["stream_force"] = v["flow"] / 3.6 * speed
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Impact of lumps and of the stream at a loading point",
        version="1.0.0",
        summary="Energy of a falling lump, the force and travel when elastic idlers stop it, the stiffness that keeps the force within a limit, and the steady force of the falling stream.",
        keywords=(
            "impact idler",
            "lump impact",
            "impact energy",
            "loading point",
            "drop height",
            "cushion idler",
            "缓冲托辊",
            "冲击力",
            "落料高度",
            "块料冲击",
            "受料点",
        ),
        inputs=(
            Param(
                "lump_mass", "Mass of the largest lump.", unit="kg", symbol="m", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("drop_height", "Free fall onto the belt.", unit="m", symbol="h", hard_min=0.0),
            Param(
                "stiffness",
                "Stiffness of belt and idlers where the lump lands.",
                unit="kN/m",
                symbol="k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "force_limit",
                "Greatest force that the idlers may take.",
                unit="kN",
                symbol="F_lim",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow",
                "Mass flow of the whole stream.",
                unit="t/h",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("impact_speed", "Vertical speed at the belt.", "m/s", "v_z"),
            Output("energy", "Energy of the lump at the belt.", "J", "W"),
            Output("impact_force", "Greatest force.", "kN", "F"),
            Output("travel", "Greatest travel of belt and idlers.", "mm", "δ"),
            Output("impact_factor", "Greatest force over weight of the lump.", "1", "φ"),
            Output("stiffness_limit", "Greatest stiffness that keeps the force within the limit.", "kN/m", "k_max"),
            Output("travel_at_limit", "Travel at this stiffness.", "mm", "δ_lim"),
            Output("stream_force", "Steady force of the stopped stream.", "N", "F_s"),
        ),
        formulas=(
            "v_z = √(2·g·h), W = m·g·h",
            "F = m·g·(1 + √(1 + 2·h·k/(m·g))), δ = F/k",
            "k_max = F_lim·(F_lim − 2·m·g)/(2·m·g·h)",
            "F_s = Q·v_z",
        ),
        assumptions=(
            "The lump falls freely and does not bounce or break.",
            "Belt and idlers act as one straight spring without damping, so the force is on the safe side.",
        ),
        limitations=(
            "Whether a belt type survives this energy must come from the belt maker: no readable source with limits was found.",
            "The mass of the idler that is pushed down is left out.",
            "Sharp lumps cut a belt at much lower energy.",
        ),
        sources=(DROP,),
        related=(
            "mechanical/Z-4001",
            "mechanical/Z-2104",
            "mechanical/Z-4404",
        ),
        formula=_formula,
    )
)
