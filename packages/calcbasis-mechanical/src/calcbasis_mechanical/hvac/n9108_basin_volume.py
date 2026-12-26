"""mechanical/N-9108 — volume of a cooling tower basin."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own

CALC_ID = "mechanical/N-9108"


def _formula(v, ctx):
    area = v["basin_area"]
    drain = v["riser_volume"] + v["fill_holdup"]
    flow = v["tower_flow"]
    retention = flow * v["retention_time"] / 60.0
    working = area * v["operating_depth"]
    out = {
        "drain_volume": drain,
        "retention_volume": retention,
        "working_volume": working,
        "required_volume": area * (v["operating_depth"] + v["freeboard"]) + drain,
        "required_depth": v["operating_depth"] + v["freeboard"] + drain / area,
        "rise": drain / area,
        "drain_share": drain / (flow / 60.0),
    }
    if working < retention:
        ctx.warn(
            "basin_too_shallow",
            "The water the basin keeps while the plant runs is less than the pump has to draw on, so the pump "
            "may take air before the water comes round again.",
        )
    system = v["system_volume"]
    if system is not None:
        total = working + drain + system
        out["total_volume"] = total
        out["turnover"] = 60.0 * total / flow
        if out["turnover"] < 3.0:
            ctx.warn(
                "fast_turnover",
                "The pumps move the whole water of the system in less than three minutes, which is quick for the "
                "chemicals to mix and for the control to follow.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cooling tower basin: the volume it needs so the pump is not starved when the plant stops",
        version="1.0.0",
        summary=(
            "Volume a cooling tower basin needs: the water that drains back into it from the pipes above its "
            "water line and from the fill and the distribution of the tower when the pumps stop, the water that "
            "is on its way through the system while they run, and the water that is held back for the pump to "
            "draw on, which together set how deep the basin has to be and how much water the system holds."
        ),
        keywords=(
            "cooling tower basin",
            "drain down volume",
            "pump starvation",
            "system water volume",
            "make up and overflow",
            "冷却塔集水盘",
            "停泵回水量",
            "集水盘容积",
            "系统水容量",
            "防抽空",
        ),
        inputs=(
            Param(
                "tower_flow",
                "Water the pumps circulate.",
                unit="m**3/h",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e5,
            ),
            Param(
                "basin_area",
                "Water area of the basin.",
                unit="m**2",
                symbol="A_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "riser_volume",
                "Water in the pipes that lie above the water line of the basin and drain back into it when the pumps stop.",
                unit="m**3",
                symbol="V_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
            ),
            Param(
                "fill_holdup",
                "Water that hangs in the fill and in the distribution of the tower while it runs and drains back when it stops. About 0.01 to 0.03 m³ for every m³/h of water over a film fill.",
                unit="m**3",
                symbol="V_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
            ),
            Param(
                "operating_depth",
                "Depth of water the basin keeps while the plant runs, from the strainer to the working level.",
                unit="m",
                symbol="h_o",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
                default=0.25,
                default_reason="a usual packaged tower",
            ),
            Param(
                "retention_time",
                "How long the pump can draw on the basin alone, which sets the water that is held back for it.",
                unit="min",
                symbol="θ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=30.0,
                default=1.0,
                default_reason="the minute that is usually asked for",
            ),
            Param(
                "freeboard",
                "Height kept above the highest water level, to the overflow.",
                unit="m",
                symbol="h_f",
                hard_min=0.0,
                hard_max=1.0,
                default=0.1,
                default_reason="a usual freeboard",
            ),
            Param(
                "system_volume",
                "Water the rest of the system holds, in the chillers, the pipes below the water line and the plant. Leave it out not to report the system in all.",
                unit="m**3",
                symbol="V_s",
                hard_min=0.0,
                hard_max=1e4,
                required=False,
            ),
        ),
        outputs=(
            Output("drain_volume", "Water that drains back into the basin when the pumps stop.", "m**3", "V_d"),
            Output("retention_volume", "Water held back for the pump to draw on.", "m**3", "V_p"),
            Output("working_volume", "Water the basin holds while the plant runs.", "m**3", "V_o"),
            Output(
                "required_volume", "Volume the basin has to have, with the drain back and the freeboard.", "m**3", "V_b"
            ),
            Output("required_depth", "Depth the basin has to have, from the strainer to the overflow.", "m", "h_b"),
            Output("rise", "How far the water rises in the basin when the pumps stop.", "m", "Δh"),
            Output("total_volume", "Water the whole system holds while it runs.", "m**3", "V_t"),
            Output("turnover", "How long the pumps take to move the water of the whole system once.", "min", "θ_t"),
            Output(
                "drain_share", "Water that drains back, as a share of the water the pumps move in a minute.", "1", "x_d"
            ),
        ),
        formulas=(
            "V_d = V_r + V_f, V_p = Q·θ/60",
            "V_o = A_b·h_o, V_b = A_b·(h_o + h_f) + V_d",
            "Δh = V_d/A_b",
            "V_t = V_o + V_d + V_s",
        ),
        assumptions=(
            "The basin has straight sides, so its volume goes with its depth.",
            (
                "Everything above the water line of the basin drains into it; nothing is trapped in a loop or held by "
                "a check valve."
            ),
            "The pumps stop together, and the water drains back faster than the basin can be let down.",
            "The water the pump draws on is the water above the strainer.",
        ),
        limitations=(
            (
                "The water that hangs in the fill depends on what fill it is and how fast the water runs over it. The "
                "figure per m³/h is a guide; the maker of the tower gives a better one."
            ),
            (
                "A basin that is too small overflows when the pumps stop and goes short when they start, which is the "
                "usual reason a system loses water and draws air."
            ),
            (
                "Where the basin cannot be made large enough, a tank below the tower or a basin shared between towers "
                "is used instead, and then the water that drains back goes there."
            ),
            (
                "The water of the system matters for the chemicals that are dosed into it as well; use "
                "mechanical/N-9105 for the time they stay in the system."
            ),
        ),
        sources=(
            own(
                "Volume of a cooling tower basin",
                "What drains back when the pumps stop has to fit between the working level and the overflow, and what the pump draws on before the water comes round has to be kept above the strainer.",
            ),
        ),
        related=(
            "mechanical/N-9101",
            "mechanical/N-9103",
            "mechanical/N-9105",
            "mechanical/N-9006",
        ),
        formula=_formula,
    )
)
