"""mechanical/V-9204 — pressure drop in crossflow over a bank of plain tubes (Jakob)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v9102_tube_side_coefficient import TUBE_OD, VISCOSITY, WALL_VISCOSITY
from .v9203_tube_bank_crossflow import ARRANGEMENTS, maximum_velocity_ratio

CALC_ID = "mechanical/V-9204"

JAKOB = Source(
    title="Jakob, M., Heat transfer and flow resistance in cross flow of gases over tube banks, Trans. ASME 60 "
    "(1938), 384; as given in Holman, Heat Transfer, section 6-4",
    license_status="method_cited",
    note="Δp = 2·f′·G_max²·N/ρ·(μ_w/μ)^0.14, the same as 4·f′·N velocity heads on the maximum velocity, with f′ = "
    "[0.25 + 0.118/((S_T − d)/d)^1.08]·Re^−0.16 for staggered rows and f′ = [0.044 + 0.08·(S_L/d)/((S_T − "
    "d)/d)^(0.43 + 1.13·d/S_L)]·Re^−0.15 for aligned rows. Neither the paper nor the book was read. On "
    "2026-12-22 the pressure drop formula and all the constants and Reynolds exponents were found in an "
    "open-access paper that quotes them (J. Applied Fluid Mechanics 19 (2026), 3335-3353); the arrangement of "
    "the fractions was not legible in the text of that copy and is from memory. They were compared with the "
    "digitised Zukauskas charts in the ht library: for the example in its documentation (staggered, Re 13 943, "
    "7 rows) the charts give 235 Pa and this correlation 224 Pa; at Re near 10 000 the two agree within about "
    "12 % for pitch ratios of 1.5 to 2.5 and Jakob is 40 to 50 % higher at a pitch ratio of 1.25; away from "
    "Re 10 000 the difference grows, which is why the Reynolds number is limited here.",
)


def friction_factor(reynolds: float, d: float, s_t: float, s_l: float, arrangement: str) -> float:
    """Jakob's f′ for a bank with pitches s_t across and s_l along the flow."""
    gap = (s_t - d) / d
    if arrangement == "staggered":
        return (0.25 + 0.118 / gap**1.08) * reynolds**-0.16
    return (0.044 + 0.08 * (s_l / d) / gap ** (0.43 + 1.13 * d / s_l)) * reynolds**-0.15


def _formula(v, ctx):
    d = v["tube_outside_diameter"] / 1e3
    s_t, s_l = v["transverse_pitch"] / 1e3, v["longitudinal_pitch"] / 1e3
    arrangement = v["arrangement"]
    if s_t <= d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the transverse pitch ({s_t * 1e3:g} mm) must be larger than the tube diameter "
            f"({d * 1e3:g} mm).",
            hint="Pitches are measured between tube centres.",
        )
    if arrangement == "aligned" and s_l <= d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the longitudinal pitch ({s_l * 1e3:g} mm) must be larger than the tube diameter "
            f"({d * 1e3:g} mm) in an aligned bank.",
            hint="Pitches are measured between tube centres.",
        )
    if arrangement == "staggered" and math.hypot(s_l, s_t / 2.0) <= d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: with these pitches the tubes of neighbouring rows touch or overlap.",
            hint="The diagonal pitch √(S_L² + (S_T/2)²) must be larger than the tube diameter.",
        )
    ratio, diagonal = maximum_velocity_ratio(d, s_t, s_l, arrangement)
    v_max = v["approach_velocity"] * ratio
    mu = v["dynamic_viscosity"] * 1e-3
    rho = v["density"]
    reynolds = rho * v_max * d / mu
    if reynolds < 1000.0 or reynolds > 1.0e5:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: Re = {reynolds:.4g} is outside 1000 to 100 000.",
            hint="Re is formed with the tube diameter and the velocity in the narrowest cross section. "
            "Outside this range use Zukauskas's charts.",
        )
    f = friction_factor(reynolds, d, s_t, s_l, arrangement)
    correction = 1.0 if v["wall_viscosity"] is None else (v["wall_viscosity"] * 1e-3 / mu) ** 0.14
    heads = 4.0 * f * v["tube_rows"] * correction
    if not 2000.0 <= reynolds <= 40000.0:
        ctx.warn(
            "reynolds_outside_data",
            f"Re = {reynolds:.4g} is outside about 2000 to 40 000, where the correlation was fitted; expect a "
            "larger error.",
        )
    if s_t / d < 1.3:
        ctx.warn(
            "close_pitch",
            f"S_T/d = {s_t / d:.2f} is below 1.3: for such close pitches this correlation gives 40 to 50 % "
            "more than Zukauskas's charts.",
        )
    if diagonal:
        ctx.warn(
            "diagonal_gap_governs",
            "The narrowest cross section is between tubes of neighbouring rows; the maximum velocity is taken "
            "there, but the correlation is written with the transverse gap.",
        )
    return {
        "pressure_drop": heads * rho * v_max * v_max / 2.0,
        "friction_factor": f,
        "velocity_heads": heads,
        "reynolds_number": reynolds,
        "maximum_velocity": v_max,
    }


def _pitch(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Pressure drop in crossflow over a tube bank (Jakob)",
        version="1.0.0",
        summary=(
            "Pressure drop of a fluid flowing across a bank of plain tubes, aligned or staggered, by Jakob's "
            "friction factor on the velocity in the narrowest cross section, with the number of velocity heads "
            "lost."
        ),
        keywords=(
            "tube bank pressure drop",
            "tube bundle crossflow",
            "Jakob",
            "staggered tubes",
            "in-line tubes",
            "flow resistance",
            "管束压降",
            "横掠管束阻力",
            "叉排",
            "顺排",
            "管束阻力",
        ),
        inputs=(
            Param(
                "approach_velocity",
                "Velocity of the fluid ahead of the bank, on the empty duct cross section.",
                unit="m/s",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            TUBE_OD,
            _pitch("transverse_pitch", "Tube spacing across the flow, centre to centre.", "S_T"),
            _pitch("longitudinal_pitch", "Row spacing along the flow, centre to centre.", "S_L"),
            Param("arrangement", "aligned (in-line) or staggered rows.", kind="choice", choices=ARRANGEMENTS),
            Param(
                "tube_rows",
                "Number of tube rows along the flow.",
                unit="1",
                symbol="N_L",
                whole=True,
                hard_min=1.0,
            ),
            Param(
                "density",
                "Density of the fluid at its mean temperature.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            VISCOSITY,
            WALL_VISCOSITY,
        ),
        outputs=(
            Output("pressure_drop", "Pressure drop across the bank.", "Pa", "Δp"),
            Output("friction_factor", "Jakob's friction factor.", "1", "f′"),
            Output("velocity_heads", "Pressure drop in velocity heads ρ·V_max²/2.", "1", "K"),
            Output("reynolds_number", "Reynolds number with the maximum velocity.", "1", "Re_max"),
            Output("maximum_velocity", "Velocity in the narrowest cross section.", "m/s", "V_max"),
        ),
        formulas=(
            "Δp = 4·f′·N_L·(ρ·V_max²/2)·(μ_w/μ)^0.14",
            "f′ = [0.25 + 0.118/((S_T − d_o)/d_o)^1.08]·Re_max^−0.16   (staggered)",
            "f′ = [0.044 + 0.08·(S_L/d_o)/((S_T − d_o)/d_o)^(0.43 + 1.13·d_o/S_L)]·Re_max^−0.15   (aligned)",
            "Re_max = ρ·V_max·d_o/μ, V_max = V·S_T/(S_T − d_o)",
        ),
        assumptions=(
            "Plain round tubes, flow at right angles to the tubes, uniform approach velocity.",
            "Properties at the mean of the fluid inlet and outlet temperatures; constant density.",
        ),
        limitations=(
            "Published tube bank correlations differ from one another by tens of percent; allow a margin on "
            "the fan or pump.",
            "No finned tubes (see mechanical/V-9404), no baffled shell (see mechanical/V-9202), no entry, "
            "exit or acceleration losses.",
        ),
        sources=(JAKOB,),
        related=("mechanical/V-9203", "mechanical/V-9202", "mechanical/V-9404"),
        formula=_formula,
    )
)
