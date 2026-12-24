"""mechanical/C-3107 — Secondary compression of clay and peat."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gec5, positive

CALC_ID = "mechanical/C-3107"
SCOPE = "Follows FHWA GEC 5. Not tied to one code."
SHARES = {"inorganic_clay": 0.05, "organic_clay": 0.06, "peat": 0.07}


def _formula(v, ctx):
    start, end = v["primary_end"], v["time"]
    if end <= start:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the time must be later than the end of the primary consolidation.",
            hint="Before that use C-3201. Both times count from the loading.",
        )
    cycles = math.log10(end / start)
    share = SHARES.get(v["index_kind"], 1.0)
    settlement = height = 0.0
    for number, row in enumerate(v["layers"], 1):
        if row["thickness"] <= 0.0 or row["void_ratio"] <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: layer {number} needs a thickness and a void ratio above 0.",
                hint="Give the void ratio at the end of the primary consolidation, or the first one.",
            )
        settlement += 1000.0 * row["thickness"] * share * row["index"] / (1.0 + row["void_ratio"]) * cycles
        height += row["thickness"]
    return {
        "settlement": settlement,
        "settlement_per_cycle": settlement / cycles,
        "log_cycles": cycles,
        "strain": 100.0 * settlement / (1000.0 * height),
        "rate_at_end": settlement / cycles / (math.log(10.0) * end),
        "index_ratio": share,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Secondary compression of clay and peat",
        version="1.0.0",
        summary="Settlement of clay or peat that goes on after the pore water has drained, from the secondary compression index and the time.",
        keywords=(
            "主固结完了以后",
            "主固结以后的沉降",
            "peat keeps settling",
            "secondary compression",
            "secondary consolidation",
            "creep settlement",
            "long-term settlement",
            "peat",
            "organic clay",
            "C alpha",
            "次固结",
            "次固结沉降",
            "次固结系数",
            "蠕变沉降",
            "泥炭",
            "有机质土",
        ),
        inputs=(
            Param(
                "layers",
                "Layers of clay or peat.",
                kind="table",
                min_rows=1,
                max_rows=50,
                fields=(
                    Param("thickness", "Thickness of the layer.", unit="m", symbol="H_i", hard_min=0.0),
                    Param("void_ratio", "Void ratio of the layer.", unit="1", symbol="e_i", hard_min=0.0),
                    Param(
                        "index",
                        "Secondary compression index when index_kind is measured. Otherwise the compression index, or the recompression index when the final stress stays below the preconsolidation stress.",
                        unit="1",
                        symbol="C_i",
                        hard_min=0.0,
                    ),
                ),
            ),
            Param(
                "index_kind",
                "What the column index holds: the measured secondary index, or the compression index of a soil whose secondary index is then estimated.",
                kind="choice",
                choices=("measured", "inorganic_clay", "organic_clay", "peat"),
            ),
            positive(
                "primary_end",
                "Time from the loading to the end of the primary consolidation, for example 95 % by C-3201.",
                "year",
                "t_p",
            ),
            positive(
                "time",
                "Time from the loading for which the settlement counts, such as the life of the building.",
                "year",
                "t",
            ),
        ),
        outputs=(
            Output("settlement", "Secondary settlement between the two times.", "mm", "s_s"),
            Output("settlement_per_cycle", "Settlement for each tenfold time.", "mm", "s_10"),
            Output("log_cycles", "Number of tenfold steps in time.", "1", "n_t"),
            Output("strain", "Settlement over the thickness.", "percent", "ε_s"),
            Output("rate_at_end", "Rate of settlement at the end.", "mm/year", "v_s"),
            Output("index_ratio", "Secondary index over the given index.", "1", "r_α"),
        ),
        formulas=(
            "n_t = lg(t/t_p)",
            "C_α,i = r_α·C_i, r_α = 1 when measured",
            "s_s = Σ H_i·C_α,i/(1 + e_i)·n_t",
            "s_10 = s_s/n_t, ε_s = s_s/Σ H_i",
            "v_s = s_10/(t·ln 10)",
        ),
        assumptions=(
            "The void ratio falls in a straight line with the logarithm of the time.",
            "Estimated ratios are 0.04 ± 0.01 for inorganic clay, 0.05 ± 0.01 for organic clay and 0.06 ± 0.01 for peat. The upper ends are used.",
        ),
        limitations=(
            SCOPE,
            "Preloading above the final load cuts the secondary settlement strongly; this is not included.",
            "Soils in which this part is large are poor ground for shallow foundations. Measure the index in a long test.",
        ),
        sources=(
            gec5(
                "5.4.2.7, equation 40 and table of ratios",
                "Secondary compression index and its ratio to the compression index.",
            ),
        ),
        related=(
            "mechanical/C-3105",
            "mechanical/C-3201",
            "mechanical/C-1107",
        ),
        formula=_formula,
    )
)
