"""mechanical/F-1003 — hydraulic power from pressure and flow, solved for any of the three."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CFI_FORMULAS, MECHANICS, efficiency

CALC_ID = "mechanical/F-1003"
NAMES = ("pressure_difference", "flow", "hydraulic_power")


def _formula(v, ctx):
    p, q, power = (v[n] for n in NAMES)
    if sum(x is not None for x in (p, q, power)) != 2:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give exactly two of pressure_difference, flow and hydraulic_power; the third is calculated.",
            hint="For the power of a pump give its pressure difference and its flow.",
        )
    if power is None:
        power = p * q / 600.0
    elif q is None:
        q = 600.0 * power / p
    else:
        p = 600.0 * power / q
    return {
        "power": power,
        "pressure": p,
        "flow_rate": q,
        "input_power": power / v["overall_efficiency"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic power from pressure and flow (P = p·Q)",
        version="1.0.0",
        summary=(
            "Hydraulic power P = Δp·Q of an oil flow, in the working form P [kW] = Δp [bar]·Q [L/min]/600, solved "
            "for whichever of power, pressure or flow is left out, with the shaft power a pump of the given "
            "overall efficiency needs. The same expression gives the heat released when oil is throttled "
            "through a valve."
        ),
        keywords=(
            "hydraulic power",
            "fluid power",
            "hydraulic horsepower",
            "pressure times flow",
            "pQ/600",
            "gpm psi 1714",
            "power pack",
            "液压功率",
            "压力乘流量",
        ),
        inputs=(
            Param(
                "pressure_difference",
                "Pressure difference across the pump, motor or valve.",
                unit="bar",
                symbol="Δp",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=700.0,
                range_reason="common hydraulic systems work below about 700 bar; check the unit of the pressure",
            ),
            Param(
                "flow", "Volume flow.", unit="L/min", symbol="Q", required=False, hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "hydraulic_power",
                "Hydraulic power, when pressure or flow is wanted.",
                unit="kW",
                symbol="P",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            efficiency(
                "overall_efficiency",
                "Overall efficiency of the pump, for its shaft power.",
                "η_t",
                default=1.0,
                default_reason="ideal pump: the shaft power then equals the hydraulic power",
            ),
        ),
        outputs=(
            Output("power", "Hydraulic power.", "kW", "P"),
            Output("pressure", "Pressure difference.", "bar", "Δp"),
            Output("flow_rate", "Volume flow.", "L/min", "Q"),
            Output("input_power", "Shaft power at the given overall efficiency.", "kW", "P_in"),
        ),
        formulas=("P = Δp·Q (P [kW] = Δp [bar]·Q [L/min]/600)", "P_in = P/η_t"),
        assumptions=("The flow is the same at the inlet and the outlet: compression of the oil is neglected.",),
        limitations=("Steady flow; the efficiency is an input and is not estimated.",),
        sources=(MECHANICS, CFI_FORMULAS),
        related=("mechanical/F-2003", "mechanical/F-2202", "mechanical/P-338"),
        formula=_formula,
    )
)
