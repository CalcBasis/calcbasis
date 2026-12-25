"""mechanical/H-3205 — natural convection between horizontal concentric cylinders."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import own, positive, scope_error, temperature
from ._convection import GRAVITY, US_ATMOSPHERE, air
from ._radiation import ZERO, emissive_power, emissivity

CALC_ID = "mechanical/H-3205"


SANDIA = Source(
    title="CFD calculation of internal natural convection in the annulus between horizontal concentric cylinders, "
    "SAND2002-3132",
    publisher="N. D. Francis, M. T. Itamura, S. W. Webb and D. L. James, Sandia National Laboratories",
    year=2002,
    license_status="method_cited",
    section="Section 2.3, equations 14 to 22",
    url="https://www.osti.gov/servlets/purl/805831",
    note="Read for the equations of Kuehn and Goldstein (1978) and their range; the report compares them with "
    "computed flows.",
)
GREY = own(
    "Radiation between long concentric cylinders",
    "Derived from the balance of two grey surfaces that see only each other.",
)


def _blend(a: float, b: float) -> float:
    """(a^15 + b^15)^(1/15) without overflow."""
    top = max(a, b)
    return top * ((a / top) ** 15 + (b / top) ** 15) ** (1.0 / 15.0) if top > 0.0 else 0.0


def _inner(ra: float) -> float:
    x = _blend(0.5 * ra**0.25, 0.12 * ra ** (1.0 / 3.0))
    return 2.0 / math.log1p(2.0 / x) if x > 0.0 else 0.0


def _outer(ra: float) -> float:
    x = _blend(ra**0.25, 0.12 * ra ** (1.0 / 3.0))
    return -2.0 / math.log1p(-2.0 / x) if x > 2.0 else 0.0


def _formula(v, ctx):
    di, do = v["inner_diameter"] / 1000.0, v["outer_diameter"] / 1000.0
    if do <= di * (1.0 + 1e-6):
        raise scope_error(CALC_ID, "there is no gap between the cylinders.", "The outer diameter has to be larger.")
    ti, to = v["inner_temperature"] + ZERO, v["outer_temperature"] + ZERO
    if min(ti, to) <= 0.0:
        raise scope_error(CALC_ID, "a surface is at absolute zero.", "Check the temperatures.")
    names = ("conductivity", "kinematic_viscosity", "prandtl")
    if v["gas"] == "other" and any(v[n] is None for n in names):
        raise CalcError(
            "missing_input", f"{CALC_ID}: another gas needs {', '.join(names)}.", hint="Give its properties."
        )

    def gas(kelvin):
        """Conductivity and g·β·Pr/ν² at a temperature."""
        if v["gas"] == "air":
            p = air(kelvin, v["pressure"] * 1000.0)
            return p["conductivity"], GRAVITY / kelvin * p["prandtl"] / p["kinematic"] ** 2
        return v["conductivity"], GRAVITY / kelvin * v["prandtl"] / (v["kinematic_viscosity"] * 1e-6) ** 2

    def layers(bulk):
        a = _inner(gas((ti + bulk) / 2.0)[1] * abs(ti - bulk) * di**3)
        return a, _outer(gas((to + bulk) / 2.0)[1] * abs(bulk - to) * do**3)

    if v["gas"] == "air" and not 100.0 <= (ti + to) / 2.0 <= 1900.0:
        raise scope_error(CALC_ID, "the air is outside -170 to 1600 °C.", "Give the properties of the gas.")
    low, high = 0.0, 1.0  # share of the drop between the gas and the outer cylinder
    for _ in range(60):
        share = (low + high) / 2.0
        a, b = layers(to + share * (ti - to))
        low, high = (share, high) if a * (1.0 - share) > b * share else (low, share)
    bulk = to + share * (ti - to)
    a, b = layers(bulk)
    still = 2.0 / math.log(do / di)
    nu = _blend(still, 1.0 / (1.0 / a + 1.0 / b) if a > 0.0 and b > 0.0 else 0.0)
    k, group = gas((ti + to) / 2.0)
    rayleigh = group * abs(ti - to) * ((do - di) / 2.0) ** 3
    if rayleigh > 8e7:
        ctx.warn("rayleigh_range", "The Rayleigh number is above 8e7, the end of the tests behind the equation.")
    if not 1.3 <= do / di <= 5.0:
        ctx.warn("ratio_range", "The ratio of the diameters is far from 2.6, that of the tests behind the equation.")
    flow = math.pi * k * v["length"] * nu * (ti - to)
    out = {
        "heat_flow": flow,
        "conductivity_ratio": nu / still,
        "conduction_heat": flow * still / nu,
        "nusselt": nu,
        "bulk_temperature": bulk - ZERO,
        "rayleigh": rayleigh,
    }
    e1, e2 = v["inner_emissivity"], v["outer_emissivity"]
    if (e1 is None) != (e2 is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: the radiation needs both emissivities.", hint="Give both or none."
        )
    if e1 is not None:
        power = emissive_power(v["inner_temperature"]) - emissive_power(v["outer_temperature"])
        out["radiation_heat"] = math.pi * di * v["length"] * power / (1.0 / e1 + di / do * (1.0 / e2 - 1.0))
        out["total_heat"] = flow + out["radiation_heat"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gas gap between horizontal concentric cylinders: heat flow",
        version="1.0.0",
        summary=(
            "Heat through the still gas between a horizontal pipe and the round casing around it, by conduction, "
            "natural convection and radiation, and how much more than conduction alone."
        ),
        keywords=(
            "natural convection horizontal annulus",
            "concentric cylinders natural convection",
            "equivalent conductivity gas gap",
            "pipe in casing heat loss",
            "air gap between pipe and jacket",
            "Kuehn Goldstein correlation",
            "水平环形夹层自然对流",
            "同心圆柱夹层换热",
            "套管空气层散热",
            "当量导热系数",
            "管道套管空气夹层",
        ),
        inputs=(
            positive("inner_diameter", "Outside diameter of the inner cylinder.", "mm", "D_i"),
            positive("outer_diameter", "Inside diameter of the outer cylinder.", "mm", "D_o"),
            temperature("inner_temperature", "Temperature of the inner cylinder.", "t_i"),
            temperature("outer_temperature", "Temperature of the outer cylinder.", "t_o"),
            Param(
                "gas",
                "Air, with its properties worked out here, or another gas with given properties.",
                kind="choice",
                choices=("air", "other"),
            ),
            Param(
                "pressure",
                "Absolute pressure of the air.",
                unit="kPa",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10000.0,
                required=False,
                default=101.325,
                default_reason="air at sea level",
            ),
            positive("conductivity", "Thermal conductivity of the other gas.", "W/(m*K)", "k", required=False),
            positive("kinematic_viscosity", "Kinematic viscosity of the other gas.", "mm**2/s", "ν", required=False),
            Param(
                "prandtl",
                "Prandtl number of the other gas.",
                unit="1",
                symbol="Pr",
                hard_min=0.6,
                hard_max=0.8,
                required=False,
            ),
            positive("length", "Length of the cylinders.", "m", "L"),
            emissivity(
                "inner_emissivity", "Emissivity of the inner surface, for the radiation.", "ε_1", required=False
            ),
            emissivity(
                "outer_emissivity", "Emissivity of the outer surface, for the radiation.", "ε_2", required=False
            ),
        ),
        outputs=(
            Output("heat_flow", "Heat flow through the gas from the inner to the outer cylinder.", "W", "Q_g"),
            Output("conductivity_ratio", "Heat flow over that of conduction in still gas.", "1", "k_q"),
            Output("conduction_heat", "Heat flow by conduction alone.", "W", "Q_c"),
            Output("nusselt", "Nusselt number on the diameter of either cylinder with its own heat flux.", "1", "Nu"),
            Output("bulk_temperature", "Temperature of the gas in the middle of the gap.", "degC", "t_m"),
            Output("rayleigh", "Rayleigh number on the width of the gap.", "1", "Ra_L"),
            Output("radiation_heat", "Heat flow by radiation.", "W", "Q_r"),
            Output("total_heat", "Heat flow by gas and radiation.", "W", "Q"),
        ),
        formulas=(
            "Ra_L = g·β·|t_i − t_o|·s³·Pr/ν², s = (D_o − D_i)/2",
            (
                "Nu_i = 2/ln{1 + 2/[(0.5·Ra_i^(1/4))^15 + (0.12·Ra_i^(1/3))^15]^(1/15)}, Ra_i = g·β·|t_i − "
                "t_m|·D_i³·Pr/ν²"
            ),
            "Nu_o = −2/ln{1 − 2/[Ra_o^(15/4) + (0.12·Ra_o^(1/3))^15]^(1/15)}, Ra_o = g·β·|t_m − t_o|·D_o³·Pr/ν²",
            "Nu_i·(t_i − t_m) = Nu_o·(t_m − t_o)",
            "Nu_c = 2/ln(D_o/D_i), 1/Nu_v = 1/Nu_i + 1/Nu_o",
            "Nu = (Nu_c^15 + Nu_v^15)^(1/15), k_q = Nu/Nu_c",
            "Q_g = π·k·L·Nu·(t_i − t_o), Q_c = Q_g/k_q",
            "Q_r = π·D_i·L·σ·(T_i⁴ − T_o⁴)/[1/ε_1 + (D_i/D_o)·(1/ε_2 − 1)], Q = Q_g + Q_r",
        ),
        assumptions=(
            "Long level cylinders on one axis, each with one temperature, with a closed gas space.",
            (
                "The gas is ideal: β = 1/T. Air has its properties at the mean temperature of each layer and, for k "
                "and Ra_L, at the mean of both cylinders."
            ),
            "A cold inner cylinder gives the same numbers as a warm one: the flow is turned upside down.",
        ),
        limitations=(
            (
                "The equation was fitted to tests with a ratio of the diameters of 2.6, a Prandtl number of 0.7 and "
                "Ra_L from 200 to 8·10⁷; a warning is given above that and for ratios far from it."
            ),
            "For liquids and upright or eccentric cylinders other equations are needed.",
            "Spacers and supports add conduction of their own.",
        ),
        sources=(
            SANDIA,
            GREY,
            US_ATMOSPHERE,
        ),
        related=(
            "mechanical/H-1002",
            "mechanical/H-1201",
            "mechanical/H-3208",
            "mechanical/H-4003",
            "mechanical/P-801",
        ),
        formula=_formula,
    )
)
