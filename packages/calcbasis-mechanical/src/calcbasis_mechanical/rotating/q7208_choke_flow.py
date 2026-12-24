"""mechanical/Q-7208 — choke flow of a compressor."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import HEAT_RATIO, KELVIN, R_GAS, SONIC, scope_error

CALC_ID = "mechanical/Q-7208"


def _formula(v, ctx):
    k, pressure = v["heat_capacity_ratio"], v["inlet_pressure"]
    if (v["throat_diameter"] is None) != (v["speed"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a turning passage needs throat_diameter and speed.",
            hint="Leave both out for a stator.",
        )
    energy = 1000.0 * v["compressibility"] * R_GAS * (v["inlet_temperature"] + KELVIN) / v["molar_mass"]  # J/kg
    sound, density = math.sqrt(k * energy), 1000.0 * pressure / energy
    tip = 0.0 if v["speed"] is None else math.pi * v["throat_diameter"] * v["speed"] / 60000.0
    if tip > 3.0 * sound:
        raise scope_error(
            CALC_ID, "the blades run at more than three times the speed of sound.", "Check speed and size."
        )
    tau = (2.0 + (k - 1.0) * (tip / sound) ** 2) / (k + 1.0)
    # tau^(1/(k - 1)) through the logarithm keeps values of k near one safe
    thinning = math.exp(math.log(tau) / (k - 1.0))
    mass = v["flow_coefficient"] * v["throat_area"] / 1e4 * density * thinning * sound * math.sqrt(tau) * 3600.0
    out = {
        "choke_mass_flow": mass,
        "choke_volume_flow": mass / density,
        "inlet_sound_speed": sound,
        "throat_velocity": sound * math.sqrt(tau),
        "throat_pressure": pressure * thinning * tau,
    }
    if v["present_flow"] is not None:
        out["choke_margin"] = mass / v["present_flow"] - 1.0
        if out["choke_margin"] < 0.0:
            ctx.warn("beyond_choke", "The passage cannot take the present flow: check area and inlet state.")
        elif out["choke_margin"] < 0.05:
            ctx.warn("near_choke", "Less than 5 % to the choke flow: head and efficiency fall steeply here.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Choke flow of a compressor",
        version="1.0.0",
        summary="Largest flow that the throat of a stator or of a turning impeller can pass at the speed of sound, with the pressure ratio at the throat and the distance of the present flow from it.",
        keywords=(
            "choke flow",
            "stonewall",
            "compressor maximum flow",
            "impeller throat area",
            "sonic flow",
            "堵塞流量",
            "阻塞工况",
            "最大流量",
            "喉部音速",
        ),
        inputs=(
            Param(
                "throat_area",
                "Smallest flow area between the blades, all passages together.",
                unit="cm**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow_coefficient",
                "Share of that area that the flow fills.",
                symbol="C_d",
                required=False,
                default=1.0,
                default_reason="no blockage",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "inlet_pressure",
                "Total pressure before the passage, absolute.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_temperature",
                "Total temperature before the passage.",
                unit="degC",
                symbol="t_1",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            HEAT_RATIO,
            Param(
                "molar_mass", "Molar mass of the gas.", unit="g/mol", symbol="M", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "compressibility",
                "Compressibility factor of the gas.",
                symbol="Z",
                required=False,
                default=1.0,
                default_reason="ideal gas",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "throat_diameter",
                "Mean diameter of the throat, for an impeller.",
                unit="mm",
                symbol="D_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "speed",
                "Speed of the impeller.",
                unit="rpm",
                symbol="N",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "present_flow",
                "Mass flow now.",
                unit="kg/hour",
                symbol="m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("choke_mass_flow", "Largest mass flow.", "kg/hour", "m_ch"),
            Output("choke_volume_flow", "The same as volume at the inlet.", "m**3/h", "Q_ch"),
            Output("inlet_sound_speed", "Speed of sound at the total temperature of the inlet.", "m/s", "a_0"),
            Output("throat_velocity", "Velocity at the throat, relative to the blades.", "m/s", "w"),
            Output("throat_pressure", "Pressure at the throat.", "kPa", "p_t"),
            Output("choke_margin", "Choke flow over the present flow, less one.", "1", "m_c"),
        ),
        formulas=(
            "a_0 = √(k·Z·R·T_1/M), ρ_0 = p_1·M/(Z·R·T_1)",
            "τ = [2 + (k − 1)·u²/a_0²]/(k + 1), u = π·D_t·N (0 for a stator)",
            "m_ch = C_d·A·ρ_0·a_0·τ^[(k + 1)/(2·(k − 1))]",
            "w = a_0·√τ, p_t = p_1·τ^[k/(k − 1)]",
        ),
        assumptions=(
            "The flow reaches the throat without loss and without swirl before an impeller.",
            "The gas is ideal with a constant compressibility factor.",
        ),
        limitations=(
            "Each blade row chokes on its own; the row with the smallest result decides. For a row behind others give the total state before it.",
            "Losses and boundary layers make the real choke flow smaller; use the flow coefficient for them.",
        ),
        sources=(SONIC,),
        related=(
            "mechanical/P-404",
            "mechanical/Q-7201",
            "mechanical/Q-1006",
        ),
        formula=_formula,
    )
)
