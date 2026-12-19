"""mechanical/G-7512 — GB 50017 stress in the slab reinforcement of a cracked hogging composite section."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from .g7502_gb_composite_sagging_moment import SECTION_INPUTS, plates

CALC_ID = "mechanical/G-7512"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="14.5.1, 14.5.2, expressions (14.5.2-1) and (14.5.2-2)",
    note="Stress in the longitudinal bars of the cracked section under the characteristic combination: "
    "σ_sk = M_k·y_s/I_cr with M_k = M_e·(1 − α_r). I_cr is the second moment of area of the section made of "
    "the bars and the steel beam, y_s the distance from the bar centroid to its neutral axis, M_e the "
    "support moment from uncracked elastic analysis of the loads applied after composite action, α_r the "
    "serviceability redistribution, preferably not above 15 %. The crack width itself follows GB 50010 for "
    "a member in axial tension. Method cited; text not reproduced. Checked against a public online copy of "
    "the text of GB 50017-2017 on 2026-12-19.",
)

ELASTIC = Source(
    title="Elastic properties of the section made of the steel beam and the bars",
    publisher="CalcBasis",
    license_status="public_domain",
    note="Centroid and second moment of area of three rectangular plates and a point area for the bars, by "
    "the parallel axis theorem. Plain geometry worked out here; the bars count with their full area "
    "(same modulus as the steel beam).",
)


def cracked_section(parts, bar_area: float, bar_height: float) -> dict:
    """Elastic properties of plates (top down) plus bars `bar_height` above the top of the steel beam."""
    area = bar_area
    moment = -bar_area * bar_height
    top = 0.0
    for width, height in parts:
        area += width * height
        moment += width * height * (top + height / 2.0)
        top += height
    centroid = moment / area
    inertia = bar_area * (centroid + bar_height) ** 2
    top = 0.0
    for width, height in parts:
        inertia += width * height**3 / 12.0 + width * height * (top + height / 2.0 - centroid) ** 2
        top += height
    return {"area": area, "centroid": centroid, "inertia": inertia, "bar_distance": centroid + bar_height}


def _formula(v, ctx):
    r = cracked_section(plates(v), v["rebar_area"], v["rebar_height"])
    moment = v["elastic_moment"] * (1.0 - v["redistribution"])
    out = {
        "service_moment": moment,
        "neutral_axis_depth": r["centroid"],
        "bar_distance": r["bar_distance"],
        "cracked_inertia": r["inertia"] * 1e-4,
        "rebar_stress": moment * 1e6 * r["bar_distance"] / r["inertia"],
    }
    if v["redistribution"] > 0.15 + 1e-12:
        ctx.warn("redistribution_above_15_percent", "The serviceability redistribution should not exceed 15 %.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Reinforcement stress in the cracked hogging section of a composite beam (GB 50017)",
        version="1.0.0",
        summary=(
            "Stress in the longitudinal slab reinforcement over the support of a continuous composite beam "
            "under the characteristic combination per GB 50017 clause 14.5.2, with the cracked section "
            "properties of the steel beam and the bars. It is the input to the crack width check of GB 50010."
        ),
        keywords=(
            "GB 50017 composite beam crack width hogging",
            "reinforcement stress cracked section sigma sk",
            "continuous composite beam serviceability support moment",
            "cracked second moment of area steel beam and rebar",
            "组合梁 负弯矩区 裂缝宽度",
            "纵向受拉钢筋应力 σsk",
            "开裂截面惯性矩",
            "连续组合梁 支座负弯矩调幅",
        ),
        inputs=(
            *[p for p in SECTION_INPUTS if p.name != "steel_strength"],
            Param(
                "rebar_area",
                "Longitudinal slab reinforcement within the effective width.",
                unit="mm**2",
                symbol="A_st",
                **_POS,
            ),
            Param(
                "rebar_height",
                "Height of the bar centroid above the top of the steel beam.",
                unit="mm",
                symbol="h_st",
                **_POS,
            ),
            Param(
                "elastic_moment",
                "Hogging support moment from uncracked elastic analysis, characteristic loads applied after "
                "composite action.",
                unit="kN*m",
                symbol="M_e",
                **_POS,
            ),
            Param(
                "redistribution",
                "Serviceability moment redistribution at the support, as a fraction.",
                symbol="α_r",
                hard_min=0.0,
                hard_max=0.5,
            ),
        ),
        outputs=(
            Output("rebar_stress", "Stress in the longitudinal bars of the cracked section.", "MPa", "σ_sk"),
            Output("service_moment", "Support moment after redistribution.", "kN*m", "M_k"),
            Output("cracked_inertia", "Second moment of area of the steel beam with the bars.", "cm**4", "I_cr"),
            Output("bar_distance", "Distance from the bar centroid to the neutral axis.", "mm", "y_s"),
            Output(
                "neutral_axis_depth",
                "Depth of the elastic neutral axis below the top of the steel beam.",
                "mm",
                "y_0",
                intermediate=True,
            ),
        ),
        formulas=(
            "M_k = M_e·(1 − α_r)",
            "σ_sk = M_k·y_s/I_cr",
            "I_cr, y_s: elastic section of the steel beam plus A_st at h_st above its top",
        ),
        assumptions=(
            "The concrete is fully cracked; only the bars and the steel beam resist the moment.",
            "The bars are counted with their full area, without a modular ratio to the steel beam.",
            "The steel beam is an I-section of three rectangular plates.",
        ),
        limitations=(
            "The crack width and its limit follow GB 50010 and are not calculated here.",
            "For a cantilever the moment follows from equilibrium; enter it with zero redistribution.",
            "Moments from loads applied before composite action are not included.",
        ),
        sources=(GB_50017, ELASTIC),
        related=("mechanical/G-7504", "mechanical/G-7501"),
        formula=_formula,
    )
)
