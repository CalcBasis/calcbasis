"""mechanical/Q-4104 — relief valve and return line of a displacement pump."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CONTINUITY, HEAT_BALANCE

CALC_ID = "mechanical/Q-4104"


def _formula(v, ctx):
    pump, back = v["pump_flow"], v["pump_flow"] - v["line_flow"]
    if back <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the line takes the whole flow, so the valve stays closed.",
            hint="Lower line_flow.",
        )
    full = v["set_pressure"] * (1.0 + v["accumulation"])
    rise = full - v["suction_pressure"]
    if rise <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the set pressure must be above the suction pressure.",
            hint="Give gauge pressures.",
        )
    capacity = v["density"] * v["specific_heat"]  # kJ/(m³·K)
    power = pump / 3600.0 * rise / v["efficiency"]
    heat = power * back / pump
    out = {
        "relief_flow": back,
        "full_pressure": full,
        "shaft_power": power,
        "heat": heat,
        "rise_per_pass": rise / v["efficiency"] / capacity,
    }
    if v["return_velocity"] is not None:
        out["return_bore"] = 1000.0 * math.sqrt(4.0 * back / 3600.0 / (math.pi * v["return_velocity"]))
    if v["allowed_rise"] is not None and v["loop_volume"] is None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: the time needs loop_volume.", hint="Give the liquid that goes round."
        )
    if v["loop_volume"] is not None:
        out["heating_rate"] = 60.0 * heat / (capacity * v["loop_volume"] / 1000.0)
        if v["allowed_rise"] is not None:
            out["time_allowed"] = v["allowed_rise"] / out["heating_rate"]
            if out["time_allowed"] < 5.0:
                ctx.warn(
                    "fast_heating",
                    "The liquid heats up within minutes: return it to the tank or stop the pump by a switch.",
                )
    if v["allowed_pressure"] is not None:
        out["pressure_use"] = full / v["allowed_pressure"]
        if full > v["allowed_pressure"] * (1.0 + 1e-12):
            ctx.warn("too_high", "The pressure at full relief flow exceeds what pump, pipe and fittings may carry.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Relief valve and return line of a displacement pump",
        version="1.0.0",
        summary="Flow that the relief valve of a displacement pump must take when the line is closed or partly closed, the pressure and the shaft power at that moment, the bore of the return line, and how fast the liquid heats up when it goes round in a circle.",
        keywords=(
            "positive displacement pump relief valve",
            "deadhead",
            "return line",
            "internal relief heating",
            "bypass",
            "容积泵安全阀",
            "回流管",
            "憋压",
            "液体发热",
            "齿轮泵溢流",
        ),
        inputs=(
            Param(
                "pump_flow",
                "Flow of the pump at the relief pressure.",
                unit="m**3/h",
                symbol="Q_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "line_flow",
                "Flow that still goes into the line.",
                unit="m**3/h",
                symbol="Q_l",
                required=False,
                default=0.0,
                default_reason="closed line",
                hard_min=0.0,
            ),
            Param(
                "set_pressure",
                "Gauge pressure at which the valve begins to open.",
                unit="kPa",
                symbol="p_o",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "accumulation",
                "Rise of the pressure until the valve passes the full flow, over the set pressure.",
                symbol="a",
                required=False,
                default=0.1,
                default_reason="usual full opening at 10 % above the set pressure",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "suction_pressure",
                "Gauge pressure before the pump.",
                unit="kPa",
                symbol="p_s",
                required=False,
                default=0.0,
                default_reason="atmospheric tank",
            ),
            Param(
                "allowed_pressure",
                "Gauge pressure allowed for pump, pipe and fittings.",
                unit="kPa",
                symbol="p_z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "efficiency",
                "Efficiency of the pump at this pressure.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "return_velocity",
                "Velocity allowed in the return line.",
                unit="m/s",
                symbol="c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density", "Density of the liquid.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "specific_heat",
                "Specific heat of the liquid.",
                unit="kJ/(kg*K)",
                symbol="c_l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "loop_volume",
                "Liquid that goes round: the tank, or only pump and valve with an internal relief valve.",
                unit="L",
                symbol="V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_rise",
                "Temperature rise allowed.",
                unit="K",
                symbol="Δt_z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("relief_flow", "Flow that the valve must pass.", "m**3/h", "Q_r"),
            Output("full_pressure", "Gauge pressure before the valve at this flow.", "kPa", "p_m"),
            Output("shaft_power", "Shaft power at this pressure.", "kW", "P"),
            Output("heat", "Power that ends as heat in the liquid that returns.", "kW", "P_h"),
            Output(
                "rise_per_pass", "Temperature rise of the liquid from the suction to behind the valve.", "K", "Δt_1"
            ),
            Output("return_bore", "Least bore of the return line.", "mm", "d"),
            Output("heating_rate", "Temperature rise per minute of the liquid that goes round.", "K/min", "r_t"),
            Output("time_allowed", "Time until the allowed rise is reached.", "min", "t_z"),
            Output("pressure_use", "Pressure before the valve over the allowed one.", "1", "y"),
        ),
        formulas=(
            "Q_r = Q_p − Q_l, p_m = p_o·(1 + a)",
            "P = Q_p·(p_m − p_s)/η, P_h = P·Q_r/Q_p",
            "Δt_1 = (p_m − p_s)/(η·ρ·c_l), d = √[4·Q_r/(π·c)]",
            "r_t = P_h/(ρ·V·c_l), t_z = Δt_z/r_t",
        ),
        assumptions=(
            "The pump keeps its flow while the pressure rises.",
            "All shaft power of the returned share ends as heat in the liquid, and nothing is lost to the air.",
            "The return line ends at the pressure of the suction side.",
        ),
        limitations=(
            "Choose the valve itself for this flow with mechanical/P-903.",
            "A thin oil lowers the flow at the relief pressure; use the largest viscosity for the flow and the coldest oil for the pressure.",
            "Rules for pressure equipment may limit the rise above the set pressure.",
        ),
        sources=(
            HEAT_BALANCE,
            CONTINUITY,
        ),
        related=(
            "mechanical/P-903",
            "mechanical/Q-4101",
            "mechanical/F-7103",
        ),
        formula=_formula,
    )
)
