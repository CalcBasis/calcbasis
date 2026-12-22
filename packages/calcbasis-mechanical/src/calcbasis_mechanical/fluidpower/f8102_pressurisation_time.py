"""mechanical/F-8102 — time to build up the pressure in an oil volume."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS, exactly_one
from ._dynamics import volume
from ._oil import AALTO_FLOW, oil_modulus, positive

CALC_ID = "mechanical/F-8102"


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, ("flow", "time"), "Give the flow to get the time, or the time to get the flow.")
    modulus = 10.0 * v["bulk_modulus"]
    squeezed = v["oil_volume"] * v["pressure_rise"] / modulus
    leak = v["leakage_flow"]
    if given == "flow":
        flow = v["flow"]
        if leak >= flow:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the leakage takes the whole flow and the pressure does not rise. No result is returned.",
                hint="Check the flow and the leakage.",
            )
        time = 60.0 * squeezed / (flow - leak)
    else:
        time = v["time"]
        flow = 60.0 * squeezed / time + leak
    if modulus < 20.0 * v["pressure_rise"]:
        ctx.warn(
            "soft_oil",
            "The pressure rise is more than 5 % of the bulk modulus; the small-compression model gets rough.",
        )
    return {
        "build_up_time": time,
        "required_flow": flow,
        "compression_volume": squeezed,
        "pressure_rate": v["pressure_rise"] / time,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pressure build-up time of an oil volume",
        version="1.0.0",
        summary=(
            "Time a pump or valve flow needs to raise the pressure in a closed oil volume, t = V·Δp/(K·(Q − Q_l)), or "
            "the flow for a wanted time. It shows the delay of long lines, hoses and large press cylinders before "
            "the force is there."
        ),
        keywords=(
            "pressure build-up",
            "pressure rise time",
            "pressurisation",
            "compression of oil",
            "press cylinder",
            "response delay",
            "dp/dt",
            "建压时间",
            "升压时间",
            "压力建立",
            "油液压缩",
            "压力机",
        ),
        inputs=(
            volume("oil_volume", "Oil volume under pressure: cylinder side, lines and hoses.", "V"),
            oil_modulus(
                "Effective bulk modulus of the oil with air and container, see mechanical/F-1204 and mechanical/F-1205."
            ),
            positive("pressure_rise", "Rise of the pressure.", "bar", "Δp"),
            positive("flow", "Flow into the volume.", "L/min", "Q", required=False),
            positive("time", "Time wanted for the pressure rise.", "s", "t_w", required=False),
            Param(
                "leakage_flow",
                "Leakage out of the volume while the pressure rises.",
                unit="L/min",
                symbol="Q_l",
                required=False,
                default=0.0,
                default_reason="tight volume",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("build_up_time", "Time until the pressure is there.", "s", "t"),
            Output("required_flow", "Flow into the volume.", "L/min", "Q"),
            Output("compression_volume", "Oil that has to be pushed in.", "L", "ΔV"),
            Output("pressure_rate", "Rise of the pressure per second.", "bar/s", "r_p"),
        ),
        formulas=(
            "ΔV = V·Δp/K",
            "t = ΔV/(Q − Q_l)",
            "Q = ΔV/t_w + Q_l",
            "r_p = Δp/t",
        ),
        assumptions=("The piston does not move and the flow stays constant while the pressure rises.",),
        limitations=(
            "Free air makes the oil much softer at low pressure; with a constant bulk modulus the start is too fast.",
            "The opening time of valves and the response of the pump come on top.",
        ),
        sources=(MECHANICS, AALTO_FLOW),
        related=("mechanical/F-1203", "mechanical/F-1204", "mechanical/F-8101"),
        formula=_formula,
    )
)
