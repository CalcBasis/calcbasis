"""mechanical/V-9603 — film coefficient on the wall of an agitated vessel."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..piping.p808_fluid_temperature_drop import SPECIFIC_HEAT
from .v9102_tube_side_coefficient import CONDUCTIVITY, VISCOSITY, WALL_VISCOSITY

CALC_ID = "mechanical/V-9603"

# impeller: ((Re from, Re to, a, b, m), ...) in Nu = a·Re^b·Pr^(1/3)·(μ/μ_w)^m
IMPELLERS = {
    "paddle": ((300.0, 3.0e5, 0.36, 2.0 / 3.0, 0.21),),
    "flat_blade_turbine": ((30.0, 3.0e5, 0.54, 2.0 / 3.0, 0.14),),
    "flat_blade_turbine_baffled": ((500.0, 3.0e5, 0.74, 2.0 / 3.0, 0.14),),
    "propeller": ((5000.0, 3.0e5, 0.64, 2.0 / 3.0, 0.14),),
    "anchor": ((10.0, 300.0, 1.0, 0.5, 0.18), (300.0, 4.0e4, 0.36, 2.0 / 3.0, 0.18)),
    "helical_ribbon": ((8.0, 1.0e5, 0.633, 0.5, 0.18),),
}

AGITATED = Source(
    title="Chilton, Drew and Jebens, Heat transfer coefficients in agitated vessels, Ind. Eng. Chem. 36 (1944), "
    "510; constants as collected in Geankoplis, Transport Processes and Separation Process Principles, "
    "section 4.13, and Sinnott, Chemical Engineering Design (Coulson and Richardson vol. 6), section 12.18",
    license_status="method_cited",
    note="Nu = h·D_T/k = a·Re^b·Pr^(1/3)·(μ/μ_w)^m with Re = ρ·N·D_a²/μ on the impeller diameter and speed. "
    "Constants a, b, m and Reynolds range: paddle 0.36, 2/3, 0.21 (300 to 3·10⁵); flat-blade turbine "
    "without baffles 0.54, 2/3, 0.14 (30 to 3·10⁵) and with baffles 0.74, 2/3, 0.14 (500 to 3·10⁵); "
    "three-blade propeller 0.64, 2/3, 0.14 (above 5000); anchor 1.0, 1/2, 0.18 (10 to 300) and 0.36, 2/3, "
    "0.18 (300 to 4·10⁴); helical ribbon 0.633, 1/2, 0.18 (8 to 10⁵). The paddle, turbine, propeller and "
    "upper anchor constants were read on 2026-12-17 in public lecture notes that restate Sinnott's list "
    "(uomus.edu.iq, MUCLecture_2024_4231334.pdf); the low-Reynolds anchor and the helical ribbon constants, "
    "the upper Reynolds limits of the turbines and the propeller's upper limit used here are restated from "
    "memory. The paper and the books were not read.",
    url="https://uomus.edu.iq/img/lectures21/MUCLecture_2024_4231334.pdf",
)


def impeller_reynolds(density: float, speed_rpm: float, impeller_mm: float, viscosity_mpas: float) -> float:
    """Re = ρ·N·D_a²/μ with N in revolutions per second."""
    return density * (speed_rpm / 60.0) * (impeller_mm / 1e3) ** 2 / (viscosity_mpas * 1e-3)


def constants(impeller: str, reynolds: float) -> tuple[float, float, float, bool]:
    """(a, b, m, True when Re is inside the range of the correlation)."""
    ranges = IMPELLERS[impeller]
    for low, high, a, b, m in ranges:
        if low <= reynolds <= high:
            return a, b, m, True
    _low, _high, a, b, m = ranges[0] if reynolds < ranges[0][0] else ranges[-1]
    return a, b, m, False


def _formula(v, ctx):
    d_a, d_t = v["impeller_diameter"], v["vessel_diameter"]
    if d_a >= d_t:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the impeller diameter ({d_a:g} mm) must be smaller than the vessel diameter ({d_t:g} mm).",
            hint="Give the swept diameter of the impeller and the inside diameter of the vessel.",
        )
    mu = v["dynamic_viscosity"] * 1e-3
    k = v["thermal_conductivity"]
    reynolds = impeller_reynolds(v["density"], v["speed"], d_a, v["dynamic_viscosity"])
    prandtl = v["specific_heat"] * mu / k
    a, b, m, inside = constants(v["impeller"], reynolds)
    ratio = 1.0 if v["wall_viscosity"] is None else v["dynamic_viscosity"] / v["wall_viscosity"]
    nusselt = a * reynolds**b * prandtl ** (1.0 / 3.0) * ratio**m
    if not inside:
        low, high = IMPELLERS[v["impeller"]][0][0], IMPELLERS[v["impeller"]][-1][1]
        ctx.warn(
            "reynolds_outside_range",
            f"Re = {reynolds:.4g} is outside {low:g} to {high:g}, the range of the constants for this "
            "impeller; the nearest constants were used.",
        )
    if v["impeller"] in ("anchor", "helical_ribbon") and d_a / d_t < 0.85:
        ctx.warn(
            "impeller_small_for_type",
            f"D_a/D_T = {d_a / d_t:.2f}: anchors and helical ribbons sweep close to the wall (0.9 or more).",
        )
    if v["impeller"] not in ("anchor", "helical_ribbon") and d_a / d_t > 0.7:
        ctx.warn(
            "impeller_large_for_type",
            f"D_a/D_T = {d_a / d_t:.2f}: the constants are for impellers of about 0.3 to 0.6 of the vessel diameter.",
        )
    return {
        "heat_transfer_coefficient": nusselt * k / (d_t / 1e3),
        "nusselt_number": nusselt,
        "reynolds_number": reynolds,
        "prandtl_number": prandtl,
        "correlation_constant": a,
        "reynolds_exponent": b,
    }


IMPELLER_DIAMETER = Param(
    "impeller_diameter",
    "Swept diameter of the impeller.",
    unit="mm",
    symbol="D_a",
    hard_min=0.0,
    hard_min_exclusive=True,
)
VESSEL_DIAMETER = Param(
    "vessel_diameter",
    "Inside diameter of the vessel.",
    unit="mm",
    symbol="D_T",
    hard_min=0.0,
    hard_min_exclusive=True,
)
SPEED = Param(
    "speed",
    "Rotational speed of the impeller.",
    unit="rpm",
    symbol="N",
    hard_min=0.0,
    hard_min_exclusive=True,
)
DENSITY = Param(
    "density",
    "Density of the liquid in the vessel.",
    unit="kg/m**3",
    symbol="ρ",
    hard_min=0.0,
    hard_min_exclusive=True,
)

register(
    Calculation(
        id=CALC_ID,
        name="Film coefficient on the wall of an agitated vessel",
        version="1.0.0",
        summary=(
            "Heat transfer coefficient between the liquid in an agitated vessel and its jacketed wall, for "
            "paddles, flat-blade turbines with and without baffles, propellers, anchors and helical ribbons, "
            "from the impeller Reynolds number."
        ),
        keywords=(
            "agitated vessel",
            "stirred tank heat transfer",
            "jacketed vessel",
            "impeller Reynolds number",
            "anchor agitator",
            "turbine agitator",
            "搅拌釜",
            "釜内侧膜系数",
            "夹套釜传热",
            "搅拌传热",
            "反应釜",
        ),
        inputs=(
            Param(
                "impeller",
                "Impeller type: paddle, flat_blade_turbine, flat_blade_turbine_baffled, propeller, anchor or "
                "helical_ribbon.",
                kind="choice",
                choices=tuple(IMPELLERS),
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
            Output("heat_transfer_coefficient", "Film coefficient on the vessel wall.", "W/(m**2*K)", "h"),
            Output("nusselt_number", "Nusselt number on the vessel diameter.", "1", "Nu"),
            Output("reynolds_number", "Impeller Reynolds number.", "1", "Re"),
            Output("prandtl_number", "Prandtl number of the liquid.", "1", "Pr", intermediate=True),
            Output("correlation_constant", "Constant a used.", "1", "a", intermediate=True),
            Output("reynolds_exponent", "Exponent b used.", "1", "b", intermediate=True),
        ),
        formulas=(
            "Nu = h·D_T/k = a·Re^b·Pr^(1/3)·(μ/μ_w)^m",
            "Re = ρ·N·D_a²/μ, Pr = c_p·μ/k",
        ),
        assumptions=(
            "Newtonian liquid, standard vessel proportions (liquid depth about equal to the diameter), "
            "impeller on the axis.",
            "Without the wall viscosity the viscosity ratio is taken as 1.",
        ),
        limitations=(
            "The constants hold for the geometries tested and scatter by about 20 to 30 %; other blade "
            "numbers, clearances and liquid depths shift them.",
            "Wall side of the liquid only: the jacket side and the wall resistance are separate "
            "(mechanical/V-9008 combines them); coils are in mechanical/V-9605.",
            "No boiling, no gas sparging, no non-Newtonian liquids.",
        ),
        sources=(AGITATED,),
        related=("mechanical/V-9605", "mechanical/V-9602", "mechanical/V-9008"),
        formula=_formula,
    )
)
