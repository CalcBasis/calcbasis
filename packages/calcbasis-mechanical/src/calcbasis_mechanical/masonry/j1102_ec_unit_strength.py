"""mechanical/J-1102 — normalised strength of masonry units (Eurocode 6)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC_SCOPE, en1996, wrong

CALC_ID = "mechanical/J-1102"


def _formula(v, ctx):
    mean = v["tested_strength"]
    if v["value"] == "characteristic":
        if v["variation"] is None or v["variation"] >= 0.5:
            raise wrong(
                CALC_ID,
                "a characteristic value needs a coefficient of variation below 0.5.",
                "Give variation or a mean.",
            )
        mean /= 1.0 - 1.645 * v["variation"]
    return {"unit_strength": v["conditioning_factor"] * v["shape_factor"] * mean, "mean_strength": mean}


register(
    Calculation(
        id=CALC_ID,
        name="Normalised strength of masonry units (Eurocode 6)",
        version="1.0.0",
        summary="Normalised mean compressive strength of bricks and blocks from a test value, with its scatter, the moisture of the test and the shape of the unit.",
        keywords=(
            "normalised compressive strength",
            "unit strength",
            "shape factor",
            "conditioning factor",
            "EN 772-1",
            "归一化抗压强度",
            "块体强度",
            "形状系数",
            "含水状态系数",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
        ),
        inputs=(
            Param(
                "tested_strength",
                "Compressive strength of the units from the test or the declaration.",
                unit="MPa",
                symbol="f_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "value",
                "mean, or characteristic: exceeded by 95 % of the units.",
                kind="choice",
                choices=("mean", "characteristic"),
                required=False,
                default="mean",
                default_reason="EN 772-1 gives a mean",
            ),
            Param(
                "variation",
                "Coefficient of variation of the unit strength, for a characteristic value.",
                symbol="v_c",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "conditioning_factor",
                "Factor for the moisture of the units in the test, from EN 772-1. 1 for units that were air dry.",
                symbol="k_c",
                required=False,
                default=1.0,
                default_reason="units tested air dry",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shape_factor",
                "Shape factor from EN 772-1, by height and width of the unit. 1 for a unit of 100 mm by 100 mm.",
                symbol="δ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("unit_strength", "Normalised mean compressive strength.", "MPa", "f_b"),
            Output("mean_strength", "Mean strength of the units as tested.", "MPa", "f_cm"),
        ),
        formulas=(
            "f_b = k_c·δ·f_cm",
            "f_cm = f_c, or f_c/(1 − 1.645·v_c) for a characteristic value",
        ),
        assumptions=(
            "The strength of the units is normally distributed, so 5 % of them lie 1.645 standard deviations below the mean.",
            "The load in the test acts as it does in the wall, normal to the bed joints.",
        ),
        limitations=(
            EC_SCOPE,
            "The tables of shape and conditioning factors are in EN 772-1 and are not part of this calculation; the two factors are inputs.",
            "If the maker already declares a normalised mean strength, use it as it is.",
        ),
        sources=(
            en1996(
                "3.1.2.1",
                "Normalised mean compressive strength of the units, and the conversion of a characteristic value.",
            ),
        ),
        related=(
            "mechanical/J-1101",
            "mechanical/J-1103",
            "mechanical/J-1108",
        ),
        formula=_formula,
    )
)
