"""mechanical/J-1009 — design strengths of autoclaved aerated concrete block masonry (JGJ/T 17)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import AERATED, AERATED_PRODUCT, jgj17, scope_error

CALC_ID = "mechanical/J-1009"


_JOINT = {"general": (0.05, 0.06), "aac": (0.06, 0.07)}  # f_v and f_tm in MPa, Tables 3.3.2-2 and 3.3.2-3


def _formula(v, ctx):
    table, modulus, _ = AERATED[v["grade"]]
    height = v["block_height"]
    if height < 200.0:
        raise scope_error(
            CALC_ID, "the standard has no factor for blocks below 200 mm.", "Use blocks 200 mm high or more."
        )
    factor = 1.0 if height >= 250.0 else min(0.01 * height**2 / v["block_length"], 1.0)
    if v["grade"] in ("A2.5", "A3.5"):
        ctx.warn(
            "weak_blocks", "Load-bearing blocks need at least A5.0 (JGJ/T 17, 3.2.1). Use this grade for infill only."
        )
    if height < 240.0:
        ctx.warn("low_blocks", "The notes to 3.3.3 advise against blocks below 240 mm in load-bearing walls.")
    shear, bending = _JOINT[v["mortar"]]
    return {
        "strength": factor * table,
        "table_strength": table,
        "height_factor": factor,
        "shear_strength": shear,
        "bending_strength": bending,
        "elastic_modulus": modulus[v["product"]],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Design strengths of autoclaved aerated concrete block masonry (JGJ/T 17)",
        version="1.0.0",
        summary="Compressive, shear and bending strength and elastic modulus of masonry of autoclaved aerated concrete blocks, with the reduction for blocks lower than 250 mm.",
        keywords=(
            "autoclaved aerated concrete",
            "AAC blocks",
            "aircrete masonry",
            "block height reduction",
            "加气混凝土",
            "加气块",
            "砌块高度折减",
            "抗剪强度",
            "masonry",
            "砌体结构",
            "JGJ/T 17",
        ),
        inputs=(
            Param("grade", "Strength grade of the blocks.", kind="choice", choices=("A2.5", "A3.5", "A5.0", "A7.5")),
            Param(
                "mortar",
                "general: common mortar of at least M5. aac: mortar made for aerated concrete, at least Ma5.",
                kind="choice",
                choices=("general", "aac"),
                required=False,
                default="general",
                default_reason="the lower strengths",
            ),
            AERATED_PRODUCT,
            Param(
                "block_height",
                "Height of the blocks.",
                unit="mm",
                symbol="H_1",
                required=False,
                default=250.0,
                default_reason="height for which the table is made",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "block_length",
                "Length of the blocks.",
                unit="mm",
                symbol="L_1",
                required=False,
                default=600.0,
                default_reason="common length",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("strength", "Design compressive strength, reduced for low blocks.", "MPa", "f"),
            Output("table_strength", "Strength of the table.", "MPa", "f_t"),
            Output("height_factor", "Reduction for low blocks.", "1", "C_z"),
            Output("shear_strength", "Design shear strength along the bed joints.", "MPa", "f_v"),
            Output("bending_strength", "Design bending tensile strength along the bed joints.", "MPa", "f_tm"),
            Output("elastic_modulus", "Elastic modulus of the masonry.", "MPa", "E"),
        ),
        formulas=(
            "f = C_z·f_t",
            "C_z = 0.01·H_1²/L_1 ≤ 1 for H_1 < 250 mm, both in mm",
        ),
        assumptions=(
            "Workmanship of class B, mortar 28 days old.",
            "The factor C_z is printed for blocks longer than 600 mm. Here it also reduces shorter blocks below 250 mm, which is on the safe side.",
        ),
        limitations=(
            "Load-bearing walls of aerated concrete must not be built to class C (3.3.5).",
            "Mortar below M5 is not covered.",
            "Not for walls below the damp course, under water or chemicals, or hotter than 80 °C (4.1.1).",
        ),
        sources=(jgj17("3.3.2, 3.3.3", "Tables 3.3.2-1 to 3.3.2-4 and equation 3.3.3."),),
        related=(
            "mechanical/J-2007",
            "mechanical/J-2303",
            "mechanical/J-1406",
        ),
        formula=_formula,
    )
)
