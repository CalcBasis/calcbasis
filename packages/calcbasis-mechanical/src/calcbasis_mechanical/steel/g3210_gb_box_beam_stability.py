"""mechanical/G-3210 — when a box beam needs no overall stability check, GB 50017 clause 6.2.4."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3210"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="6.2.4",
    note="A simply supported box beam needs no overall stability calculation when h/b_0 ≤ 6 and "
    "l_1/b_0 ≤ 95·ε_k², with ε_k = √(235/f_y). Method cited; text not reproduced. Written from memory of the "
    "2017 edition, not checked against the text.",
)


def _formula(v, ctx):
    eps2 = 235.0 / v["yield_strength"]
    depth_ratio = v["depth"] / v["web_spacing"]
    limit = 95.0 * eps2
    max_length = limit * v["web_spacing"] / 1000.0
    out = {
        "max_unbraced_length": max_length,
        "depth_ratio": depth_ratio,
        "length_ratio_limit": limit,
        "steel_grade_factor": math.sqrt(eps2),
    }
    depth_ok = depth_ratio <= 6.0 + 1e-9
    if not depth_ok:
        ctx.warn(
            "depth_ratio_exceeded",
            f"h/b_0 = {depth_ratio:.2f} is above 6, so the exemption does not apply whatever the unbraced length.",
        )
    if v["unbraced_length"] is not None:
        ratio = v["unbraced_length"] * 1000.0 / v["web_spacing"]
        out["length_ratio"] = ratio
        out["utilization"] = ratio / limit
        if ratio > limit * (1.0 + 1e-9):
            ctx.warn(
                "stability_check_needed",
                f"l_1/b_0 = {ratio:.1f} is above the limit {limit:.1f}: the overall stability of the beam has "
                "to be calculated (G-3204).",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Box beam exempt from the overall stability check (GB 50017)",
        version="1.0.0",
        summary=(
            "Condition under which a simply supported box beam needs no overall (lateral-torsional) stability "
            "calculation, by GB 50017 clause 6.2.4: the depth is not more than 6 times the web spacing, and the "
            "unbraced length of the compression flange is not more than 95·ε_k² times the web spacing. Returns "
            "the longest unbraced length that still qualifies."
        ),
        keywords=(
            "GB 50017",
            "box beam",
            "box girder stability",
            "overall stability exemption",
            "unbraced length limit",
            "95 epsilon",
            "6.2.4",
            "国标",
            "箱形截面梁",
            "整体稳定",
            "可不计算整体稳定",
            "侧向支承间距",
            "钢号修正系数",
        ),
        inputs=(
            Param("depth", "Overall depth of the box section.", unit="mm", symbol="h", **_POS),
            Param(
                "web_spacing",
                "Width of the compression flange between the two webs.",
                unit="mm",
                symbol="b_0",
                **_POS,
            ),
            Param(
                "yield_strength",
                "Nominal yield strength of the steel grade (235 for Q235, 355 for Q355).",
                unit="MPa",
                symbol="f_y",
                soft_min=235.0,
                soft_max=460.0,
                range_reason="the grades of GB 50017, Q235 to Q460",
                **_POS,
            ),
            Param(
                "unbraced_length",
                "Distance between lateral supports of the compression flange. Optional.",
                unit="m",
                symbol="l_1",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output(
                "max_unbraced_length",
                "Longest unbraced length for which no stability calculation is needed.",
                "m",
                "l_1,max",
            ),
            Output("utilization", "(l_1/b_0)/(95·ε_k²), when l_1 is given.", "1"),
            Output("depth_ratio", "h/b_0; must not exceed 6.", "1", intermediate=True),
            Output("length_ratio", "l_1/b_0.", "1", intermediate=True),
            Output("length_ratio_limit", "95·ε_k².", "1", intermediate=True),
            Output("steel_grade_factor", "ε_k = √(235/f_y).", "1", "ε_k", intermediate=True),
        ),
        formulas=(
            "ε_k = √(235/f_y)",
            "h/b_0 ≤ 6",
            "l_1/b_0 ≤ 95·ε_k²;   l_1,max = 95·ε_k²·b_0",
        ),
        assumptions=(
            "Simply supported box beam with two webs, with twist prevented at the supports.",
            "Both conditions have to hold; local stability of the plates is checked separately.",
        ),
        limitations=(
            "Limits are written from memory of the 2017 edition and were not checked against the text.",
            "Cantilevers and continuous beams are outside the clause.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-3204", "mechanical/G-3205", "mechanical/G-3107"),
        formula=_formula,
    )
)
