"""mechanical/Q-2205 — duty of a slurry pump: water head, power and motor."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SLURRY, G, one_of, scope_error

CALC_ID = "mechanical/Q-2205"


def _formula(v, ctx):
    heavy, light = v["solids_density"], v["liquid_density"]
    if heavy <= light:
        raise scope_error(CALC_ID, "the solids are not denser than the liquid.", "Check solids_density.")
    if one_of(CALC_ID, v, ("volume_concentration", "mass_concentration")) == "volume_concentration":
        share = v["volume_concentration"]
    else:
        mass = v["mass_concentration"]
        share = mass / heavy / (mass / heavy + (1.0 - mass) / light)
        if share > 0.6:
            raise scope_error(
                CALC_ID,
                "the solids fill more than 60 % of the volume, which does not flow.",
                "Check mass_concentration.",
            )
    density = light + share * (heavy - light)
    flow = v["flow"] / 3600.0
    water_head = v["slurry_head"] / v["head_ratio"]
    power = density * G * flow * v["slurry_head"] / (v["efficiency_ratio"] * v["water_efficiency"]) / 1000.0
    solids = 3.6 * share * heavy * flow
    out = {
        "water_head": water_head,
        "slurry_density": density,
        "volume_share": share,
        "mass_share": share * heavy / density,
        "pressure_rise": density * G * v["slurry_head"] / 1000.0,
        "shaft_power": power,
        "water_power": light * G * flow * water_head / v["water_efficiency"] / 1000.0,
        "motor_power": v["motor_margin"] * power,
        "solids_flow": solids,
    }
    if solids > 0.0:
        out["energy_per_tonne"] = power / solids
    if v["efficiency_ratio"] > v["head_ratio"]:
        ctx.warn(
            "ratios",
            "The efficiency falls less than the head: on slurry the pump then needs less torque per density than on water.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Duty of a slurry pump: water head, power and motor",
        version="1.0.0",
        summary="Density of a slurry from its solids, the head on water for which a slurry pump must be picked, its shaft power, the motor, the solids moved per hour and the energy per tonne.",
        keywords=(
            "slurry pump",
            "head ratio",
            "efficiency ratio",
            "slurry density",
            "solids concentration",
            "mining",
            "dredging",
            "浆体泵",
            "渣浆泵",
            "扬程比",
            "效率比",
            "浆体密度",
            "矿浆",
        ),
        inputs=(
            Param("flow", "Flow of slurry.", unit="m**3/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "slurry_head",
                "Head that the pump must give, in metres of slurry.",
                unit="m",
                symbol="H_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "solids_density",
                "Density of the solids.",
                unit="kg/m**3",
                symbol="ρ_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "liquid_density",
                "Density of the carrier liquid.",
                unit="kg/m**3",
                symbol="ρ_l",
                required=False,
                default=1000.0,
                default_reason="water",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "volume_concentration",
                "Volume of solids over the volume of slurry. Give this or mass_concentration.",
                symbol="C_v",
                required=False,
                hard_min=0.0,
                hard_max=0.6,
            ),
            Param(
                "mass_concentration",
                "Mass of solids over the mass of slurry. Give this or volume_concentration.",
                symbol="C_w",
                required=False,
                hard_min=0.0,
                hard_max=0.95,
            ),
            Param(
                "head_ratio",
                "Head in metres of slurry over the head on water at the same flow and speed, from the maker.",
                symbol="R_H",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "efficiency_ratio",
                "Efficiency on slurry over the efficiency on water, from the maker.",
                symbol="R_η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "water_efficiency",
                "Efficiency of the pump on water at this flow.",
                symbol="η_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "motor_margin",
                "Motor rating over shaft power.",
                symbol="k",
                required=False,
                default=1.0,
                default_reason="no margin",
                hard_min=1.0,
                hard_max=3.0,
            ),
        ),
        outputs=(
            Output("water_head", "Head on water that the pump must have at this flow.", "m", "H_w"),
            Output("slurry_density", "Density of the slurry.", "kg/m**3", "ρ_m"),
            Output("volume_share", "Volume of solids over the volume of slurry.", "1", "C_v"),
            Output("mass_share", "Mass of solids over the mass of slurry.", "1", "C_w"),
            Output("pressure_rise", "Pressure rise of the pump.", "kPa", "Δp"),
            Output("shaft_power", "Shaft power on slurry.", "kW", "P"),
            Output("water_power", "Shaft power of the same pump on water at this flow.", "kW", "P_w"),
            Output("motor_power", "Least motor rating.", "kW", "P_M"),
            Output("solids_flow", "Solids moved.", "t/hour", "m_s"),
            Output("energy_per_tonne", "Shaft energy per tonne of solids.", "kWh/t", "e"),
        ),
        formulas=(
            "ρ_m = ρ_l + C_v·(ρ_s − ρ_l), C_w = C_v·ρ_s/ρ_m",
            "H_w = H_m/R_H",
            "P = ρ_m·g·Q·H_m/(R_η·η_w), P_M = k·P",
            "m_s = C_v·ρ_s·Q",
        ),
        assumptions=(
            "Both ratios hold at the flow entered.",
            "The solids move with the liquid, so the concentration in the pump is that of the flow.",
        ),
        limitations=(
            "The ratios depend on grain size, density, concentration and impeller diameter: take them from the maker or a test.",
            "Froth, pastes with a yield stress and very long fibres are not covered.",
            "Wear, suction conditions and the settling speed in the pipe need their own checks.",
        ),
        sources=(SLURRY,),
        related=(
            "mechanical/Q-2206",
            "mechanical/P-327",
            "mechanical/Q-2010",
        ),
        formula=_formula,
    )
)
