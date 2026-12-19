"""mechanical/G-6309 — GB 50017 embedment depth of an embedded column base."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6309"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="12.7.9, expressions (12.7.9-1) and (12.7.9-2); Table 12.7.10",
    note="Embedment depth d of an embedded column base. H and box columns: V/(b_f·d) + 2M/(b_f·d²) + "
    "½·√[(2V/(b_f·d) + 4M/(b_f·d²))² + 4V²/(b_f²·d²)] ≤ f_c. Circular tubes: the same expression with the "
    "outside diameter D in place of b_f, limited to 0.8·f_c. M and V are the design moment and shear at the "
    "bottom of the column, f_c the design compressive strength of the concrete. The depth is also not less "
    "than the value of Table 12.7.10 for solid columns: 1.5 times the section depth, or 1.5·D. Method "
    "cited; text not reproduced. Checked against a public online copy of the text of GB 50017-2017 on "
    "2026-12-19.",
)

TYPES = {"h_or_box": 1.0, "circular_tube": 0.8}


def bearing_stress(moment: float, shear: float, width: float, depth: float) -> float:
    """Left side of (12.7.9-1); N·mm, N, mm."""
    a = shear / (width * depth)
    b = 2.0 * moment / (width * depth**2)
    return a + b + 0.5 * math.sqrt((2.0 * a + 2.0 * b) ** 2 + 4.0 * a**2)


def required_depth(moment: float, shear: float, width: float, limit: float) -> float:
    """Smallest depth at which the stress equals the limit, by bisection (the stress falls as d grows)."""
    low, high = 1.0, 10.0
    while bearing_stress(moment, shear, width, high) > limit:
        high *= 2.0
    for _ in range(200):
        mid = 0.5 * (low + high)
        if bearing_stress(moment, shear, width, mid) > limit:
            low = mid
        else:
            high = mid
    return high


def _formula(v, ctx):
    kind = v["column_type"]
    moment = abs(v["moment"]) * 1e6
    shear = abs(v["shear"]) * 1e3
    if moment == 0.0 and shear == 0.0:
        raise CalcError(
            "invalid_value",
            "Moment and shear are both zero.",
            hint="Enter the design moment and shear at the bottom of the column.",
        )
    width = v["width"]
    limit = TYPES[kind] * v["concrete_strength"]
    d_stress = required_depth(moment, shear, width, limit)
    out = {"stress_limit": limit, "strength_depth": d_stress, "minimum_depth": d_stress}
    section = width if kind == "circular_tube" else v["section_depth"]
    if kind == "circular_tube" and v["section_depth"] is not None:
        raise CalcError(
            "invalid_value",
            "A circular tube has no separate section depth.",
            hint="Leave section_depth out; width is the outside diameter.",
        )
    if section is not None:
        out["table_depth"] = 1.5 * section
        out["minimum_depth"] = max(d_stress, out["table_depth"])
    if v["embedment_depth"] is not None:
        d = v["embedment_depth"]
        out["concrete_stress"] = bearing_stress(moment, shear, width, d)
        out["stress_utilisation"] = out["concrete_stress"] / limit
        out["depth_utilisation"] = out["minimum_depth"] / d
        if out["depth_utilisation"] > 1.0:
            ctx.warn("embedment_too_shallow", "The embedment is less than the depth required.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Embedment depth of an embedded column base (GB 50017)",
        version="1.0.0",
        summary=(
            "Embedment depth of a steel column cast into a reinforced concrete foundation per GB 50017 clause "
            "12.7.9: the concrete bearing stress from the moment and shear at the column bottom for H, box "
            "and circular tube columns, the depth at which it meets the limit, and the least depth of Table "
            "12.7.10."
        ),
        keywords=(
            "GB 50017 embedded column base depth",
            "column embedment concrete bearing stress",
            "embedded base moment shear check",
            "steel column cast into foundation",
            "埋入式柱脚 埋深",
            "柱脚埋入深度",
            "埋入式柱脚 混凝土承压",
            "插入式柱脚 实腹柱 计算",
        ),
        inputs=(
            Param("column_type", "H or box column, or circular tube column.", kind="choice", choices=tuple(TYPES)),
            Param("moment", "Design moment at the bottom of the column.", unit="kN*m", symbol="M"),
            Param("shear", "Design shear at the bottom of the column.", unit="kN", symbol="V"),
            Param(
                "width", "Flange width of the column, or outside diameter of the tube.", unit="mm", symbol="b_f", **_POS
            ),
            Param(
                "concrete_strength",
                "Design compressive strength of the concrete (GB 50010).",
                unit="MPa",
                symbol="f_c",
                **_POS,
            ),
            Param(
                "section_depth",
                "Depth of the H or box section, for the least depth of Table 12.7.10.",
                unit="mm",
                symbol="h_c",
                required=False,
                **_POS,
            ),
            Param("embedment_depth", "Embedment depth to be checked.", unit="mm", symbol="d", required=False, **_POS),
        ),
        outputs=(
            Output("minimum_depth", "Least embedment depth.", "mm", "d_min"),
            Output("strength_depth", "Depth at which the concrete stress equals its limit.", "mm", "d_s"),
            Output("table_depth", "Least depth of Table 12.7.10.", "mm", "d_t"),
            Output("concrete_stress", "Concrete bearing stress at the depth entered.", "MPa", "σ_c"),
            Output("stress_utilisation", "Concrete stress divided by its limit.", "1", "u_σ"),
            Output("depth_utilisation", "Least depth divided by the depth entered.", "1", "u_d"),
            Output("stress_limit", "f_c, or 0.8·f_c for circular tubes.", "MPa", "f_lim", intermediate=True),
        ),
        formulas=(
            "a = V/(b_f·d), b = 2M/(b_f·d²)",
            "σ_c = a + b + ½·√((2a + 2b)² + 4a²)",
            "H, box: σ_c ≤ f_c; circular tube (b_f = D): σ_c ≤ 0.8·f_c",
            "d ≥ 1.5·h_c or 1.5·D",
        ),
        assumptions=("The moment and shear act in the plane for which the width is entered.",),
        limitations=(
            "Reinforcement around the embedded column, cover and edge distances, and the base plate follow "
            "clauses 12.7.7 and 12.7.8 and GB 50010; they are not checked here.",
            "The same expressions serve solid columns set in a socket (clause 12.7.10).",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-6310", "mechanical/G-6311", "mechanical/G-6005"),
        formula=_formula,
    )
)
