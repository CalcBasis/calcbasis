"""mechanical/J-1007 — mean, characteristic and design strength of masonry (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MATERIAL_FACTOR, SCOPE, WORKMANSHIP, gb50003, gb55007, missing, wrong

CALC_ID = "mechanical/J-1007"


_COMPRESSION = {  # Table B.0.1-1: k1, exponent of f1, coefficient of variation
    "brick": (0.78, 0.5, 0.17),
    "autoclaved_brick": (0.78, 0.5, 0.17),
    "block": (0.46, 0.9, 0.17),
    "dressed_stone": (0.79, 0.5, 0.17),
    "rubble": (0.22, 0.5, 0.24),
}
_JOINTS = {  # Table B.0.1-2: tension, bending with a stepped crack, bending along a bed joint, shear
    "brick": (0.141, 0.250, 0.125, 0.125),
    "autoclaved_brick": (0.09, 0.18, 0.09, 0.09),
    "block": (0.069, 0.081, 0.056, 0.069),
    "rubble": (0.075, 0.113, None, 0.188),
}
_PLACE = {"tension": 0, "bending_toothed": 1, "bending_bed": 2, "shear": 3}


def _compression(kind, unit, mortar):
    if unit is None:
        raise missing(CALC_ID, "compression needs the strength of the units.", "Give unit_strength.")
    first, power, variation = _COMPRESSION[kind]
    second = 1.0
    if kind == "block":
        if unit > 20.0 or mortar > unit:
            raise wrong(CALC_ID, "for blocks the equation needs f_2 ≤ f_1 ≤ 20 MPa.", "Check the two strengths.")
        if mortar == 0.0:
            second = 0.8
        if mortar > 10.0:
            second *= 1.1 - 0.01 * mortar
        if unit == 20.0:
            second *= 0.95
    elif kind == "rubble":
        second = 0.4 + 0.24 * mortar if mortar < 2.5 else 1.0
    elif mortar < 1.0:
        second = 0.6 + 0.4 * mortar
    return first * unit**power * (1.0 + 0.07 * mortar) * second, variation


def _formula(v, ctx):
    kind, mortar = v["masonry"], v["mortar_strength"]
    if v["property"] == "compression":
        mean, variation = _compression(kind, v["unit_strength"], mortar)
    else:
        factor = _JOINTS.get(kind, (None,) * 4)[_PLACE[v["property"]]]
        if factor is None:
            raise wrong(CALC_ID, "the code gives no such joint strength for this masonry.", "Choose another property.")
        if mortar > 10.0:
            ctx.warn("strong_mortar", "The tables stop at M10 for the joints: mortar above 10 MPa counts as 10 MPa.")
        mean, variation = factor * min(mortar, 10.0) ** 0.5, 0.26 if kind == "rubble" else 0.20
    if v["workmanship"] == "C":
        ctx.warn("workmanship_c", "Class C is not allowed for a design working life of 50 years or more (GB 55007).")
    characteristic, partial = mean * (1.0 - 1.645 * variation), MATERIAL_FACTOR[v["workmanship"]]
    return {
        "design": characteristic / partial,
        "characteristic": characteristic,
        "mean": mean,
        "variation": variation,
        "material_factor": partial,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Mean, characteristic and design strength of masonry (GB 50003)",
        version="1.0.0",
        summary="Mean strength of masonry from the strength of its units and mortar, and the characteristic and design values that follow from it.",
        keywords=(
            "mean strength",
            "characteristic strength",
            "design strength",
            "masonry appraisal",
            "tested mortar strength",
            "砌体强度平均值",
            "砌体强度标准值",
            "强度换算",
            "实测砂浆强度",
            "变异系数",
            "masonry",
            "GB 50003",
            "砌体结构",
        ),
        inputs=(
            Param(
                "property",
                "compression, or a strength along the joints: tension, bending with a stepped crack (bending_toothed), bending along a bed joint (bending_bed) or shear.",
                kind="choice",
                choices=("compression", "tension", "bending_toothed", "bending_bed", "shear"),
                required=False,
                default="compression",
                default_reason="most common",
            ),
            Param(
                "masonry",
                "Kind of masonry. brick: fired or concrete bricks. block: small hollow concrete blocks. dressed_stone: rough-dressed stone in courses.",
                kind="choice",
                choices=("brick", "autoclaved_brick", "block", "dressed_stone", "rubble"),
            ),
            Param(
                "unit_strength",
                "Strength grade of the units, the number after MU. Needed for compression.",
                unit="MPa",
                symbol="f_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mortar_strength",
                "Mean compressive strength of the mortar; 0 for mortar that has not hardened.",
                unit="MPa",
                symbol="f_2",
                hard_min=0.0,
            ),
            WORKMANSHIP,
        ),
        outputs=(
            Output("design", "Design strength.", "MPa", "f"),
            Output("characteristic", "Characteristic strength.", "MPa", "f_k"),
            Output("mean", "Mean strength.", "MPa", "f_m"),
            Output("variation", "Coefficient of variation behind the tables.", "1", "δ_f"),
            Output("material_factor", "Partial factor of the material.", "1", "γ_f"),
        ),
        formulas=(
            "compression: f_m = k_1·f_1^α·(1 + 0.07·f_2)·k_2",
            "k_1 = 0.78 bricks, 0.46 blocks, 0.79 dressed stone, 0.22 rubble",
            "α = 0.5, blocks 0.9",
            "k_2 = 1; bricks and dressed stone 0.6 + 0.4·f_2 for f_2 < 1",
            "k_2 = 0.4 + 0.24·f_2 for rubble with f_2 < 2.5, 0.8 for blocks with f_2 = 0",
            "blocks: f_m also times 1.1 - 0.01·f_2 for f_2 > 10, and times 0.95 for MU20",
            "joints: f_m = k·√f_2",
            "f_k = f_m·(1 - 1.645·δ_f), f = f_k/γ_f",
        ),
        assumptions=(
            "The strengths of the units and the mortar are those of the standard tests, or were converted to them.",
            "The coefficient of variation is the one with which the equations give the printed tables of characteristic strength: 0.17 in compression (rubble 0.24) and 0.20 along the joints (rubble 0.26).",
        ),
        limitations=(
            SCOPE,
            "The adjustment factors of 3.2.3 for small sections, mortar and stage are not in the result (mechanical/J-1001).",
            "For a new design use the tables (mechanical/J-1001 to J-1005), which come from these equations; most agree to the last digit, some joint strengths differ by up to 4 %.",
        ),
        sources=(
            gb50003(
                "4.1.5, Appendix B",
                "Tables B.0.1-1 and B.0.1-2 for the mean, Tables B.0.2-1 to B.0.2-5 for the characteristic strength.",
            ),
            gb55007("2.0.4", "Partial factors of the material."),
        ),
        related=(
            "mechanical/J-1001",
            "mechanical/J-1002",
            "mechanical/J-1005",
            "mechanical/J-2001",
        ),
        formula=_formula,
    )
)
