"""mechanical/J-8501 — longest span of a floor board or plywood panel."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import beam_theory

CALC_ID = "mechanical/J-8501"


# Moment divisor, share of q l in the shear force, deflection coefficient
_SPANS = {"one": (8.0, 0.5, 5.0 / 384.0), "two": (8.0, 0.625, 1.0 / 185.0), "three": (10.0, 0.6, 1.0 / 145.0)}


def _formula(v, ctx):
    thick, load = v["thickness"], v["load"] / 1000.0  # N/mm for each mm of width
    moment, shear, sag = _SPANS[v["spans"]]
    section = thick**2 / 6.0 if v["section_modulus"] is None else v["section_modulus"] / 1000.0
    inertia = thick**3 / 12.0 if v["inertia"] is None else v["inertia"] / 1000.0
    area = 2.0 * thick / 3.0 if v["shear_section"] is None else v["shear_section"] / 1000.0
    bending = math.sqrt(moment * v["bending_strength"] * section / load)
    shearing = v["shear_strength"] * area / (shear * load)
    bent = (v["modulus"] * inertia / (sag * load * v["limit_ratio"])) ** (1.0 / 3.0)
    return {
        "longest_span": min(bending, shearing, bent),
        "bending_span": bending,
        "shear_span": shearing,
        "deflection_span": bent,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Longest span of a floor board or plywood panel",
        version="1.0.0",
        summary="Longest span of a deck of boards, plywood or OSB under an even load by bending, shear and deflection, for one, two or three and more spans.",
        keywords=(
            "floor board",
            "plywood",
            "OSB",
            "decking",
            "span",
            "subfloor",
            "木地板",
            "胶合板",
            "定向刨花板",
            "跨度",
            "楼面板",
            "timber",
            "木结构",
        ),
        inputs=(
            Param("load", "Even load per area.", unit="kN/m**2", symbol="q", hard_min=0.0, hard_min_exclusive=True),
            Param("thickness", "Thickness of the board.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "spans",
                "one, two, or three for three and more equal spans.",
                kind="choice",
                choices=("one", "two", "three"),
                required=False,
                default="two",
                default_reason="boards run over several joists",
            ),
            Param(
                "bending_strength",
                "Bending strength, design or allowable to match the load.",
                unit="MPa",
                symbol="f_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_strength",
                "Shear strength, for plywood that of its layers.",
                unit="MPa",
                symbol="f_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus",
                "Modulus of elasticity in bending.",
                unit="MPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "limit_ratio",
                "Span over the largest deflection.",
                symbol="l/w",
                required=False,
                default=250.0,
                default_reason="usual for floors",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "section_modulus",
                "Section modulus of a strip of 1 m, for a panel whose layers do not all count. Without it that of the full thickness.",
                unit="mm**3/m",
                symbol="W",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inertia",
                "Moment of inertia of a strip of 1 m, for the same case.",
                unit="mm**4/m",
                symbol="I",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_section",
                "Shear section I·b/S of a strip of 1 m, for the same case.",
                unit="mm**2/m",
                symbol="A_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("longest_span", "Longest span.", "mm", "l"),
            Output("bending_span", "Longest span by bending.", "mm", "l_b"),
            Output("shear_span", "Longest span by shear.", "mm", "l_v"),
            Output("deflection_span", "Longest span by deflection.", "mm", "l_d"),
        ),
        formulas=(
            "l_b = √(k_m·f_m·W/q), k_m = 8, 8, 10",
            "l_v = f_v·A_s/(k_v·q), k_v = 0.5, 0.625, 0.6",
            "l_d = (E·I/(k_w·q·(l/w)))^(1/3), k_w = 5/384, 1/185, 1/145",
            "W = t²/6, I = t³/12, A_s = 2·t/3 per width",
        ),
        assumptions=(
            "Equal spans, all loaded, elastic boards.",
            "The same load is used for strength and deflection.",
        ),
        limitations=(
            "A point load, for example the leg of a cupboard or a person on a thin board, can govern: check it apart.",
            "Plywood is weaker across the grain of its faces: use the values of the direction in which it spans.",
        ),
        sources=(beam_theory,),
        related=(
            "mechanical/J-6101",
            "mechanical/J-6104",
            "mechanical/J-8107",
        ),
        formula=_formula,
    )
)
