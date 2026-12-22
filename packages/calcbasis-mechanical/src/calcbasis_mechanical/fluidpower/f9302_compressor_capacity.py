"""mechanical/F-9302 — compressor capacity from the air consumers."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS
from ._oil import positive

CALC_ID = "mechanical/F-9302"


def _formula(v, ctx):
    rows = v["consumers"]
    mean = sum(r["count"] * r["flow"] * r["use_share"] for r in rows)
    if mean <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: no consumer uses air. No result is returned.",
            hint="Give the flow and the use share of at least one consumer.",
        )
    delivered = mean / (1.0 - v["leakage_share"])
    needed = delivered * (1.0 + v["growth_reserve"])
    out = {
        "required_capacity": needed / 1000.0,
        "mean_demand": mean / 1000.0,
        "leakage_flow": (delivered - mean) / 1000.0,
        "connected_flow": sum(r["count"] * r["flow"] for r in rows) / 1000.0,
    }
    if v["chosen_capacity"] is not None:
        out["load_share"] = delivered / 1000.0 / v["chosen_capacity"]
        if out["load_share"] > 1.0:
            ctx.warn(
                "compressor_too_small",
                f"The chosen compressor delivers less than the {delivered / 1000.0:.2f} m³/min used on average.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Compressor capacity from a list of air consumers",
        version="1.0.0",
        summary=(
            "Free air a compressor has to deliver for a list of machines and tools with their number, flow and share "
            "of use, with leakage and a reserve for growth, and how much of the time a chosen compressor would run "
            "loaded."
        ),
        keywords=(
            "compressor size",
            "compressor capacity",
            "free air delivery",
            "air demand",
            "use factor",
            "compressed air consumption",
            "load share",
            "空压机选型",
            "排气量",
            "总耗气量",
            "同时使用系数",
            "用气量",
        ),
        inputs=(
            Param(
                "consumers",
                "Machines and tools that use air, one row for each kind.",
                kind="table",
                fields=(
                    Param(
                        "count",
                        "Number of equal consumers.",
                        symbol="z_i",
                        hard_min=1.0,
                        whole=True,
                    ),
                    Param(
                        "flow",
                        "Free air one of them uses while it works.",
                        unit="L/min",
                        symbol="q_i",
                        hard_min=0.0,
                    ),
                    Param(
                        "use_share",
                        "Share of the time in which it works, 0 to 1.",
                        symbol="u_i",
                        hard_min=0.0,
                        hard_max=1.0,
                    ),
                ),
                min_rows=1,
                max_rows=40,
            ),
            Param(
                "leakage_share",
                "Share of the delivered air that leaks away, measured or estimated; see mechanical/F-9204.",
                symbol="x_l",
                hard_min=0.0,
                hard_max=0.9,
                soft_max=0.4,
                range_reason="a network that loses more than this should be repaired first",
            ),
            Param(
                "growth_reserve",
                "Reserve for later machines, as a share.",
                symbol="x_g",
                required=False,
                default=0.0,
                default_reason="no reserve asked for",
                hard_min=0.0,
                hard_max=2.0,
            ),
            positive(
                "chosen_capacity",
                "Free air delivery of the compressor you choose, at your pressure.",
                "m**3/min",
                "Q_c",
                required=False,
            ),
        ),
        outputs=(
            Output("required_capacity", "Free air delivery needed, with the reserve.", "m**3/min", "Q_K"),
            Output("mean_demand", "Mean use of the consumers.", "m**3/min", "Q_m"),
            Output("leakage_flow", "Flow lost through leaks.", "m**3/min", "Q_l"),
            Output("connected_flow", "Use if everything worked at once.", "m**3/min", "Q_a"),
            Output("load_share", "Mean load of the chosen compressor.", "1", "x_L"),
        ),
        formulas=(
            "Q_a = Σz_i·q_i",
            "Q_m = Σz_i·q_i·u_i",
            "Q_l = Q_m·x_l/(1 − x_l)",
            "Q_K = (Q_m + Q_l)·(1 + x_g)",
            "x_L = (Q_m + Q_l)/Q_c",
        ),
        assumptions=("All flows are free air at the same reference state; the uses are spread evenly in time.",),
        limitations=(
            "Peaks above the mean have to come from the receiver, mechanical/F-9303.",
            "A dryer that regenerates with compressed air uses more; add it as a consumer.",
            "Hot or thin intake air lowers the delivery of the compressor.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/F-9303", "mechanical/F-9204", "mechanical/F-9103"),
        formula=_formula,
    )
)
