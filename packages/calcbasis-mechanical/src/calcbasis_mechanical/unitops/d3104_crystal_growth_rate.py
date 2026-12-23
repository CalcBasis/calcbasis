"""mechanical/D-3104 — crystal growth by diffusion and surface reaction in series."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GROWTH, one_of, positive

CALC_ID = "mechanical/D-3104"


def _formula(v, ctx):
    drive = v["bulk_concentration"] - v["saturation_concentration"]
    if drive <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the solution is not supersaturated, so crystals do not grow.",
            hint="bulk_concentration must be above saturation_concentration.",
        )
    kd = v["mass_transfer_coefficient"]
    if one_of(CALC_ID, v, ("surface_constant_1", "surface_constant_2")) == "surface_constant_1":
        kr = v["surface_constant_1"]
        inner = drive * kd / (kd + kr)
        flux, alone = kr * inner, kr * drive
    else:
        kr = v["surface_constant_2"]
        # kr·x² + kd·x − kd·Δc = 0, written so that nothing cancels
        inner = 2.0 * drive / (1.0 + math.sqrt(1.0 + 4.0 * kr * drive / kd))
        flux, alone = kr * inner**2, kr * drive**2
    growth = 2.0 * flux / v["crystal_density"]
    return {
        "growth_rate": growth * 1e6 * 3600.0,
        "mass_flux": flux * 3600.0,
        "overall_coefficient": flux / drive,
        "surface_concentration": v["saturation_concentration"] + inner,
        "diffusion_share": flux / (kd * drive),
        "effectiveness": flux / alone,
        "supersaturation": drive,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Crystal growth rate: diffusion and surface reaction",
        version="1.0.0",
        summary=(
            "Growth rate of crystals when the solute first diffuses through the film and then enters the lattice "
            "in a reaction of first or second order, with the concentration at the surface and the step that "
            "controls."
        ),
        keywords=(
            "crystal growth rate",
            "diffusion controlled growth",
            "surface integration",
            "growth kinetics",
            "mass transfer crystals",
            "晶体生长速率",
            "扩散控制",
            "表面反应控制",
            "生长动力学",
            "传质系数",
        ),
        inputs=(
            positive("bulk_concentration", "Concentration of the solute in the solution.", "kg/m**3", "c_b"),
            Param(
                "saturation_concentration", "Concentration at saturation.", unit="kg/m**3", symbol="c_s", hard_min=0.0
            ),
            positive(
                "mass_transfer_coefficient", "Mass transfer coefficient of the film around the crystals.", "m/s", "k_d"
            ),
            positive(
                "surface_constant_1",
                "Rate constant of a surface reaction of first order. Give this or the constant of second order.",
                "m/s",
                "k_1",
                required=False,
            ),
            positive(
                "surface_constant_2",
                "Rate constant of a surface reaction of second order.",
                "m**4/(kg*s)",
                "k_2",
                required=False,
            ),
            positive("crystal_density", "Density of the crystals.", "kg/m**3", "ρ_c"),
        ),
        outputs=(
            Output("growth_rate", "Growth of the crystal size.", "um/hour", "G_L"),
            Output("mass_flux", "Mass that settles on the surface.", "kg/(m**2*hour)", "R_G"),
            Output("overall_coefficient", "Overall coefficient, related to the whole supersaturation.", "m/s", "K_G"),
            Output("surface_concentration", "Concentration at the crystal surface.", "kg/m**3", "c_i"),
            Output(
                "diffusion_share",
                "Share of the supersaturation used up by diffusion: close to 1 means that diffusion controls.",
                "1",
                "y_d",
            ),
            Output("effectiveness", "Growth over the growth without a resistance of the film.", "1", "η_r"),
            Output("supersaturation", "Supersaturation of the solution.", "kg/m**3", "Δc"),
        ),
        formulas=(
            "Δc = c_b − c_s",
            "R_G/3600 = k_d·(c_b − c_i) = k_1·(c_i − c_s)",
            "R_G/3600 = k_d·(c_b − c_i) = k_2·(c_i − c_s)²",
            "G_L = 2·10⁶·R_G/ρ_c",
            "K_G = R_G/(3600·Δc)",
            "y_d = (c_b − c_i)/Δc",
            "η_r = R_G/(3600·k_1·Δc) or R_G/(3600·k_2·Δc²)",
        ),
        assumptions=(
            (
                "Crystals keep their shape and are as wide as long, like cubes or spheres, so that the size grows "
                "by two layers."
            ),
            ("The flow of solute towards the crystal does not add to the diffusion, which holds for dilute solutions."),
        ),
        limitations=(
            ("The constants depend on the temperature and on impurities, and must come from measurements."),
            ("Crystals of the same size often grow at different rates."),
        ),
        sources=(GROWTH,),
        related=(
            "mechanical/D-3006",
            "mechanical/D-3201",
            "mechanical/D-3209",
        ),
        formula=_formula,
    )
)
