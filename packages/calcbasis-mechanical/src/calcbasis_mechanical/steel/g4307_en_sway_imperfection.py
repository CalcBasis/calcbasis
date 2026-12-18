"""mechanical/G-4307 — global initial sway imperfection φ, EN 1993-1-1 clause 5.3.2."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4307"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993 = Source(
    title="EN 1993-1-1, Eurocode 3: Design of steel structures — General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="5.3.2(3), (4), (7) (2005 edition)",
    note="φ = φ_0·α_h·α_m with φ_0 = 1/200, α_h = 2/√h limited to 2/3 ≤ α_h ≤ 1.0 (h in metres) and "
    "α_m = √(0.5·(1 + 1/m)). The imperfection may be replaced by equivalent horizontal forces φ·N_Ed. For "
    "building frames it may be disregarded where H_Ed ≥ 0.15·V_Ed. Method cited; text not reproduced. "
    "Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-18.",
)


def sway_imperfection(height, columns, phi_0=1.0 / 200.0):
    """Return (φ, α_h, α_m) for a height in metres and m columns in a row."""
    alpha_h = min(max(2.0 / math.sqrt(height), 2.0 / 3.0), 1.0)
    alpha_m = math.sqrt(0.5 * (1.0 + 1.0 / columns))
    return phi_0 * alpha_h * alpha_m, alpha_h, alpha_m


def _formula(v, ctx):
    phi, alpha_h, alpha_m = sway_imperfection(v["height"], v["columns"], v["basic_value"])
    out = {
        "sway_imperfection": phi,
        "slope_denominator": 1.0 / phi,
        "height_factor": alpha_h,
        "column_factor": alpha_m,
    }
    if v["vertical_load"] is not None:
        out["equivalent_force"] = phi * v["vertical_load"]
        if v["horizontal_load"] is not None and v["horizontal_load"] >= 0.15 * v["vertical_load"]:
            ctx.warn(
                "imperfection_may_be_disregarded",
                "H_Ed is at least 0.15·V_Ed: for a building frame the sway imperfection may be disregarded.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Global sway imperfection φ and equivalent horizontal force (EN 1993-1-1 5.3.2)",
        version="1.0.0",
        summary=(
            "Initial out-of-plumb of a frame for global analysis by EN 1993-1-1 clause 5.3.2: "
            "φ = φ_0·α_h·α_m, starting from 1/200 and reduced for the height of the structure and the number "
            "of columns in a row. With the vertical load it also gives the equivalent horizontal force φ·N_Ed."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "sway imperfection",
            "initial out-of-plumb",
            "equivalent horizontal force",
            "phi 1/200",
            "5.3.2",
            "frame imperfection",
            "欧标",
            "整体初始侧倾缺陷",
            "等效水平力",
            "初始缺陷",
            "假想水平力",
        ),
        inputs=(
            Param("height", "Height of the structure.", unit="m", symbol="h", **_POS),
            Param(
                "columns",
                "Number of columns in a row that carry at least half the average column load in the plane considered.",
                unit="1",
                symbol="m",
                default=1.0,
                default_reason="one column, no reduction",
                hard_min=1.0,
            ),
            Param(
                "basic_value",
                "Basic value of the imperfection.",
                unit="1",
                symbol="φ_0",
                default=0.005,
                default_reason="1/200, the basic value of EN 1993-1-1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.02,
            ),
            Param(
                "vertical_load",
                "Design vertical load applied at the level, for the equivalent force. Optional.",
                unit="kN",
                symbol="N_Ed",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "horizontal_load",
                "Design horizontal load on the storey, to see whether the imperfection may be disregarded. Optional.",
                unit="kN",
                symbol="H_Ed",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("sway_imperfection", "Initial sway imperfection (slope).", "1", "φ"),
            Output("equivalent_force", "Equivalent horizontal force φ·N_Ed, when N_Ed is given.", "kN", "H_φ"),
            Output("slope_denominator", "1/φ, so that the slope reads 1 in this number.", "1", intermediate=True),
            Output("height_factor", "Reduction factor for height.", "1", "α_h", intermediate=True),
            Output(
                "column_factor", "Reduction factor for the number of columns in a row.", "1", "α_m", intermediate=True
            ),
        ),
        formulas=(
            "φ = φ_0·α_h·α_m",
            "α_h = 2/√h,   2/3 ≤ α_h ≤ 1.0   (h in metres)",
            "α_m = √(0.5·(1 + 1/m))",
            "H_φ = φ·N_Ed",
        ),
        assumptions=(
            "The equivalent forces are applied at each floor and roof level in the least favourable direction.",
        ),
        limitations=(
            "Member bow imperfections are separate (G-4308).",
            "The National Annex may set other values.",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-4308", "mechanical/G-4305", "mechanical/G-4303"),
        formula=_formula,
    )
)
