"""mechanical/M-8304 — design strength of an adhesive after temperature, ageing and fatigue."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-8304"
SIKA = Source(
    title="General Guideline Structural Bonding, version 2, July 2022",
    publisher="Sika Services AG",
    license_status="method_cited",
    section="2.5 and 2.6, equations 1, 2 and 7",
    url="https://industry.sika.com/dam/dms/global-industry/b/general-guidelinestructuralbonding.pdf",
    note="Read on 2026-12-23: the reduction factors, the safety factor of 1.5 to 2.5, the example of a train door and the "
    "combined check of shear and tension.",
)


def _share(name: str, text: str, symbol: str, reason: str) -> Param:
    return Param(
        name,
        text,
        unit="1",
        symbol=symbol,
        default=1.0,
        default_reason=reason,
        hard_min=0.0,
        hard_min_exclusive=True,
        hard_max=1.5,
    )


def _formula(v, ctx):
    total = v["temperature_factor"] * v["thickness_factor"] * v["ageing_factor"] * v["load_factor"]
    scale = total / v["safety_factor"]
    shear = v["shear_strength"] * scale
    out = {"total_factor": total, "design_shear_strength": shear}
    tension = None
    if v["tensile_strength"] is not None:
        tension = v["tensile_strength"] * scale
        out["design_tensile_strength"] = tension
    if v["peak_tensile_stress"] is not None and tension is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: tensile_strength is needed to check peak_tensile_stress.",
            hint="Give the tensile or peel strength of the adhesive as a stress.",
        )
    uses = []
    if v["peak_shear_stress"] is not None:
        uses.append(v["peak_shear_stress"] / shear)
    if v["peak_tensile_stress"] is not None:
        uses.append(v["peak_tensile_stress"] / tension)
    if uses:
        out["utilization"] = math.hypot(*uses)
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn("overloaded", "The bond is overloaded; the utilization is above 1.")
    if v["safety_factor"] < 1.5 - 1e-9:
        ctx.warn("low_safety", "The guideline says that the safety factor is mostly between 1.5 and 2.5.")
    if v["temperature_factor"] == v["ageing_factor"] == v["load_factor"] == 1.0:
        ctx.warn(
            "no_reduction",
            "No factor for temperature, ageing or repeated load is given. The result holds only for a new joint at room "
            "temperature.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Design strength of an adhesive joint",
        version="1.0.0",
        summary="Strength of an adhesive that is left for the design after heat, thickness, ageing and repeated load, and the check of "
        "the peak shear and tensile stress against it.",
        keywords=(
            "adhesive design strength",
            "adhesive reduction factor",
            "bonded joint safety factor",
            "adhesive ageing factor",
            "adhesive temperature factor",
            "adhesive fatigue reduction",
            "structural bonding design",
            "VDI 2229",
            "胶接强度",
            "胶水强度",
            "胶粘剂 折减系数",
            "胶接 设计强度",
            "胶接 安全系数",
            "结构胶 老化",
        ),
        inputs=(
            positive("shear_strength", "Lap shear strength of the new adhesive at room temperature.", "MPa", "τ_c"),
            optional("tensile_strength", "Tensile strength of the new adhesive at room temperature.", "MPa", "σ_c"),
            _share(
                "temperature_factor",
                "Strength at the hottest or coldest use over the strength at room temperature.",
                "γ_T",
                "use at room temperature",
            ),
            _share(
                "thickness_factor",
                "Strength at your glue line thickness over the strength at the tested thickness.",
                "γ_t",
                "same thickness as in the test",
            ),
            _share("ageing_factor", "Strength after the ageing test over the new strength.", "γ_a", "no ageing"),
            _share(
                "load_factor",
                "Strength at the number of load cycles, or under lasting load, over the static strength.",
                "γ_L",
                "static load for a short time",
            ),
            Param(
                "safety_factor",
                "Safety factor, mostly 1.5 to 2.5.",
                unit="1",
                symbol="S_d",
                default=2.0,
                default_reason="middle of the usual range",
                hard_min=1.0,
            ),
            optional("peak_shear_stress", "Largest shear stress in the glue line.", "MPa", "τ_max"),
            optional("peak_tensile_stress", "Largest tensile or peel stress in the glue line.", "MPa", "σ_max"),
        ),
        outputs=(
            Output("design_shear_strength", "Shear strength for the design.", "MPa", "τ_a"),
            Output("design_tensile_strength", "Tensile strength for the design.", "MPa", "σ_a"),
            Output("utilization", "Peak stresses over the design strength.", "1", "u"),
            Output("total_factor", "Product of all reduction factors.", "1", "γ"),
        ),
        formulas=(
            "γ = γ_T·γ_t·γ_a·γ_L",
            "τ_a = τ_c·γ/S_d, σ_a = σ_c·γ/S_d",
            "u = √((σ_max/σ_a)² + (τ_max/τ_a)²) ≤ 1",
        ),
        assumptions=(
            "The effects are independent, so their factors multiply.",
            "Tension is reduced by the same factors as shear.",
        ),
        limitations=(
            "The factors must come from tests of your adhesive on your surfaces. This calculation does not know them.",
            "Compare the peak stress at the ends of the overlap, not the mean stress. M-8302 gives it.",
            "Ageing in the laboratory does not predict the life outdoors.",
        ),
        sources=(SIKA,),
        related=("mechanical/M-8301", "mechanical/M-8302", "mechanical/M-8303"),
        formula=_formula,
    )
)
