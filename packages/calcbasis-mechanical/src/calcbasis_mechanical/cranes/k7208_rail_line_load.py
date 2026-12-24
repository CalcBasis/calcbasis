"""mechanical/K-7208 — crane wheel loads as load per metre of rail."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import STATICS, positive

CALC_ID = "mechanical/K-7208"


def _formula(v, ctx):
    count, load, gap = int(v["wheels"]), v["wheel_load"], v["wheel_spacing"]
    spread = v["contact_length"] / 1000.0 + 2.0 * v["spread_depth"] / 1000.0 * math.tan(math.radians(v["spread_angle"]))
    # A strip counts for a point if the point lies inside it. Strips that only touch do not add up.
    layers = 1 if spread <= gap else min(count, math.ceil(spread / gap * (1.0 - 1e-12)))
    whole = (count - 1) * gap + spread
    result = {
        "spread_length": spread,
        "layers": float(layers),
        "peak_load": layers * load / spread,
        "group_length": whole,
        "group_load": count * load / whole,
    }
    if v["group_distance"] is not None:
        result["mean_load"] = count * load / max(v["group_distance"], whole)
        if v["group_distance"] < whole:
            ctx.warn("groups_overlap", "The next wheel group stands so close that both spread into each other.")
    if v["allowed_load"] is not None:
        result["utilization"] = result["group_load"] / v["allowed_load"] * 100.0
        result["allowed_wheel_load"] = v["allowed_load"] * whole / count
        if result["utilization"] > 100.0:
            ctx.warn("too_much_load", "The wheels load the rail beam more than it allows.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Crane wheel loads as load per metre of rail or quay beam",
        version="1.0.0",
        summary="Turns the wheel loads of a crane corner into a load per metre at the depth of the beam or quay slab, with overlapping load spread, and compares it with the load that the quay allows.",
        keywords=(
            "crane wheel load per metre quay",
            "equivalent uniform load crane bogie",
            "line load crane rail beam wharf",
            "轮压 换算 每米载荷 码头",
            "起重机 轨道 等效均布载荷",
            "码头 轨道梁 允许 每米 荷载",
        ),
        inputs=(
            positive("wheel_load", "Load of one wheel.", "kN", "P"),
            Param("wheels", "Wheels of one corner.", kind="integer", symbol="n", hard_min=1, hard_max=64),
            positive("wheel_spacing", "Mean distance between the wheels.", "m", "s"),
            positive("spread_depth", "Depth from the top of the rail to the level that you check.", "mm", "h"),
            Param(
                "spread_angle",
                "Angle at which the load spreads, from the upright line.",
                unit="deg",
                symbol="α",
                default=45.0,
                default_reason="spread of 1:1",
                hard_min=0.0,
                hard_max=70.0,
            ),
            positive(
                "contact_length",
                "Length of the contact between wheel and rail.",
                "mm",
                "c",
                default=1.0,
                default_reason="almost a point",
            ),
            positive(
                "group_distance",
                "Middle of this wheel group to the next one on the same rail.",
                "m",
                "a",
                required=False,
            ),
            positive("allowed_load", "Load per metre that the quay or beam allows.", "kN/m", "q_a", required=False),
        ),
        outputs=(
            Output("group_load", "Load per metre below the whole wheel group.", "kN/m", "q"),
            Output("peak_load", "Largest load per metre where wheels overlap.", "kN/m", "q_max"),
            Output("spread_length", "Length over which one wheel spreads.", "m", "b"),
            Output("layers", "Wheels whose spread overlaps at one point.", "1", "k"),
            Output("group_length", "Loaded length of the group.", "m", "L"),
            Output("mean_load", "Load per metre, evened out up to the next group.", "kN/m", "q_m"),
            Output("utilization", "Load below the group over the allowed load.", "percent", "η"),
            Output("allowed_wheel_load", "Wheel load for full use of the allowed load.", "kN", "P_a"),
        ),
        formulas=(
            "b = c + 2·h·tan α, L = (n − 1)·s + b, q = n·P/L",
            "k = 1 if b ≤ s, otherwise k = min(n, ⌈b/s⌉), q_max = k·P/b",
            "q_m = n·P/max(a, L)",
            "η = q/q_a, P_a = q_a·L/n",
        ),
        assumptions=(
            "Every wheel carries the same load and spreads it evenly over the length b.",
            "The wheels have equal distances. Take the mean value if the bogies have gaps of different size.",
        ),
        limitations=(
            "This is a quick comparison. The moments in a rail beam need the wheel loads at their places.",
            "Quay drawings may state the load for a given wheel spacing. Compare like with like.",
            "A soft rail on a stiff bed spreads the load less, and a stiff beam on soft ground spreads it more.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-7204", "mechanical/K-6109", "mechanical/K-3306", "mechanical/K-3101"),
        formula=_formula,
    )
)
