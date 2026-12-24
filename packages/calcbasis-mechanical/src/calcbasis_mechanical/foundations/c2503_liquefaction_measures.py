"""mechanical/C-2503 — Measures against liquefaction (GB 50011)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50011, not_negative, positive

CALC_ID = "mechanical/C-2503"
SCOPE = "Follows GB 50011-2010 (2016). GB 55002-2021 overrides it where the two differ."
# Table 4.3.6: smallest measure for the grades slight, moderate and severe
_LEVELS = {"b": (2, 4, 5), "c": (1, 2, 4), "d": (0, 0, 2)}
_TEXT = (
    "No measure is needed.",
    "Treat the foundation and the structure; doing nothing is also allowed.",
    "Treat the foundation and the structure, or do more.",
    "",
    "Remove all liquefaction settlement, or remove a part of it and also treat the foundation and the structure.",
    "Remove all liquefaction settlement.",
)


def _formula(v, ctx):
    index, kind = v["liquefaction_index"], v["building_class"]
    if index <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a site with an index of zero does not liquefy.",
            hint="Use the index of L-8008. No measure is needed without liquefaction.",
        )
    grade = 1 if index <= 6.0 else 2 if index <= 18.0 else 3
    level = _LEVELS["b" if kind == "a" else kind][grade - 1]
    text = _TEXT[level]
    if level == 2 and kind in "ab":
        text = "Remove a part of the liquefaction settlement, or treat the foundation and the structure."
    ctx.warn("measure", text)
    if kind == "a":
        ctx.warn("special_study", "A class A building needs its own study. The measures for class B are the least.")
    depth, base, width = v["liquefaction_depth"], v["base_depth"], v["base_width"]
    below = depth - base
    if below <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the base already lies below the layer that liquefies.",
            hint="Clause 4.3.7 asks for 0.5 m of a deep foundation in the stable layer.",
        )
    full_side = max(below / 2.0, width / 5.0)
    result = {
        "liquefaction_grade": float(grade),
        "measure_level": float(level),
        "full_treatment_depth": below,
        "full_treatment_side": full_side,
        "deep_base_depth": depth + 0.5,
        "pile_embedment": 0.8 if v["bearing_layer"] == "dense_or_hard" else 1.5,
        "remaining_index_limit": 4.0 if v["foundation"] == "raft_centre" else 5.0,
    }
    if v["foundation"] == "pad_or_strip":
        mark = v["characteristic_depth"]
        if mark is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: pads and strips need characteristic_depth.",
                hint="Table 4.3.3: 6, 7, 8 m for silt and 7, 8, 9 m for sand at 7, 8, 9 degrees.",
            )
        partial = min(max(mark, width), below)
        result["partial_treatment_depth"] = partial
        result["partial_treatment_side"] = max(partial / 2.0, width / 5.0)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Measures against liquefaction (GB 50011)",
        version="1.0.0",
        summary="Required measures against liquefaction from the building class and the liquefaction grade, with the depth, width and length limits of GB 50011, 4.3.6 to 4.3.8.",
        keywords=(
            "ground below my building liquefies what to do",
            "what must I do when the ground liquefies",
            "地基会液化采取什么措施",
            "liquefaction measures",
            "liquefaction mitigation",
            "liquefaction index",
            "building seismic category",
            "treatment width",
            "treatment depth",
            "抗液化措施",
            "液化等级",
            "抗震设防类别",
            "全部消除液化沉陷",
            "部分消除液化沉陷",
            "处理深度",
            "处理宽度",
            "GB 50011",
        ),
        inputs=(
            Param(
                "building_class",
                "Seismic class of the building, 甲 a, 乙 b, 丙 c, 丁 d.",
                kind="choice",
                choices=("a", "b", "c", "d"),
            ),
            positive("liquefaction_index", "Liquefaction index of the site (L-8008).", "1", "I_lE"),
            positive("liquefaction_depth", "Depth of the bottom of the layer that liquefies.", "m", "d_l"),
            not_negative("base_depth", "Depth of the base.", "m", "d_b"),
            positive("base_width", "Width of the foundation.", "m", "b"),
            Param(
                "foundation",
                "Kind of foundation: pad_or_strip, the edge zone of a large raft or box, or its centre, a quarter of the length away from every edge.",
                kind="choice",
                choices=("pad_or_strip", "raft_edge", "raft_centre"),
                default="pad_or_strip",
                default_reason="most footings",
            ),
            positive(
                "characteristic_depth",
                "Characteristic depth of the soil that liquefies, Table 4.3.3; needed for pads and strips.",
                "m",
                "d_0",
                False,
            ),
            Param(
                "bearing_layer",
                "Stable layer that carries piles: dense_or_hard is gravel, coarse or medium sand, hard clay and dense silt.",
                kind="choice",
                choices=("dense_or_hard", "other"),
                default="other",
                default_reason="the longer length is on the safe side",
            ),
        ),
        outputs=(
            Output("liquefaction_grade", "1 slight, 2 moderate, 3 severe.", "1", "G_l"),
            Output(
                "measure_level",
                "0 none, 1 optional, 2 foundation and structure or partial removal, 4 full removal or partial with structure, 5 full removal.",
                "1",
                "G_m",
            ),
            Output("full_treatment_depth", "Depth of ground treatment below the base for full removal.", "m", "h_f"),
            Output("full_treatment_side", "Width of this treatment beyond the edge of the base.", "m", "w_f"),
            Output("deep_base_depth", "Least depth of the base of a deep foundation.", "m", "d_f"),
            Output("pile_embedment", "Least length of the pile in the stable layer, without its tip.", "m", "l_s"),
            Output("remaining_index_limit", "Largest index left after a partial treatment.", "1", "I_r"),
            Output(
                "partial_treatment_depth",
                "Least depth of a partial treatment below the base of a pad or strip.",
                "m",
                "h_p",
            ),
            Output("partial_treatment_side", "Width of the partial treatment beyond the edge.", "m", "w_p"),
        ),
        formulas=(
            "slight: I_lE ≤ 6, moderate: I_lE ≤ 18, else severe",
            "h_f = d_l − d_b, w_f = max(h_f/2, b/5)",
            "d_f = d_l + 0.5, l_s = 0.8 or 1.5",
            "h_p = max(d_0, b) ≤ h_f, w_p = max(h_p/2, b/5)",
        ),
        assumptions=("The layer that liquefies is level and even.",),
        limitations=(
            SCOPE,
            "The length of a pile must also follow from its capacity.",
            "The rest of the index after a partial treatment must be checked with L-8008.",
            "Ground near old rivers, banks and slopes, where it can flow sideways, needs its own check (4.3.10).",
        ),
        sources=(gb50011("4.3.5 to 4.3.8, Table 4.3.6", "Liquefaction grades, measures and their limits."),),
        related=(
            "mechanical/L-8008",
            "mechanical/C-2502",
            "mechanical/C-2505",
            "mechanical/C-9304",
        ),
        formula=_formula,
    )
)
