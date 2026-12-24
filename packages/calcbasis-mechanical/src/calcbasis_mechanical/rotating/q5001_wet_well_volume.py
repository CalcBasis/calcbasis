"""mechanical/Q-5001 — wet well volume and pump starts."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import CYCLES, one_of, scope_error

CALC_ID = "mechanical/Q-5001"


def _formula(v, ctx):
    pump, n = v["pump_flow"], v["alternating_pumps"]
    if one_of(CALC_ID, v, ("starts_per_hour", "active_volume")) == "starts_per_hour":
        volume = pump / (4.0 * v["starts_per_hour"] * n)
    else:
        volume = v["active_volume"]
    starts = pump / (4.0 * volume * n)
    out = {"volume": volume, "starts": starts, "shortest_cycle": 60.0 / starts}
    if v["plan_area"] is not None:
        out["level_difference"] = volume / v["plan_area"]
    if v["inflow"] is not None:
        if v["inflow"] >= pump:
            raise scope_error(
                CALC_ID, "the inflow is not below the flow of the pump, so the pump never stops.", "Use a larger pump."
            )
        fill, empty = 60.0 * volume / v["inflow"], 60.0 * volume / (pump - v["inflow"])
        out.update(filling_time=fill, emptying_time=empty, starts_at_inflow=60.0 / (n * (fill + empty)))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wet well volume and pump starts",
        version="1.0.0",
        summary="Volume between start and stop level that keeps a pump below its allowed starts per hour, the height of that volume, or the starts that an existing well gives, also for pumps that take turns.",
        keywords=(
            "wet well volume",
            "pump starts per hour",
            "sump sizing",
            "lift station",
            "pump cycle time",
            "集水池容积",
            "有效容积",
            "起停次数",
            "污水泵站",
            "调节池",
        ),
        inputs=(
            Param(
                "pump_flow",
                "Flow of one running pump.",
                unit="m**3/h",
                symbol="Q_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "starts_per_hour",
                "Starts per hour that motor and starter allow. Give this or the volume of an existing well.",
                unit="1/hour",
                symbol="Z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "active_volume",
                "Volume between start and stop level of an existing well.",
                unit="m**3",
                symbol="V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "alternating_pumps",
                "Equal pumps that take turns, one runs at a time.",
                symbol="n",
                required=False,
                default=1.0,
                default_reason="one pump",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "plan_area",
                "Free area of the well.",
                unit="m**2",
                symbol="A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inflow",
                "Inflow, for the cycle at that inflow.",
                unit="m**3/h",
                symbol="Q_i",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("volume", "Volume between start and stop level.", "m**3", "V_a"),
            Output("starts", "Most starts per hour of each pump, at half the pump flow.", "1/hour", "Z_m"),
            Output("shortest_cycle", "Shortest time between two starts of the same pump.", "min", "T_m"),
            Output("level_difference", "Height between start and stop level.", "m", "h_a"),
            Output("filling_time", "Filling time at the inflow.", "min", "t_1"),
            Output("emptying_time", "Running time at the inflow.", "min", "t_2"),
            Output("starts_at_inflow", "Starts per hour of each pump at the inflow.", "1/hour", "Z_i"),
        ),
        formulas=(
            "T = V_a/Q_i + V_a/(Q_p − Q_i), least at Q_i = Q_p/2",
            "V_a = Q_p/(4·Z·n) or V, Z_m = Q_p/(4·V_a·n)",
            "T_m = 60/Z_m, h_a = V_a/A",
            "t_1 = 60·V_a/Q_i, t_2 = 60·V_a/(Q_p − Q_i), Z_i = 60/[n·(t_1 + t_2)]",
        ),
        assumptions=(
            "Inflow and pump flow stay constant during a cycle.",
            "Pumps that take turns start one after the other in a fixed order.",
        ),
        limitations=(
            "When one pump fails the others start more often: size with one pump less if that must be covered.",
            "Pumps that start in steps at rising levels need more volume.",
            "The water below the stop level, for submergence and against air, comes on top; see mechanical/P-346.",
        ),
        sources=(CYCLES,),
        related=(
            "mechanical/P-346",
            "mechanical/P-341",
        ),
        formula=_formula,
    )
)
