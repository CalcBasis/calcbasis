"""mechanical/G-4405 — equivalent stabilizing force on a bracing system, EN 1993-1-1 clause 5.3.3."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4405"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993 = Source(
    title="EN 1993-1-1, Eurocode 3: Design of steel structures — General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="5.3.3(1), (2) (2005 edition)",
    note="Members restrained by a bracing system are given an initial bow e_0 = α_m·L/500 with "
    "α_m = √(0.5·(1 + 1/m)). The bow may be replaced by the equivalent stabilizing load "
    "q_d = ΣN_Ed·8·(e_0 + δ_q)/L², where δ_q is the in-plane deflection of the bracing system under q_d and "
    "external loads (zero if second-order theory is used). For a beam N_Ed = M_Ed/h. Method cited; text not "
    "reproduced. "
    "Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-18.",
)


def _formula(v, ctx):
    span = v["span"] * 1000.0
    alpha_m = math.sqrt(0.5 * (1.0 + 1.0 / v["members"]))
    bow = alpha_m * span / 500.0
    load = v["total_axial_force"] * 8.0 * (bow + v["bracing_deflection"]) / span**2 * 1000.0
    return {
        "stabilizing_load": load,
        "bow_imperfection": bow,
        "member_factor": alpha_m,
        "end_reaction": load * v["span"] / 2.0,
        "load_fraction": load * v["span"] / v["total_axial_force"] if v["total_axial_force"] > 0.0 else 0.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Equivalent stabilizing force on a bracing system (EN 1993-1-1 5.3.3)",
        version="1.0.0",
        summary=(
            "Uniform load that a bracing system has to carry for holding compression members or compression "
            "flanges straight, by EN 1993-1-1 clause 5.3.3. The restrained members get an initial bow "
            "e_0 = α_m·L/500, which is equivalent to q_d = ΣN_Ed·8·(e_0 + δ_q)/L² on the bracing."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "bracing system imperfection",
            "stabilizing force",
            "equivalent stabilizing load",
            "roof bracing",
            "5.3.3",
            "L/500",
            "欧标",
            "支撑体系",
            "等效稳定力",
            "屋面支撑",
            "初弯曲",
        ),
        inputs=(
            Param("span", "Span of the bracing system.", unit="m", symbol="L", **_POS),
            Param(
                "members",
                "Number of members restrained by the bracing system.",
                unit="1",
                symbol="m",
                default=1.0,
                default_reason="one restrained member, no reduction",
                hard_min=1.0,
            ),
            Param(
                "total_axial_force",
                "Sum of the design compression forces in the restrained members; for a beam, M_Ed/h per beam.",
                unit="kN",
                symbol="ΣN_Ed",
                hard_min=0.0,
            ),
            Param(
                "bracing_deflection",
                "In-plane deflection of the bracing system under q_d and external loads from first-order analysis.",
                unit="mm",
                symbol="δ_q",
                default=0.0,
                default_reason="zero when second-order theory is used; otherwise iterate with the calculated deflection",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("stabilizing_load", "Equivalent stabilizing load on the bracing system.", "kN/m", "q_d"),
            Output("bow_imperfection", "Initial bow of the restrained members.", "mm", "e_0", intermediate=True),
            Output("member_factor", "Reduction factor for the number of members.", "1", "α_m", intermediate=True),
            Output("end_reaction", "q_d·L/2 at each end of the bracing system.", "kN", intermediate=True),
            Output(
                "load_fraction",
                "q_d·L/ΣN_Ed, the total stabilizing load as a fraction of the compression.",
                "1",
                intermediate=True,
            ),
        ),
        formulas=(
            "e_0 = α_m·L/500",
            "α_m = √(0.5·(1 + 1/m))",
            "q_d = ΣN_Ed·8·(e_0 + δ_q)/L²",
        ),
        assumptions=(
            "The compression force is constant along the span; for a beam with varying moment use the largest M_Ed/h.",
            "The stabilizing load is added to wind and other external loads on the bracing.",
        ),
        limitations=(
            "Forces at splices in compression members (clause 5.3.3(4)) are not covered.",
            "With first-order analysis the deflection δ_q has to be found by iteration.",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-4308", "mechanical/G-4401", "mechanical/G-4402"),
        formula=_formula,
    )
)
