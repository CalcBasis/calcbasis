"""mechanical/Y-2309 — force of thread rolling with flat dies."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import THREAD_ROLLING, bisect, scope_error

CALC_ID = "mechanical/Y-2309"


STEPS = 20  # steps in half a turn


def _formula(v, ctx):
    entry, last, full = v["entry_revolutions"], v["total_revolutions"], v["overtravel"]
    if last < entry:
        raise scope_error(CALC_ID, "the dies open before they have closed.", "Raise total_revolutions.")
    height, spring = v["thread_height"], v["compliance"]
    unit = v["resistance"] * v["thread_length"] * math.sqrt(v["blank_diameter"] * height / 2.0) / 1000.0
    soft = spring * unit / height
    if full > 1.0 and soft == 0.0:
        raise scope_error(CALC_ID, "dies that close beyond the full thread need a spring.", "Give compliance.")

    def width(depth):
        return 1.0 - math.sqrt(max(0.0, 1.0 - depth))

    def load(depth, before):
        return 0.5 * (width(depth) + width(before)) * math.sqrt(max(0.0, depth - before))

    def step(turn, before):
        """Depth and relative force at this turn, from the depth half a turn earlier."""
        gap = full * min(1.0, turn / entry)
        if gap <= before:
            return before, 0.0
        top = min(gap, 1.0)
        if soft * load(top, before) + top <= gap:
            return top, (gap - 1.0) / soft if gap > 1.0 else load(top, before)
        depth = bisect(lambda x: soft * load(x, before) + x - gap, before, top)
        return depth, load(depth, before)

    rows, grid = [], []
    for k in range(1, math.floor(last * 2 * STEPS + 1.0e-9) + 1):
        turn = k / (2.0 * STEPS)
        before = grid[k - 1 - STEPS] if k > STEPS else 0.0
        depth, force = step(turn, before)
        grid.append(depth)
        rows.append((force, turn, depth, before))
    for end in (entry, last):  # the closing and the relief of the dies, off the grid
        depth, turn = 0.0, end - math.floor(2.0 * end) / 2.0
        while turn <= end + 1.0e-9:
            before = depth
            if turn > 0.0:
                depth, force = step(turn, before)
            turn += 0.5
        rows.append((force, end, depth, before))
    peak = max(rows)
    force, _, depth, _ = rows[-1]
    side = max(p * math.sqrt(height * max(0.0, x - y) / (2.0 * v["blank_diameter"])) for p, _, x, y in rows)
    out = {
        "largest_force": peak[0] * unit,
        "peak_revolution": peak[1],
        "final_force": force * unit,
        "final_fill": depth,
        "side_force": side * unit,
    }
    if v["die_speed"] is not None:
        out["power"] = out["side_force"] * v["die_speed"]
    if depth < 0.98:
        ctx.warn("not_full", "The thread is not filled at the end: let the dies close further.")
    if last - entry < 1.0:
        ctx.warn("short_dwell", "The dies open less than one turn after closing; the thread may come out of round.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Force of thread rolling with flat dies",
        version="1.0.0",
        summary="Force over the revolutions of the blank when a thread is rolled between two dies, from the rise of the dies, the resistance of the metal and the spring of the machine.",
        keywords=(
            "thread rolling",
            "flat die",
            "rolling force",
            "thread rolling power",
            "搓丝",
            "滚丝",
            "滚压力",
            "搓丝板",
        ),
        inputs=(
            Param(
                "blank_diameter",
                "Diameter of the blank.",
                unit="mm",
                symbol="d_k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thread_height",
                "Height of the thread as the dies form it.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thread_length",
                "Length of the thread that is rolled.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "resistance",
                "Resistance of the metal to the thread ridges, close to its Vickers hardness after rolling, in MPa.",
                unit="MPa",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "entry_revolutions",
                "Turns of the blank over which the dies close.",
                symbol="ν_e",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
            ),
            Param(
                "overtravel",
                "Total closing of both dies over the thread height, without spring.",
                symbol="f_m",
                required=False,
                default=1.0,
                default_reason="dies close by just the thread height",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "total_revolutions",
                "Turns of the blank up to the relief of the dies.",
                symbol="ν_t",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
            ),
            Param(
                "compliance",
                "Spring of machine and blank per unit of force.",
                unit="mm/kN",
                symbol="s",
                required=False,
                default=0.0,
                default_reason="stiff machine",
                hard_min=0.0,
            ),
            Param(
                "die_speed",
                "Speed of the moving die.",
                unit="m/s",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("largest_force", "Largest force between the dies.", "kN", "P_x"),
            Output("peak_revolution", "Turn at which it acts.", "1", "ν_x"),
            Output("final_force", "Force just before the relief.", "kN", "P_e"),
            Output("final_fill", "Depth of the thread reached over the full height.", "1", "ξ_e"),
            Output("side_force", "Largest force along the die.", "kN", "T_x"),
            Output("power", "Largest power at the moving die.", "kW", "N"),
        ),
        formulas=(
            "ξ(ν) = f(ν) − s·P/h",
            "λ = 1 − √(1 − ξ)",
            "P(ν) = ½·H·L·√(d_k·h/2)·(λ(ν) + λ(ν − ½))·√(ξ(ν) − ξ(ν − ½))",
            "T = P·b/d_k, b = √(d_k·h/2·(ξ(ν) − ξ(ν − ½)))",
        ),
        assumptions=(
            "The thread is a triangle, and the metal pressed out of the groove fills the ridge beside it.",
            "Half a turn after one die the other die meets the same place.",
            "The dies close evenly over the entry.",
        ),
        limitations=(
            "This is a first approximation: at the peak the source lies about a third above its test.",
            "Bearing friction and slip are not in the power; the hardness of the metal rises while it is rolled.",
        ),
        sources=(THREAD_ROLLING,),
        related=(
            "mechanical/Y-2308",
            "mechanical/Y-2302",
            "mechanical/Y-2310",
        ),
        formula=_formula,
    )
)
