"""mechanical/Q-2109 — nPSH reduction by the thermodynamic effect."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import INDUCER, KELVIN, THERMAL_CAVITATION, G, scope_error

CALC_ID = "mechanical/Q-2109"


def _formula(v, ctx):
    liquid, vapour = v["liquid_density"], v["vapour_density"]
    if vapour >= 0.5 * liquid:
        raise scope_error(
            CALC_ID, "the vapour is too dense: the liquid is near its critical point.", "Check vapour_density."
        )
    kelvin = v["temperature"] + KELVIN
    drop = v["volume_ratio"] * vapour / liquid * v["latent_heat"] / v["heat_capacity"]
    if drop > 0.1 * kelvin:
        raise scope_error(
            CALC_ID, "the liquid would cool by more than a tenth of its temperature.", "Check volume_ratio."
        )
    slope = v["latent_heat"] / (kelvin * (1.0 / vapour - 1.0 / liquid))
    head = 1000.0 * slope * drop / (liquid * G)
    out = {
        "suppression_head": head,
        "temperature_drop": drop,
        "vapour_pressure_drop": slope * drop,
        "vapour_pressure_slope": slope,
        "thermal_length": head / v["volume_ratio"],
    }
    if v["cold_npsh"] is not None:
        out["needed_npsh"] = max(0.0, v["cold_npsh"] - head)
        if head > 0.5 * v["cold_npsh"]:
            ctx.warn(
                "large_reduction", "More than half of the NPSH would be taken off: do not count on it without a test."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="NPSH reduction by the thermodynamic effect",
        version="1.0.0",
        summary="Head by which hot water, hydrocarbons, refrigerants or cryogenic liquids need less NPSH than cold water, from the cooling of the liquid that feeds the cavity, with the drop of temperature and of vapour pressure.",
        keywords=(
            "thermodynamic suppression head",
            "NPSH reduction",
            "hot water pump",
            "cryogenic pump",
            "hydrocarbon pump",
            "B factor",
            "热力学效应",
            "汽蚀余量修正",
            "低温泵",
            "热水泵",
            "烃类",
        ),
        inputs=(
            Param(
                "temperature",
                "Temperature of the liquid.",
                unit="degC",
                symbol="t",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "liquid_density",
                "Density of the liquid.",
                unit="kg/m**3",
                symbol="ρ_l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "vapour_density",
                "Density of the saturated vapour.",
                unit="kg/m**3",
                symbol="ρ_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "latent_heat", "Heat of evaporation.", unit="kJ/kg", symbol="h_v", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "heat_capacity",
                "Specific heat of the liquid.",
                unit="kJ/(kg*K)",
                symbol="c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "volume_ratio",
                "Volume of vapour over the volume of the liquid that gives the heat. It must come from tests of a like pump.",
                symbol="B",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
            ),
            Param(
                "cold_npsh",
                "NPSH that the pump needs on cold water.",
                unit="m",
                symbol="NPSH_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("suppression_head", "Head by which the NPSH may fall.", "m", "ΔH"),
            Output("temperature_drop", "Drop of the temperature at the cavity.", "delta_degC", "Δt"),
            Output("vapour_pressure_drop", "Drop of the vapour pressure.", "kPa", "Δp_v"),
            Output("vapour_pressure_slope", "Rise of the vapour pressure per degree.", "kPa/K", "p'"),
            Output("thermal_length", "Head for a volume ratio of one.", "m", "α"),
            Output("needed_npsh", "NPSH that the pump needs on this liquid.", "m", "NPSH_h"),
        ),
        formulas=(
            "Δt = B·(ρ_v/ρ_l)·h_v/c",
            "p' = h_v/[T·(1/ρ_v − 1/ρ_l)], Δp_v = p'·Δt",
            "ΔH = Δp_v/(ρ_l·g) = B·α",
            "NPSH_h = NPSH_c − ΔH",
        ),
        assumptions=(
            "The liquid next to the cavity gives all of the heat of evaporation.",
            "Vapour and liquid are in equilibrium.",
            "The slope of the vapour pressure stays the same over the small drop.",
        ),
        limitations=(
            "The volume ratio depends on pump, speed and liquid and cannot be predicted; take it from tests.",
            "Mixtures boil over a range of temperature and need the properties of the first bubble.",
            "Gas that is dissolved in the liquid undoes the gain.",
        ),
        sources=(
            THERMAL_CAVITATION,
            INDUCER,
        ),
        related=(
            "mechanical/Q-2102",
            "mechanical/Q-2108",
            "mechanical/P-337",
        ),
        formula=_formula,
    )
)
