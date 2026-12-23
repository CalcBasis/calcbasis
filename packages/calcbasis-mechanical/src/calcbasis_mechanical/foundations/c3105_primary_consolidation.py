"""mechanical/C-3105 — Consolidation settlement of clay from the compression index."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE_FREE as SCOPE
from ._gb import fhwa_soils, is8009, positive, zero

CALC_ID = "mechanical/C-3105"


def _formula(v, ctx):
    virgin = again = height = 0.0
    for number, row in enumerate(v["layers"], 1):
        start, more = row["initial_stress"], row["stress_increase"]
        past = row["preconsolidation_stress"] or start
        if past < start * (1.0 - 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: layer {number} has a preconsolidation stress below its present stress.",
                hint="Leave it out for clay that never carried more than now. Clay that still settles under its own weight is not covered.",
            )
        past, end = max(past, start), start + more
        if past > start and more > 0.0 and row["recompression_index"] <= 0.0:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: layer {number} needs recompression_index.",
                hint="Clay that was loaded higher before needs the slope of the unloading and reloading line.",
            )
        unit = 1000.0 * row["thickness"] / (1.0 + row["void_ratio"])
        again += unit * row["recompression_index"] * math.log10(min(end, past) / start)
        virgin += unit * row["compression_index"] * math.log10(max(end, past) / past)
        height += row["thickness"]
    total = virgin + again
    return {
        "settlement": v["correction"] * total,
        "oedometer_settlement": total,
        "virgin_part": virgin,
        "recompression_part": again,
        "strain": total / (10.0 * height),
        "clay_thickness": height,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Consolidation settlement of clay from the compression index",
        version="1.0.0",
        summary="Settlement of clay layers from the compression index and the void ratio, for clay that never carried more than now and for clay that was loaded higher before, to IS 8009 and the FHWA manual.",
        keywords=(
            "primary consolidation",
            "compression index",
            "preconsolidation",
            "overconsolidated",
            "normally consolidated",
            "主固结沉降",
            "压缩指数",
            "先期固结压力",
            "超固结",
            "正常固结",
        ),
        inputs=(
            Param(
                "layers",
                "Clay layers. Divide a thick layer into slices and give the stresses at the middle of each.",
                kind="table",
                max_rows=50,
                fields=(
                    positive("thickness", "Thickness of the layer.", "m", "H_i"),
                    positive("void_ratio", "Void ratio before loading.", "1", "e_0", hard_max=15.0),
                    positive(
                        "compression_index",
                        "Slope of the void ratio over lg of the stress, first loading.",
                        "1",
                        "C_c",
                        hard_max=10.0,
                    ),
                    positive("initial_stress", "Effective stress before loading, at the middle.", "kPa", "p_i"),
                    zero(
                        "stress_increase", "Added stress at the middle.", "kPa", "Δp", "no added stress in this layer"
                    ),
                    zero(
                        "preconsolidation_stress",
                        "Largest effective stress that the clay ever carried. Leave it out when this is the present stress.",
                        "kPa",
                        "p_c",
                        "normally consolidated",
                    ),
                    zero(
                        "recompression_index",
                        "Slope for unloading and reloading. Needed with preconsolidation_stress.",
                        "1",
                        "C_r",
                        "normally consolidated",
                    ),
                ),
            ),
            positive(
                "correction",
                "Factor for the pore pressure below a footing, from Fig. 10 or Table 1 of IS 8009: 0.7 to 1.0 for normally consolidated clay, 0.5 to 0.7 for overconsolidated clay.",
                "1",
                "λ",
                False,
                default=1.0,
                default_reason="no reduction, on the safe side",
                hard_max=1.2,
            ),
        ),
        outputs=(
            Output("settlement", "Final consolidation settlement.", "mm", "S_f"),
            Output("oedometer_settlement", "Settlement before the correction.", "mm", "S_oed"),
            Output("virgin_part", "Part above the preconsolidation stress.", "mm", "S_v"),
            Output("recompression_part", "Part below the preconsolidation stress.", "mm", "S_r"),
            Output("strain", "Settlement over the thickness of the clay.", "percent", "ε"),
            Output("clay_thickness", "Thickness of all layers.", "m", "H"),
        ),
        formulas=(
            "p_f = p_i + Δp, layer by layer; p_c = p_i when not given",
            "S_r = Σ H_i/(1 + e_0)·C_r·lg[min(p_f, p_c)/p_i]",
            "S_v = Σ H_i/(1 + e_0)·C_c·lg[max(p_f, p_c)/p_c]",
            "S_oed = S_r + S_v, S_f = λ·S_oed",
            "ε = S_oed/H",
        ),
        assumptions=(
            "The clay is saturated and strains only downwards.",
            "Below the preconsolidation stress the curve is a straight line with the slope C_r, as IS 8009, C-2.1.1, draws it.",
        ),
        limitations=(
            SCOPE,
            "Thin slices matter: the stress changes with the depth, and lg of it even more.",
            "Immediate settlement and slow creep after consolidation are not included.",
        ),
        sources=(
            is8009(
                "9.2.2.2, equation 6, 9.2.3.1 and Appendix C",
                "Settlement from the compression index, field curve of overconsolidated clay, and the factor λ.",
            ),
            fhwa_soils("8.5.3, Example 8-3", "The same formula with a worked example."),
        ),
        related=(
            "mechanical/C-3201",
            "mechanical/C-1301",
            "mechanical/C-1308",
            "mechanical/C-3101",
        ),
        formula=_formula,
    )
)
