"""mechanical/D-6101 — solubility in supercritical carbon dioxide."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CHRASTIL, positive, scope_error

CALC_ID = "mechanical/D-6101"


def solubility(density: float, t: float, k: float, a: float, b: float) -> float:
    """kg/m³ at the density in kg/m³ and t in °C."""
    return math.exp(k * math.log(density) + a / (t + 273.15) + b)


def _formula(v, ctx):
    k, a, b = v["association_number"], v["constant_a"], v["constant_b"]
    density, t = v["fluid_density"], v["temperature"]
    log = k * math.log(density) + a / (t + 273.15) + b
    if log > math.log(density):
        raise scope_error(
            CALC_ID,
            "these constants give more solute than fluid.",
            "Check the units: the equation uses kg/m³ for both and natural logarithms.",
        )
    if log < -100.0:
        raise scope_error(CALC_ID, "these constants give no solubility at all.", "Check the constants.")
    c = math.exp(log)
    if c > 0.1 * density:
        ctx.warn("concentrated", "The solute is more than a tenth of the fluid; the equation is for thin solutions.")
    out = {
        "solubility": c,
        "mass_ratio": c / density,
        "density_effect": k,
        "temperature_effect": -a / (t + 273.15) ** 2,
    }
    d2, t2 = v["separator_density"], v["separator_temperature"]
    if (d2 is None) != (t2 is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the separator needs its density and its temperature.",
            hint="Give both or leave both out.",
        )
    left = 0.0
    if d2 is not None:
        left = solubility(d2, t2, k, a, b) / d2
        out["separator_mass_ratio"] = left
        if left >= c / density:
            raise scope_error(
                CALC_ID, "the separator holds more solute than the extractor.", "Lower its pressure further."
            )
        out["separated_share"] = 1.0 - left * density / c
    if v["extract_flow"] is not None:
        out["fluid_flow"] = v["extract_flow"] / (c / density - left)
    if v["wanted_solubility"] is not None:
        need = (math.log(v["wanted_solubility"]) - a / (t + 273.15) - b) / k
        if not 0.0 < need < math.log(2000.0):
            raise scope_error(CALC_ID, "no usual density gives this solubility.", "Change the temperature.")
        out["density_needed"] = math.exp(need)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Solubility in supercritical carbon dioxide (Chrastil)",
        version="1.0.0",
        summary=(
            "Solubility of a substance in a dense gas from its density and temperature with the equation of "
            "Chrastil, and the least flow of the gas to carry away an extract."
        ),
        keywords=(
            "Chrastil equation",
            "supercritical CO2 solubility",
            "SFE solubility",
            "density of carbon dioxide extraction",
            "solvent power",
            "超临界二氧化碳溶解度",
            "超临界萃取",
            "Chrastil 方程",
            "溶解度与密度",
        ),
        inputs=(
            positive(
                "fluid_density",
                "Density of the fluid in the extractor, from its equation of state.",
                "kg/m**3",
                "ρ_f",
                hard_max=2000.0,
            ),
            Param(
                "temperature", "Temperature of the extractor.", unit="degC", symbol="t", hard_min=-50.0, hard_max=300.0
            ),
            positive(
                "association_number", "Constant k of the solute, the exponent of the density.", "1", "k", hard_max=50.0
            ),
            Param(
                "constant_a", "Constant a of the solute.", unit="K", symbol="a_C", hard_min=-100000.0, hard_max=100000.0
            ),
            Param(
                "constant_b",
                "Constant b of the solute, for densities and solubilities in kg/m³.",
                unit="1",
                symbol="b_C",
                hard_min=-500.0,
                hard_max=500.0,
            ),
            positive(
                "separator_density",
                "Density of the fluid in the separator.",
                "kg/m**3",
                "ρ_2",
                required=False,
                hard_max=2000.0,
            ),
            Param(
                "separator_temperature",
                "Temperature of the separator.",
                unit="degC",
                symbol="t_2",
                hard_min=-50.0,
                hard_max=300.0,
                required=False,
            ),
            positive("extract_flow", "Extract to be carried away.", "kg/h", "m_E", required=False),
            positive(
                "wanted_solubility", "Solubility wanted, to find the density for it.", "kg/m**3", "c_w", required=False
            ),
        ),
        outputs=(
            Output("solubility", "Solubility.", "kg/m**3", "c"),
            Output("mass_ratio", "Solute per mass of the fluid.", "1", "y_c"),
            Output("density_effect", "Percent more solute for one percent more density.", "1", "E_ρ"),
            Output(
                "temperature_effect", "Relative change of the solubility per degree at the same density.", "1/K", "E_t"
            ),
            Output("separator_mass_ratio", "Solute left per mass of the fluid behind the separator.", "1", "y_2"),
            Output("separated_share", "Share of the dissolved extract that falls out.", "1", "y_s"),
            Output("fluid_flow", "Least flow of the fluid.", "kg/h", "G_f"),
            Output("density_needed", "Density for the wanted solubility.", "kg/m**3", "ρ_w"),
        ),
        formulas=(
            "ln c = k·ln ρ_f + a_C/T + b_C, T = t + 273.15",
            "y_c = c/ρ_f, E_ρ = k",
            "E_t = −a_C/T²",
            "y_2 = c(ρ_2, t_2)/ρ_2, y_s = 1 − y_2/y_c",
            "G_f = m_E/(y_c − y_2)",
            "ln ρ_w = (ln c_w − a_C/T − b_C)/k",
        ),
        assumptions=(
            ("The gas leaves the extractor saturated; the flow is therefore the least one."),
            ("The constants were fitted to the solute in the same range of density and temperature."),
        ),
        limitations=(
            (
                "At the same pressure a higher temperature lowers the density, so the solubility can fall; only "
                "the density enters here."
            ),
            ("Mixtures of solutes and moist or bound material give much less than the solubility."),
        ),
        sources=(CHRASTIL,),
        related=(
            "mechanical/D-6103",
            "mechanical/D-6001",
        ),
        formula=_formula,
    )
)
