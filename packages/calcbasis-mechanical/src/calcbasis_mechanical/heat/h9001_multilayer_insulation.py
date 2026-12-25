"""mechanical/H-9001 — heat through multilayer insulation in vacuum."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import positive, scope_error
from ._cryogenic import kelvin
from ._radiation import emissivity

CALC_ID = "mechanical/H-9001"


TORR = 133.322368  # Pa
LOCKHEED = Source(
    title="Analytical Modeling and Test Correlation of Variable Density Multilayer Insulation for Cryogenic Storage",
    publisher="NASA Marshall Space Flight Center (NASA/TM-2004-213175)",
    year=2004,
    license_status="public_domain",
    section="Section 4.2, equations 6 to 13",
    url="https://ntrs.nasa.gov/citations/20040121015",
    note="Read for the Lockheed equation and its form for Dacron net, for their coefficients and for the comparison "
    "with tests.",
)


def _formula(v, ctx):
    hot, cold, count, density = v["warm_temperature"], v["cold_temperature"], v["shields"], v["layer_density"]
    if hot <= cold:
        raise scope_error(CALC_ID, "the warm face is not warmer than the cold face.", "Check the temperatures.")
    if hot > 400.0:
        raise scope_error(CALC_ID, f"the warm face at {hot:.4g} K is beyond the tests.", "Stay at 400 K or below.")
    if not 2.0 <= density <= 60.0:
        raise scope_error(CALC_ID, f"{density:.4g} layers per cm is outside 2 to 60.", "Check the layer density.")
    rise, mean = hot - cold, (hot + cold) / 2.0
    if v["spacer"] == "glass_tissue":
        solid, open_sheet = 7.30e-8 * mean, 7.07e-10
    else:
        solid, open_sheet = 2.4e-4 * (0.017 + 7e-6 * (800.0 - mean) + 0.0228 * math.log(mean)), 4.944e-10
    factor = v["installation_factor"]
    spacer = factor * solid * density**2.63 * rise / count
    radiant = factor * open_sheet * v["shield_emissivity"] * (hot**4.67 - cold**4.67) / count
    gas = factor * 1.46e4 * v["pressure"] / TORR * (hot**0.52 - cold**0.52) / count
    if v["pressure"] > 0.05:
        ctx.warn("poor_vacuum", "At this pressure the gas is no longer in free molecular flow: the flux is overstated.")
    elif gas > spacer + radiant:
        ctx.warn("gas_leads", "The residual gas carries more than half of the heat: improve the vacuum.")
    flux, thickness = spacer + radiant + gas, count / density / 100.0
    ratio = ((radiant + gas) / (1.63 * spacer)) ** (1.0 / 2.63)
    out = {
        "heat_flux": flux,
        "spacer_flux": spacer,
        "radiant_flux": radiant,
        "gas_flux": gas,
        "thickness": thickness * 1000.0,
        "effective_conductivity": flux * thickness / rise * 1000.0,
        "best_density": density * ratio,
        "best_flux": spacer * ratio**1.63 + (radiant + gas) / ratio,
    }
    if v["area"] is not None:
        out["heat_flow"] = flux * v["area"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Multilayer insulation in vacuum: heat flux by the Lockheed equation",
        version="1.0.0",
        summary=(
            "Heat that passes a blanket of reflecting shields and spacers in vacuum, split into conduction "
            "through the spacers, radiation and residual gas, with the best layer density for the same thickness."
        ),
        keywords=(
            "multilayer insulation heat flux",
            "MLI heat leak",
            "lockheed equation MLI",
            "superinsulation cryogenic",
            "layer density MLI",
            "liquid hydrogen tank insulation",
            "多层绝热",
            "多层绝热漏热",
            "超级绝热",
            "低温真空多层绝热",
            "层密度",
            "液氢储罐绝热",
        ),
        inputs=(
            Param(
                "spacer",
                "Spacer between the perforated aluminized shields: glass tissue (shields with small holes, 1 % open), or Dacron net (large holes, 2 % open).",
                kind="choice",
                choices=("glass_tissue", "dacron_net"),
            ),
            Param("shields", "Number of shields.", unit="1", symbol="N", hard_min=2, hard_max=300, whole=True),
            positive("layer_density", "Layers per thickness of the blanket.", "1/cm", "n"),
            kelvin("warm_temperature", "Temperature of the warm face.", "T_h"),
            kelvin("cold_temperature", "Temperature of the cold face.", "T_c"),
            Param(
                "pressure",
                "Pressure of the residual gas (nitrogen) between the shields.",
                unit="Pa",
                symbol="p",
                hard_min=0.0,
                default=0.0,
                default_reason="gas left out: vacuum better than about 1e-4 Pa",
            ),
            emissivity(
                "shield_emissivity",
                "Emissivity of the shields.",
                "ε",
                default=0.04,
                default_reason="value of the source for aluminized film",
            ),
            Param(
                "installation_factor",
                "Heat flux of the installed blanket over that of the equation, for seams, edges and compression.",
                unit="1",
                symbol="f",
                hard_min=1.0,
                default=1.0,
                default_reason="blanket as in the laboratory",
            ),
            positive("area", "Area covered.", "m**2", "A", required=False),
        ),
        outputs=(
            Output("heat_flux", "Heat flux through the blanket.", "W/m**2", "q"),
            Output("spacer_flux", "Part conducted by the spacers.", "W/m**2", "q_s"),
            Output("radiant_flux", "Part radiated between the shields.", "W/m**2", "q_r"),
            Output("gas_flux", "Part conducted by the gas.", "W/m**2", "q_g"),
            Output("thickness", "Thickness of the blanket.", "mm", "s"),
            Output(
                "effective_conductivity",
                "Conductivity of a solid layer of the same thickness and flux.",
                "mW/(m*K)",
                "k_e",
            ),
            Output("best_density", "Layer density with the least flux at the same thickness.", "1/cm", "n_b"),
            Output("best_flux", "Heat flux with that density.", "W/m**2", "q_b"),
            Output("heat_flow", "Heat through the area.", "W", "Q"),
        ),
        formulas=(
            "Glass tissue: q_s = 7.30·10⁻⁸·n^2.63·T_m·(T_h − T_c)/N, q_r = 7.07·10⁻¹⁰·ε·(T_h^4.67 − T_c^4.67)/N",
            (
                "Dacron net: q_s = 2.4·10⁻⁴·k_s·n^2.63·(T_h − T_c)/N, k_s = 0.017 + 7·10⁻⁶·(800 − T_m) + "
                "0.0228·ln(T_m), q_r = 4.944·10⁻¹⁰·ε·(T_h^4.67 − T_c^4.67)/N"
            ),
            "q_g = 1.46·10⁴·(p/133.322)·(T_h^0.52 − T_c^0.52)/N, T_m = (T_h + T_c)/2, n in 1/cm",
            "q = f·(q_s + q_r + q_g), s = N/n, k_e = q·s/(T_h − T_c)",
            "n_b = [(q_r + q_g)/(1.63·q_s)]^(1/2.63)·n: least q at the same s",
        ),
        assumptions=(
            "The layers lie loose and evenly, as in the tests behind the equation.",
            "The gas is in free molecular flow: pressures well below 0.01 Pa between the shields.",
        ),
        limitations=(
            (
                "The equation is a fit to tests of flat and tank blankets. In tank tests with hydrogen a blanket of "
                "45 shields let 0.22 W/m² to 0.28 W/m² through from 305 K, where the equation gives 0.28, but 0.08 "
                "W/m² to 0.11 W/m² from 164 K, where it gives 0.06."
            ),
            (
                "Installed blankets leak more than laboratory ones, often several times more at seams and "
                "penetrations: set installation_factor from tests of like blankets."
            ),
            (
                "Glass tissue has a rather larger radiation term than closed shields, because the holes let radiation "
                "through."
            ),
        ),
        sources=(LOCKHEED,),
        related=(
            "mechanical/H-4003",
            "mechanical/H-9003",
            "mechanical/H-9008",
        ),
        formula=_formula,
    )
)
