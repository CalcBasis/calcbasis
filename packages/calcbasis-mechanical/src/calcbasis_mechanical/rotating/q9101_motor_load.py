"""mechanical/Q-9101 — motor load from power, current or slip."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MOTOR_LOAD, scope_error

CALC_ID = "mechanical/Q-9101"


def _formula(v, ctx):
    volts, amps, factor = v["voltage"], v["current"], v["power_factor"]
    power = v["input_power"]
    if power is not None and factor is not None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give the input power or the power factor, not both.",
            hint="One follows from the other.",
        )
    if power is None and None not in (volts, amps, factor):
        power = math.sqrt(3.0) * volts * amps * factor / 1000.0
    out, best = {}, None
    if power is not None:
        out["input_power_used"] = power
        if v["rated_efficiency"] is not None:
            best = out["load_by_power"] = power * v["rated_efficiency"] / v["rated_power"]
            if best < 0.5:
                ctx.warn(
                    "efficiency_falls",
                    "Below half load the efficiency is lower than at full load, so the real load is smaller.",
                )
    if amps is not None and v["rated_current"] is not None:
        share = amps / v["rated_current"]
        if volts is not None and v["rated_voltage"] is not None:
            share *= volts / v["rated_voltage"]
        out["load_by_current"] = share
        if share < 0.5:
            ctx.warn(
                "current_unreliable",
                "Below half load the current is mostly magnetizing current and says little about the load.",
            )
        if best is None and share >= 0.5:
            best = share
    speeds = [v[n] for n in ("synchronous_speed", "rated_speed", "speed")]
    if any(x is not None for x in speeds):
        if None in speeds:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the slip method needs synchronous_speed, rated_speed and speed.",
                hint="Give all three or none.",
            )
        synchronous, rated, now = speeds
        if rated >= synchronous or now > synchronous:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: rated and measured speed of a motor lie below the synchronous speed.",
                hint="At 50 Hz the synchronous speeds are 3000, 1500, 1000 and 750 rpm.",
            )
        slip = (synchronous - now) / (synchronous - rated)
        if volts is not None and v["rated_voltage"] is not None:
            slip *= (v["rated_voltage"] / volts) ** 2
        out["load_by_slip"] = slip
        ctx.warn(
            "slip_uncertain",
            "The rated speed on the plate may be off by a fifth of the slip, so this method is only a rough check.",
        )
        if best is None:
            best = slip
    if not any(n.startswith("load_") for n in out):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: no method has all of its values.",
            hint="Give power and rated_efficiency, or current and rated_current, or the three speeds.",
        )
    loads = [out[n] for n in ("load_by_power", "load_by_current", "load_by_slip") if n in out]
    if max(loads) > 1.5:
        raise scope_error(CALC_ID, f"a load of {max(loads):.3g} is not credible.", "Check the plate and the units.")
    if best is not None:
        out["best_load"] = best
        out["shaft_power"] = best * v["rated_power"]
        if best > 1.0:
            ctx.warn("overload", "The motor gives more than its rating.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Motor load from power, current or slip",
        version="1.0.0",
        summary="Load of a running induction motor from measured input power, line current or speed, with the correction for the voltage, the power at its shaft, and a comparison of the methods.",
        keywords=(
            "motor load factor",
            "motor load estimation",
            "slip method",
            "current method",
            "input power method",
            "电机负载率",
            "转差法",
            "电流法",
            "功率法",
            "电机轴功率实测",
        ),
        inputs=(
            Param(
                "rated_power",
                "Rated shaft power of the motor.",
                unit="kW",
                symbol="P_N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rated_efficiency",
                "Efficiency at full load.",
                symbol="η_N",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "input_power",
                "Measured electric power, for the power method.",
                unit="kW",
                symbol="P_i",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "voltage",
                "Measured voltage between the lines, mean of three.",
                unit="V",
                symbol="U",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "current",
                "Measured line current, mean of three.",
                unit="A",
                symbol="I",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "power_factor",
                "Measured power factor.",
                symbol="cos_φ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "rated_voltage",
                "Rated voltage.",
                unit="V",
                symbol="U_N",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rated_current",
                "Rated current, for the current method.",
                unit="A",
                symbol="I_N",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "synchronous_speed",
                "Synchronous speed, for the slip method.",
                unit="rpm",
                symbol="N_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rated_speed",
                "Speed at full load.",
                unit="rpm",
                symbol="N_N",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "speed",
                "Measured speed.",
                unit="rpm",
                symbol="N",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("load_by_power", "Load by the input power.", "1", "y_P"),
            Output("load_by_current", "Load by the line current.", "1", "y_I"),
            Output("load_by_slip", "Load by the slip.", "1", "y_s"),
            Output("input_power_used", "Electric power.", "kW", "P_i"),
            Output(
                "best_load", "Load by the best method on hand: power, then current from half load, then slip.", "1", "y"
            ),
            Output("shaft_power", "Power at the shaft at this load.", "kW", "P"),
        ),
        formulas=(
            "P_i = √3·U·I·cos_φ, y_P = P_i·η_N/P_N",
            "y_I = I/I_N·U/U_N",
            "y_s = (N_s − N)/(N_s − N_N)·(U_N/U)²",
            "P = y·P_N",
        ),
        assumptions=(
            "The three phases carry equal voltage and current.",
            "The motor runs on the mains, not on a converter.",
        ),
        limitations=(
            "Plate values have tolerances of their own: about 10 % on the current and 20 % on the slip.",
            "The input power method needs the efficiency at the load found; it changes little above half load.",
        ),
        sources=(MOTOR_LOAD,),
        related=(
            "mechanical/Q-1101",
            "mechanical/Q-2010",
            "mechanical/Q-9106",
        ),
        formula=_formula,
    )
)
