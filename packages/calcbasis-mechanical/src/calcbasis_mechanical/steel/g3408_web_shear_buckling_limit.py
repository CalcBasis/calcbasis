"""mechanical/G-3408 — web slenderness above which shear buckling must be checked (EN 1993-1-1, AISC 360, GB 50017)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3408"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993 = Source(
    title="EN 1993-1-1:2005, Eurocode 3: Design of steel structures, Part 1-1, with EN 1993-1-5 for η",
    publisher="CEN",
    license_status="method_cited",
    section="6.2.6(6)",
    note="Webs without intermediate stiffeners need a shear buckling check to EN 1993-1-5 when h_w/t_w > 72·ε/η, "
    "ε = √(235/f_y). η = 1.2 is recommended for grades up to S460 and 1.0 above; the national annex may fix "
    "another value. Method cited; text not reproduced. "
    "Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-18.",
)
AISC_G2 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter G, section G2.1",
    publisher="AISC",
    license_status="method_cited",
    note="Rolled I-shapes with h/t_w ≤ 2.24·√(E/F_y): C_v1 = 1.0 with φ_v = 1.00. Other webs: C_v1 = 1.0 while "
    "h/t_w ≤ 1.10·√(k_v·E/F_y), with k_v = 5.34 for webs without transverse stiffeners. Method cited; text not "
    "reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-18; the 2022 "
    "edition was not read.",
)
GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures",
    publisher="MOHURD",
    license_status="method_cited",
    section="6.3.1, 6.3.2",
    note="Webs with h_0/t_w > 80·ε_k, ε_k = √(235/f_y), need transverse stiffeners or a buckling check. Method "
    "cited; text not reproduced. Written from memory, not checked against the text.",
)


def slenderness_limit(rule: str, fy: float, e: float, eta: float) -> float:
    """Web slenderness up to which shear buckling need not be checked."""
    if rule == "en_unstiffened_web":
        return 72.0 * math.sqrt(235.0 / fy) / eta
    if rule == "aisc_rolled_i_shape":
        return 2.24 * math.sqrt(e / fy)
    if rule == "aisc_unstiffened_web":
        return 1.10 * math.sqrt(5.34 * e / fy)
    return 80.0 * math.sqrt(235.0 / fy)


def _formula(v, ctx):
    limit = slenderness_limit(v["rule"], v["yield_strength"], v["elastic_modulus"], v["eta"])
    out = {"slenderness_limit": limit}
    if v["web_slenderness"] is not None:
        out["slenderness_ratio"] = v["web_slenderness"] / limit
        if out["slenderness_ratio"] > 1.0 + 1e-9:
            ctx.warn(
                "shear_buckling_check_needed",
                f"The web slenderness {v['web_slenderness']:.1f} is above the limit {limit:.1f}: the shear "
                "strength must allow for web buckling.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Web slenderness limit for shear buckling (EN 1993-1-1, AISC 360, GB 50017)",
        version="1.0.0",
        summary=(
            "The web depth-to-thickness ratio up to which a beam web reaches its full shear yield strength "
            "without buckling, by Eurocode 3, AISC 360 or GB 50017. Above the limit the shear strength must be "
            "reduced for web buckling or the web stiffened. Give the web slenderness as well to see how it "
            "compares."
        ),
        keywords=(
            "shear buckling",
            "web slenderness limit",
            "72 epsilon",
            "EN 1993-1-1",
            "AISC 360",
            "GB 50017",
            "h/tw",
            "unstiffened web",
            "腹板高厚比",
            "受剪屈曲",
            "腹板稳定",
            "加劲肋",
        ),
        inputs=(
            Param(
                "rule",
                "en_unstiffened_web: 72·ε/η of EN 1993-1-1. aisc_rolled_i_shape: 2.24·√(E/F_y) of AISC 360 G2.1(a). "
                "aisc_unstiffened_web: 1.10·√(k_v·E/F_y) with k_v = 5.34. gb_unstiffened_web: 80·ε_k of GB 50017.",
                kind="choice",
                choices=("en_unstiffened_web", "aisc_rolled_i_shape", "aisc_unstiffened_web", "gb_unstiffened_web"),
            ),
            Param(
                "yield_strength",
                "Yield strength of the web. No default: it depends on the grade and thickness.",
                unit="MPa",
                symbol="f_y",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by the three standards lie in this range.",
                **_POS,
            ),
            Param(
                "web_slenderness",
                "Web depth over thickness, as the chosen standard measures it (h_w/t_w, h/t_w or h_0/t_w). Optional.",
                symbol="h_w/t_w",
                required=False,
                **_POS,
            ),
            Param(
                "eta",
                "Factor η of EN 1993-1-5 for the Eurocode rule.",
                symbol="η",
                default=1.2,
                default_reason="recommended in EN 1993-1-5 for grades up to S460; use 1.0 above S460 or where the "
                "national annex says so",
                hard_min=1.0,
                hard_max=1.2,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of steel, used by the AISC rules.",
                unit="MPa",
                symbol="E",
                default=199947.96,
                default_reason="29,000 ksi, the value AISC 360 states for steel",
                **_POS,
            ),
        ),
        outputs=(
            Output(
                "slenderness_limit",
                "Web slenderness up to which shear buckling need not be checked.",
                "1",
            ),
            Output(
                "slenderness_ratio",
                "web_slenderness / limit (when the slenderness is given). Above 1.0 a buckling check is needed.",
                "1",
            ),
        ),
        formulas=(
            "EN 1993-1-1: h_w/t_w ≤ 72·ε/η,   ε = √(235/f_y)",
            "AISC 360, rolled I-shapes: h/t_w ≤ 2.24·√(E/F_y)",
            "AISC 360, other webs without stiffeners: h/t_w ≤ 1.10·√(5.34·E/F_y)",
            "GB 50017: h_0/t_w ≤ 80·ε_k,   ε_k = √(235/f_y)",
        ),
        assumptions=("The web has no transverse stiffeners between supports.",),
        limitations=(
            "Stiffened webs have higher limits that depend on the panel aspect ratio; they are not given here.",
            "The GB 50017 limit is written from memory and has not been checked against the text.",
            "Each standard measures the web depth in its own way; use the matching definition.",
        ),
        sources=(EN_1993, AISC_G2, GB_50017),
        related=("mechanical/G-3401", "mechanical/G-3406", "mechanical/G-3202", "mechanical/G-3402"),
        formula=_formula,
    )
)
