"""mechanical/G-3504 — torsion and combined shear and torsion, EN 1993-1-1 clause 6.2.7."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3504"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

SECTIONS = ("i_section", "channel", "hollow")

EN_1993 = Source(
    title="EN 1993-1-1, Eurocode 3: Design of steel structures — General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="6.2.7 (2005 edition)",
    note="T_Ed/T_Rd ≤ 1.0. With shear and torsion together the plastic shear resistance is reduced to "
    "V_pl,T,Rd: for I or H sections by √(1 − τ_t,Ed/(1.25·τ_y)), for channels by that factor less τ_w,Ed/τ_y, "
    "and for hollow sections by 1 − τ_t,Ed/τ_y, where τ_y = (f_y/√3)/γ_M0. Method cited; text not reproduced. "
    "Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-18.",
)


def reduction_factor(section, tau_t, tau_w, tau_y):
    """V_pl,T,Rd / V_pl,Rd by expressions (6.26) to (6.28)."""
    if section == "hollow":
        return 1.0 - tau_t / tau_y
    if section not in SECTIONS:
        raise CalcError(
            "invalid_value",
            f"Unknown section_type {section!r}.",
            hint="Use one of: " + ", ".join(SECTIONS) + ".",
        )
    inside = 1.0 - tau_t / (1.25 * tau_y)
    if inside < 0.0:
        return -1.0
    factor = math.sqrt(inside)
    if section == "channel":
        factor -= tau_w / tau_y
    return factor


def _formula(v, ctx):
    tau_y = v["yield_strength"] / math.sqrt(3.0) / v["gamma_m0"]
    factor = reduction_factor(v["section_type"], v["torsion_shear_stress"], v["warping_shear_stress"], tau_y)
    if factor <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the shear stress from torsion alone uses up the whole "
            "shear strength of the section. No result is returned.",
            hint="Check the torsional shear stresses, or choose a section with more torsional resistance.",
        )
    if v["section_type"] != "channel" and v["warping_shear_stress"] > 0.0:
        ctx.warn(
            "warping_stress_not_used",
            "The warping shear stress enters the reduction only for channel sections; it was not used.",
        )
    resistance = factor * v["shear_resistance"]
    out = {
        "reduced_shear_resistance": resistance,
        "reduction_factor": factor,
        "shear_yield_stress": tau_y,
    }
    if v["design_shear"] is not None:
        out["shear_utilization"] = v["design_shear"] / resistance
        if out["shear_utilization"] > 1.0 + 1e-9:
            ctx.warn(
                "shear_resistance_exceeded",
                f"V_Ed is {out['shear_utilization']:.2f} times the shear resistance reduced for torsion.",
            )
    if v["design_torsion"] is not None:
        if v["torsion_resistance"] is None:
            raise CalcError(
                "missing_input",
                "torsion_resistance is needed when design_torsion is given.",
                hint="Give the design torsional resistance T_Rd of the cross-section.",
            )
        out["torsion_utilization"] = v["design_torsion"] / v["torsion_resistance"]
        if out["torsion_utilization"] > 1.0 + 1e-9:
            ctx.warn(
                "torsion_resistance_exceeded",
                f"T_Ed is {out['torsion_utilization']:.2f} times the torsional resistance.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Torsion and shear with torsion (EN 1993-1-1 6.2.7)",
        version="1.0.0",
        summary=(
            "Cross-section checks for torsion by EN 1993-1-1 clause 6.2.7: T_Ed/T_Rd ≤ 1.0, and the plastic "
            "shear resistance reduced for the shear stresses that torsion already puts in the section, "
            "V_pl,T,Rd. The reduction differs for I and H sections, channels and hollow sections."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "torsion check",
            "shear and torsion",
            "Vpl,T,Rd",
            "St Venant shear stress",
            "6.2.7",
            "reduced plastic shear resistance",
            "欧标",
            "扭转校核",
            "剪扭共同作用",
            "受剪承载力折减",
            "自由扭转剪应力",
        ),
        inputs=(
            Param(
                "section_type",
                "i_section: I or H section; channel; hollow: structural hollow section.",
                kind="choice",
                choices=SECTIONS,
            ),
            Param(
                "torsion_shear_stress",
                "Design shear stress from St Venant torsion.",
                unit="MPa",
                symbol="τ_t,Ed",
                hard_min=0.0,
            ),
            Param(
                "warping_shear_stress",
                "Design shear stress from warping torsion (used for channels only).",
                unit="MPa",
                symbol="τ_w,Ed",
                default=0.0,
                default_reason="no warping shear stress unless you give it",
                hard_min=0.0,
            ),
            Param(
                "shear_resistance",
                "Plastic shear resistance without torsion (G-3406).",
                unit="kN",
                symbol="V_pl,Rd",
                **_POS,
            ),
            Param("yield_strength", "Yield strength.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "gamma_m0",
                "Partial factor for resistance of cross-sections.",
                unit="1",
                symbol="γ_M0",
                default=1.0,
                default_reason="recommended value of EN 1993-1-1; check the National Annex",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "design_shear", "Design shear force. Optional.", unit="kN", symbol="V_Ed", required=False, hard_min=0.0
            ),
            Param(
                "design_torsion",
                "Design torsional moment. Optional.",
                unit="kN*m",
                symbol="T_Ed",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "torsion_resistance",
                "Design torsional resistance of the cross-section. Needed with T_Ed.",
                unit="kN*m",
                symbol="T_Rd",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output(
                "reduced_shear_resistance",
                "Plastic shear resistance reduced for torsion.",
                "kN",
                "V_pl,T,Rd",
            ),
            Output("shear_utilization", "V_Ed/V_pl,T,Rd, when V_Ed is given.", "1"),
            Output("torsion_utilization", "T_Ed/T_Rd, when T_Ed is given.", "1"),
            Output("reduction_factor", "V_pl,T,Rd/V_pl,Rd.", "1", intermediate=True),
            Output("shear_yield_stress", "τ_y = (f_y/√3)/γ_M0.", "MPa", "τ_y", intermediate=True),
        ),
        formulas=(
            "τ_y = (f_y/√3)/γ_M0;   T_Ed/T_Rd ≤ 1.0;   V_Ed/V_pl,T,Rd ≤ 1.0",
            "I or H section: V_pl,T,Rd = √(1 − τ_t,Ed/(1.25·τ_y))·V_pl,Rd",
            "channel: V_pl,T,Rd = [√(1 − τ_t,Ed/(1.25·τ_y)) − τ_w,Ed/τ_y]·V_pl,Rd",
            "hollow section: V_pl,T,Rd = [1 − τ_t,Ed/τ_y]·V_pl,Rd",
        ),
        assumptions=(
            "The torsional shear stresses come from an elastic analysis of the member (G-3506, G-3509).",
            "Distortion of the cross-section is prevented.",
        ),
        limitations=(
            "Normal stresses from warping (the bimoment) are checked separately, for example with G-3507 and "
            "the yield criterion (G-4111).",
            "Shear buckling of slender webs is outside this clause.",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-3406", "mechanical/G-3509", "mechanical/G-3507"),
        formula=_formula,
    )
)
