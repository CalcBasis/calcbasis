"""mechanical/G-8407 — critical temperature of carbon steel members from the degree of utilization, EN 1993-1-2 4.2.4."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8407"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
MU_MIN = 0.013

EN = Source(
    title="EN 1993-1-2:2005, Eurocode 3: Design of steel structures, Part 1-2: Structural fire design",
    publisher="CEN",
    license_status="method_cited",
    section="4.2.4 (2) to (4), equations (4.22) to (4.24), table 4.1; 4.2.3.6 NOTE 2",
    note="θ_a,cr = 39.19·ln[1/(0.9674·μ_0^3.833) − 1] + 482 for a uniform temperature, μ_0 not less than 0.013. "
    "μ_0 = E_fi,d/R_fi,d,0 for class 1, 2, 3 sections and tension members; for tension members and beams without "
    "lateral-torsional buckling μ_0 = η_fi may be used conservatively. Not for deformation criteria or where "
    "instability has to be taken into account. Class 4 sections: θ_crit = 350 °C recommended (4.2.3.6). Table 4.1 "
    "gives θ_a,cr = 711 °C at μ_0 = 0.22, 585 °C at 0.50 and 526 °C at 0.70. Method cited; text not reproduced. "
    "Checked against the public copy on 2026-12-19.",
)


def critical_temperature(mu0):
    """θ_a,cr of (4.22) in °C for a degree of utilization μ_0 (taken not less than 0.013)."""
    mu = max(mu0, MU_MIN)
    return 39.19 * math.log(1.0 / (0.9674 * mu**3.833) - 1.0) + 482.0


def _formula(v, ctx):
    method = v["method"]
    if method == "utilization":
        need = ["utilization"]
    elif method == "resistance":
        need = ["fire_design_effect", "fire_resistance"]
    else:
        need = ["eta_fi"]
    missing = [n for n in need if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: method {method} needs {', '.join(missing)}. No result is returned.",
            hint="utilization: give μ_0; resistance: give E_fi,d and R_fi,d,0; eta_fi: give η_fi.",
        )
    if method == "utilization":
        mu0 = v["utilization"]
    elif method == "resistance":
        mu0 = v["fire_design_effect"] / v["fire_resistance"]
    else:
        mu0 = v["eta_fi"]
    if mu0 >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: μ_0 = {mu0:.4g} ≥ 1, the member already fails at the start of the fire. No result is returned.",
            hint="μ_0 = E_fi,d/R_fi,d,0 must be below 1.",
        )
    if mu0 < MU_MIN:
        ctx.warn("utilization_floor", f"μ_0 = {mu0:.4g} is below 0.013; 0.013 is used, as 4.2.4 (2) requires.")
    out = {"utilization_used": max(mu0, MU_MIN), "critical_temperature": critical_temperature(mu0)}
    if v["steel_temperature"] is not None:
        out["temperature_margin"] = out["critical_temperature"] - v["steel_temperature"]
        if out["temperature_margin"] < 0.0:
            ctx.warn("above_critical", "The steel temperature exceeds θ_a,cr: the member fails before this time.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Critical temperature θ_a,cr of steel members from the degree of utilization μ_0 (EN 1993-1-2 4.2.4)",
        version="1.0.0",
        summary=(
            "Critical temperature of a carbon steel member with uniform temperature, θ_a,cr = 39.19·ln[1/(0.9674·"
            "μ_0^3.833) − 1] + 482, from the degree of utilization μ_0 given directly, as E_fi,d/R_fi,d,0, or "
            "conservatively as η_fi for tension members and restrained beams (EN 1993-1-2 4.2.4), with the margin "
            "against a given steel temperature."
        ),
        keywords=(
            "critical temperature",
            "degree of utilization mu0",
            "EN 1993-1-2 4.2.4",
            "temperature domain verification",
            "fire resistance of steel member",
            "欧标",
            "火灾",
            "临界温度",
            "荷载比",
        ),
        inputs=(
            Param(
                "method",
                "How μ_0 is found: utilization (given), resistance (E_fi,d/R_fi,d,0) or eta_fi (μ_0 = η_fi).",
                kind="choice",
                choices=("utilization", "resistance", "eta_fi"),
            ),
            Param("utilization", "Degree of utilization μ_0 at t = 0.", symbol="μ_0", required=False, **_POS),
            Param(
                "fire_design_effect",
                "Design effect in fire E_fi,d (any force; kN).",
                unit="kN",
                symbol="E_fi,d",
                required=False,
                **_POS,
            ),
            Param(
                "fire_resistance",
                "Design resistance in fire at t = 0, R_fi,d,0, from 4.2.3 (same kind of force as E_fi,d).",
                unit="kN",
                symbol="R_fi,d,0",
                required=False,
                **_POS,
            ),
            Param("eta_fi", "Load level reduction factor η_fi (2.4.2).", symbol="η_fi", required=False, **_POS),
            Param(
                "steel_temperature",
                "Steel temperature reached at the required time, for the margin.",
                unit="degC",
                symbol="θ_a",
                required=False,
                hard_min=20.0,
            ),
        ),
        outputs=(
            Output("critical_temperature", "θ_a,cr (4.22).", "degC", "θ_a,cr"),
            Output("utilization_used", "μ_0 used, not less than 0.013.", "1", "μ_0"),
            Output("temperature_margin", "θ_a,cr − θ_a.", "delta_degC", "Δθ"),
        ),
        formulas=(
            "θ_a,cr = 39.19·ln[1/(0.9674·μ_0^3.833) − 1] + 482",
            "μ_0 = E_fi,d/R_fi,d,0 ≥ 0.013",
            "tension members, beams without LTB: μ_0 = η_fi (conservative)",
        ),
        assumptions=(
            "Uniform temperature over the member (the factors κ_1, κ_2 for non-uniform temperature are not applied).",
        ),
        limitations=(
            "Not for deformation criteria, members where instability has to be taken into account (columns, beams "
            "with lateral-torsional buckling) or class 4 sections, for which 4.2.3.6 recommends θ_crit = 350 °C.",
            "Carbon steel only. Heat transfer to find the steel temperature is not calculated.",
        ),
        sources=(EN,),
        related=("mechanical/G-8410", "mechanical/G-8405"),
        formula=_formula,
    )
)
