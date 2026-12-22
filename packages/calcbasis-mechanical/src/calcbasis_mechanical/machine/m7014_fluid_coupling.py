"""mechanical/M-7014 — fluid coupling."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive
from ._strength import optional

CALC_ID = "mechanical/M-7014"
FLUID = Source(
    title="Similarity of fluid couplings",
    license_status="own_derivation",
    note="The oil carries angular momentum from the pump wheel to the turbine wheel. Mass flow grows with ρ·ω·D³ and momentum per mass with ω·D², so at one "
    "slip and filling the torque is λ·ρ·ω²·D⁵. Both wheels carry the same torque; the lost power is torque times the difference of the speeds.",
)


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, "profile_diameter", "torque")
    omega = v["pump_speed"] * math.pi / 30.0
    slip = v["slip"] / 100.0
    push = v["performance_number"] * v["density"] * omega**2
    if given == "torque":
        torque = v["torque"]
        size = (torque / push) ** 0.2
    else:
        size = v["profile_diameter"] / 1e3
        torque = push * size**5
    power = torque * omega
    heat = power * slip
    out = {
        "coupling_torque": torque,
        "profile_diameter_result": 1e3 * size,
        "input_power": power / 1e3,
        "output_power": (power - heat) / 1e3,
        "heat": heat / 1e3,
        "turbine_speed": v["pump_speed"] * (1.0 - slip),
        "efficiency": 100.0 * (1.0 - slip),
    }
    if v["load_torque"] is not None:
        out["torque_reserve"] = torque / v["load_torque"]
        if torque < v["load_torque"] * (1.0 - 1e-9):
            ctx.warn(
                "slips_more", "The load needs more torque than the coupling gives at this slip. The slip will grow."
            )
    if v["heat_capacity_total"] is not None and heat > 0.0:
        rate = heat / (v["heat_capacity_total"] * 1e3)
        out["heating_rate"] = 60.0 * rate
        if v["temperature_room"] is not None:
            out["time_to_limit"] = v["temperature_room"] / rate
    if slip > 0.1:
        ctx.warn(
            "much_heat",
            "More than a tenth of the power heats the oil. This is only for a short time, such as starting.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fluid coupling: torque, size, slip and heat",
        version="1.0.0",
        summary="Torque of a hydrodynamic coupling from its size, speed and performance number, or the size for a torque, with the output speed, the "
        "efficiency, and how quickly the oil heats up.",
        keywords=(
            "fluid coupling",
            "hydrodynamic coupling",
            "turbo coupling",
            "hydraulic coupling slip",
            "coupling performance number",
            "液力偶合器",
            "液力耦合器",
            "泵轮力矩系数",
            "滑差",
            "偶合器发热",
            "液力传动",
        ),
        inputs=(
            positive("pump_speed", "Speed of the driving wheel.", "rpm", "n_P"),
            Param(
                "slip",
                "Slip: speed difference over speed of the driving wheel.",
                unit="percent",
                symbol="s",
                hard_min=0.0,
                hard_max=100.0,
            ),
            positive(
                "performance_number",
                "Performance number at this slip and filling, for ω in rad/s, from the curve of the maker.",
                None,
                "λ",
            ),
            positive("density", "Density of the oil.", "kg/m**3", "ρ"),
            optional(
                "profile_diameter", "Profile diameter: outside diameter of the oil ring in the wheels.", "mm", "D_g"
            ),
            optional("torque", "Torque, to find the profile diameter.", "N*m", "M_g"),
            optional("load_torque", "Torque that the load needs.", "N*m", "M_L"),
            optional("heat_capacity_total", "Heat that oil and housing take up per kelvin.", "kJ/K", "C_t"),
            optional(
                "temperature_room", "Rise of the temperature up to the limit of the fuse plug.", "delta_degC", "Δ t"
            ),
        ),
        outputs=(
            Output("coupling_torque", "Torque of the coupling.", "N*m", "M"),
            Output("profile_diameter_result", "Profile diameter.", "mm", "D"),
            Output("turbine_speed", "Speed of the driven wheel.", "rpm", "n_T"),
            Output("efficiency", "Efficiency.", "percent", "η"),
            Output("input_power", "Power of the driving wheel.", "kW", "P_P"),
            Output("output_power", "Power of the driven wheel.", "kW", "P_T"),
            Output("heat", "Power that heats the oil.", "kW", "P_V"),
            Output("torque_reserve", "Torque of the coupling over load torque.", "1", "r"),
            Output("heating_rate", "Rise of the temperature per minute without cooling.", "K/min", "q"),
            Output("time_to_limit", "Time until the limit without cooling.", "s", "t"),
        ),
        formulas=(
            "M = λ·ρ·ω_P²·D⁵, ω_P = 2·π·n_P",
            "D = [M/(λ·ρ·ω_P²)]^(1/5)",
            "n_T = n_P·(1 − s), η = 1 − s",
            "P_P = M·ω_P, P_V = s·P_P, P_T = P_P − P_V",
            "q = P_V/C_t, t = Δt/q, r = M/M_L",
        ),
        assumptions=(
            "Steady speeds; drag of the housing in the air is left out.",
            "The performance number belongs to the same slip, filling and oil.",
        ),
        limitations=(
            "Makers define the performance number in different ways, some with revolutions per minute. Convert it to ω in rad/s and the profile diameter first.",
            "The curve of torque over slip and its peak come from the maker.",
        ),
        sources=(FLUID,),
        related=("mechanical/M-7001", "mechanical/M-7102", "mechanical/M-7303"),
        formula=_formula,
    )
)
