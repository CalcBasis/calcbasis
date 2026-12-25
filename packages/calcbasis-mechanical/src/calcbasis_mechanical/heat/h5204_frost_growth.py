"""mechanical/H-5204 — frost on a cold plate in moist air."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import fraction, positive, saturation_pressure, scope_error
from ._convection import air

CALC_ID = "mechanical/H-5204"


KANDULA = Source(
    title="Frost growth and densification in laminar flow over flat surfaces",
    publisher="M. Kandula, NASA Kennedy Space Center",
    year=2011,
    license_status="method_cited",
    section="Equations 2, 3, 12 to 20, section 4",
    url="https://ntrs.nasa.gov/citations/20110009969",
    note="Read for the density, the conductivity, the balance of the layer, the coefficients and the properties; the "
    "model results printed for the tests of Cheng and Wu are used as verification cases.",
)
POROUS = Source(
    title="Correlation of water frost porosity in laminar flow over flat surfaces",
    publisher="M. Kandula, NASA Kennedy Space Center",
    year=2011,
    license_status="method_cited",
    section="Equations 7 to 12",
    url="https://ntrs.nasa.gov/citations/20110011501",
    note="Read for the Reynolds number of 100 000 that scales the density of the frost.",
)
PRESSURE, ICE, VAPOR = 101325.0, 917.0, 461.52
STEPS = 150


def _vapor(t: float) -> float:
    p = saturation_pressure(CALC_ID, t)
    return 0.622 * p / (PRESSURE - p)


def _heat(kelvin: float) -> float:
    """Heat of sublimation in J/kg."""
    return 2.833e6 - 108.3 * (1.8 * (kelvin - 273.16) + 32.0)


def _conductivity(t: float, density: float) -> float:
    kelvin, solid = t + 273.15, density / ICE
    spread = 2.11e-5 * (kelvin / 273.15) ** 1.94
    vapor = _heat(kelvin) ** 2 * spread * 1.608 * saturation_pressure(CALC_ID, t) / (VAPOR**2 * kelvin**3)
    gas = 2.0 * air(kelvin, PRESSURE)["conductivity"] + vapor
    b, z, root = 2.5 * (solid / (1.0 - solid)) ** (10.0 / 9.0), gas * kelvin / 630.0, math.sqrt(solid)
    rest = 1.0 - z * b
    core = (1.0 - z) * b / rest**2 * math.log(1.0 / (z * b)) - (b + 1.0) / 2.0 - (b - 1.0) / rest
    return gas * (1.0 - root + 2.0 * root / rest * core)


def _formula(v, ctx):
    tf, tw, length = v["air_temperature"], v["plate_temperature"], v["length"] / 1000.0
    if tf <= tw:
        raise scope_error(CALC_ID, "the air is not warmer than the plate.", "Check the temperatures.")
    pressure = v["humidity"] * saturation_pressure(CALC_ID, tf)
    wet = 0.622 * pressure / (PRESSURE - pressure)
    if wet <= _vapor(tw):
        raise scope_error(CALC_ID, "the air is too dry for frost at this plate temperature.", "No frost forms.")
    film, free = air((tf + tw) / 2.0 + 273.15, PRESSURE), air(tf + 273.15, PRESSURE)
    re = v["velocity"] * length / free["kinematic"]
    if re > 1e5:
        raise scope_error(
            CALC_ID, f"the Reynolds number {re:.4g} is above 100 000.", "The model holds for laminar flow."
        )
    h = (
        0.664
        * math.sqrt(v["velocity"] * length / film["kinematic"])
        * film["prandtl"] ** (1.0 / 3.0)
        * film["conductivity"]
        / length
    )
    move, loose = h / film["specific_heat"], 1.0 - math.sqrt(re / 1e5)

    def state(ts, mass, thick, step):
        """Error of the surface temperature and the layer that belongs to it at the end of a step."""
        share = (ts - tw) / -tw
        density = ICE * 0.5 * share * math.exp(-(0.376 + 1.5 * (1.0 - share)) * loose)
        gain = move * (wet - _vapor(ts))
        now = (mass + gain * step) / density
        middle = (ts + tw) / 2.0
        k, r = _conductivity(middle, density), _heat(middle + 273.15)
        flux = h * (tf - ts) + 0.5 * r * (gain + density * (now - thick) / step)
        return ts - tw - now / k * flux, now, density, k, h * (tf - ts) + r * gain, mass + gain * step

    end, mass, thick, before = v["time"] * 60.0, 0.0, 0.0, 0.0
    top, last = min(tf, 0.0), None
    for n in range(1, STEPS + 1):
        now = end * (n / STEPS) ** 2
        step = now - before
        low, high = tw, top
        if state(high, mass, thick, step)[0] < 0.0:
            ctx.warn(
                "surface_melts",
                "The surface of the frost comes to 0 °C before this time; the results hold for time_reached.",
            )
            break
        for _ in range(45):
            middle = (low + high) / 2.0
            low, high = (middle, high) if state(middle, mass, thick, step)[0] < 0.0 else (low, middle)
        last = state(high, mass, thick, step)
        _, thick, density, k, flux, mass = last
        surface, before = high, now
    if last is None:
        raise scope_error(CALC_ID, "the frost melts right away.", "The air is too warm and wet for a layer of frost.")
    return {
        "thickness": thick * 1000.0,
        "density": density,
        "mass": mass,
        "surface_temperature": surface,
        "frost_conductivity": k,
        "resistance": thick / k,
        "heat_flux": flux,
        "clean_flux": h * (tf - tw) + _heat(tw + 273.15) * move * (wet - _vapor(tw)),
        "coefficient": h,
        "reynolds": re,
        "time_reached": before / 60.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Frost on a cold plate: thickness, density and heat flux over time",
        version="1.0.0",
        summary=(
            "Growth of the layer of frost on a flat cold surface along which moist air flows: thickness, density, "
            "mass, conductivity and surface temperature after a given time, and how much it lowers the heat flux."
        ),
        keywords=(
            "frost growth cold plate",
            "frost thickness calculation",
            "frost density",
            "frost thermal conductivity",
            "evaporator frosting",
            "frost thermal resistance",
            "结霜厚度",
            "霜层密度",
            "霜层导热系数",
            "冷表面结霜",
            "蒸发器结霜",
            "霜层热阻",
        ),
        inputs=(
            positive("length", "Length of the plate along the stream.", "mm", "L"),
            positive("velocity", "Velocity of the air.", "m/s", "v"),
            Param(
                "air_temperature", "Temperature of the air.", unit="degC", symbol="t_f", hard_min=-20.0, hard_max=50.0
            ),
            fraction("humidity", "Relative humidity of the air; below 0 °C over ice.", "RH"),
            Param(
                "plate_temperature",
                "Temperature of the cold surface.",
                unit="degC",
                symbol="t_w",
                hard_min=-60.0,
                hard_max=-0.5,
            ),
            Param(
                "time",
                "Time since the plate was clean.",
                unit="min",
                symbol="τ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=6000.0,
            ),
        ),
        outputs=(
            Output("thickness", "Thickness of the frost.", "mm", "x"),
            Output("density", "Mean density of the frost.", "kg/m**3", "ρ_f"),
            Output("mass", "Mass of the frost per area.", "kg/m**2", "M"),
            Output("surface_temperature", "Temperature of the surface of the frost.", "degC", "t_s"),
            Output("frost_conductivity", "Thermal conductivity of the frost.", "W/(m*K)", "k_f"),
            Output("resistance", "Thermal resistance of the frost.", "m**2*K/W", "R_f"),
            Output(
                "heat_flux", "Heat flux into the plate at the end, with the heat of the freezing vapour.", "W/m**2", "q"
            ),
            Output("clean_flux", "Heat flux of the clean plate at the start.", "W/m**2", "q_0"),
            Output("coefficient", "Heat transfer coefficient of the air.", "W/(m**2*K)", "h"),
            Output("reynolds", "Reynolds number on the length of the plate.", "1", "Re"),
            Output("time_reached", "Time up to which the results hold.", "min", "τ_e"),
        ),
        formulas=(
            "ρ_f = 917·0.5·θ·e^{−[0.376 + 1.5·(1 − θ)]·(1 − ξ^(1/2))}, θ = (t_s − t_w)/(0 °C − t_w), ξ = Re/10⁵",
            (
                "k_f = k_e·{1 − (1 − ψ)^(1/2) + 2·(1 − ψ)^(1/2)/(1 − ζ·B)·[(1 − ζ)·B/(1 − ζ·B)²·ln(1/(ζ·B)) − (B + "
                "1)/2 − (B − 1)/(1 − ζ·B)]}"
            ),
            "ψ = 1 − ρ_f/917, B = 2.5·[(1 − ψ)/ψ]^(10/9), ζ = k_e/k_i, k_i = 630/T, k_e = 2·k_a + k_d",
            "k_d = 1.608·r²·D_v·p_s/(R_v²·T³), D_v = 2.11·10⁻⁵·(T/273.15)^1.94",
            "h = 0.664·Re^(1/2)·Pr^(1/3)·k/L, h_m = h/c",
            "ω = 0.622·p/(P − p)",
            "dM/dτ = h_m·(ω_f − ω_s), x = M/ρ_f",
            "t_s − t_w = x/k_f·{h·(t_f − t_s) + r/2·[dM/dτ + ρ_f·dx/dτ]}",
            "q = h·(t_f − t_s) + r·dM/dτ, R_f = x/k_f",
        ),
        assumptions=(
            "Laminar flow along a flat plate of one temperature; the results are means over its length.",
            (
                "The air at the surface of the frost is saturated over ice. Half of the vapour that does not add "
                "thickness freezes inside the layer."
            ),
            "Pressure of the atmosphere at sea level, 101.325 kPa.",
        ),
        limitations=(
            (
                "Holds for Reynolds numbers below 10⁵. In tests of others the model met thickness and density mostly "
                "within 10 to 25 %."
            ),
            (
                "When the surface of the frost comes to 0 °C it melts and freezes again and turns to dense ice; the "
                "calculation stops there with a warning."
            ),
            (
                "Fins, tubes and narrow channels, in which the frost slows the air, need more than this. In still air "
                "use mechanical/H-3209 for the start."
            ),
        ),
        sources=(
            KANDULA,
            POROUS,
        ),
        related=(
            "mechanical/H-3209",
            "mechanical/H-5202",
            "mechanical/H-3001",
        ),
        formula=_formula,
    )
)
