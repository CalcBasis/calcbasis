"""mechanical/A-7010 — hot spot reference detail method for aluminium (EN 1999-1-3)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999_fatigue import (
    EN_FATIGUE_NOTE,
    GAMMA_LOAD,
    LOW_ALLOYS,
    SLOPE,
    Curve,
    en1999_fatigue,
    passes,
    positive,
)

CALC_ID = "mechanical/A-7010"


def _formula(v, ctx):
    ratio = v["reference_hot_spot"] / v["detail_hot_spot"]
    category = ratio * v["reference_category"]
    curve = Curve(category, v["slope"], "welded")
    out = {"category": category, "stress_ratio": ratio, "limit": curve.limit, "cut_off": curve.cut_off}
    if not 0.5 <= ratio <= 2.0:
        ctx.warn("unlike_details", "The two details differ by more than a factor of 2. Choose a closer reference.")
    if v["stress_range"] is not None:
        out["utilization"] = v["gamma_ff"] * v["stress_range"] * v["gamma_mf"] / category
        passes(ctx, out["utilization"], "The detail")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hot spot reference detail method for aluminium welds (EN 1999-1-3)",
        version="1.0.0",
        summary=(
            "Fatigue strength of a welded aluminium detail that is not in the tables, from the hot spot stresses of "
            "two finite element models: the detail itself and a similar one from the tables."
        ),
        keywords=(
            "aluminium hot spot stress reference detail",
            "aluminum structural stress fatigue FEM weld",
            "fatigue category of a detail not in the tables",
            "铝合金 热点应力 参考细节 疲劳",
            "EN 1999-1-3 附录 K 热点应力法",
        ),
        inputs=(
            positive("reference_category", "Category of the reference detail.", "MPa", "Δσ_ref"),
            SLOPE,
            positive("reference_hot_spot", "Hot spot stress range of the reference detail.", "MPa", "σ_HS,ref"),
            positive("detail_hot_spot", "Hot spot stress range of your detail, same nominal stress.", "MPa", "σ_HS"),
            positive(
                "stress_range",
                "Damage equivalent nominal stress range at 2 million cycles, for a check.",
                "MPa",
                "Δσ_E",
                required=False,
            ),
            positive(
                "gamma_mf",
                "Partial factor for the fatigue strength (A-7007 gives values).",
                "1",
                "γ_Mf",
                default=1.3,
                default_reason="Highest value of table L.2, the safe choice.",
            ),
            GAMMA_LOAD,
        ),
        outputs=(
            Output("category", "Fatigue strength of your detail at 2 million cycles.", "MPa", "Δσ_C"),
            Output("utilization", "Utilization.", "1", "U"),
            Output("limit", "Constant amplitude fatigue limit.", "MPa", "Δσ_D"),
            Output("cut_off", "Cut-off limit at 100 million cycles.", "MPa", "Δσ_L"),
            Output("stress_ratio", "Hot spot stress of the reference over that of your detail.", "1", "r_HS"),
        ),
        formulas=(
            "r_HS = σ_HS,ref/σ_HS, Δσ_C = r_HS·Δσ_ref",
            "Δσ_D = Δσ_C·(2/5)^(1/m_1), Δσ_L = Δσ_D·(1/20)^(1/(m_1 + 2))",
            "U = γ_Ff·Δσ_E·γ_Mf/Δσ_C",
        ),
        assumptions=(
            "Both models carry the same nominal stress and use the same type and size of elements near the weld.",
            "Your detail gets the slopes of the reference detail.",
        ),
        limitations=(
            EN_FATIGUE_NOTE,
            LOW_ALLOYS,
            "The reference must be close to your detail in weld quality, shape and loading. For cracks at the weld toe.",
            "Strain gauges for a check of the model belong outside the heat-affected zone.",
        ),
        sources=(en1999_fatigue("6.2.4 and annex K, equation (K.1)", "Hot spot reference detail method."),),
        related=("mechanical/A-7002", "mechanical/A-7003", "mechanical/W-31"),
        formula=_formula,
    )
)
