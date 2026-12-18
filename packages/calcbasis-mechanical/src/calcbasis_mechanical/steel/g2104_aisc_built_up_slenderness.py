"""mechanical/G-2104 — modified slenderness of built-up compression members and connector spacing, AISC 360 section E6."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2104"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
_KI = {"angles_back_to_back": 0.50, "channels_back_to_back": 0.75, "other": 0.86}

AISC_E6 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter E, section E6 (built-up members)",
    publisher="AISC",
    license_status="method_cited",
    note="For the buckling mode that shears the connectors. Snug-tight bolts: (L_c/r)_m = √((L_c/r)_o² + (a/r_i)²). "
    "Welds or pretensioned bolts: (L_c/r)_m = (L_c/r)_o when a/r_i ≤ 40, otherwise √((L_c/r)_o² + (K_i·a/r_i)²), "
    "K_i = 0.50 for angles back-to-back, 0.75 for channels back-to-back, 0.86 otherwise. The slenderness a/r_i of "
    "each component between connectors must not exceed three-quarters of the governing slenderness of the "
    "member. Method cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-18; the 2022 "
    "edition was not read.",
)


def modified_slenderness(overall: float, component: float, connectors: str, shape: str) -> float:
    """(L_c/r)_m for the overall slenderness and the component slenderness a/r_i."""
    if connectors == "snug_tight_bolts":
        return math.hypot(overall, component)
    if component <= 40.0:
        return overall
    return math.hypot(overall, _KI[shape] * component)


def _formula(v, ctx):
    overall, component = v["overall_slenderness"], v["component_slenderness"]
    modified = modified_slenderness(overall, component, v["connectors"], v["shape"])
    governing = max(modified, v["other_axis_slenderness"] or 0.0)
    limit = 0.75 * governing
    out = {
        "modified_slenderness": modified,
        "component_limit": limit,
        "component_ratio": component / limit,
        "increase": modified / overall,
    }
    if component > limit * (1.0 + 1e-9):
        ctx.warn(
            "connector_spacing_too_large",
            f"a/r_i = {component:.1f} exceeds three-quarters of the governing slenderness ({limit:.1f}): put the "
            "connectors closer.",
        )
    if governing > 200.0:
        ctx.warn("slenderness_above_200", f"The governing slenderness {governing:.0f} is above the recommended 200.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Modified slenderness of built-up compression members (AISC 360 E6)",
        version="1.0.0",
        summary=(
            "Slenderness to use for a compression member made of two or more shapes joined at intervals, such "
            "as double angles or double channels, by AISC 360 section E6. When the member buckles about the axis "
            "that makes the components slide past each other, shear in the connectors makes it more flexible, "
            "and the slenderness is increased. It also checks the spacing rule for the connectors."
        ),
        keywords=(
            "AISC 360",
            "E6",
            "built-up member",
            "double angle",
            "modified slenderness",
            "connector spacing",
            "stitch bolts",
            "intermediate connectors",
            "美标",
            "组合受压构件",
            "修正长细比",
            "双角钢",
            "填板间距",
        ),
        inputs=(
            Param(
                "overall_slenderness",
                "(L_c/r)_o of the built-up member acting as a unit, about the axis whose buckling shears the "
                "connectors.",
                symbol="(L_c/r)_o",
                **_POS,
            ),
            Param(
                "component_slenderness",
                "a/r_i: distance between connectors over the least radius of gyration of one component.",
                symbol="a/r_i",
                **_POS,
            ),
            Param(
                "connectors",
                "snug_tight_bolts, or welded_or_pretensioned (welds or pretensioned bolts).",
                kind="choice",
                choices=("snug_tight_bolts", "welded_or_pretensioned"),
            ),
            Param(
                "shape",
                "Sets K_i for welded or pretensioned connectors: angles_back_to_back 0.50, channels_back_to_back "
                "0.75, other 0.86.",
                kind="choice",
                choices=("angles_back_to_back", "channels_back_to_back", "other"),
            ),
            Param(
                "other_axis_slenderness",
                "L_c/r about the other axis, which the connectors do not affect. Optional; used for the spacing "
                "rule, which refers to the governing slenderness.",
                symbol="L_c/r",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("modified_slenderness", "Slenderness to use in place of (L_c/r)_o.", "1", "(L_c/r)_m"),
            Output(
                "component_ratio",
                "a/r_i over its limit of 0.75 times the governing slenderness; must not exceed 1.0.",
                "1",
            ),
            Output("component_limit", "Largest a/r_i allowed.", "1", intermediate=True),
            Output("increase", "(L_c/r)_m/(L_c/r)_o.", "1", intermediate=True),
        ),
        formulas=(
            "snug-tight bolts: (L_c/r)_m = √((L_c/r)_o² + (a/r_i)²)",
            "welded or pretensioned, a/r_i ≤ 40: (L_c/r)_m = (L_c/r)_o",
            "welded or pretensioned, a/r_i > 40: (L_c/r)_m = √((L_c/r)_o² + (K_i·a/r_i)²)",
            "a/r_i ≤ 0.75 × governing slenderness of the member",
        ),
        assumptions=("The end connections are welded or made with pretensioned bolts, as section E6 requires.",),
        limitations=(
            "Buckling about the axis that does not shear the connectors uses the unmodified slenderness.",
            "Laced and battened columns with open sides are not covered.",
            "The strength itself follows from sections E3 or E4 with the modified slenderness (G-2101, G-2102).",
        ),
        sources=(AISC_E6,),
        related=("mechanical/G-2101", "mechanical/G-2102", "mechanical/G-2108"),
        formula=_formula,
    )
)
