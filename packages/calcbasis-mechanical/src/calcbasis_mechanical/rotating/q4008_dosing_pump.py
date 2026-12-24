"""mechanical/Q-4008 — dosing pump: solution flow and stroke setting."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, scope_error

CALC_ID = "mechanical/Q-4008"


def _formula(v, ctx):
    mass = v["water_flow"] * v["dose"] / 1000.0
    flow = 1000.0 * mass / (v["solution_strength"] * v["solution_density"])
    out = {"solution_flow": flow, "substance_flow": mass, "daily_solution": 24.0 * flow}
    stroke, frequency = v["stroke_setting"], v["frequency_setting"]
    if v["pump_capacity"] is not None:
        share = flow / v["pump_capacity"]
        if stroke is not None and frequency is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: give stroke_setting or frequency_setting, not both.",
                hint="The other one follows from the flow.",
            )
        if stroke is not None:
            frequency = share / stroke
        else:
            frequency = 1.0 if frequency is None else frequency
            stroke = share / frequency
        if max(stroke, frequency) > 1.0 + 1e-9:
            raise scope_error(
                CALC_ID,
                f"the pump would have to give {share:.3g} times its capacity at settings above 100 %.",
                "Use a larger pump, a stronger solution or a higher setting.",
            )
        if stroke < 0.2:
            ctx.warn("short_stroke", "Below about 20 % stroke the dose is less accurate; lower the frequency instead.")
        out.update(capacity_share=share, stroke_result=stroke, frequency_result=frequency)
    elif stroke is not None or frequency is not None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: a setting needs pump_capacity.", hint="Take it from the name plate."
        )
    if v["tank_volume"] is not None:
        out["tank_days"] = v["tank_volume"] / (24.0 * flow)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Dosing pump: solution flow and stroke setting",
        version="1.0.0",
        summary="Flow of a chemical solution for a wanted dose in a water stream, the setting of stroke and frequency of the metering pump, the daily use and how long a tank lasts.",
        keywords=(
            "dosing pump",
            "metering pump stroke",
            "chemical feed rate",
            "ppm dosing",
            "chlorine dosing",
            "计量泵",
            "加药量",
            "投加量",
            "行程设定",
            "加药泵选型",
        ),
        inputs=(
            Param(
                "water_flow", "Water to be treated.", unit="m**3/h", symbol="Q_w", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "dose",
                "Wanted dose of the active substance in the water.",
                unit="mg/L",
                symbol="c_d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "solution_strength",
                "Active substance in the solution as a mass fraction.",
                symbol="w",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "solution_density",
                "Density of the solution.",
                unit="kg/m**3",
                symbol="ρ_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pump_capacity",
                "Flow of the pump at full stroke and full frequency, at the working pressure.",
                unit="L/h",
                symbol="q_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stroke_setting",
                "Stroke as a share of the full stroke. Give this or the frequency; without both the frequency is full.",
                symbol="y_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "frequency_setting",
                "Frequency as a share of the full frequency.",
                symbol="y_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "tank_volume",
                "Usable volume of the solution tank.",
                unit="L",
                symbol="V_T",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("solution_flow", "Flow of the solution.", "L/h", "q_s"),
            Output("substance_flow", "Active substance.", "kg/h", "m_d"),
            Output("daily_solution", "Solution used in 24 hours.", "L", "V_d"),
            Output("capacity_share", "Solution flow over the full capacity.", "1", "y_q"),
            Output("stroke_result", "Stroke to set.", "1", "x_s"),
            Output("frequency_result", "Frequency to set.", "1", "x_f"),
            Output("tank_days", "Time that a full tank lasts.", "day", "t_T"),
        ),
        formulas=(
            "m_d = Q_w·c_d/1000",
            "q_s = 1000·m_d/(w·ρ_s)",
            "y_q = q_s/q_max = x_s·x_f",
            "V_d = 24·q_s, t_T = V_T/V_d",
        ),
        assumptions=(
            "The flow of the pump is proportional to stroke and frequency.",
            "The solution adds little to the water flow.",
        ),
        limitations=(
            "The real flow depends on pressure and valves. Measure it with a calibration column and correct the setting.",
        ),
        sources=(BALANCE,),
        related=("mechanical/Q-4001",),
        formula=_formula,
    )
)
