"""mechanical/F-1401 — flow, pressure drop or diameter of a sharp-edged orifice in an oil line."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import pressure
from ._oil import AALTO_FLOW, DENSITY, ORIFICE_RE_MIN, SHARP_EDGE_CD, UFL_ORIFICE, bore_reynolds, positive

CALC_ID = "mechanical/F-1401"
_THREE = ("orifice_diameter", "pressure_difference", "flow")


def _formula(v, ctx):
    given = [n for n in _THREE if v[n] is not None]
    if len(given) != 2:
        raise CalcError(
            "missing_input" if len(given) < 2 else "invalid_value",
            f"{CALC_ID}: give exactly two of {', '.join(_THREE)}; {len(given)} were given.",
            hint="The third one is calculated.",
        )
    cd, rho = v["discharge_coefficient"], v["density"]
    d, dp, q = (v[n] for n in _THREE)
    # Q [L/min] = 6e4 · Cd · A [m²] · sqrt(2·Δp/ρ)
    if q is None:
        q = 0.06 * cd * math.pi * d**2 / 4.0 * math.sqrt(2e5 * dp / rho)
    elif dp is None:
        dp = rho / 2e5 * (q / (0.06 * cd * math.pi * d**2 / 4.0)) ** 2
    else:
        if dp <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: without a pressure difference no orifice passes the flow.",
                hint="Give a pressure difference above zero.",
            )
        d = math.sqrt(4.0 / math.pi * q / (0.06 * cd * math.sqrt(2e5 * dp / rho)))
    out = {
        "flow_rate": q,
        "pressure_drop": dp,
        "diameter": d,
        "area": math.pi * d**2 / 4.0,
        "power_loss": q * dp / 600.0,
    }
    if v["dynamic_viscosity"] is not None:
        reynolds = bore_reynolds(q, d, rho, v["dynamic_viscosity"])
        out["reynolds_number"] = reynolds
        if reynolds < ORIFICE_RE_MIN:
            ctx.warn(
                "reynolds_number_low",
                f"The Reynolds number {reynolds:.0f} is below {ORIFICE_RE_MIN:.0f}, where the discharge coefficient "
                "is no longer constant. Take the coefficient from a test or a curve for this Reynolds number.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Orifice in a hydraulic line: flow, pressure drop or diameter",
        version="1.0.0",
        summary=(
            "Turbulent flow of oil through a sharp-edged orifice or throttle, Q = C_d·A·√(2·Δp/ρ). Give two of "
            "diameter, pressure difference and flow, and the third is calculated, with the power turned into heat "
            "and, when the viscosity is given, a check of the Reynolds number."
        ),
        keywords=(
            "orifice",
            "hydraulic orifice",
            "throttle",
            "restrictor",
            "damping orifice",
            "orifice diameter",
            "discharge coefficient",
            "阻尼孔",
            "节流孔",
            "薄壁孔口",
            "孔口流量",
            "流量系数",
        ),
        inputs=(
            DENSITY,
            positive("orifice_diameter", "Diameter of the orifice.", "mm", "d", required=False),
            pressure("pressure_difference", "Pressure difference across the orifice.", "Δp", required=False),
            positive("flow", "Flow through the orifice.", "L/min", "Q", required=False),
            Param(
                "discharge_coefficient",
                "Discharge coefficient of the orifice.",
                symbol="C_d",
                required=False,
                default=SHARP_EDGE_CD,
                default_reason="sharp-edged orifice in turbulent flow; rounded edges pass more",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive(
                "dynamic_viscosity",
                "Dynamic viscosity of the oil, for the check of the Reynolds number.",
                "mPa*s",
                "μ",
                required=False,
            ),
        ),
        outputs=(
            Output("flow_rate", "Flow through the orifice.", "L/min", "Q"),
            Output("pressure_drop", "Pressure difference.", "bar", "Δp"),
            Output("diameter", "Diameter of the orifice.", "mm", "d"),
            Output("area", "Area of the orifice.", "mm**2", "A"),
            Output("power_loss", "Hydraulic power turned into heat.", "kW", "P_v"),
            Output("reynolds_number", "Reynolds number in the orifice (with the viscosity).", "1", "Re"),
        ),
        formulas=(
            "Q = C_d·A·√(2·Δp/ρ), A = π·d²/4",
            "Δp = ρ/2·(Q/(C_d·A))²",
            "d = √(4·Q/(π·C_d·√(2·Δp/ρ)))",
            "P_v = Q·Δp",
            "Re = ρ·v·d/μ, v = Q/A",
        ),
        assumptions=("Turbulent flow with a constant discharge coefficient, and an orifice small against the line.",),
        limitations=(
            "Cavitation behind the orifice is not checked.",
            "A long narrow bore follows mechanical/F-1403 instead.",
        ),
        sources=(UFL_ORIFICE, AALTO_FLOW),
        related=("mechanical/F-1403", "mechanical/F-4002", "mechanical/F-7103"),
        formula=_formula,
    )
)
