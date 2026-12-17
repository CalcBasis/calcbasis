"""mechanical/V-9203 — heat transfer in crossflow over a bank of plain tubes (Zukauskas)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..piping.p808_fluid_temperature_drop import SPECIFIC_HEAT
from .v9102_tube_side_coefficient import CONDUCTIVITY, TUBE_OD, VISCOSITY

CALC_ID = "mechanical/V-9203"
ARRANGEMENTS = ("aligned", "staggered")

# Correction for fewer than 20 rows: (rows, aligned, staggered); 1.0 from 20 rows.
ROW_FACTORS = (
    (1, 0.70, 0.64),
    (2, 0.80, 0.76),
    (3, 0.86, 0.84),
    (4, 0.90, 0.89),
    (5, 0.92, 0.92),
    (7, 0.95, 0.95),
    (10, 0.97, 0.97),
    (13, 0.98, 0.98),
    (16, 0.99, 0.99),
    (20, 1.00, 1.00),
)

ZUKAUSKAS = Source(
    title="Zukauskas, A., Heat transfer from tubes in crossflow, Advances in Heat Transfer 8 (1972), 93-160; "
    "constants as tabulated in Incropera, DeWitt, Bergman and Lavine, Fundamentals of Heat and Mass Transfer, "
    "section 7.6",
    license_status="method_cited",
    note="Nu = C_2·C·Re_max^m·Pr^0.36·(Pr/Pr_w)^0.25 with Re_max on the tube diameter and the velocity in the "
    "narrowest cross section. C and m: 0.80 and 0.40 (aligned) or 0.90 and 0.40 (staggered) for Re 20 to 100; "
    "0.27 and 0.63 (aligned) or 0.35·(S_T/S_L)^0.2 and 0.60 (staggered, S_T/S_L below 2; 0.40 from 2) for Re "
    "1000 to 2·10⁵; 0.021 and 0.84 (aligned) or 0.022 and 0.84 (staggered) up to 2·10⁶; between 100 and 1000 "
    "the bank is treated as a single cylinder, here with Zukauskas's cylinder relation 0.51·Re^0.5·Pr^0.37 "
    "(Pr^0.36 above Pr 10). Valid for Pr 0.7 to 500. The constants were read on 2026-12-17 on a public page "
    "that restates the Incropera table (alinbobolea.github.io, htcie, tube banks); the cylinder constants "
    "were compared with the ht library (Nu_cylinder_Zukauskas). The row factors C_2 are restated from "
    "memory of the same textbook table and were compared with the factors digitised from Zukauskas's graph "
    "in the ht library: within 3.5 %. The paper and the book were not read.",
    url="https://alinbobolea.github.io/docs/htcie/correlations/tube_banks.html",
)


def row_factor(rows: float, arrangement: str) -> float:
    """C_2 by linear interpolation between the tabulated numbers of rows."""
    col = 1 if arrangement == "aligned" else 2
    if rows >= 20:
        return 1.0
    for low, high in zip(ROW_FACTORS, ROW_FACTORS[1:], strict=False):
        if low[0] <= rows <= high[0]:
            share = (rows - low[0]) / (high[0] - low[0])
            return low[col] + share * (high[col] - low[col])
    return ROW_FACTORS[0][col]


def maximum_velocity_ratio(d: float, s_t: float, s_l: float, arrangement: str) -> tuple[float, bool]:
    """(V_max/V, True when the diagonal gap governs) for a bank with pitches s_t across and s_l along the flow."""
    transverse = s_t / (s_t - d)
    if arrangement == "staggered":
        diagonal = math.hypot(s_l, s_t / 2.0)
        if diagonal < (s_t + d) / 2.0:
            return s_t / (2.0 * (diagonal - d)), True
    return transverse, False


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
    ratio, _diagonal = maximum_velocity_ratio(d, s_t, s_l, arrangement)
    v_max = v["approach_velocity"] * ratio
    mu = v["dynamic_viscosity"] * 1e-3
    k = v["thermal_conductivity"]
    reynolds = v["density"] * v_max * d / mu
    prandtl = v["specific_heat"] * mu / k
    if reynolds < 20.0 or reynolds > 2.0e6:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: Re = {reynolds:.4g} is outside 20 to 2 000 000, the "
            "range of the correlation.",
            hint="Re is formed with the tube diameter and the velocity in the narrowest cross section.",
        )
    pitch_ratio = s_t / s_l
    exponent = 0.36
    if reynolds < 100.0:
        c, m = (0.80, 0.40) if arrangement == "aligned" else (0.90, 0.40)
    elif reynolds < 1000.0:
        c, m = 0.51, 0.50
        exponent = 0.37 if prandtl <= 10.0 else 0.36
    elif reynolds < 2.0e5:
        if arrangement == "aligned":
            c, m = 0.27, 0.63
        else:
            c, m = (0.35 * pitch_ratio**0.2 if pitch_ratio < 2.0 else 0.40), 0.60
    else:
        c, m = (0.021, 0.84) if arrangement == "aligned" else (0.022, 0.84)
    wall = 1.0 if v["prandtl_wall"] is None else (prandtl / v["prandtl_wall"]) ** 0.25
    c2 = row_factor(v["tube_rows"], arrangement)
    nusselt = c2 * c * reynolds**m * prandtl**exponent * wall
    if arrangement == "aligned" and pitch_ratio < 0.7:
        ctx.warn(
            "aligned_pitch_ratio_low",
            f"S_T/S_L = {pitch_ratio:.2f} is below 0.7: in such an aligned bank the tubes shield one another "
            "and the correlation does not hold; the arrangement is not recommended.",
        )
    if not 0.7 <= prandtl <= 500.0:
        ctx.warn("prandtl_outside_range", f"Pr = {prandtl:.3g} is outside 0.7 to 500.")
    if reynolds < 1000.0 and v["tube_rows"] < 20:
        ctx.warn(
            "row_factor_range",
            "The row factor is tabulated for Re above about 1000; below that its use is an approximation.",
        )
    return {
        "heat_transfer_coefficient": nusselt * k / d,
        "nusselt_number": nusselt,
        "reynolds_number": reynolds,
        "maximum_velocity": v_max,
        "prandtl_number": prandtl,
        "row_factor": c2,
        "correlation_constant": c,
        "reynolds_exponent": m,
    }


def _pitch(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Heat transfer in crossflow over a tube bank (Zukauskas)",
        version="1.0.0",
        summary=(
            "Mean heat transfer coefficient of a fluid flowing across a bank of plain tubes, aligned or "
            "staggered, by Zukauskas's correlation, with the velocity in the narrowest cross section and "
            "the correction for fewer than 20 rows."
        ),
        keywords=(
            "tube bank",
            "tube bundle crossflow",
            "Zukauskas",
            "staggered tubes",
            "in-line tubes",
            "crossflow heat transfer",
            "横掠管束",
            "管束换热",
            "叉排",
            "顺排",
            "管排修正",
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
            SPECIFIC_HEAT,
            CONDUCTIVITY,
            Param(
                "prandtl_wall",
                "Prandtl number of the fluid at the tube wall temperature (optional; gives the "
                "(Pr/Pr_w)^0.25 correction).",
                unit="1",
                symbol="Pr_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("heat_transfer_coefficient", "Mean film coefficient on the tubes.", "W/(m**2*K)", "h"),
            Output("nusselt_number", "Mean Nusselt number on the tube diameter.", "1", "Nu"),
            Output("reynolds_number", "Reynolds number with the maximum velocity.", "1", "Re_max"),
            Output("maximum_velocity", "Velocity in the narrowest cross section.", "m/s", "V_max"),
            Output("prandtl_number", "Prandtl number of the fluid.", "1", "Pr", intermediate=True),
            Output("row_factor", "Correction for fewer than 20 rows.", "1", "C_2", intermediate=True),
            Output("correlation_constant", "Constant C of the correlation.", "1", "C", intermediate=True),
            Output("reynolds_exponent", "Exponent m of the correlation.", "1", "m", intermediate=True),
        ),
        formulas=(
            "Nu = C_2·C·Re_max^m·Pr^0.36·(Pr/Pr_w)^0.25, h = Nu·k/d_o",
            "Re_max = ρ·V_max·d_o/μ, V_max = V·S_T/(S_T − d_o)",
            "V_max = V·S_T/[2·(S_D − d_o)] when S_D = √[S_L² + (S_T/2)²] < (S_T + d_o)/2   (staggered)",
        ),
        assumptions=(
            "Plain round tubes, flow at right angles to the tubes, uniform approach velocity.",
            "Properties at the mean of the fluid inlet and outlet temperatures.",
        ),
        limitations=(
            "Between Re 100 and 1000 the single-cylinder relation is used, which is an approximation.",
            "No finned tubes, no baffled shell (see mechanical/V-9201), no pressure drop.",
            "The heat exchanged must be found with the log mean temperature difference between tube wall "
            "and fluid, as the fluid temperature changes through the bank.",
        ),
        sources=(ZUKAUSKAS,),
        related=("mechanical/V-9201", "mechanical/V-9402", "mechanical/V-9004", "mechanical/P-801"),
        formula=_formula,
    )
)
