"""mechanical/L-1210 — imposed loads on roofs, EN 1991-1-1 6.3.4 (categories H and K)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb_live_sources import en1991_1_1

CALC_ID = "mechanical/L-1210"
H_QK, H_QK_POINT, H_AREA = 0.4, 1.0, 10.0
HELI = {"HC1": (20.0, 0.2), "HC2": (60.0, 0.3)}
DYNAMIC = 1.40


def _formula(v, ctx):
    cat = v["roof_category"]
    if cat == "H":
        out = {"distributed_load": H_QK, "concentrated_load": H_QK_POINT, "loaded_area": H_AREA,
               "non_sheeting_point_load": 1.5}  # fmt: skip
        ctx.warn("separate", "qk and Qk are checked separately (6.3.4.2(3)); category H imposed loads need not be "
                 "combined with snow or wind (3.3.2(1)).")  # fmt: skip
        if v["slope"] is not None and v["slope"] < 20.0:
            ctx.warn("walkways", "Access ladders and walkways on roofs below 20° take Table 6.10 loads; service "
                     "walkways at least Qk = 1.5 kN (6.3.4.2(7)).")  # fmt: skip
        return out
    q, side = HELI[cat]
    ctx.warn("helicopter", "Category K: take-off load on the square area, with the dynamic factor 1.40 (6.3.4.2(6)).")
    return {"concentrated_load": q, "dynamic_concentrated_load": DYNAMIC * q, "contact_side": side}


register(
    Calculation(
        id=CALC_ID,
        name="Roof imposed loads, categories H and K (EN 1991-1-1)",
        version="1.0.0",
        summary=(
            "Recommended imposed loads on roofs not accessible except for maintenance (category H: qk = 0.4 "
            "kN/m² on 10 m², Qk = 1.0 kN; 1.5 kN on a 50 mm square for roofs other than sheeting) and helicopter "
            "landing roofs (category K: HC1 20 kN on 0.2 m, HC2 60 kN on 0.3 m, dynamic factor 1.40) by EN "
            "1991-1-1 6.3.4."
        ),
        keywords=(
            "EN 1991-1-1",
            "roof imposed load",
            "category H",
            "helicopter",
            "欧标屋面活荷载",
            "不上人屋面",
            "直升机",
            "活荷载",
        ),  # fmt: skip
        inputs=(
            Param(
                "roof_category",
                "H (maintenance only), HC1 or HC2 (category K helicopter class).",
                kind="choice",
                choices=("H", "HC1", "HC2"),
            ),  # fmt: skip
            Param(
                "slope",
                "Roof slope, for the walkway rule.",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_max=90.0,
            ),  # fmt: skip
        ),
        outputs=(
            Output("distributed_load", "Characteristic distributed load (category H).", "kN/m^2", "q_k"),
            Output("concentrated_load", "Characteristic concentrated or take-off load.", "kN", "Q_k"),
            Output("dynamic_concentrated_load", "Take-off load with φ = 1.40.", "kN", "φ Q_k"),
            Output("loaded_area", "Area over which qk acts (recommended).", "m^2", "A"),
            Output(
                "non_sheeting_point_load", "Point load on 50 mm square for roofs other than sheeting.", "kN", "Q_50"
            ),  # fmt: skip
            Output("contact_side", "Side of the square loaded area (category K).", "m", "a"),
        ),
        formulas=(
            "H: q_k = 0.4 kN/m² on A = 10 m², Q_k = 1.0 kN; 1.5 kN on 50 mm square (not sheeting)",
            "K: Q_k = 20 kN (HC1, 0.2 m), 60 kN (HC2, 0.3 m); φ = 1.40",
        ),  # fmt: skip
        assumptions=("Recommended values; check the National Annex.",),
        limitations=("Category I roofs take the floor loads of their use (L-1202, L-1214).",),
        sources=(
            en1991_1_1(
                "6.3.4.1, 6.3.4.2(1) to (7), Tables 6.9 to 6.11; 3.3.2(1)",
                "Category H qk 0.4 kN/m² (range 0 to 1.0) on A = 10 m², Qk 1.0 kN (range 0.9 to 1.5); qk "
                "and Qk separately; roofs other than sheeting 1.5 kN on 50 mm square; HC1 Q ≤ 20 kN: Qk 20 "
                "kN on 0.2 m × 0.2 m, HC2 20 < Q ≤ 60 kN: Qk 60 kN on 0.3 m × 0.3 m; φ = 1.40. Read from a "
                "public PDF copy.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-1209", "mechanical/L-1216"),
        formula=_formula,
    )
)
