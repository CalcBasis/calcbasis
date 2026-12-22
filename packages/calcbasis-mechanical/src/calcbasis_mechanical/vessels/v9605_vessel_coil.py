"""mechanical/V-9605 — helical coil in an agitated vessel: film coefficients inside and outside the coil."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..piping.p808_fluid_temperature_drop import SPECIFIC_HEAT
from .v9102_tube_side_coefficient import CONDUCTIVITY, VISCOSITY, WALL_VISCOSITY
from .v9603_agitated_vessel_coefficient import DENSITY, IMPELLER_DIAMETER, SPEED, VESSEL_DIAMETER, impeller_reynolds

CALC_ID = "mechanical/V-9605"

COIL = Source(
    title="Chilton, Drew and Jebens, Ind. Eng. Chem. 36 (1944), 510 (paddle and coil); Sieder and Tate, Ind. "
    "Eng. Chem. 28 (1936), 1429; coil factor as given in Kern, Process Heat Transfer, chapter 20, and Perry's "
    "Chemical Engineers' Handbook; Srinivasan, Nandapurkar and Holland, Chem. Eng. (London) 218 (1968), CE113",
    license_status="method_cited",
    note="Outside the coil, with a flat paddle: Nu = h_o·D_T/k = 0.87·Re^0.62·Pr^(1/3)·(μ/μ_w)^0.14, Re = "
    "ρ·N·D_a²/μ from 300 to 4·10⁵; the constant and the exponents were read on 2026-12-17 in public lecture "
    "notes that restate Sinnott's list (uomus.edu.iq, MUCLecture_2024_4231334.pdf), the Reynolds range is "
    "restated from memory. Inside the coil: the straight-tube coefficient 0.027·Re^0.8·Pr^(1/3)·k/d_i "
    "multiplied by 1 + 3.5·d_i/D_c, which was found on 2026-12-22 in the notes of an open simulation model "
    "(FOSSEE, DWSIM) that follows Patil and others, Designing a helical-coil heat exchanger (1984). Turbulent "
    "flow in the coil starts at about 2100·(1 + 12·√(d_i/D_c)); this expression equals "
    "helical_transition_Re_Srinivasan in the fluids library. The coil-side result was compared with Schmidt's "
    "correlation in the ht library (helical_turbulent_Nu_Schmidt): within about 8 % for a water-like liquid at "
    "Re 2·10⁴ to 10⁵. None of the papers or books was read.",
    url="https://uomus.edu.iq/img/lectures21/MUCLecture_2024_4231334.pdf",
)


def critical_reynolds(d_i: float, d_c: float) -> float:
    """Reynolds number at which flow in a helical coil becomes turbulent."""
    return 2100.0 * (1.0 + 12.0 * math.sqrt(d_i / d_c))


def coil_inside(reynolds: float, prandtl: float, k: float, d_i: float, d_c: float) -> tuple[float, float]:
    """(straight-tube coefficient, coil coefficient) in W/(m²·K)."""
    straight = 0.027 * reynolds**0.8 * prandtl ** (1.0 / 3.0) * k / d_i
    return straight, straight * (1.0 + 3.5 * d_i / d_c)


def _formula(v, ctx):
    d_a, d_t = v["impeller_diameter"], v["vessel_diameter"]
    d_i, d_c = v["coil_tube_inside_diameter"] / 1e3, v["coil_diameter"] / 1e3
    if d_a >= d_t:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the impeller diameter ({d_a:g} mm) must be smaller than the vessel diameter ({d_t:g} mm).",
            hint="Give the swept diameter of the impeller and the inside diameter of the vessel.",
        )
    if not d_a / 1e3 < d_c < d_t / 1e3:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the coil diameter ({d_c * 1e3:g} mm) must lie between the impeller diameter "
            f"({d_a:g} mm) and the vessel diameter ({d_t:g} mm).",
            hint="coil_diameter is the diameter of the helix, measured to the centre line of the coil tube.",
        )
    if d_i >= d_c / 4.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the coil tube ({d_i * 1e3:g} mm inside) is too large for a helix of {d_c * 1e3:g} mm.",
            hint="The coil factor is for tubes much smaller than the helix diameter.",
        )
    # inside the coil
    mu_c = v["coil_fluid_viscosity"] * 1e-3
    k_c = v["coil_fluid_conductivity"]
    re_c = 4.0 * v["coil_mass_flow"] / (math.pi * d_i * mu_c)
    pr_c = v["coil_fluid_specific_heat"] * mu_c / k_c
    re_crit = critical_reynolds(d_i, d_c)
    if re_c < re_crit:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the flow in the coil is not turbulent (Re = {re_c:.4g}, "
            f"turbulent from about {re_crit:.4g} in this coil).",
            hint="Raise the flow or use a smaller coil tube; laminar flow in coils is not covered.",
        )
    straight, inside = coil_inside(re_c, pr_c, k_c, d_i, d_c)
    # outside the coil
    mu = v["dynamic_viscosity"] * 1e-3
    k = v["thermal_conductivity"]
    reynolds = impeller_reynolds(v["density"], v["speed"], d_a, v["dynamic_viscosity"])
    prandtl = v["specific_heat"] * mu / k
    ratio = 1.0 if v["wall_viscosity"] is None else v["dynamic_viscosity"] / v["wall_viscosity"]
    nusselt = 0.87 * reynolds**0.62 * prandtl ** (1.0 / 3.0) * ratio**0.14
    if not 300.0 <= reynolds <= 4.0e5:
        ctx.warn(
            "reynolds_outside_range",
            f"Impeller Re = {reynolds:.4g} is outside 300 to 400 000, the range of the coil correlation.",
        )
    if re_c < 1.0e4:
        ctx.warn(
            "coil_transition_flow",
            f"Coil Re = {re_c:.4g} is below 10 000: the straight-tube relation is for fully turbulent flow and "
            "overestimates the coefficient here.",
        )
    return {
        "outside_coefficient": nusselt * k / (d_t / 1e3),
        "inside_coefficient": inside,
        "straight_tube_coefficient": straight,
        "coil_factor": 1.0 + 3.5 * d_i / d_c,
        "impeller_reynolds_number": reynolds,
        "coil_reynolds_number": re_c,
        "critical_reynolds_number": re_crit,
    }


def _positive(name: str, text: str, unit: str, symbol: str) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Helical coil in an agitated vessel: inside and outside film coefficients",
        version="1.0.0",
        summary=(
            "Film coefficient on the outside of a helical coil in a vessel stirred by a paddle, and inside "
            "the coil with the factor for the curvature of the tube, ready to combine into an overall "
            "coefficient."
        ),
        keywords=(
            "helical coil",
            "internal coil",
            "coil in tank",
            "agitated vessel coil",
            "coil curvature factor",
            "stirred tank cooling coil",
            "釜内盘管",
            "螺旋盘管",
            "盘管传热",
            "搅拌釜盘管",
            "蛇管",
        ),
        inputs=(
            _positive("coil_mass_flow", "Mass flow of the fluid inside the coil.", "kg/s", "ṁ_c"),
            _positive("coil_tube_inside_diameter", "Inside diameter of the coil tube.", "mm", "d_i"),
            _positive("coil_diameter", "Diameter of the helix, to the centre line of the tube.", "mm", "D_c"),
            _positive("coil_fluid_viscosity", "Dynamic viscosity of the fluid inside the coil.", "mPa*s", "μ_c"),
            _positive(
                "coil_fluid_specific_heat", "Specific heat capacity of the fluid inside the coil.", "J/(kg*K)", "c_pc"
            ),
            _positive(
                "coil_fluid_conductivity", "Thermal conductivity of the fluid inside the coil.", "W/(m*K)", "k_c"
            ),
            IMPELLER_DIAMETER,
            VESSEL_DIAMETER,
            SPEED,
            DENSITY,
            VISCOSITY,
            WALL_VISCOSITY,
            SPECIFIC_HEAT,
            CONDUCTIVITY,
        ),
        outputs=(
            Output("outside_coefficient", "Film coefficient on the outside of the coil.", "W/(m**2*K)", "h_o"),
            Output("inside_coefficient", "Film coefficient inside the coil.", "W/(m**2*K)", "h_i"),
            Output(
                "straight_tube_coefficient",
                "Coefficient the same flow would give in a straight tube.",
                "W/(m**2*K)",
                "h_s",
                intermediate=True,
            ),
            Output("coil_factor", "Curvature factor 1 + 3.5·d_i/D_c.", "1", "F_c", intermediate=True),
            Output("impeller_reynolds_number", "Impeller Reynolds number.", "1", "Re"),
            Output("coil_reynolds_number", "Reynolds number inside the coil.", "1", "Re_c"),
            Output(
                "critical_reynolds_number",
                "Reynolds number at which the coil flow becomes turbulent.",
                "1",
                "Re_crit",
                intermediate=True,
            ),
        ),
        formulas=(
            "h_o·D_T/k = 0.87·Re^0.62·Pr^(1/3)·(μ/μ_w)^0.14, Re = ρ·N·D_a²/μ",
            "h_i = 0.027·Re_c^0.8·Pr_c^(1/3)·(k_c/d_i)·(1 + 3.5·d_i/D_c), Re_c = 4·ṁ_c/(π·d_i·μ_c)",
            "Re_crit = 2100·(1 + 12·√(d_i/D_c))",
        ),
        assumptions=(
            "Flat paddle on the axis, Newtonian liquid, coil between the impeller and the wall.",
            "The properties without a prefix are those of the liquid in the vessel; wall_viscosity is that "
            "liquid at the coil surface. No viscosity correction is made inside the coil.",
        ),
        limitations=(
            "Turbulent single-phase flow in the coil only: no condensing steam (its coefficient is high and "
            "rarely governs), no laminar flow.",
            "Other impellers shift the outside constant; correlations for coils scatter by about 20 to 30 %.",
            "Film coefficients only; combine them with the tube wall and fouling in mechanical/V-9008.",
        ),
        sources=(COIL,),
        related=("mechanical/V-9603", "mechanical/V-9008", "mechanical/V-9602", "mechanical/V-9102"),
        formula=_formula,
    )
)
