"""mechanical/H-3204 — natural convection in a tilted flat gas layer."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import positive, scope_error, temperature
from ._convection import air
from ._gaslayer import LBL_GLAZING, nusselt, pure, rayleigh
from ._radiation import ZERO, emissive_power, emissivity

CALC_ID = "mechanical/H-3204"


HOLLANDS = Source(
    title="Studies on methods of reducing heat losses from flat plate solar collectors, annual progress report, "
    "COO-2597-1",
    publisher="K. G. T. Hollands, University of Waterloo Research Institute",
    year=1975,
    license_status="method_cited",
    section="Equation for the inclined air layer",
    url="https://www.osti.gov/servlets/purl/5004874",
    note="Read for the equation for layers tilted up to 60° and for its range and accuracy.",
)


def _formula(v, ctx):
    t1, t2 = v["warm_temperature"], v["cold_temperature"]
    if t1 < t2:
        raise scope_error(CALC_ID, "the warm plate is colder than the cold one.", "Exchange them and set warm_side.")
    mean, gap = (t1 + t2) / 2.0, v["gap"] / 1000.0
    kelvin = mean + ZERO
    names = ("conductivity", "kinematic_viscosity", "prandtl")
    if v["gas"] == "other":
        if any(v[n] is None for n in names):
            raise CalcError(
                "missing_input", f"{CALC_ID}: another gas needs {', '.join(names)}.", hint="Give its properties."
            )
        gas = (1.0, v["conductivity"], v["kinematic_viscosity"] * 1e-6, v["prandtl"])
    elif v["gas"] == "air":
        if not -170.0 <= mean <= 1600.0:
            raise scope_error(CALC_ID, "the air is outside -170 to 1600 °C.", "Give the properties of the gas.")
        p = air(kelvin, 101325.0)
        gas = (1.0, p["conductivity"], p["kinematic"], p["prandtl"])
    else:
        if not -60.0 <= mean <= 100.0:
            raise scope_error(CALC_ID, "the gas is outside -60 to 100 °C.", "Give its properties as another gas.")
        gas = pure(v["gas"], mean)
    ra = rayleigh(gas, kelvin, t1 - t2, gap)
    tilt = v["tilt"] if v["warm_side"] == "lower" else 180.0 - v["tilt"]
    nu = nusselt(ra, tilt)
    if ra > (1e5 if tilt < 60.0 else 2e5):
        ctx.warn("rayleigh_range", "The Rayleigh number is above the tests behind the equation.")
    if v["height"] is not None and v["height"] < 40.0 * v["gap"]:
        ctx.warn("short_layer", "The layer is shorter than 40 gaps: its ends change the flow.")
    hc = nu * gas[1] / gap
    out = {
        "convection_coefficient": hc,
        "nusselt": nu,
        "rayleigh": ra,
        "convection_flux": hc * (t1 - t2),
        "resistance": 1.0 / hc,
    }
    e1, e2 = v["warm_emissivity"], v["cold_emissivity"]
    if (e1 is None) != (e2 is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: the radiation needs both emissivities.", hint="Give both or none."
        )
    if e1 is not None:
        a, b = t1 + ZERO, t2 + ZERO
        hr = emissive_power(0.0) / ZERO**4 * (a * a + b * b) * (a + b) / (1.0 / e1 + 1.0 / e2 - 1.0)
        out["radiation_coefficient"] = hr
        out["total_coefficient"] = hc + hr
        out["total_flux"] = (hc + hr) * (t1 - t2)
        out["resistance"] = 1.0 / (hc + hr)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flat gas layer at any tilt: convection, radiation and resistance",
        version="1.0.0",
        summary=(
            "Heat through a flat gap filled with air, argon, krypton or another gas between two plates, level, "
            "tilted or upright, with the warm plate below or above: solar collectors, skylights, double roofs, "
            "cavity walls."
        ),
        keywords=(
            "tilted air gap natural convection",
            "inclined air layer Nusselt number",
            "Hollands correlation",
            "solar collector glass cover convection",
            "air cavity thermal resistance",
            "horizontal air layer heated from below",
            "倾斜空气夹层",
            "空气间层自然对流",
            "集热器盖板间换热",
            "封闭空气层热阻",
            "夹层努塞尔数",
            "水平空气夹层下热上冷",
        ),
        inputs=(
            Param(
                "tilt",
                "Tilt of the layer from the horizontal: 0 level, 90° upright.",
                unit="deg",
                symbol="φ",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "warm_side",
                "Plate that is warmer; for an upright layer either.",
                kind="choice",
                choices=("lower", "upper"),
                default="lower",
                default_reason="the gas is set in motion",
            ),
            positive("gap", "Distance between the plates.", "mm", "s"),
            temperature("warm_temperature", "Temperature of the warm plate.", "t_1"),
            temperature("cold_temperature", "Temperature of the cold plate.", "t_2"),
            Param(
                "gas",
                "Gas in the gap, at the pressure of the atmosphere; other with its properties.",
                kind="choice",
                choices=("air", "argon", "krypton", "other"),
                default="air",
                default_reason="usual filling",
            ),
            positive("conductivity", "Thermal conductivity of the other gas.", "W/(m*K)", "k", required=False),
            positive("kinematic_viscosity", "Kinematic viscosity of the other gas.", "mm**2/s", "ν", required=False),
            Param(
                "prandtl",
                "Prandtl number of the other gas.",
                unit="1",
                symbol="Pr",
                hard_min=0.5,
                hard_max=1.0,
                required=False,
            ),
            positive(
                "height", "Length of the layer up the slope, to check that it is thin.", "mm", "H", required=False
            ),
            emissivity("warm_emissivity", "Emissivity of the warm plate, for the radiation.", "ε_1", required=False),
            emissivity("cold_emissivity", "Emissivity of the cold plate, for the radiation.", "ε_2", required=False),
        ),
        outputs=(
            Output(
                "convection_coefficient",
                "Coefficient of conduction and convection through the gas.",
                "W/(m**2*K)",
                "h_c",
            ),
            Output("nusselt", "Nusselt number: 1 for still gas.", "1", "Nu"),
            Output("rayleigh", "Rayleigh number on the gap.", "1", "Ra"),
            Output("convection_flux", "Heat flux through the gas.", "W/m**2", "q_c"),
            Output("radiation_coefficient", "Coefficient of the radiation.", "W/(m**2*K)", "h_r"),
            Output("total_coefficient", "Coefficient of gas and radiation.", "W/(m**2*K)", "h_t"),
            Output("total_flux", "Heat flux by gas and radiation.", "W/m**2", "q"),
            Output(
                "resistance",
                "Thermal resistance of the layer, with the radiation if emissivities are given.",
                "m**2*K/W",
                "R",
            ),
        ),
        formulas=(
            "Ra = g·β·(t_1 − t_2)·s³·Pr/ν², β = 1/T_m",
            "φ_1 = φ (warm plate below), φ_1 = 180° − φ (warm plate above)",
            (
                "Nu = 1 + 1.44·[1 − 1708/(Ra·cos φ_1)]·[1 − 1708·(sin 1.8·φ_1)^1.6/(Ra·cos φ_1)] + [(Ra·cos "
                "φ_1/5830)^(1/3) − 1] (φ_1 ≤ 60°)"
            ),
            "Nu_v = [1 + (0.0303·Ra^0.402)^11]^(1/11) (φ_1 = 90°)",
            "Nu = Nu_60 + (φ_1 − 60°)/30°·(Nu_v − Nu_60) (60° < φ_1 < 90°)",
            "Nu = 1 + (Nu_v − 1)·sin φ_1 (φ_1 > 90°)",
            "h_c = Nu·k/s, q_c = h_c·(t_1 − t_2)",
            "h_r = σ·(T_1⁴ − T_2⁴)/[(1/ε_1 + 1/ε_2 − 1)·(T_1 − T_2)]",
            "h_t = h_c + h_r, q = h_t·(t_1 − t_2), R = 1/h_t",
        ),
        assumptions=(
            "Large parallel plates, each with one temperature, with a closed gap of even width.",
            (
                "In the equation for tilts up to 60° the first and the last square bracket count as 0 when they are "
                "negative."
            ),
            "The properties are those at the mean temperature.",
        ),
        limitations=(
            (
                "The equation up to 60° was fitted to tests with air for Ra up to 10⁵ and holds within 5 % for long "
                "layers; the one for upright layers for Ra up to 2·10⁵ and a height of at least 40 gaps. Warnings are "
                "given outside."
            ),
            "Between 60° and 90° the values are interpolated.",
            "Honeycombs, fins and spacers in the gap change the flow and conduct heat themselves.",
            "For cavity walls to the Chinese code use mechanical/H-7004.",
        ),
        sources=(
            LBL_GLAZING,
            HOLLANDS,
        ),
        related=(
            "mechanical/H-3201",
            "mechanical/H-3205",
            "mechanical/H-4001",
            "mechanical/H-4305",
            "mechanical/H-7206",
        ),
        formula=_formula,
    )
)
