"""mechanical/U-5011 — cooling by boiling and reflux."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import GAS_CONSTANT, ZERO, missing, nonnegative, own, positive, scope_error, temperature

CALC_ID = "mechanical/U-5011"


def _formula(v, ctx):
    duty = v["heat_released"] - v["heat_jacket"]
    if duty <= 0.0:
        raise scope_error(CALC_ID, "the jacket takes up all the heat, so nothing boils.", "Lower heat_jacket.")
    if v["subcooling"] > 0.0 and v["liquid_specific_heat"] is None:
        raise missing(CALC_ID, "subcooling needs the heat capacity.", "Give liquid_specific_heat.")
    sensible = v["subcooling"] * (v["liquid_specific_heat"] or 0.0)
    flow = 3600.0 * duty / (v["evaporation_heat"] + sensible)
    out = {"vapour_flow": flow, "condenser_duty": duty}
    t = v["boiling_temperature"]
    if v["molar_mass"] is not None:
        density = 100.0 * v["pressure"] * v["molar_mass"] / (GAS_CONSTANT * (t + ZERO))
        volume = flow / density
        out |= {"vapour_density": density, "vapour_volume": volume}
        for name, size in (
            ("riser_velocity", None if v["riser_diameter"] is None else v["riser_diameter"] / 1000.0),
            ("surface_velocity", v["vessel_diameter"]),
        ):
            if size is not None:
                out[name] = volume / 3600.0 / (math.pi / 4.0 * size**2)
    elif v["riser_diameter"] is not None or v["vessel_diameter"] is not None:
        raise missing(CALC_ID, "the speed of the vapour needs its molar mass.", "Give molar_mass.")
    water = (v["water_in"], v["water_out"])
    if (water[0] is None) != (water[1] is None):
        raise missing(CALC_ID, "the cooling water needs two temperatures.", "Give water_in and water_out.")
    if water[0] is None:
        if v["condenser_coefficient"] is not None:
            raise missing(CALC_ID, "the condenser needs the cooling water.", "Give water_in and water_out.")
        return out
    if not water[0] < water[1] < t:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the water must warm up and stay below the boiling temperature.",
            hint="Check water_in and water_out.",
        )
    mean = (water[1] - water[0]) / math.log((t - water[0]) / (t - water[1]))
    out["mean_difference"] = mean
    out["water_flow"] = 3600.0 * duty / (4.19 * (water[1] - water[0]))
    if v["condenser_coefficient"] is not None:
        out["condenser_area"] = 1000.0 * duty / (v["condenser_coefficient"] * mean)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cooling a reactor by boiling under reflux",
        version="1.0.0",
        summary=(
            "Solvent that has to evaporate to carry away the heat of reaction, load and area of the reflux "
            "condenser, and speed of the vapour in the riser and above the liquid."
        ),
        keywords=(
            "reflux cooling reactor",
            "evaporative cooling",
            "reflux condenser duty",
            "boiling reactor",
            "vapour velocity riser",
            "solvent evaporation rate",
            "回流冷凝",
            "蒸发冷却",
            "冷凝器负荷",
            "沸腾反应器",
            "溶剂蒸发量",
            "移热",
        ),
        inputs=(
            positive("heat_released", "Heat released by the reaction.", "kW", "Q_r"),
            nonnegative(
                "heat_jacket",
                "Heat that the jacket and the cold feed take up at the same time.",
                "kW",
                "Q_j",
                required=False,
                default=0.0,
                default_reason="all heat goes into the vapour",
            ),
            positive(
                "evaporation_heat", "Heat of evaporation of the solvent at the boiling temperature.", "kJ/kg", "h_v"
            ),
            positive(
                "liquid_specific_heat", "Specific heat capacity of the condensate.", "kJ/(kg*K)", "c_l", required=False
            ),
            nonnegative(
                "subcooling",
                "Cooling of the condensate below its boiling temperature.",
                "delta_degC",
                "Δ t_u",
                required=False,
                default=0.0,
                default_reason="condensate returns boiling",
            ),
            positive("molar_mass", "Molar mass of the vapour, for its density.", "g/mol", "M", required=False),
            temperature("boiling_temperature", "Boiling temperature at the pressure of the reactor.", "t_b"),
            positive(
                "pressure",
                "Absolute pressure in the reactor.",
                "bar",
                "p",
                required=False,
                default=1.01325,
                default_reason="open to the atmosphere",
            ),
            positive("riser_diameter", "Inner diameter of the vapour pipe.", "mm", "d_r", required=False),
            positive("vessel_diameter", "Inner diameter of the vessel.", "m", "D_v", required=False),
            positive(
                "condenser_coefficient",
                "Overall heat transfer coefficient of the condenser.",
                "W/(m**2*K)",
                "U_c",
                required=False,
            ),
            temperature("water_in", "Cooling water into the condenser.", "t_w1", required=False),
            temperature("water_out", "Cooling water out of the condenser.", "t_w2", required=False),
        ),
        outputs=(
            Output("vapour_flow", "Solvent that evaporates.", "kg/h", "m_v"),
            Output("condenser_duty", "Load of the condenser.", "kW", "Q_c"),
            Output("vapour_density", "Density of the vapour as an ideal gas.", "kg/m**3", "ρ_v"),
            Output("vapour_volume", "Volume flow of the vapour.", "m**3/h", "q_v"),
            Output("riser_velocity", "Speed in the vapour pipe.", "m/s", "w_r"),
            Output("surface_velocity", "Speed of the vapour above the liquid.", "m/s", "w_s"),
            Output("mean_difference", "Mean temperature difference in the condenser.", "delta_degC", "Δ t_m"),
            Output("condenser_area", "Area of the condenser.", "m**2", "A_c"),
            Output("water_flow", "Cooling water.", "kg/h", "m_w"),
        ),
        formulas=(
            "m_v = 3600·(Q_r − Q_j)/(h_v + c_l·Δt_u)",
            "Q_c = Q_r − Q_j",
            "ρ_v = p·M/(R·T_b), q_v = m_v/ρ_v, w = q_v/(3600·A)",
            "Δt_m = (t_w2 − t_w1)/ln[(t_b − t_w1)/(t_b − t_w2)], A_c = 1000·Q_c/(U_c·Δt_m)",
            "m_w = 3600·Q_c/[4.19·(t_w2 − t_w1)]",
        ),
        assumptions=(
            (
                "One solvent that boils at a constant temperature, all vapour condenses, and the condensate flows "
                "back. Subcooled condensate also takes up heat on its way back."
            ),
            (
                "Water has a specific heat capacity of 4.19 kJ/(kg·K), and the condensation at constant temperature "
                "fills the whole condenser."
            ),
        ),
        limitations=(
            (
                "The highest speeds that a riser and a boiling surface can take before liquid is carried along are "
                "not checked."
            ),
            "Gas that does not condense blocks the condenser; the level swells while the liquid boils.",
            "If the condenser fails, the cooling is gone at once: a safety study is needed.",
        ),
        sources=(
            own(
                "Heat balance of a boiling reactor",
                "The heat of reaction leaves as heat of evaporation and is given off in the condenser; ideal gas law for the vapour.",
            ),
        ),
        related=(
            "mechanical/U-5001",
            "mechanical/U-1106",
            "mechanical/U-5009",
            "mechanical/U-5012",
        ),
        formula=_formula,
    )
)
