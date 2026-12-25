"""mechanical/Q-3304 — cooling flow of a magnetic drive or canned motor pump."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import HEAT_BALANCE, scope_error

CALC_ID = "mechanical/Q-3304"


def _formula(v, ctx):
    heat = v["eddy_loss"] + v["friction_loss"]
    if heat <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: there is no heat to remove.", hint="Give eddy_loss or friction_loss."
        )
    room = v["boiling_temperature"] - v["inlet_temperature"]
    if room <= v["reserve"]:
        raise scope_error(
            CALC_ID, "the liquid enters too close to its boiling point.", "Cool it, or raise the pressure."
        )
    capacity = v["density"] * v["specific_heat"]  # kJ/(m³·K)
    least = 3600.0 * heat / (capacity * (room - v["reserve"]))
    out = {"heat": heat, "least_flow": least}
    flow = least
    if v["cooling_flow"] is not None:
        flow = v["cooling_flow"]
        rise = 3600.0 * heat / (capacity * flow)
        if rise > 1000.0:
            raise scope_error(CALC_ID, "the liquid would heat by more than 1000 K.", "Check the cooling flow.")
        out["temperature_rise"] = rise
        out["outlet_temperature"] = v["inlet_temperature"] + rise
        out["boiling_reserve"] = room - rise
        if rise >= room:
            ctx.warn("boiling", "The liquid boils in the rotor space: the bearings run dry.")
        elif flow < least * (1.0 - 1e-12):
            ctx.warn("small_reserve", "The outlet comes closer to boiling than the reserve allows.")
    if v["pump_flow"] is not None:
        out["flow_share"] = flow / v["pump_flow"]
    if v["shaft_power"] is not None:
        if heat >= v["shaft_power"]:
            raise CalcError("invalid_value", f"{CALC_ID}: the losses exceed the shaft power.", hint="Check the units.")
        out["loss_share"] = heat / v["shaft_power"]
    if v["trapped_volume"] is not None:
        out["time_to_boiling"] = capacity * v["trapped_volume"] / 1000.0 * room / heat
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cooling flow of a magnetic drive or canned motor pump",
        version="1.0.0",
        summary="Temperature rise of the liquid that cools the containment shell and the bearings of a sealless pump, the least cooling flow that keeps it below its boiling point, and the time to boiling when the flow stops.",
        keywords=(
            "magnetic drive pump",
            "canned motor pump",
            "eddy current loss",
            "sealless pump",
            "containment shell cooling",
            "磁力泵",
            "屏蔽泵",
            "涡流损失",
            "隔离套冷却",
            "液体温升",
        ),
        inputs=(
            Param(
                "eddy_loss",
                "Heat from eddy currents in the shell, or from the can of the motor.",
                unit="kW",
                symbol="P_e",
                hard_min=0.0,
            ),
            Param(
                "friction_loss",
                "Heat from the bearings and from the liquid around the rotor.",
                unit="kW",
                symbol="P_f",
                required=False,
                default=0.0,
                default_reason="included or neglected",
                hard_min=0.0,
            ),
            Param(
                "cooling_flow",
                "Flow through the rotor space.",
                unit="m**3/h",
                symbol="Q_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_temperature",
                "Temperature of the liquid that enters.",
                unit="degC",
                symbol="t_1",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "boiling_temperature",
                "Boiling temperature at the least pressure in the rotor space.",
                unit="degC",
                symbol="t_s",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "reserve",
                "Distance that the outlet shall keep from boiling.",
                unit="K",
                symbol="Δt_r",
                required=False,
                default=0.0,
                default_reason="no reserve",
                hard_min=0.0,
            ),
            Param(
                "density", "Density of the liquid.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "specific_heat",
                "Specific heat of the liquid.",
                unit="kJ/(kg*K)",
                symbol="c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pump_flow",
                "Flow of the pump.",
                unit="m**3/h",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shaft_power",
                "Shaft power of the pump.",
                unit="kW",
                symbol="P",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "trapped_volume",
                "Liquid in the rotor space.",
                unit="L",
                symbol="V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("heat", "Heat that the liquid takes up.", "kW", "P_h"),
            Output("least_flow", "Least cooling flow.", "m**3/h", "Q_min"),
            Output("temperature_rise", "Temperature rise with the given flow.", "K", "Δt"),
            Output("outlet_temperature", "Temperature at the end of the rotor space.", "degC", "t_2"),
            Output("boiling_reserve", "Distance of the outlet from boiling.", "K", "Δt_s"),
            Output("flow_share", "Cooling flow, or the least one, over the flow of the pump.", "1", "q"),
            Output("loss_share", "These losses over the shaft power.", "1", "y"),
            Output("time_to_boiling", "Time until the trapped liquid boils when the cooling flow stops.", "s", "t_b"),
        ),
        formulas=(
            "P_h = P_e + P_f, Δt = P_h/(ρ·Q_c·c)",
            "Q_min = P_h/[ρ·c·(t_s − Δt_r − t_1)]",
            "t_b = ρ·V·c·(t_s − t_1)/P_h",
        ),
        assumptions=(
            "All the heat goes into the liquid; the outer surface gives none to the air.",
            "Density and specific heat stay constant.",
            "The trapped liquid heats evenly.",
        ),
        limitations=(
            "The pressure in the rotor space is lowest near the shaft and at the return hole: take the boiling point there.",
            "A metal shell with no liquid at all overheats within seconds.",
            "Eddy current losses come from the maker; they grow with the square of the speed.",
        ),
        sources=(HEAT_BALANCE,),
        related=(
            "mechanical/Q-3302",
            "mechanical/Q-2006",
            "mechanical/Q-2101",
        ),
        formula=_formula,
    )
)
