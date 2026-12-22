"""mechanical/F-9511 — time to release a part from a vacuum gripper."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._air import KELVIN, gauge
from ._oil import ATMOSPHERE, positive
from .f9201_pneumatic_valve_flow import ISO6358_PREVIEW, MATHWORKS_ISO6358, T_REF
from .f9210_air_tank_time import _charge

CALC_ID = "mechanical/F-9511"

RELEASE = Source(
    title="CalcBasis derivation: air that flows into an evacuated gripper through a valve",
    license_status="own_derivation",
    note="Ideal gas at constant temperature with the flow equations of ISO 6358, integrated in closed form.",
)


def _formula(v, ctx):
    patm, b = v["atmospheric_pressure"], v["critical_pressure_ratio"]
    start, end = patm - v["vacuum"], patm - v["remaining_vacuum"]
    if not 0.0 <= start < end:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the vacuum must be larger than the remaining one and not larger than the atmospheric pressure. No "
            "result is returned.",
            hint="Give both values in bar below the atmosphere.",
        )
    heat = math.sqrt(T_REF / (v["air_temperature"] + KELVIN))
    unit = v["gripper_volume"] * heat / v["sonic_conductance"]  # s for one bar over one bar
    supply = v["supply_pressure"] + patm
    release = unit * _charge(supply, start, end, b)
    vent = unit * _charge(patm, start, end, b)
    out = {
        "release_time": release,
        "venting_time": vent,
        "time_saved": vent - release,
        "air_used": v["gripper_volume"] * (end - start) * heat**2,
    }
    if v["wanted_time"] is not None:
        out["needed_conductance"] = v["sonic_conductance"] * release / v["wanted_time"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Vacuum release time: blow-off or venting of a suction gripper",
        version="1.0.0",
        summary=(
            "Time until a suction gripper lets go of its part when air flows in through a valve, blown off with "
            "compressed air or only vented to the atmosphere, and the flow capacity C that a wanted time needs."
        ),
        keywords=(
            "vacuum release time",
            "blow-off suction cup",
            "venting vacuum gripper",
            "part release time",
            "vacuum break",
            "真空破坏时间",
            "吸盘吹脱",
            "破真空",
            "释放时间 吸盘",
            "真空解除",
        ),
        inputs=(
            positive("gripper_volume", "Volume of cups, hoses and channels up to the valve.", "L", "V"),
            positive("vacuum", "Vacuum at the start, in bar below the atmosphere.", "bar", "p_V"),
            Param(
                "remaining_vacuum",
                "Vacuum at which the part falls off, in bar below the atmosphere.",
                unit="bar",
                symbol="p_r",
                required=False,
                default=0.0,
                default_reason="gripper back at atmospheric pressure",
                hard_min=0.0,
            ),
            gauge(
                "supply_pressure", "Pressure of the blow-off air; 0 when the valve only opens to the atmosphere.", "p_1"
            ),
            positive(
                "sonic_conductance",
                "Sonic conductance C of valve and line together, see mechanical/F-9206.",
                "L/(s*bar)",
                "C",
            ),
            Param(
                "critical_pressure_ratio",
                "Critical pressure ratio b from the data sheet.",
                symbol="b",
                hard_min=0.0,
                hard_max=0.99,
                soft_max=0.53,
                range_reason="0.528 is the value of an ideal nozzle; valves lie below it",
            ),
            positive("wanted_time", "Release time wanted, to get the C.", "s", "t_w", required=False),
            Param(
                "air_temperature",
                "Temperature of the air.",
                unit="degC",
                symbol="T",
                required=False,
                default=20.0,
                default_reason="reference temperature of ISO 6358",
                hard_min=-KELVIN,
                hard_min_exclusive=True,
                soft_min=-20.0,
                soft_max=80.0,
                range_reason="usual limits of pneumatic components; check the unit",
            ),
            ATMOSPHERE,
        ),
        outputs=(
            Output("release_time", "Time until the remaining vacuum is reached.", "s", "t"),
            Output("venting_time", "Time through the same valve from the atmosphere alone.", "s", "t_0"),
            Output("time_saved", "Time the compressed air saves.", "s", "Δt"),
            Output("air_used", "Reference air that flows in.", "L", "V_n"),
            Output("needed_conductance", "Sonic conductance for the wanted time.", "L/(s*bar)", "C_n"),
        ),
        formulas=(
            "P_a = p_atm − p_V, P_e = p_atm − p_r, P_1 = p_1 + p_atm",
            "ψ = 1 for P/P_1 ≤ b, else ψ = √{1 − [(P/P_1 − b)/(1 − b)]²}",
            "t = V/(C·1 bar)·√[293.15/(T + 273.15)]·∫ dP/(P_1·ψ) from P_a to P_e",
            "t_0: the same with P_1 = p_atm, Δt = t_0 − t",
            "V_n = V·(P_e − P_a)/(1 bar)·293.15/(T + 273.15)",
            "C_n = C·t/t_w",
        ),
        assumptions=(
            ("The supply pressure stays the same, and the air in the gripper settles to the temperature of the room."),
            ("The cups keep sealing until the end."),
        ),
        limitations=(
            ("The switching time of the valve comes on top."),
            ("A light or porous part falls off earlier, a sticky cup lets go later."),
        ),
        sources=(
            RELEASE,
            ISO6358_PREVIEW,
            MATHWORKS_ISO6358,
        ),
        related=(
            "mechanical/F-9504",
            "mechanical/F-9210",
            "mechanical/F-9206",
            "mechanical/F-9510",
        ),
        formula=_formula,
    )
)
