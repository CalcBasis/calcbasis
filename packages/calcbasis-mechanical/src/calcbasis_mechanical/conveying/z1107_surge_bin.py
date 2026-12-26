"""mechanical/Z-1107 — surge bin between two conveying lines."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BUFFER

CALC_ID = "mechanical/Z-1107"


def _formula(v, ctx):
    first, second = v["inflow"], v["outflow"]
    stock = second * v["upstream_stop"] / 60.0
    free = first * v["downstream_stop"] / 60.0
    if stock + free <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: no stop is to be covered.", hint="Give at least one stop.")
    dense = v["bulk_density"] / 1000.0
    out = {
        "stock_volume": stock / dense,
        "free_volume": free / dense,
        "gross_volume": (stock + free) / dense / v["live_share"],
        "stock_mass": stock,
        "target_level": stock / (stock + free),
    }
    for name, top, base, amount in (
        ("refill_time", v["highest_inflow"], second, stock),
        ("drain_time", v["highest_outflow"], first, free),
    ):
        if top is None or amount <= 0.0:
            continue
        if top <= base * (1.0 + 1e-12):
            ctx.warn("no_recovery", "One line has no spare capacity: the bin does not get back to its level.")
        else:
            out[name] = 60.0 * amount / (top - base)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Surge bin between two conveying lines",
        version="1.0.0",
        summary="Volume of a buffer bin that lets the downstream line run on while the upstream one stands still, and the reverse, with the level to hold and the time to get back to it.",
        keywords=(
            "surge bin",
            "buffer bin",
            "surge capacity",
            "downtime cover",
            "bin volume",
            "缓冲仓",
            "中间仓",
            "缓冲容积",
            "停机时间",
            "料位",
        ),
        inputs=(
            Param(
                "inflow",
                "Flow into the bin when the upstream line runs.",
                unit="t/h",
                symbol="Q_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outflow",
                "Flow out of the bin when the downstream line runs.",
                unit="t/h",
                symbol="Q_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("upstream_stop", "Stop of the upstream line to be covered.", unit="min", symbol="t_1", hard_min=0.0),
            Param(
                "downstream_stop", "Stop of the downstream line to be covered.", unit="min", symbol="t_2", hard_min=0.0
            ),
            Param(
                "bulk_density",
                "Bulk density of the material in the bin.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "live_share",
                "Share of the bin volume that flows out and can be filled, after dead corners and the free cone on top.",
                symbol="φ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "highest_inflow",
                "Greatest flow of the upstream line, to refill the bin.",
                unit="t/h",
                symbol="Q_1max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "highest_outflow",
                "Greatest flow of the downstream line, to empty the bin.",
                unit="t/h",
                symbol="Q_2max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("stock_volume", "Live volume to be held in stock.", "m**3", "V_1"),
            Output("free_volume", "Volume to be kept free.", "m**3", "V_2"),
            Output("gross_volume", "Total volume of the bin.", "m**3", "V"),
            Output("stock_mass", "Mass to be held in stock.", "t", "m_1"),
            Output("target_level", "Share of the live volume to be kept filled.", "1", "z"),
            Output("refill_time", "Time to rebuild the stock after an upstream stop.", "min", "t_r"),
            Output("drain_time", "Time to win back the free volume after a downstream stop.", "min", "t_d"),
        ),
        formulas=(
            "V_1 = Q_2·t_1/ρ, V_2 = Q_1·t_2/ρ",
            "V = (V_1 + V_2)/φ, z = V_1/(V_1 + V_2)",
            "t_r = Q_2·t_1/(Q_1max − Q_2), t_d = Q_1·t_2/(Q_2max − Q_1)",
        ),
        assumptions=(
            "Both lines run at the given steady flows, and only one of them stops at a time.",
            "The bin is at its target level when a stop begins.",
        ),
        limitations=(
            "A second stop before the bin is back at its level is not covered.",
            "Run down time of the conveyors comes on top.",
        ),
        sources=(BUFFER,),
        related=(
            "mechanical/Z-1106",
            "mechanical/Z-3104",
            "mechanical/Z-9003",
        ),
        formula=_formula,
    )
)
