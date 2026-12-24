"""mechanical/C-3009 — Settlement of a column footing from floor loads (GB 50007)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, positive
from ._ground import by_layers, corner, integral, step

CALC_ID = "mechanical/C-3009"

LONG = (0.30, 0.29, 0.22, 0.15, 0.10, 0.08, 0.06, 0.04, 0.03, 0.02, 0.01)
SHORT = (0.52, 0.40, 0.30, 0.13, 0.08, 0.05, 0.02, 0.01, 0.01, 0.0, 0.0)
TILT = 0.008


def _formula(v, ctx):
    b, a, depth = v["width"], v["load_length"], v["footing_depth"]
    wide = 5.0 * b
    weights = LONG if a / wide >= 1.0 - 1e-9 else SHORT
    pressure = 0.8 * sum(k * (row["inside"] - row["outside"]) for k, row in zip(weights, v["loads"], strict=False))
    if pressure <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the equivalent load is not positive, so the footing tilts outwards or not at all.",
            hint="Clause 7.5.5 is for a footing that tilts inwards. Check the order of the loads, or treat the outer load as a neighbour (C-3003).",
        )
    near = min(wide, a / 2.0)

    def inner(z):
        return 2.0 * corner(wide, a / 2.0, z)

    def outer(z):
        return 2.0 * (corner(wide + b, a / 2.0, z) - corner(b, a / 2.0, z))

    s = by_layers(inner, v["layers"], near, step(min(wide, a)))
    if s["share"] > 2.5 * (1.0 + 1e-9):
        ctx.warn(
            "layers_too_shallow",
            f"The lowest slice still gives {s['share']:.3g} % of the settlement; the limit is 2.5 %. Add deeper layers.",
        )
    settlement = pressure * s["settlement"]
    allowed = v["allowed_settlement"]
    end, scale = s["depth"], min(b, a / 2.0)
    if allowed is None:
        if depth >= end:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the footing depth is larger than the depth of the layers.",
                hint="The layers must reach far below the footing.",
            )
        whole = integral(inner, 0.0, end, scale)
        gap = (
            whole
            - integral(outer, 0.0, end, scale)
            - integral(inner, 0.0, depth, scale)
            + integral(outer, 0.0, depth, scale)
        )
        allowed = 1000.0 * TILT * b * whole / gap
    ratio = settlement / allowed
    if ratio > 1.0 + 1e-9:
        ctx.warn(
            "settlement_too_large",
            "The settlement is above the allowed value. Less load near the columns, better ground or piles are needed (7.5.7).",
        )
    return {
        "settlement": settlement,
        "allowed": allowed,
        "utilization": ratio,
        "equivalent_load": pressure,
        "load_width": wide,
        "lowest_share": s["share"],
        "calculation_depth": end,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Settlement of a column footing from floor loads (GB 50007)",
        version="1.0.0",
        summary="Extra settlement and inward tilt of an industrial column footing from stored goods and fill on the floor, by GB 50007-2011, 7.5.5 and Appendix N.",
        keywords=(
            "floor load",
            "stockpile",
            "surcharge",
            "workshop column",
            "crane rail",
            "footing tilt",
            "ground surcharge",
            "大面积地面荷载",
            "地面堆载",
            "附加沉降",
            "柱基内倾",
            "厂房柱基",
            "吊车轨道",
            "GB 50007 附录N",
        ),
        inputs=(
            positive("width", "Width of the footing at right angles to the row of columns.", "m", "b"),
            positive("footing_depth", "Depth of the footing base below the floor.", "m", "d"),
            positive("load_length", "Length of the loaded floor along the row of columns.", "m", "a"),
            Param(
                "loads",
                "Floor loads in strips of half a footing width, from the footing outwards: strip 0 first, then 1 to 10. Goods and new fill count.",
                kind="table",
                min_rows=1,
                max_rows=11,
                fields=(
                    Param(
                        "inside",
                        "Mean load of the strip on the side of the hall.",
                        unit="kPa",
                        symbol="q_i",
                        hard_min=0.0,
                    ),
                    Param(
                        "outside",
                        "Mean load of the strip on the other side of the column.",
                        unit="kPa",
                        symbol="p_i",
                        hard_min=0.0,
                    ),
                ),
            ),
            Param(
                "layers",
                "Soil layers below the footing base, from the top down.",
                kind="table",
                min_rows=1,
                max_rows=50,
                fields=(
                    Param("thickness", "Thickness of the layer.", unit="m", symbol="h_i", hard_min=0.0),
                    Param("modulus", "Compression modulus of the layer.", unit="MPa", symbol="E_si", hard_min=0.0),
                ),
            ),
            positive(
                "allowed_settlement",
                "Allowed extra settlement read from Table 7.5.5. Left out, it is worked out with the formula of the commentary.",
                "mm",
                "s_t",
                False,
            ),
        ),
        outputs=(
            Output("settlement", "Extra settlement at the middle of the inner edge of the footing.", "mm", "s_g"),
            Output("allowed", "Allowed extra settlement.", "mm", "s_a"),
            Output("utilization", "Settlement over the allowed value.", "1", "η"),
            Output("equivalent_load", "Even floor load with the same effect, over five footing widths.", "kPa", "q_eq"),
            Output("load_width", "Width of the even load.", "m", "b_q"),
            Output("lowest_share", "Share of the lowest slice in the settlement; at most 2.5 %.", "percent", "δ_n"),
            Output("calculation_depth", "Depth of all layers.", "m", "z_n"),
        ),
        formulas=(
            "q_eq = 0.8·(Σ β_i·q_i − Σ β_i·p_i)",
            "b_q = 5·b",
            "s_g = Σ q_eq·A_i/E_si, A_i = ∫ α_A dz over layer i",
            "G = ∫ (α_A − α_B) dz from d to z_n",
            "s_a = 0.008·b·∫ α_A dz/G, or s_t when given",
            "η = s_g/s_a",
        ),
        assumptions=(
            "The floor load acts at the level of the footing base and on one side of the footing.",
            "α_A and α_B are the stress factors below the middle of the inner and outer edge.",
            "β_i are the factors of Table N.0.4, for a loaded length of at least, or less than, five footing widths.",
        ),
        limitations=(
            SCOPE,
            "For single-storey concrete workshops and open bays whose crane rails can be adjusted, on natural ground.",
            "The formula for the allowed value holds the tilt at 0.008. The printed table rounds it to 5 mm.",
            "The settlement from the column load itself is not included.",
            "For cranes from 300 kN with heavy duty the standard prefers piles.",
        ),
        sources=(
            gb50007(
                "7.5.5 and commentary, Table 13; 7.5.7; Appendix N",
                "Equivalent floor load, settlement, allowed value from a tilt of 0.008, and a worked example with 77.3 mm.",
            ),
        ),
        related=(
            "mechanical/C-3001",
            "mechanical/C-3003",
            "mechanical/C-3305",
        ),
        formula=_formula,
    )
)
