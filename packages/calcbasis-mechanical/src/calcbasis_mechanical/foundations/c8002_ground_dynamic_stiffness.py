"""mechanical/C-8002 — Dynamic stiffness of a machine foundation on natural ground (GB 50040)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50040, positive, zero
from ._machine import SCOPE, embedment

CALC_ID = "mechanical/C-8002"


def _formula(v, ctx):
    a, b, cz = v["base_x"], v["base_y"], v["coefficient"]
    if v["shape"] == "round":
        if v["base_y"] is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a round base has one diameter.",
                hint="Give the diameter as base_x and leave base_y out.",
            )
        area = math.pi * a**2 / 4.0
        around_x = around_y = math.pi * a**4 / 64.0
    else:
        if v["base_y"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a rectangular base needs base_y.",
                hint="Give both sides, or set shape to round.",
            )
        area = a * b
        around_x, around_y = a * b**3 / 12.0, b * a**3 / 12.0
    vertical = other = 1.0
    ratio = 0.0
    if v["embedment_depth"] > 0.0:
        if v["bearing_capacity"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: an embedded base needs bearing_capacity.",
                hint="Embedment counts only for soil below 350 kPa. Set embedment_depth to 0 to leave it out.",
            )
        if v["bearing_capacity"] >= 350.0:
            ctx.warn("embedment_ignored", "Embedment does not count, since the soil has 350 kPa or more.")
        elif v["backfill_density_ratio"] < 0.85:
            ctx.warn(
                "embedment_ignored", "Embedment does not count, since the backfill is lighter than 0.85 of the soil."
            )
        else:
            ratio = embedment(v["embedment_depth"], area)
            vertical = (1.0 + 0.4 * ratio) ** 2
            other = (1.0 + 1.2 * ratio) ** 2
    other *= v["floor_factor"]
    return {
        "vertical_stiffness": vertical * cz * area,
        "horizontal_stiffness": other * 0.7 * cz * area,
        "rocking_stiffness_x": other * 2.15 * cz * around_x,
        "rocking_stiffness_y": other * 2.15 * cz * around_y,
        "torsional_stiffness": other * 1.05 * cz * (around_x + around_y),
        "vertical_factor": vertical,
        "other_factor": other,
        "embedment_ratio": ratio,
        "base_area": area,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Dynamic stiffness of a machine foundation on natural ground (GB 50040)",
        version="1.0.0",
        summary="Springs of a block on natural ground against vertical, sliding, rocking and twisting vibration, with the effect of embedment and of a rigid floor, to GB 50040-2020, 3.4.5 to 3.4.8.",
        keywords=(
            "machine foundation",
            "dynamic stiffness",
            "rocking stiffness",
            "torsional stiffness",
            "embedment",
            "soil spring",
            "动力机器基础",
            "地基刚度",
            "抗剪刚度",
            "抗弯刚度",
            "抗扭刚度",
            "基础埋深",
            "刚性地面",
            "提高系数",
            "GB 50040",
        ),
        inputs=(
            positive("coefficient", "Coefficient of vertical stiffness for this base (C-8001).", "kN/m**3", "C_z"),
            Param(
                "shape",
                "Shape of the base.",
                kind="choice",
                choices=("rectangle", "round"),
                default="rectangle",
                default_reason="most blocks are rectangular",
            ),
            positive("base_x", "Side of the base along x, or its diameter.", "m", "a"),
            positive("base_y", "Side of the base along y. Leave out for a round base.", "m", "b", False),
            zero(
                "embedment_depth",
                "Depth of the base below the ground, with backfill on all sides.",
                "m",
                "h_t",
                "embedment is left out, on the safe side for the stiffness",
            ),
            positive(
                "bearing_capacity",
                "Characteristic bearing capacity of the soil. Needed with embedment.",
                "kPa",
                "f_ak",
                False,
            ),
            positive(
                "backfill_density_ratio",
                "Density of the backfill over that of the soil.",
                "1",
                "r_ρ",
                default=0.85,
                default_reason="the least that the standard accepts",
            ),
            Param(
                "floor_factor",
                "Factor for a base joined to a rigid floor, 1.0 to 1.4. The upper value is for soft soil.",
                unit="1",
                symbol="α_1",
                default=1.0,
                default_reason="the block is not joined to a floor",
                hard_min=1.0,
                hard_max=1.4,
            ),
        ),
        outputs=(
            Output("vertical_stiffness", "Stiffness against vertical movement.", "kN/m", "K_z"),
            Output("horizontal_stiffness", "Stiffness against sliding along x or y.", "kN/m", "K_x"),
            Output("rocking_stiffness_x", "Stiffness against rocking about the x axis.", "kN*m/rad", "K_θ"),
            Output("rocking_stiffness_y", "Stiffness against rocking about the y axis.", "kN*m/rad", "K_φ"),
            Output("torsional_stiffness", "Stiffness against twisting about the vertical axis.", "kN*m/rad", "K_ψ"),
            Output("vertical_factor", "Factor of embedment on the vertical stiffness.", "1", "α_z"),
            Output("other_factor", "Factor of embedment and floor on the other stiffnesses.", "1", "α_t"),
            Output("embedment_ratio", "Embedment ratio used.", "1", "δ_d"),
            Output("base_area", "Area of the base.", "m**2", "A"),
        ),
        formulas=(
            "K_z = α_z·C_z·A",
            "K_x = K_y = α_t·0.7·C_z·A",
            "K_θ = α_t·2.15·C_z·I_x, K_φ = α_t·2.15·C_z·I_y",
            "K_ψ = α_t·1.05·C_z·(I_x + I_y)",
            "δ_d = h_t/√A ≤ 0.6",
            "α_z = (1 + 0.4·δ_d)², α_t = α_1·(1 + 1.2·δ_d)²",
            "rectangle: I_x = a·b³/12, I_y = b·a³/12; round: I_x = I_y = π·a⁴/64",
        ),
        assumptions=(
            "Embedment counts only when f_ak is below 350 kPa and the backfill has at least 0.85 of the density of the soil (3.4.7).",
            "The rigid floor acts on sliding, rocking and twisting, not on the vertical stiffness (3.4.8).",
        ),
        limitations=(
            SCOPE,
            "The standard prefers values measured on site to GB/T 50269.",
            "A stiffer spring is not always safer. Check the vibration with and without embedment when the machine runs above the natural frequency.",
            "For piles see C-8004.",
        ),
        sources=(
            gb50040(
                "3.4.5, 3.4.6, 3.4.7, 3.4.8",
                "Coefficients of the other directions, stiffness, embedment and rigid floor.",
            ),
        ),
        related=(
            "mechanical/C-8001",
            "mechanical/C-8003",
            "mechanical/C-8101",
            "mechanical/C-8103",
        ),
        formula=_formula,
    )
)
