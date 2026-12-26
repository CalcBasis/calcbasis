"""mechanical/X-5106 — diffusion through a stagnant film."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import R_GAS, ZERO, own, positive, scope_error, temperature, value_error

CALC_ID = "mechanical/X-5106"


FILM = own(
    "Diffusion through a layer at rest",
    "Derived by integrating Fick's law with the flow that the diffusion itself causes (Stefan).",
)


def _formula(v, ctx):
    t, pressure, p1, p2 = v["temperature"] + ZERO, v["pressure"], v["partial_pressure_1"], v["partial_pressure_2"]
    if t <= 0.0:
        raise value_error(CALC_ID, "the temperature is absolute zero.", "Check the temperature.")
    if max(p1, p2) >= pressure:
        raise scope_error(CALC_ID, "a partial pressure reaches the total pressure.", "The liquid boils there.")
    if p1 == p2:
        raise value_error(CALC_ID, "both partial pressures are equal: nothing diffuses.", "Check the pressures.")
    z = v["thickness"] / 1000.0
    even = v["diffusivity"] * (p1 - p2) * 1000.0 / (R_GAS * t * z)
    drift = 1.0
    if v["mode"] == "stagnant":
        drift = pressure * math.log1p((p1 - p2) / (pressure - p1)) / (p1 - p2)
    flux = even * drift
    out = {"flux": flux, "drift_factor": drift, "film_coefficient": flux / (p1 - p2)}
    if v["molar_mass"] is not None:
        mass = flux * v["molar_mass"] / 1000.0
        out["mass_flux"] = mass * 3600.0
        if v["liquid_density"] is not None and flux > 0.0:
            speed = mass / v["liquid_density"]
            out["level_speed"] = speed * 3.6e6
            if v["fall"] is not None:
                end = z + v["fall"] / 1000.0
                out["time"] = (end**2 - z**2) / (2.0 * z * speed) / 3600.0
    if v["fall"] is not None and "time" not in out:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the time needs molar_mass and liquid_density, and a vapour that leaves the liquid.",
            hint="Give both.",
        )
    if p1 < p2:
        ctx.warn("condensation", "The vapour moves towards the start: it condenses there.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Diffusion through a stagnant gas film and evaporation from a tube or vessel",
        version="1.0.0",
        summary=(
            "Flux of a vapour that diffuses through a layer of gas at rest, one-way or with equal counterflow, "
            "the film coefficient that belongs to it, and the time in which the level of a liquid falls in a tube "
            "or open vessel."
        ),
        keywords=(
            "Stefan tube evaporation",
            "diffusion through a stagnant gas",
            "unimolecular diffusion",
            "equimolar counterdiffusion",
            "Stefan flow",
            "evaporation time from a narrow vessel",
            "drift factor",
            "单向扩散",
            "等摩尔反向扩散",
            "静止膜扩散",
            "斯蒂芬管",
            "漂流因子",
            "液体蒸发时间",
        ),
        inputs=(
            Param(
                "mode",
                "stagnant: only the vapour moves; counterflow: the other gas moves back at the same molar rate.",
                kind="choice",
                choices=("stagnant", "counterflow"),
                default="stagnant",
                default_reason="evaporation and absorption",
            ),
            temperature("temperature", "Temperature of the gas layer.", "t"),
            positive("pressure", "Absolute pressure.", "kPa", "P", default=101.325, default_reason="normal atmosphere"),
            positive("diffusivity", "Diffusion coefficient of the vapour in the gas.", "m**2/s", "D"),
            positive("thickness", "Thickness of the layer: the way from the liquid to the free gas.", "mm", "z"),
            positive(
                "partial_pressure_1", "Partial pressure at the start, for a liquid its vapour pressure.", "kPa", "p_1"
            ),
            Param(
                "partial_pressure_2",
                "Partial pressure at the end.",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
                default=0.0,
                default_reason="fresh gas",
            ),
            positive(
                "molar_mass",
                "Molar mass of the vapour, for flow by mass and for the time.",
                "g/mol",
                "M",
                required=False,
            ),
            positive(
                "liquid_density", "Density of the evaporating liquid, for the time.", "kg/m**3", "ρ_L", required=False
            ),
            positive("fall", "Fall of the level, for the time; the layer grows by it.", "mm", "Δz", required=False),
        ),
        outputs=(
            Output("flux", "Molar flux of the vapour.", "mol/(m**2*s)", "N_A"),
            Output("mass_flux", "Flux by mass.", "kg/(m**2*h)", "m_A"),
            Output("drift_factor", "Flux over that with equal counterflow.", "1", "f_D"),
            Output(
                "film_coefficient",
                "Film coefficient, flux over the difference of the partial pressures.",
                "mol/(m**2*s*kPa)",
                "k_p",
            ),
            Output("level_speed", "Speed at which the level falls at the start.", "mm/h", "v_L"),
            Output("time", "Time for the fall of the level.", "h", "τ"),
        ),
        formulas=(
            "stagnant: N_A = D·P/(R·T·z)·ln[(P − p_2)/(P − p_1)]",
            "counterflow: N_A = D·(p_1 − p_2)/(R·T·z)",
            "f_D = P/p_m, p_m = (p_1 − p_2)/ln[(P − p_2)/(P − p_1)]",
            "k_p = N_A/(p_1 − p_2), m_A = N_A·M",
            "v_L = N_A·M/ρ_L",
            "τ = ρ_L·[(z + Δz)^2 − z^2]/(2·z·M·N_A)",
        ),
        assumptions=(
            ("Steady diffusion in one direction through gas at rest, ideal gas, constant temperature and pressure."),
            "The level falls slowly enough for the profile in the gas to follow.",
        ),
        limitations=(
            "Draughts and warm or light vapours stir the gas: in open vessels the real evaporation is faster.",
            "The liquid cools as it evaporates; take the vapour pressure at the temperature of its surface.",
            ("In a column the thickness of the film is not known; its coefficient comes from correlations or tests."),
        ),
        sources=(FILM,),
        related=(
            "mechanical/X-1105",
            "mechanical/X-1001",
            "mechanical/X-5101",
            "mechanical/X-5102",
        ),
        formula=_formula,
    )
)
