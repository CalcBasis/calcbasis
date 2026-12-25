"""mechanical/H-3207 — mixed forced and natural convection on an upright wall."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._common import positive, scope_error, temperature
from ._convection import (
    AHTT_NATURAL,
    AHTT_PLATE,
    FLUID,
    FLUID_TEMPERATURE,
    GRAVITY,
    VELOCITY,
    prandtl,
    reynolds,
    vertical_plate_any,
)
from .h3001_flat_plate import _formula as plate_flow

CALC_ID = "mechanical/H-3207"


SIEBERS = Source(
    title="Experimental mixed convection heat transfer from a large, vertical surface in a horizontal flow, SAND83-8225",
    publisher="D. L. Siebers, R. G. Schwind and R. J. Moffat, Sandia National Laboratories",
    year=1983,
    license_status="method_cited",
    section="Summary, equations 4-6 to 4-9",
    url="https://www.osti.gov/servlets/purl/5873492",
    note="Read for the rule that joins both coefficients, its exponent of 3.2, its accuracy, and the limits 0.7 and "
    "10 between forced, mixed and natural convection.",
)


def _formula(v, ctx):
    height, length = v["height"] / 1000.0, v["length"] / 1000.0
    ts, tf = v["surface_temperature"], v["fluid_temperature"]
    kelvin = (ts + tf) / 2.0 + 273.15
    if kelvin <= 0.0:
        raise scope_error(CALC_ID, "the gas is at absolute zero.", "Check the temperatures.")
    pr = prandtl(v)
    if not 0.6 <= pr <= 1.0:
        raise scope_error(
            CALC_ID, f"the Prandtl number {pr:.3g} is not that of a gas.", "The expansion is that of a gas."
        )
    plate = {**v, "heating": "temperature", "width": v["height"], "heat_flux": None}
    forced = plate_flow(plate, ctx)["mean_coefficient"]
    nu = v["dynamic_viscosity"] / 1000.0 / v["density"]
    gr = GRAVITY / kelvin * abs(ts - tf) * height**3 / nu**2
    natural = vertical_plate_any(gr * pr, pr) * v["conductivity"] / height if gr > 0.0 else 0.0
    if gr * pr > 1e12:
        ctx.warn("rayleigh_range", "The Rayleigh number is above 1e12, the end of the equation for natural convection.")
    re, a = reynolds(v, length), v["exponent"]
    top = max(forced, natural)
    h = top * ((forced / top) ** a + (natural / top) ** a) ** (1.0 / a)
    ratio = gr / re**2
    return {
        "coefficient": h,
        "heat_flow": h * length * height * (ts - tf),
        "forced_coefficient": forced,
        "natural_coefficient": natural,
        "buoyancy_ratio": ratio,
        "grashof": gr,
        "reynolds": re,
        "regime": 1 if ratio < 0.7 else 2 if ratio <= 10.0 else 3,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Upright wall in a level wind: mixed forced and natural convection",
        version="1.0.0",
        summary=(
            "Mean heat transfer coefficient and heat loss of a warm or cold upright wall along which a gas blows "
            "level, when wind and buoyancy both count, and which of the two rules."
        ),
        keywords=(
            "mixed convection vertical wall",
            "combined forced and free convection",
            "wind and natural convection heat loss wall",
            "Richardson number heat transfer",
            "Gr/Re2 criterion",
            "receiver convection loss",
            "混合对流",
            "自然对流与强制对流并存",
            "竖壁横风换热",
            "炉墙有风散热",
            "理查森数",
            "复合对流换热系数",
        ),
        inputs=(
            VELOCITY,
            positive("length", "Length of the wall along the stream.", "mm", "L"),
            positive("height", "Height of the wall.", "mm", "H"),
            temperature("surface_temperature", "Temperature of the wall.", "t_s"),
            FLUID_TEMPERATURE,
            *FLUID,
            Param(
                "transition_reynolds",
                "Reynolds number at which the forced boundary layer starts to turn turbulent.",
                unit="1",
                symbol="Re_l",
                hard_min=30000.0,
                hard_max=500000.0,
                default=100000.0,
                default_reason="upper end of the usual range in practical, disturbed streams",
            ),
            Param(
                "exponent",
                "Exponent that joins both coefficients.",
                unit="1",
                symbol="a",
                hard_min=2.0,
                hard_max=6.0,
                default=3.2,
                default_reason="best fit of the tests in the source",
            ),
        ),
        outputs=(
            Output("coefficient", "Mean heat transfer coefficient.", "W/(m**2*K)", "h"),
            Output("heat_flow", "Heat flow from the wall to the gas.", "W", "Q"),
            Output("forced_coefficient", "Coefficient of the wind alone.", "W/(m**2*K)", "h_f"),
            Output("natural_coefficient", "Coefficient of natural convection alone.", "W/(m**2*K)", "h_n"),
            Output(
                "buoyancy_ratio",
                "Grashof number on the height over the square of the Reynolds number on the length.",
                "1",
                "Ri",
            ),
            Output("grashof", "Grashof number on the height.", "1", "Gr_H"),
            Output("reynolds", "Reynolds number on the length.", "1", "Re_L"),
            Output("regime", "1 forced, 2 mixed, 3 natural.", "1", "m"),
        ),
        formulas=(
            "h = (h_f^a + h_n^a)^(1/a)",
            "Q = h·L·H·(t_s − t_f)",
            "Re_L = ρ·v·L/μ, Gr_H = g·β·|t_s − t_f|·H³·(ρ/μ)², β = 1/T_m",
            "h_n = {0.825 + 0.387·Ra^(1/6)/[1 + (0.492/Pr)^(9/16)]^(8/27)}²·k/H, Ra = Gr_H·Pr",
            "Ri = Gr_H/Re_L²; m = 1 (Ri < 0.7), m = 2 (0.7 ≤ Ri ≤ 10), m = 3 (Ri > 10)",
        ),
        assumptions=(
            (
                "A smooth upright plane wall of one temperature, with an ideal gas that blows along it at a right "
                "angle to the lift."
            ),
            "h_f is the mean coefficient of mechanical/H-3001 for an even temperature.",
            "The properties are those at the mean of wall and gas temperature.",
        ),
        limitations=(
            (
                "The rule was found in tests with air on a wall 3 m high and long, up to 600 °C and 6 m/s, and met "
                "them within 3 % on the average when properties and single coefficients were chosen as in the source. "
                "The single coefficients used here come from a textbook, which adds their own error."
            ),
            (
                "It holds for a stream across the lift. A stream upwards helps, a stream downwards hinders the lift; "
                "then other exponents hold and a downward stream can give less than either alone."
            ),
            "Wind that hits a building at an angle, corners and rough walls give higher values.",
        ),
        sources=(
            SIEBERS,
            AHTT_PLATE,
            AHTT_NATURAL,
        ),
        related=(
            "mechanical/H-3001",
            "mechanical/H-3201",
            "mechanical/P-801",
        ),
        formula=_formula,
    )
)
