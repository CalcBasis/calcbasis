"""mechanical/U-7010 — liquid circulation in an airlift reactor."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bubbles import GRAVITY
from ._common import bisect, missing, nonnegative, own, positive, scope_error

CALC_ID = "mechanical/U-7010"


def _formula(v, ctx):
    down, ratio = v["downcomer_holdup"], v["riser_area"] / v["downcomer_area"]
    drift = [v[n] for n in ("gas_velocity", "drift_factor", "drift_velocity")]
    given = v["riser_holdup"]
    if given is None and any(x is None for x in drift):
        raise missing(
            CALC_ID,
            "the holdup of the riser is missing.",
            "Give riser_holdup, or gas_velocity, drift_factor and drift_velocity.",
        )
    if given is not None and any(x is not None for x in drift):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: give riser_holdup or the drift values, not both.", hint="Remove one."
        )

    def holdup(u: float) -> float:
        return given if given is not None else drift[0] / (drift[1] * (drift[0] + u) + drift[2])

    def loss(u: float, e: float) -> float:
        up, back = u / (1.0 - e), u * ratio / (1.0 - down)
        return (v["loss_riser"] * up**2 + v["loss_downcomer"] * back**2) / (2.0 * GRAVITY)

    start = holdup(0.0)
    if start > 0.7:
        raise scope_error(CALC_ID, "the gas share of the riser is above 0.7.", "Check the drift values.")
    if start <= down:
        raise scope_error(CALC_ID, "no more gas in the riser than in the downcomer.", "Check the holdups.")
    top = 1.0
    while loss(top, holdup(top)) < v["height"] * (holdup(top) - down):
        top *= 2.0
    u = bisect(lambda x: loss(x, holdup(x)) - v["height"] * (holdup(x) - down), 0.0, top)
    e = holdup(u)
    return {
        "riser_velocity": u,
        "downcomer_velocity": u * ratio,
        "circulation": 3600.0 * u * v["riser_area"],
        "circulation_time": v["height"] * ((1.0 - e) + (1.0 - down) / ratio) / u,
        "holdup_riser": e,
        "driving_height": v["height"] * (e - down),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Airlift reactor: velocity of the circulating liquid",
        version="1.0.0",
        summary=(
            "Liquid velocity in the riser and the downcomer of an airlift reactor with an inner tube or an outer "
            "loop, from the difference of the gas holdups and the loss coefficients, with the circulation time."
        ),
        keywords=(
            "airlift reactor",
            "loop reactor circulation",
            "riser downcomer velocity",
            "gas holdup difference",
            "internal loop",
            "external loop",
            "draft tube bubble column",
            "气升式反应器",
            "环流反应器",
            "液体循环速度",
            "导流筒",
            "上升管",
            "下降管",
            "循环时间",
        ),
        inputs=(
            positive("riser_area", "Cross-section of the riser.", "m**2", "A_r"),
            positive("downcomer_area", "Cross-section of the downcomer.", "m**2", "A_d"),
            positive("height", "Height of the aerated riser and of the downcomer.", "m", "H"),
            nonnegative(
                "loss_riser",
                "Loss coefficient of the turn at the top with the friction in the riser, for the velocity in the riser.",
                "1",
                "ζ_r",
                required=False,
                default=0.0,
                default_reason="open top",
            ),
            positive(
                "loss_downcomer",
                "Loss coefficient of the turn at the bottom with the friction in the downcomer, for the velocity in the downcomer.",
                "1",
                "ζ_d",
            ),
            Param(
                "riser_holdup",
                "Gas share in the riser. Give this, or gas velocity with both drift values.",
                unit="1",
                symbol="ε_r",
                hard_min=0.0,
                hard_max=0.7,
                required=False,
            ),
            Param(
                "downcomer_holdup",
                "Gas share in the downcomer.",
                unit="1",
                symbol="ε_d",
                hard_min=0.0,
                hard_max=0.7,
                required=False,
                default=0.0,
                default_reason="gas leaves at the top",
            ),
            positive("gas_velocity", "Superficial gas velocity in the riser.", "m/s", "u_G", required=False),
            Param(
                "drift_factor",
                "Distribution factor of the drift flux relation, from tests.",
                unit="1",
                symbol="C_0",
                hard_min=0.8,
                hard_max=3.0,
                required=False,
            ),
            positive(
                "drift_velocity",
                "Rise velocity of the bubbles in the drift flux relation, from tests.",
                "m/s",
                "u_b",
                required=False,
            ),
        ),
        outputs=(
            Output("riser_velocity", "Superficial liquid velocity in the riser.", "m/s", "u_Lr"),
            Output("downcomer_velocity", "Superficial liquid velocity in the downcomer.", "m/s", "u_Ld"),
            Output("circulation", "Liquid flow that circulates.", "m**3/h", "q_L"),
            Output("circulation_time", "Time for one turn.", "s", "θ_c"),
            Output("holdup_riser", "Gas share in the riser.", "1", "ε_R"),
            Output("driving_height", "Driving liquid column.", "m", "h_L"),
        ),
        formulas=(
            "h_L = H·(ε_r − ε_d) = (1/(2·g))·{ζ_r·[u_Lr/(1 − ε_r)]² + ζ_d·[u_Ld/(1 − ε_d)]²}",
            "u_Ld = u_Lr·A_r/A_d, ε_r = u_G/[C_0·(u_G + u_Lr) + u_b]",
            "θ_c = H·(1 − ε_r)/u_Lr + H·(1 − ε_d)/u_Ld",
        ),
        assumptions=(
            "Steady circulation. The density of the gas is neglected and the holdup is the same over the height.",
            "All losses are proportional to the square of the velocity.",
        ),
        limitations=(
            (
                "The loss coefficients carry the result: take them from tests on a similar vessel. The turn at the "
                "bottom usually decides."
            ),
            "A fast downcomer drags gas along; its holdup then rises and slows the circulation.",
            "The turns at top and bottom are not part of the circulation time.",
        ),
        sources=(
            own(
                "Balance of the circulation",
                "The lighter column in the riser drives the flow against the losses; no empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/U-7001",
            "mechanical/U-7004",
            "mechanical/Q-4204",
        ),
        formula=_formula,
    )
)
