"""mechanical/H-3102 — laminar flow in an annulus."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import positive, scope_error, temperature
from ._convection import AHTT_LAMINAR, FLUID, VELOCITY, prandtl, reynolds

CALC_ID = "mechanical/H-3102"


ANNULUS = Source(
    title="NASA TN D-1972, Heat transfer in annular passages: hydrodynamically developed laminar flow with arbitrarily "
    "prescribed wall temperatures or heat fluxes",
    publisher="R. E. Lundberg, W. C. Reynolds and W. M. Kays, Stanford University, for NASA",
    year=1963,
    license_status="method_cited",
    section="Summary, part II.D and table II.G",
    url="https://ntrs.nasa.gov/api/citations/19630010444/downloads/19630010444.pdf",
    note="Read for the splitting into one heated and one insulated wall and for adding the two up. The Nusselt numbers "
    "are worked out here from the balance of energy for any ratio of diameters.",
)
PARTS = 400


def developed(kappa: float) -> tuple[float, float, float, float, float]:
    """M and wall less mean temperature T_ii, T_oi, T_io, T_oo in units of flux times outer radius over k.

    The first letter is the wall whose temperature is taken, the second the one that is heated.
    """
    b = (kappa**2 - 1.0) / math.log(kappa)
    m = 1.0 + kappa**2 - b
    step = (1.0 - kappa) / PARTS
    r = [kappa + i * step for i in range(PARTS + 1)]

    def below(x: float) -> float:
        """Twice the integral of u/v times r from 0 to x, with the constant left open."""
        return 4.0 / m * (x**2 / 2.0 - x**4 / 4.0 + b * (x**2 / 2.0 * math.log(x) - x**2 / 4.0))

    span = below(1.0) - below(kappa)
    passed = [(below(x) - below(kappa)) / span for x in r]
    speed = [2.0 / m * (1.0 - x**2 + b * math.log(x)) for x in r]
    result = []
    for inner in (True, False):
        # r·dT/dr: the flux enters at one wall and is taken up by the stream passed so far
        slope = [(-kappa * (1.0 - p) if inner else p) / x for p, x in zip(passed, r, strict=True)]
        t = [0.0]
        for i in range(PARTS):
            middle = r[i] + step / 2.0
            p = (below(middle) - below(kappa)) / span
            half = (-kappa * (1.0 - p) if inner else p) / middle
            t.append(t[-1] + step / 6.0 * (slope[i] + 4.0 * half + slope[i + 1]))
        weight = [
            (1.0 if i in (0, PARTS) else 4.0 if i % 2 else 2.0) * u * x
            for i, (u, x) in enumerate(zip(speed, r, strict=True))
        ]
        mean = sum(w * x for w, x in zip(weight, t, strict=True)) / sum(weight)
        result += [t[0] - mean, t[-1] - mean]
    return m, result[0], result[1], result[2], result[3]


def _formula(v, ctx):
    inner, outer = v["inner_diameter"] / 1000.0, v["outer_diameter"] / 1000.0
    kappa, gap = inner / outer, outer - inner
    if not 0.001 <= kappa <= 0.999:
        raise scope_error(CALC_ID, "the ratio of the diameters lies outside 0.001 to 0.999.", "Check the diameters.")
    re = reynolds(v, gap)
    if re > 2300.0:
        raise scope_error(CALC_ID, f"Re = {re:.4g} is not laminar.", "Use mechanical/V-9601 for turbulent flow.")
    m, ii, oi, io, oo = developed(kappa)
    k, length, radius = v["conductivity"], v["length"] / 1000.0, outer / 2.0
    qi, qo = v["inner_flux"] * 1000.0, v["outer_flux"] * 1000.0
    out_t = v["inlet_temperature"] + 4.0 * length * (qi * inner + qo * outer) / (
        v["density"] * v["velocity"] * v["specific_heat"] * (outer**2 - inner**2)
    )
    entry = 0.043 * re * prandtl(v) * gap
    if entry > length:
        ctx.warn("not_developed", "The profile of temperature is not developed: the walls are colder than given here.")
    return {
        "inner_nusselt": gap / (radius * ii),
        "outer_nusselt": gap / (radius * oo),
        "inner_influence": -io / ii,
        "outer_influence": -oi / oo,
        "outlet_temperature": out_t,
        "inner_wall_temperature": out_t + radius / k * (qi * ii + qo * io),
        "outer_wall_temperature": out_t + radius / k * (qi * oi + qo * oo),
        "pressure_drop": 8.0 * v["dynamic_viscosity"] / 1000.0 * v["velocity"] * length / (m * radius**2) / 1000.0,
        "reynolds": re,
        "entry_length": entry * 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Laminar flow in an annulus heated on one or both walls",
        version="1.0.0",
        summary=(
            "Nusselt numbers, wall temperatures and pressure drop of developed laminar flow between two "
            "concentric tubes with a constant heat flux on the inner wall, the outer wall or both."
        ),
        keywords=(
            "laminar annulus heat transfer",
            "annular gap laminar flow",
            "concentric tube annulus Nusselt number",
            "heated inner tube annulus",
            "oil in an annulus",
            "flow around a cartridge heater",
            "环隙层流换热",
            "同心环管层流",
            "环形通道努塞尔数",
            "套管环隙加热",
            "内外壁加热 环隙",
        ),
        inputs=(
            positive("inner_diameter", "Outer diameter of the inner tube.", "mm", "D_i"),
            positive("outer_diameter", "Inner diameter of the outer tube.", "mm", "D_o"),
            positive("length", "Heated length.", "mm", "L"),
            VELOCITY,
            *FLUID,
            Param("inner_flux", "Heat flux from the inner wall into the fluid.", unit="kW/m**2", symbol="q_i"),
            Param("outer_flux", "Heat flux from the outer wall into the fluid.", unit="kW/m**2", symbol="q_o"),
            temperature("inlet_temperature", "Temperature of the fluid at the inlet.", "t_1"),
        ),
        outputs=(
            Output("inner_nusselt", "Nusselt number of the inner wall with the outer one insulated.", "1", "Nu_ii"),
            Output("outer_nusselt", "Nusselt number of the outer wall with the inner one insulated.", "1", "Nu_oo"),
            Output("inner_influence", "Effect of the outer flux on the inner wall.", "1", "θ_i"),
            Output("outer_influence", "Effect of the inner flux on the outer wall.", "1", "θ_o"),
            Output("outlet_temperature", "Mean temperature of the fluid at the outlet.", "degC", "t_2"),
            Output("inner_wall_temperature", "Temperature of the inner wall at the outlet.", "degC", "t_wi"),
            Output("outer_wall_temperature", "Temperature of the outer wall at the outlet.", "degC", "t_wo"),
            Output("pressure_drop", "Pressure drop by friction.", "kPa", "Δp"),
            Output("reynolds", "Reynolds number.", "1", "Re"),
            Output("entry_length", "Length after which the profile of temperature is developed, about.", "mm", "L_e"),
        ),
        formulas=(
            "D_h = D_o − D_i, κ = D_i/D_o, Re = ρ·v·D_h/μ",
            "u/v = 2/M·(1 − r² + B·ln r), B = (κ² − 1)/ln κ, M = 1 + κ² − B",
            "Nu_ii = D_h/(k·T_ii), Nu_oo = D_h/(k·T_oo)",
            (
                "T_ii, T_io, T_oi, T_oo: wall less mean temperature for a flux of 1 on one wall, from the balance of "
                "energy"
            ),
            "t_wi − t_m = D_h/(k·Nu_ii)·(q_i − θ_i·q_o), t_wo − t_m = D_h/(k·Nu_oo)·(q_o − θ_o·q_i)",
            "t_2 = t_1 + 4·L·(q_i·D_i + q_o·D_o)/[ρ·v·c·(D_o² − D_i²)]",
            "Δp = 32·μ·v·L/(M·D_o²)",
            "L_e = 0.043·Re·Pr·D_h",
        ),
        assumptions=(
            ("The flow is laminar and developed, the tubes are concentric, and the fluxes are even along the length."),
            "The properties are constant: take them at the mean temperature of the fluid.",
        ),
        limitations=(
            (
                "Before the profile is developed the walls are colder than given here: see the entry length, which is "
                "that of a round tube."
            ),
            "An eccentric inner tube gets hot spots on its narrow side.",
            "Free convection is left out; it matters for wide gaps and low velocities.",
            "For turbulent flow see mechanical/V-9601.",
        ),
        sources=(
            ANNULUS,
            AHTT_LAMINAR,
        ),
        related=(
            "mechanical/V-9601",
            "mechanical/H-3101",
            "mechanical/H-3104",
        ),
        formula=_formula,
    )
)
