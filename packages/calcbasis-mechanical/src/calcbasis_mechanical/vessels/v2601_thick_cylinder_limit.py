"""mechanical/V-2601 — yield, full-plastic and burst pressure of a thick cylinder."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-2601"

LAME_YIELD = Source(
    title="Onset of yield and full plasticity of a thick cylinder under internal pressure (Lamé stresses with "
    "the von Mises and Tresca criteria; plasticity texts, e.g. Hill, The Mathematical Theory of Plasticity)",
    license_status="public_domain",
    note="At the bore the Lamé stress difference σ_θ − σ_r = 2·p·K²/(K² − 1); with closed ends the axial "
    "stress is their mean, so von Mises gives first yield at p = σ_y·(K² − 1)/(√3·K²) and Tresca at "
    "σ_y·(K² − 1)/(2·K²). For a perfectly plastic wall, integrating equilibrium with σ_θ − σ_r constant gives "
    "the collapse pressure (2/√3)·σ_y·ln K (von Mises) or σ_y·ln K (Tresca). Derived here from the Lamé "
    "solution used in mechanical/V-2004; the same expressions with the tensile strength are the Nadai and "
    "Turner burst formulas, whose form (strength times ln(D_o/D_i)) was confirmed on 2026-12-17 in the review "
    "by Zhu and co-workers of burst pressure models (OSTI 2998188).",
    url="https://www.osti.gov/servlets/purl/2998188",
)
FAUPEL = Source(
    title="Faupel, Yield and bursting characteristics of heavy-wall cylinders, Transactions of the ASME 78 (1956)",
    license_status="method_cited",
    note="Empirical burst pressure p_b = (2/√3)·σ_y·ln K·(2 − σ_y/σ_u): the full-plastic pressure raised towards "
    "the value for the tensile strength according to the yield ratio. The paper was not read; on 2026-12-22 "
    "the formula was found to equal equation (3) of the review cited above, which also reports that it "
    "overestimates the burst pressure of thick-walled pipe. It describes the model as empirical, using the von "
    "Mises criterion with both yield and tensile strength.",
)
SVENSSON = Source(
    title="Svensson, The bursting pressure of cylindrical and spherical vessels, Journal of Applied Mechanics "
    "25 (1958)",
    license_status="method_cited",
    note="Burst pressure of a cylinder of strain-hardening material, σ = C·ε^n: p_b = σ_u·[0.25/(n + "
    "0.227)]·(e/n)^n·ln K. The paper was not read; on 2026-12-22 the formula was found to equal equation (4) "
    "of the review cited above, which also reports that it overestimates the burst pressure of thick-walled "
    "pipe. For n between 0.05 and 0.3 the factor in front of σ_u·ln K lies between 1.04 and 1.09, between the "
    "Turner value 1 and the Nadai value 1.155.",
)


def _formula(v, ctx):
    d_out, d_in = v["outside_diameter"], v["inside_diameter"]
    if d_out <= d_in:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the outside diameter ({d_out:g} mm) must exceed the inside diameter ({d_in:g} mm).",
            hint="Check the two diameters.",
        )
    k = d_out / d_in
    sy, su, n = v["yield_strength"], v["tensile_strength"], v["strain_hardening_exponent"]
    ln = math.log(k)
    out = {
        "diameter_ratio": k,
        "first_yield_pressure": sy * (k**2 - 1.0) / (math.sqrt(3.0) * k**2),
        "first_yield_pressure_tresca": sy * (k**2 - 1.0) / (2.0 * k**2),
        "full_plastic_pressure": 2.0 / math.sqrt(3.0) * sy * ln,
        "full_plastic_pressure_tresca": sy * ln,
    }
    if su is not None:
        if su < sy:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the tensile strength ({su:g} MPa) is below the yield strength ({sy:g} MPa).",
                hint="Check the two strengths.",
            )
        out["burst_pressure_faupel"] = 2.0 / math.sqrt(3.0) * sy * ln * (2.0 - sy / su)
        out["burst_pressure_turner"] = su * ln
        out["burst_pressure_nadai"] = 2.0 / math.sqrt(3.0) * su * ln
        if n is not None:
            out["burst_pressure_svensson"] = su * 0.25 / (n + 0.227) * (math.e / n) ** n * ln
    elif n is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the Svensson burst pressure needs tensile_strength as well as the hardening exponent.",
            hint="Give the tensile strength, or leave the exponent out.",
        )
    if k < 1.1:
        ctx.warn(
            "thin_wall",
            f"K = {k:.4g} is below 1.1: this is a thin shell; the results hold, but the code formulas of "
            "mechanical/V-2002 are the usual route.",
        )
    return out


def _strength(name: str, text: str, symbol: str, required: bool = True) -> Param:
    return Param(name, text, unit="MPa", symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Yield, full-plastic and burst pressure of a thick cylinder",
        version="1.0.0",
        summary=(
            "Pressure at which a thick-walled cylinder first yields at the bore, becomes fully plastic, and "
            "bursts: von Mises and Tresca yield and collapse pressures, and the Faupel, Svensson, Turner and "
            "Nadai burst estimates. These are failure pressures without any design margin."
        ),
        keywords=(
            "burst pressure",
            "thick cylinder",
            "full plastic pressure",
            "collapse pressure",
            "Faupel",
            "Svensson",
            "high pressure vessel",
            "autofrettage limit",
            "爆破压力",
            "厚壁圆筒",
            "全屈服压力",
            "屈服压力",
            "高压容器",
        ),
        inputs=(
            Param(
                "outside_diameter", "Outside diameter.", unit="mm", symbol="D_o", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "inside_diameter", "Inside diameter.", unit="mm", symbol="D_i", hard_min=0.0, hard_min_exclusive=True
            ),
            _strength("yield_strength", "Yield strength of the material at temperature.", "σ_y"),
            _strength(
                "tensile_strength",
                "Tensile strength at temperature. Needed for the burst pressures; left out, only the yield and "
                "full-plastic pressures are returned.",
                "σ_u",
                required=False,
            ),
            Param(
                "strain_hardening_exponent",
                "Exponent n of the true stress-strain curve σ = C·ε^n (equal to the true uniform strain). "
                "Needed for the Svensson burst pressure only. No default.",
                symbol="n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                soft_min=0.02,
                soft_max=0.5,
                range_reason="Steels lie between about 0.05 (high strength) and 0.3 (annealed, austenitic 0.4 to 0.5).",
            ),
        ),
        outputs=(
            Output("first_yield_pressure", "Pressure at first yield at the bore, von Mises.", "MPa", "p_y"),
            Output("full_plastic_pressure", "Pressure at which the whole wall has yielded, von Mises.", "MPa", "p_c"),
            Output("burst_pressure_faupel", "Faupel burst pressure.", "MPa", "p_b"),
            Output("burst_pressure_svensson", "Svensson burst pressure.", "MPa", "p_b,S"),
            Output("burst_pressure_turner", "Turner (Tresca, tensile strength) burst pressure.", "MPa", "p_b,T"),
            Output("burst_pressure_nadai", "Nadai (von Mises, tensile strength) burst pressure.", "MPa", "p_b,N"),
            Output("first_yield_pressure_tresca", "Pressure at first yield at the bore, Tresca.", "MPa", "p_y,T"),
            Output("full_plastic_pressure_tresca", "Full-plastic pressure, Tresca.", "MPa", "p_c,T"),
            Output("diameter_ratio", "Outside over inside diameter.", "", "K", intermediate=True),
        ),
        formulas=(
            "K = D_o/D_i",
            "p_y = σ_y·(K² − 1)/(√3·K²), Tresca: σ_y·(K² − 1)/(2·K²)",
            "p_c = (2/√3)·σ_y·ln K, Tresca: σ_y·ln K",
            "Faupel: p_b = (2/√3)·σ_y·ln K·(2 − σ_y/σ_u)",
            "Svensson: p_b = σ_u·[0.25/(n + 0.227)]·(e/n)^n·ln K",
            "Turner: σ_u·ln K, Nadai: (2/√3)·σ_u·ln K",
        ),
        assumptions=(
            "Long cylinder with closed ends under internal pressure only, uniform temperature, no residual "
            "stress (no autofrettage), no flaws.",
            "Strengths are the actual values of the material; with specified minimum values the results are "
            "lower bounds of what a sound cylinder will show.",
        ),
        limitations=(
            "Failure pressures, not design pressures: no safety factor is applied. A design code (for example "
            "ASME VIII-3) divides a collapse pressure of this kind by its own margin.",
            "Not for brittle materials, cracks, corrosion defects, fatigue or creep.",
            "The Faupel and Svensson formulas were checked against a review paper, not the original papers; the review "
            "reports that both overestimate the burst pressure of thick-walled pipe.",
        ),
        sources=(LAME_YIELD, FAUPEL, SVENSSON),
        related=("mechanical/V-2004", "mechanical/P-209", "mechanical/V-2002"),
        formula=_formula,
    )
)
