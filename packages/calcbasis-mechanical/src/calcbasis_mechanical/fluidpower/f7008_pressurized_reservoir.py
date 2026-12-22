"""mechanical/F-7008 — closed reservoir with an air cushion."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import ATMOSPHERE, positive

CALC_ID = "mechanical/F-7008"

CUSHION = Source(
    title="CalcBasis derivation: air cushion of a closed reservoir",
    license_status="own_derivation",
    note="The mass of the air stays the same; its volume grows by the oil that leaves the tank.",
)


def _formula(v, ctx):
    atm, power = v["atmospheric_pressure"], v["polytropic_exponent"]
    volume, start = v["air_volume"], v["start_pressure"] + atm
    away, back = v["oil_taken"], v["oil_returned"]
    if back >= volume:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the returning oil fills the whole air space. No result is returned.",
            hint="oil_returned counts only the oil above the level at which the start pressure was set.",
        )
    low = start * (volume / (volume + away)) ** power
    high = start * (volume / (volume - back)) ** power
    if low < atm:
        ctx.warn("vacuum_in_the_tank", "The pressure in the tank falls below the atmosphere: the pump can draw air.")
    out = {"lowest_pressure": low - atm, "highest_pressure": high - atm}
    needed = []
    if v["least_pressure"] is not None:
        floor = v["least_pressure"] + atm
        if floor >= start:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the least pressure must lie below the start pressure. No result is returned.",
                hint="Raise start_pressure: the pressure falls as soon as oil leaves the tank.",
            )
        needed.append(away / ((start / floor) ** (1.0 / power) - 1.0))
        out["start_pressure_needed"] = floor * ((volume + away) / volume) ** power - atm
    if v["greatest_pressure"] is not None:
        roof = v["greatest_pressure"] + atm
        if roof <= start:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the greatest pressure must lie above the start pressure. No result is returned.",
                hint="Lower start_pressure or allow more pressure in the tank.",
            )
        needed.append(back / (1.0 - (start / roof) ** (1.0 / power)))
        if high > roof * (1.0 + 1e-9):
            ctx.warn("pressure_too_high", "The pressure rises above the allowed one: give the air more room.")
    if needed:
        out["air_volume_needed"] = max(needed)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pressurized hydraulic reservoir: air cushion volume and pressure range",
        version="1.0.0",
        summary=(
            "Lowest and highest pressure in a closed hydraulic reservoir with an air cushion as cylinders take "
            "oil from it and give it back, and the air volume or the start pressure that keeps the pressure "
            "within limits."
        ),
        keywords=(
            "pressurized reservoir",
            "sealed hydraulic tank air space",
            "reservoir precharge",
            "air cushion above oil",
            "closed tank pressure change",
            "压力油箱",
            "闭式油箱预压",
            "油箱气垫",
            "充气油箱",
            "油箱增压",
        ),
        inputs=(
            positive("air_volume", "Air volume above the oil when the start pressure is set.", "L", "V_0"),
            positive("start_pressure", "Gauge pressure of the air at that moment.", "bar", "p_0"),
            Param(
                "oil_taken",
                "Oil that leaves the tank from there: cylinders that fill up, and cooling.",
                unit="L",
                symbol="ΔV_a",
                hard_min=0.0,
            ),
            Param(
                "oil_returned",
                "Oil that comes on top: cylinders that empty, and warming.",
                unit="L",
                symbol="ΔV_e",
                required=False,
                default=0.0,
                default_reason="start at the highest level",
                hard_min=0.0,
            ),
            Param(
                "least_pressure",
                "Pressure the pump needs in the tank, to get the air volume.",
                unit="bar",
                symbol="p_min",
                required=False,
                hard_min=0.0,
            ),
            positive(
                "greatest_pressure",
                "Pressure the tank or its valve allows, to get the air volume.",
                "bar",
                "p_max",
                required=False,
            ),
            Param(
                "polytropic_exponent",
                "Exponent of the air: 1 for slow changes, 1.4 for fast ones.",
                symbol="n",
                required=False,
                default=1.4,
                default_reason="fast change, the larger swing",
                hard_min=1.0,
                hard_max=1.4,
            ),
            ATMOSPHERE,
        ),
        outputs=(
            Output("lowest_pressure", "Gauge pressure when the oil has left.", "bar", "p_u"),
            Output("highest_pressure", "Gauge pressure when the oil has come back.", "bar", "p_o"),
            Output("air_volume_needed", "Smallest air volume that keeps both limits.", "L", "V_n"),
            Output(
                "start_pressure_needed",
                "Start pressure that keeps the least pressure with the given air volume.",
                "bar",
                "p_0n",
            ),
        ),
        formulas=(
            "p_u + p_atm = (p_0 + p_atm)·[V_0/(V_0 + ΔV_a)]^n",
            "p_o + p_atm = (p_0 + p_atm)·[V_0/(V_0 − ΔV_e)]^n",
            "V_n ≥ ΔV_a/{[(p_0 + p_atm)/(p_min + p_atm)]^(1/n) − 1}",
            "V_n ≥ ΔV_e/{1 − [(p_0 + p_atm)/(p_max + p_atm)]^(1/n)}",
            "p_0n + p_atm = (p_min + p_atm)·[(V_0 + ΔV_a)/V_0]^n",
        ),
        assumptions=(
            ("No air enters or leaves, and none dissolves in the oil."),
            ("The temperature is the same before and after a slow change."),
        ),
        limitations=(
            ("Air under pressure dissolves in the oil over days: a bladder or a piston keeps them apart."),
            ("A closed tank under pressure can be a pressure vessel in the sense of the law."),
        ),
        sources=(CUSHION,),
        related=(
            "mechanical/F-7005",
            "mechanical/F-7007",
            "mechanical/F-2007",
            "mechanical/F-6001",
        ),
        formula=_formula,
    )
)
