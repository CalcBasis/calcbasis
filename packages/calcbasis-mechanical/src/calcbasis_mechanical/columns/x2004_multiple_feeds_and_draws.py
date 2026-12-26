"""mechanical/X-2004 — ideal stages of a column with several feeds and side draws."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import bisect, fraction, inner_fraction, own, positive, scope_error, value_error
from ._stages import liquid, vapor

CALC_ID = "mechanical/X-2004"


SECTIONS = own(
    "Balance over the top of the column down to each section",
    "With a constant volatility the equilibrium curve is hollow downwards and the operating lines are straight, so "
    "the least reflux is met where two lines join. A side draw is a feed with a negative flow.",
)


def _sections(streams, d, top, reflux):
    """Liquid, vapour and net light component going up, for each section from the top."""
    liquid_flow, vapor_flow, net = reflux * d, (reflux + 1.0) * d, d * top
    rows = [(liquid_flow, vapor_flow, net)]
    for s in streams:
        liquid_flow += s["quality"] * s["flow"]
        vapor_flow -= (1.0 - s["quality"]) * s["flow"]
        net -= s["flow"] * s["fraction"]
        rows.append((liquid_flow, vapor_flow, net))
    return rows


def _joints(streams, rows):
    """Liquid composition at which the operating lines above and below each stream meet."""
    points = []
    for s, (flow, up, net) in zip(streams, rows, strict=False):
        # line above: up·y = flow·x + net; line of the stream: (1 − q)·y = z − q·x
        q, z = s["quality"], s["fraction"]
        below = (1.0 - q) * flow + q * up
        if below <= 0.0:
            return None
        points.append((up * z - (1.0 - q) * net) / below)
    return points


def _works(a, streams, d, top, bottom, reflux):
    rows = _sections(streams, d, top, reflux)
    if min(min(flow, up) for flow, up, _ in rows) <= 0.0:
        return False
    points = _joints(streams, rows)
    if points is None:
        return False
    return all(
        0.0 < x < 1.0 and (flow * x + net) / up < vapor(a, x) for x, (flow, up, net) in zip(points, rows, strict=False)
    )


def _formula(v, ctx):
    a, streams, top, bottom = v["relative_volatility"], v["streams"], v["top_fraction"], v["bottom_fraction"]
    if any(s["flow"] == 0.0 for s in streams) or not any(s["flow"] > 0.0 for s in streams):
        raise value_error(CALC_ID, "at least one feed is needed and no stream may be zero.", "Remove empty rows.")
    for s in streams:
        if s["flow"] < 0.0 and s["quality"] not in (0.0, 1.0):
            raise value_error(CALC_ID, "a side draw has the quality 1 (liquid) or 0 (vapour).", "Change quality.")
    if top <= bottom:
        raise value_error(CALC_ID, "the distillate must be richer than the bottoms.", "Exchange the two.")
    total = sum(s["flow"] for s in streams)
    light = sum(s["flow"] * s["fraction"] for s in streams)
    d = (light - total * bottom) / (top - bottom)
    w = total - d
    if total <= 0.0 or d <= 1e-9 * total or w <= 1e-9 * total:
        raise scope_error(CALC_ID, "the balance leaves no distillate or no bottoms.", "Check flows and compositions.")
    if not _works(a, streams, d, top, bottom, 1e6):
        raise scope_error(
            CALC_ID, "these streams cannot be fed or drawn even at a very large reflux.", "Check the side draws."
        )
    least = bisect(lambda r: 1.0 if _works(a, streams, d, top, bottom, r) else -1.0, 0.0, 1e6, 100)
    reflux = v["reflux_ratio"]
    if reflux <= least * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID, f"the reflux ratio is not above the least one of {least:.5g}.", "Raise the reflux ratio."
        )
    rows = _sections(streams, d, top, reflux)
    points = _joints(streams, rows)
    if any(upper <= lower for upper, lower in zip([top, *points], [*points, bottom], strict=True)):
        raise scope_error(
            CALC_ID,
            "the streams do not follow each other from rich to lean.",
            "List them from the top down; a side draw must fit between its neighbours.",
        )
    out, section, y, before = {}, 0, top, top
    for n in range(1, 2001):
        x = liquid(a, y)
        while section < len(points) and x < points[section]:
            section += 1
            out[f"stage_{section}"] = n
        if x <= bottom:
            out["stages"] = n - 1 + (before - bottom) / (before - x)
            break
        flow, up, net = rows[section]
        y, before = (flow * x + net) / up, x
    else:
        raise scope_error(CALC_ID, "more than 2000 stages are needed.", "Raise the reflux ratio.")
    if reflux < 1.05 * least:
        ctx.warn("near_minimum", "Less than 5 % above the least reflux: the number of stages reacts strongly.")
    return {
        "distillate": d,
        "bottoms": w,
        "minimum_reflux": least,
        "top_vapor": (reflux + 1.0) * d,
        "boilup": rows[-1][1],
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Ideal stages of a binary column with several feeds and side draws (McCabe-Thiele)",
        version="1.0.0",
        summary=(
            "Ideal stages, stage of every feed and side draw, least reflux ratio and flows of a column for two "
            "components with up to six streams that enter or leave between top and bottom."
        ),
        keywords=(
            "multiple feed distillation column",
            "side draw column stages",
            "side stream distillation",
            "McCabe-Thiele with two feeds",
            "operating line of each section",
            "q line",
            "rectifying and stripping operating line",
            "多股进料",
            "侧线采出",
            "双进料精馏塔",
            "精馏段操作线",
            "提馏段操作线",
            "q线方程",
        ),
        inputs=(
            Param(
                "relative_volatility",
                "Relative volatility of the light over the heavy component.",
                symbol="α",
                hard_min=1.01,
                hard_max=1000.0,
            ),
            Param(
                "streams",
                "Feeds and side draws from the top of the column to the bottom.",
                kind="table",
                min_rows=1,
                max_rows=6,
                fields=(
                    Param(
                        "flow",
                        "Molar flow: positive for a feed, negative for a side draw.",
                        unit="kmol/h",
                        symbol="F_i",
                    ),
                    fraction("fraction", "Mole fraction of the light component in the stream.", "z_i"),
                    Param(
                        "quality",
                        "Thermal condition: 1 for a boiling liquid, 0 for a saturated vapour, above 1 for a cold liquid.",
                        symbol="q_i",
                        default=1.0,
                        default_reason="boiling liquid",
                        hard_min=-5.0,
                        hard_max=5.0,
                    ),
                ),
            ),
            inner_fraction("top_fraction", "Mole fraction of the light component in the distillate.", "x_D"),
            inner_fraction("bottom_fraction", "Mole fraction of the light component in the bottoms.", "x_W"),
            positive("reflux_ratio", "Reflux ratio.", "1", "R", hard_max=10000.0),
        ),
        outputs=(
            Output("stages", "Ideal stages with the reboiler; the last one is counted as a part.", "1", "N_S"),
            Output("distillate", "Distillate.", "kmol/h", "D"),
            Output("bottoms", "Bottoms.", "kmol/h", "W"),
            Output("minimum_reflux", "Least reflux ratio for these streams.", "1", "R_m"),
            Output("top_vapor", "Vapour at the top.", "kmol/h", "V_1"),
            Output("boilup", "Vapour from the reboiler.", "kmol/h", "V_b"),
            Output("stage_1", "Stage of stream 1, counted from the top.", "1", "n_1"),
            Output("stage_2", "Stage of stream 2, counted from the top.", "1", "n_2"),
            Output("stage_3", "Stage of stream 3, counted from the top.", "1", "n_3"),
            Output("stage_4", "Stage of stream 4, counted from the top.", "1", "n_4"),
            Output("stage_5", "Stage of stream 5, counted from the top.", "1", "n_5"),
            Output("stage_6", "Stage of stream 6, counted from the top.", "1", "n_6"),
        ),
        formulas=(
            "D + W = ΣF_i, D·x_D + W·x_W = ΣF_i·z_i",
            "top: L_1 = R·D, V_1 = (R + 1)·D",
            "below stream i: L = L + q_i·F_i, V = V − (1 − q_i)·F_i",
            "V·y = L·x + D·x_D − ΣF_i·z_i (sum over the streams above)",
            "y = α·x/[1 + (α − 1)·x]",
            "R_m: the lines just touch the equilibrium curve where two of them meet",
        ),
        assumptions=(
            (
                "Constant molar flows between the streams, constant relative volatility, total condenser and a "
                "partial reboiler that counts as a stage."
            ),
            (
                "Every stream enters or leaves where the operating lines of its two sections meet, which needs the "
                "fewest stages."
            ),
            (
                "A side draw is a boiling liquid (quality 1) or a saturated vapour (quality 0) of the composition on "
                "its stage."
            ),
        ),
        limitations=(
            (
                "The composition of a side draw cannot be chosen freely: it must lie between those of its neighbours, "
                "otherwise the calculation refuses."
            ),
            "For one feed and no draw use mechanical/S-4012, which also has the diagram.",
            "Without a relative volatility that is about constant the count is a rough one.",
        ),
        sources=(SECTIONS,),
        related=(
            "mechanical/S-4012",
            "mechanical/X-1410",
            "mechanical/X-2001",
            "mechanical/X-2012",
            "mechanical/X-2007",
        ),
        formula=_formula,
    )
)
