"""mechanical/F-9213 — time from the signal to the first movement of an air cylinder."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._air import GAS_CONSTANT, KELVIN, M_AIR, gauge
from ._common import areas
from ._oil import ATMOSPHERE, positive
from .f9201_pneumatic_valve_flow import ISO6358_PREVIEW, MATHWORKS_ISO6358, T_REF
from .f9210_air_tank_time import _charge, _discharge

START_DELAY = Source(
    title="CalcBasis derivation: filling and emptying of the two chambers until the forces on the piston are equal",
    license_status="own_derivation",
    note="Both chambers are tanks at constant temperature with the flow equations of ISO 6358. The first wave runs through "
    "the tube with the speed of sound of an ideal gas.",
)

CALC_ID = "mechanical/F-9213"


def _pressure_after(time: float, first: float, last: float, needed) -> float:
    """Pressure reached after a time, when ``needed(p)`` is the time to get from the first pressure to p."""
    if time >= needed(last):
        return last
    near, far = first, last
    for _ in range(80):
        middle = 0.5 * (near + far)
        if needed(middle) < time:
            near = middle
        else:
            far = middle
    return 0.5 * (near + far)


def _formula(v, ctx):
    patm, b = v["atmospheric_pressure"], v["critical_pressure_ratio"]
    supply = v["supply_pressure"] + patm
    piston, ring, _ = areas(v["bore_diameter"], v["rod_diameter"])
    drive, brake = (piston, ring) if v["direction"] == "extend" else (ring, piston)
    kelvin = v["air_temperature"] + KELVIN
    heat = math.sqrt(kelvin / T_REF)
    fill = v["drive_volume"] / (v["sonic_conductance"] * heat)
    drain = v["brake_volume"] / ((v["exhaust_conductance"] or v["sonic_conductance"]) * heat)
    pressurised = v["brake_side"] == "pressurised"
    behind = supply if pressurised else patm

    def drive_at(time: float) -> float:
        return _pressure_after(time, patm, supply, lambda p: fill * _charge(supply, patm, p, b))

    def brake_at(time: float) -> float:
        if not pressurised:
            return patm
        # close to the outside pressure the last bit takes long and no longer matters
        return _pressure_after(time, supply, patm * 1.0001, lambda p: drain * _discharge(patm, supply, p, b))

    def push(time: float) -> float:
        """Force on the piston in N, with the atmosphere on the rod."""
        return 10.0 * ((drive_at(time) - patm) * drive - (brake_at(time) - patm) * brake)

    load = v["load"]
    largest = 10.0 * (supply - patm) * drive
    if load >= largest * (1.0 - 1e-6):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the load of {load:.4g} N is not below the {largest:.4g} N of the cylinder. No result is returned.",
            hint="Take a larger bore or a higher pressure.",
        )
    last = max(
        fill * _charge(supply, patm, supply, b),
        drain * _discharge(patm, supply, patm * 1.0001, b) if pressurised else 0.0,
    )
    low, high = 0.0, last
    if push(0.0) >= load:
        high = 0.0
    for _ in range(60):
        middle = 0.5 * (low + high)
        if push(middle) < load:
            low = middle
        else:
            high = middle
    wait = 0.5 * (low + high)
    sound = math.sqrt(1.4 * GAS_CONSTANT * kelvin / M_AIR)
    wave = 1000.0 * v["tube_length"] / sound
    delay = 1000.0 * wait
    out = {
        "start_delay": v["valve_time"] + wave + delay,
        "wave_time": wave,
        "pressure_time": delay,
        "drive_pressure_at_start": drive_at(wait) - patm,
        "brake_pressure_at_start": brake_at(wait) - patm if pressurised else behind - patm,
        "load_ratio": load / largest,
    }
    if out["load_ratio"] > 0.7:
        ctx.warn(
            "high_load_ratio", "The load takes more than 70 % of the force; the start is late and the movement slow."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pneumatic cylinder start delay: valve, tube and pressure build-up",
        version="1.0.0",
        summary=(
            "Time from the electric signal to the first movement of a pneumatic cylinder: switching of the valve, "
            "the wave through the tube, and the time in which one chamber fills and the other empties until the "
            "piston breaks loose."
        ),
        keywords=(
            "pneumatic cylinder start delay",
            "pneumatic response time valve tube cylinder",
            "time until air cylinder moves",
            "dead time pneumatic actuator",
            "pressure build-up time cylinder",
            "气缸 起动延迟",
            "气动系统 响应时间",
            "气缸 动作滞后",
            "电磁阀 气缸 反应时间",
            "气缸 充气时间 起动",
        ),
        inputs=(
            positive("bore_diameter", "Bore of the cylinder.", "mm", "D"),
            Param(
                "rod_diameter",
                "Diameter of the rod; 0 without a rod.",
                unit="mm",
                symbol="d",
                required=False,
                default=0.0,
                default_reason="rod neglected",
                hard_min=0.0,
            ),
            Param(
                "direction",
                "extend: the full piston side drives. retract: the rod side drives.",
                kind="choice",
                choices=("extend", "retract"),
                required=False,
                default="extend",
                default_reason="usual question",
            ),
            Param(
                "load",
                "Force against the start: weight, spring and friction at rest.",
                unit="N",
                symbol="F",
                hard_min=0.0,
            ),
            gauge("supply_pressure", "Pressure in front of the valve.", "p_1"),
            positive(
                "sonic_conductance",
                "Sonic conductance C of valve and tube on the way in, in L/(s·bar).",
                "L/(s*bar)",
                "C_1",
            ),
            positive(
                "exhaust_conductance",
                "The same on the way out with silencer or throttle; the same as in when left out.",
                "L/(s*bar)",
                "C_2",
                required=False,
            ),
            Param(
                "critical_pressure_ratio",
                "Critical pressure ratio b of both ways.",
                symbol="b",
                required=False,
                default=0.3,
                default_reason="middle value of valves with tubes",
                hard_min=0.0,
                hard_max=0.99,
            ),
            positive("drive_volume", "Dead volume of the chamber that fills, with its tube.", "L", "V_1"),
            positive("brake_volume", "Volume of the chamber that empties at the start, with its tube.", "L", "V_2"),
            Param(
                "brake_side",
                "pressurised: the other chamber stands under supply pressure before the start. empty: it is vented.",
                kind="choice",
                choices=("pressurised", "empty"),
                required=False,
                default="pressurised",
                default_reason="double-acting cylinder at the end of its stroke",
            ),
            Param(
                "valve_time",
                "Switching time of the valve, from its data sheet.",
                unit="ms",
                symbol="t_v",
                required=False,
                default=0.0,
                default_reason="valve left out",
                hard_min=0.0,
            ),
            Param(
                "tube_length",
                "Length of the tube between valve and cylinder.",
                unit="m",
                symbol="l",
                required=False,
                default=0.0,
                default_reason="valve on the cylinder",
                hard_min=0.0,
            ),
            Param(
                "air_temperature",
                "Temperature of the air.",
                unit="degC",
                symbol="T",
                required=False,
                default=20.0,
                default_reason="reference temperature of ISO 6358",
                hard_min=-60.0,
                hard_max=150.0,
            ),
            ATMOSPHERE,
        ),
        outputs=(
            Output("start_delay", "Time from the signal to the first movement.", "ms", "t_s"),
            Output("wave_time", "Time of the first wave through the tube.", "ms", "t_w"),
            Output("pressure_time", "Time in which the pressures build up and fall.", "ms", "t_p"),
            Output("drive_pressure_at_start", "Pressure in the driving chamber at the start.", "bar", "p_A"),
            Output("brake_pressure_at_start", "Pressure in the other chamber at the start.", "bar", "p_B"),
            Output("load_ratio", "Load over the largest force.", "1", "x_F"),
        ),
        formulas=(
            "dp_A/dt = C_1·p_1·ψ(p_A/p_1)·√(T/T_0)/V_1",
            "dp_B/dt = −C_2·p_B·ψ(p_atm/p_B)·√(T/T_0)/V_2",
            "ψ(r) = 1 for r ≤ b, √{1 − [(r − b)/(1 − b)]²} above",
            "t_p: (p_A − p_atm)·A_1 − (p_B − p_atm)·A_2 = F",
            "t_w = l/√(1.4·R·T/M)",
            "t_s = t_v + t_w + t_p",
            "x_F = F/[(p_1 − p_atm)·A_1]",
        ),
        assumptions=(
            ("The piston stands still until the forces are equal, so both volumes stay the same."),
            ("The air in both chambers keeps its temperature. All pressures in the formulas are absolute."),
        ),
        limitations=(
            ("When the chamber fills fast the air gets warmer and the pressure rises up to 1.4 times faster."),
            (
                "The volume of the tube is counted as part of the chamber; long thin tubes are slower. The way "
                "after the start is in mechanical/F-9215 and its end in mechanical/F-9104."
            ),
        ),
        sources=(
            START_DELAY,
            MATHWORKS_ISO6358,
            ISO6358_PREVIEW,
        ),
        related=(
            "mechanical/F-9210",
            "mechanical/F-9408",
            "mechanical/F-9215",
            "mechanical/F-9102",
        ),
        formula=_formula,
    )
)
