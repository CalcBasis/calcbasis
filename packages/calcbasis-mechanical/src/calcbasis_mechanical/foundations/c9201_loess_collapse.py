"""mechanical/C-9201 — Collapse of loess when it gets wet (GB 50025)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._gb import gb50025, positive
from ._loess import LAYERS, REGION, REGIONS, WATER, study

CALC_ID = "mechanical/C-9201"
SCOPE = "Follows GB 50025-2018. Test the soil on site; the coefficients change with depth and place."


def _formula(v, ctx):
    found = study(v, CALC_ID)
    if found["self_weight"]:
        ctx.warn("self_weight_site", "The site collapses under its own weight (more than 70 mm).")
    return {
        "self_weight_collapse": found["own"],
        "total_collapse": found["total"],
        "collapsible_depth": found["collapsible_bottom"],
        "counted_depth": min(found["end"], found["collapsible_bottom"]),
        "local_factor": REGIONS[v["region"]],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Collapse of loess when it gets wet (GB 50025)",
        version="1.0.0",
        summary="Collapse under the weight of the soil alone and collapse below a foundation of wet loess, from the coefficients of collapsibility of the layers, to GB 50025-2018, 4.4.2 to 4.4.4.",
        keywords=(
            "黄土遇水下沉",
            "黄土遇水会沉多少",
            "loess sinks when it gets wet",
            "loess",
            "collapsible soil",
            "collapse settlement",
            "self-weight collapse",
            "wetting",
            "coefficient of collapsibility",
            "GB 50025",
            "湿陷性黄土",
            "湿陷量",
            "自重湿陷量",
            "湿陷系数",
            "自重湿陷系数",
            "黄土地基",
            "自重湿陷性场地",
            "湿陷量计算值",
        ),
        inputs=(
            LAYERS,
            REGION,
            positive(
                "base_depth",
                "Depth of the base below the level where the layers start.",
                "m",
                "d_b",
                default=1.5,
                default_reason="the standard uses 1.5 m when the depth is not known yet (4.4.4)",
            ),
            WATER,
            positive(
                "compression_depth",
                "Depth of the compressed ground below the base. It counts only above 10 m and only when the site does not collapse under its own weight.",
                "m",
                "z_n",
                False,
            ),
        ),
        outputs=(
            Output("self_weight_collapse", "Collapse under the weight of the soil.", "mm", "Δ_zs"),
            Output("total_collapse", "Collapse of the ground below the base.", "mm", "Δ_s"),
            Output(
                "collapsible_depth",
                "Depth of the lowest layer below the base that collapses, from the base.",
                "m",
                "z_s",
            ),
            Output("counted_depth", "Depth below the base that was counted.", "m", "z_c"),
            Output("local_factor", "Factor of the region.", "1", "β_0"),
        ),
        formulas=(
            "Δ_zs = β_0·Σ(δ_zsi·h_i), layers with δ_zsi ≥ 0.015",
            "Δ_zs > 70 mm: the site collapses under its own weight",
            "Δ_s = Σ(α·β·δ_si·h_i), layers with δ_si ≥ 0.015",
            "β_0 = 1.5 longxi, 1.2 longdong, shanbei and jinxi, 0.9 guanzhong, 0.5 other",
            "β = 1.5 to 5 m below the base; then to 10 m 1.0, at a self-weight site max(β_0, 1); below 10 m β_0, but 1.0 in the first two regions without self-weight collapse",
            "α = 1.0 to 10 m, 0.9 to 20 m, 0.6 to 25 m, 0.5 below; 1.0 everywhere with water from below or from the side",
        ),
        assumptions=(
            "Layers that cross a border of the factors are divided there.",
            "A site without self-weight collapse is counted to 10 m below the base, or to the compression depth when that is more.",
        ),
        limitations=(
            SCOPE,
            "Coefficients: δ = (h_p − h_p')/h_0 from the test, with the height before and after wetting over the first height.",
            "A measured self-weight collapse from a wetting test on site comes before the calculated one.",
            "Factors from local tests or records come before the tables.",
        ),
        sources=(gb50025("4.4.2 to 4.4.4", "Self-weight collapse, collapse of the ground, and their factors."),),
        related=(
            "mechanical/C-9202",
            "mechanical/C-3001",
            "mechanical/C-9301",
        ),
        formula=_formula,
    )
)
