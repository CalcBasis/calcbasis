"""mechanical/H-9003 — conduction by residual gas in a vacuum space."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import fraction, own, positive, scope_error
from ._convection import US_ATMOSPHERE, air
from ._cryogenic import kelvin
from ._radiation import AHTT_ENCLOSURE, SIGMA, emissivity

CALC_ID = "mechanical/H-9003"


GAS_CONSTANT = 8.314462618  # J/(mol·K)
GASES = {  # molar mass in g/mol, ratio of the specific heats at room temperature
    "air": (28.9644, 1.4),
    "nitrogen": (28.0134, 1.4),
    "helium": (4.002602, 5.0 / 3.0),
    "hydrogen": (2.01588, 1.405),
    "argon": (39.948, 5.0 / 3.0),
    "carbon_dioxide": (44.0095, 1.29),
    "water_vapor": (18.01528, 1.33),
}
MLI_PAPER = Source(
    title="Analytical Modeling of Variable Density Multilayer Insulation for Cryogenic Storage",
    publisher="NASA Marshall Space Flight Center",
    year=2000,
    license_status="public_domain",
    section="Equation 3 with the constants of air and helium",
    url="https://ntrs.nasa.gov/citations/20000092076",
    note="Read for the equation of conduction in free molecular flow after Corruccini; its constants for air and "
    "helium are used as verification cases.",
)
KNUDSEN = own(
    "Conduction in thin gas between two walls",
    "The limit of free molecular flow follows from the kinetic theory of gases, with the exchange between the two "
    "walls treated like that of radiation; the limit of ordinary conduction from Fourier's law.",
)


def _formula(v, ctx):
    one, two, gap = v["inner_temperature"], v["outer_temperature"], v["gap"] / 1000.0
    rise, mean = abs(one - two), (one + two) / 2.0
    if rise == 0.0:
        raise scope_error(CALC_ID, "both walls have the same temperature.", "Check the temperatures.")
    if v["inner_accommodation"] == 0.0 or v["outer_accommodation"] == 0.0:
        raise scope_error(CALC_ID, "an accommodation coefficient is 0.", "Give a value above 0.")
    areas, reach = 1.0, gap
    if v["shape"] != "plates":
        if v["inner_diameter"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: {v['shape']} need inner_diameter.", hint="Give it or choose plates."
            )
        radius = v["inner_diameter"] / 2000.0
        areas = radius / (radius + gap)
        reach = radius * math.log(1.0 / areas)
        if v["shape"] == "spheres":
            reach, areas = gap * areas, areas**2
    conductivity = v["gas_conductivity"]
    if conductivity is None:
        if v["gas"] != "air":
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: {v['gas']} needs gas_conductivity.",
                hint="Give the conductivity at ordinary pressure and the mean temperature.",
            )
        conductivity = air(mean, 101325.0)["conductivity"]
    molar, ratio = GASES[v["gas"]]
    ratio = v["heat_ratio"] or ratio
    root = math.sqrt(GAS_CONSTANT / (8.0 * math.pi * molar / 1000.0 * v["gauge_temperature"]))
    unit = (ratio + 1.0) / (ratio - 1.0) * root
    factor = 1.0 / (1.0 / v["inner_accommodation"] + areas * (1.0 / v["outer_accommodation"] - 1.0))
    molecular, continuum = unit * factor * v["pressure"] * rise, conductivity * rise / reach
    flux = molecular * continuum / (molecular + continuum)
    out = {
        "gas_flux": flux,
        "molecular_flux": molecular,
        "continuum_flux": continuum,
        "molecular_coefficient": unit,
        "transition_pressure": conductivity / (reach * unit * factor),
        "gas_share": flux / continuum,
    }
    total = flux
    if v["inner_emissivity"] is not None and v["outer_emissivity"] is not None:
        resistance = 1.0 / v["inner_emissivity"] + areas * (1.0 / v["outer_emissivity"] - 1.0)
        out["radiant_flux"] = SIGMA * abs(one**4 - two**4) / resistance
        total += out["radiant_flux"]
    elif (v["inner_emissivity"] is None) != (v["outer_emissivity"] is None):
        raise CalcError("missing_input", f"{CALC_ID}: only one emissivity is given.", hint="Give both or none.")
    out["total_flux"] = total
    if v["inner_area"] is not None:
        out["heat_flow"] = total * v["inner_area"]
    if v["pressure"] > 1000.0 and gap > 0.01:
        ctx.warn("may_convect", "At this pressure and gap the gas can move by natural convection and carry more.")
    if flux > 0.5 * continuum:
        ctx.warn("little_gain", "The pressure is above the transition: the vacuum hardly insulates.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat carried by the residual gas in a vacuum space",
        version="1.0.0",
        summary=(
            "Heat that thin gas carries across a vacuum gap between plates, cylinders or spheres, from free "
            "molecular flow to ordinary conduction, with the radiation beside it and the pressure below which the "
            "vacuum starts to insulate."
        ),
        keywords=(
            "residual gas conduction",
            "vacuum insulation pressure",
            "free molecular conduction",
            "vacuum jacket heat leak",
            "accommodation coefficient",
            "dewar vacuum gas conduction",
            "真空夹层残余气体导热",
            "自由分子导热",
            "真空度对绝热的影响",
            "真空夹套漏热",
            "热适应系数",
            "杜瓦真空",
        ),
        inputs=(
            Param(
                "gas",
                "Gas left in the gap.",
                kind="choice",
                choices=("air", "nitrogen", "helium", "hydrogen", "argon", "carbon_dioxide", "water_vapor"),
            ),
            Param(
                "pressure",
                "Pressure in the gap as read by a gauge at gauge_temperature.",
                unit="Pa",
                symbol="p",
                hard_min=0.0,
                hard_max=1.1e5,
            ),
            Param(
                "shape",
                "Plates, or concentric cylinders or spheres with the cold or warm body inside.",
                kind="choice",
                choices=("plates", "cylinders", "spheres"),
                default="plates",
                default_reason="gap narrow against the size",
            ),
            positive("gap", "Width of the gap.", "mm", "s"),
            positive(
                "inner_diameter", "Diameter of the inner body, for cylinders and spheres.", "mm", "D", required=False
            ),
            kelvin("inner_temperature", "Temperature of the inner body or of one plate.", "T_1"),
            kelvin("outer_temperature", "Temperature of the outer body or of the other plate.", "T_2"),
            fraction(
                "inner_accommodation",
                "Accommodation coefficient of the gas on the inner body; 1 is on the safe side.",
                "a_1",
                default=1.0,
                default_reason="largest possible heat",
            ),
            fraction(
                "outer_accommodation",
                "Accommodation coefficient of the gas on the outer body.",
                "a_2",
                default=1.0,
                default_reason="largest possible heat",
            ),
            kelvin(
                "gauge_temperature",
                "Temperature of the vacuum gauge.",
                "T_g",
                default=300.0,
                default_reason="gauge at room temperature",
            ),
            positive(
                "gas_conductivity",
                "Conductivity of the gas at ordinary pressure and mean temperature; needed for gases other than air.",
                "W/(m*K)",
                "k_g",
                required=False,
            ),
            Param(
                "heat_ratio",
                "Ratio of the specific heats, if not that at room temperature.",
                unit="1",
                symbol="γ",
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=1.67,
                required=False,
            ),
            emissivity("inner_emissivity", "Emissivity of the inner surface.", "ε_1", required=False),
            emissivity("outer_emissivity", "Emissivity of the outer surface.", "ε_2", required=False),
            positive("inner_area", "Area of the inner body, for the heat flow.", "m**2", "A", required=False),
        ),
        outputs=(
            Output("gas_flux", "Heat flux of the gas, per area of the inner body, from warm to cold.", "W/m**2", "q_g"),
            Output("molecular_flux", "Limit of free molecular flow.", "W/m**2", "q_m"),
            Output("continuum_flux", "Limit of ordinary conduction.", "W/m**2", "q_c"),
            Output("molecular_coefficient", "Coefficient of free molecular flow per pressure.", "W/(m**2*K*Pa)", "C"),
            Output(
                "transition_pressure",
                "Pressure at which the two limits are equal: the vacuum halves the conduction.",
                "Pa",
                "p_t",
            ),
            Output("gas_share", "Heat over ordinary conduction.", "1", "x"),
            Output("radiant_flux", "Radiation beside it.", "W/m**2", "q_r"),
            Output("total_flux", "Gas and radiation.", "W/m**2", "q"),
            Output("heat_flow", "Heat over the area of the inner body.", "W", "Q"),
        ),
        formulas=(
            "C = (γ + 1)/(γ − 1)·[R/(8·π·M·T_g)]^(1/2)",
            (
                "F = 1/[1/a_1 + A_1/A_2·(1/a_2 − 1)], A_1/A_2 = 1 (plates), D/(D + 2·s) (cylinders), [D/(D + 2·s)]² "
                "(spheres)"
            ),
            "q_m = C·F·p·Δt",
            "q_c = k_g·Δt/s_e, s_e = s (plates), D/2·ln(1 + 2·s/D) (cylinders), D/2·s/(D/2 + s) (spheres)",
            "1/q_g = 1/q_m + 1/q_c, p_t = p·q_c/q_m, x = q_g/q_c",
            "q_r = σ·|T_1⁴ − T_2⁴|/[1/ε_1 + A_1/A_2·(1/ε_2 − 1)]",
        ),
        assumptions=(
            (
                "Between the limits the resistances of the two are added, which is the usual temperature jump at the "
                "walls."
            ),
            "The ratio of specific heats is that at room temperature unless given.",
        ),
        limitations=(
            (
                "Accommodation is close to 1 for heavy gases on technical surfaces, much lower for helium and "
                "hydrogen on clean metal, and rises on cold surfaces: measure or stay with 1."
            ),
            (
                "No convection: at pressures of about 1 kPa and more in wide gaps the gas starts to move and carries "
                "more."
            ),
            "The gauge reads its own gas right only: many gauges are set for nitrogen.",
            "A gap filled with powder, foam or shields behaves differently, see mechanical/H-9001.",
        ),
        sources=(
            KNUDSEN,
            MLI_PAPER,
            US_ATMOSPHERE,
            AHTT_ENCLOSURE,
        ),
        related=(
            "mechanical/H-9001",
            "mechanical/H-9008",
            "mechanical/H-4003",
            "mechanical/Q-8302",
        ),
        formula=_formula,
    )
)
