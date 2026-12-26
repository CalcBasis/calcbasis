"""mechanical/J-6005 — built-up column of dimension lumber (GB 50005)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_E_K, GB_SCOPE, gb50005, gb_column_factor, scope_error

CALC_ID = "mechanical/J-6005"


_SHARE = {"nails": 0.60, "bolts": 0.75}  # 9.1.11


def _formula(v, ctx):
    width, depth = v["pieces"] * v["thickness"], v["depth"]
    slender = math.sqrt(12.0) * 1000.0 * max(v["effective_length_depth"] / depth, v["effective_length_width"] / width)
    if slender > 200.0:
        raise scope_error(CALC_ID, "the slenderness is above 200.", "Hold the column or use more pieces.")
    if slender > 120.0:
        ctx.warn("slender", "The slenderness is above 120, the limit for main members. Others may go to 150 or 200.")
    phi = gb_column_factor(CALC_ID, v, slender)
    solid = phi * v["compressive_strength"] * width * depth / 1000.0
    capacity = _SHARE[v["fastening"]] * solid
    if v["force"] > capacity * (1.0 + 1e-9):
        ctx.warn("overloaded", "The column is not strong enough.")
    return {
        "capacity": capacity,
        "utilization": v["force"] / capacity,
        "reduction": _SHARE[v["fastening"]],
        "stability_factor": phi,
        "slenderness": slender,
        "width": width,
        "solid_capacity": solid,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Built-up column of dimension lumber (GB 50005)",
        version="1.0.0",
        summary="Capacity of a post made of two to five equal pieces that are nailed or bolted together.",
        keywords=(
            "built-up column",
            "multi-ply post",
            "nailed",
            "bolted",
            "拼合柱",
            "规格材",
            "组合柱",
            "墙骨柱",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param("pieces", "Number of equal pieces, 2 to 5.", symbol="n", hard_min=2.0, hard_max=5.0, whole=True),
            Param("thickness", "Thickness of one piece.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param("depth", "Depth of the pieces.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param("fastening", "nails, or bolts of at least 6.5 mm.", kind="choice", choices=("nails", "bolts")),
            Param(
                "wood",
                "Kind of timber for the stability factor.",
                kind="choice",
                choices=("strong", "other_sawn", "dimension"),
                required=False,
                default="dimension",
                default_reason="dimension lumber",
            ),
            Param(
                "effective_length_depth",
                "Effective length for buckling in the direction of the depth.",
                unit="m",
                symbol="l_x",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_length_width",
                "Effective length for buckling across the pieces.",
                unit="m",
                symbol="l_y",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compressive_strength",
                "Design compressive strength along the grain.",
                unit="MPa",
                symbol="f_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compressive_strength_k",
                "Characteristic compressive strength from Annex E, for dimension lumber.",
                unit="MPa",
                symbol="f_ck",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            GB_E_K,
            Param(
                "force",
                "Design compressive force.",
                unit="kN",
                symbol="N",
                required=False,
                default=0.0,
                default_reason="only the capacity is wanted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("capacity", "Design capacity.", "kN", "N_u"),
            Output("utilization", "Utilization.", "1", "U"),
            Output("reduction", "Share of the strength of a solid column.", "1", "k_n"),
            Output("stability_factor", "Stability factor of the solid column.", "1", "φ"),
            Output("slenderness", "Largest slenderness.", "1", "λ"),
            Output("width", "Width of all pieces together.", "mm", "b"),
            Output("solid_capacity", "Capacity of a solid column of the same size.", "kN", "N_s"),
        ),
        formulas=(
            "N_u = k_n·φ·f_c·b·h, b = n·t",
            "k_n = 0.60 (nails), 0.75 (bolts)",
            "φ from mechanical/J-6002 with λ = √12·max(l_x/h, l_y/b)",
        ),
        assumptions=(
            "All pieces run over the whole height without splices.",
            "The solid column of the comparison has the same width and depth.",
        ),
        limitations=(
            GB_SCOPE,
            "A rule for light timber buildings that keep to the detailing rules of chapter 9 of the standard, among them the number of nails or bolts.",
            "Where every piece is held alone, as studs under sheathing are, single studs may carry more: see mechanical/J-8008.",
        ),
        sources=(
            gb50005("9.1.11", "Factors 60 % and 75 %."),
            gb50005("5.1.2, 5.1.4", "Stability factor."),
        ),
        related=(
            "mechanical/J-6002",
            "mechanical/J-6003",
            "mechanical/J-8008",
            "mechanical/J-6707",
        ),
        formula=_formula,
    )
)
