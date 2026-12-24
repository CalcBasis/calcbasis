"""mechanical/H-7003 — mean heat transfer coefficient with thermal bridges to GB 50176."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import coefficient, gb50176, positive, scope_error, temperature

CALC_ID = "mechanical/H-7003"


GB_BRIDGE = gb50176(
    "Clause 3.4.6 and annex C.2",
    "Read for the mean coefficient of a unit with linear bridges and the definition of the linear transmittance.",
)


def _formula(v, ctx):
    losses = [row["linear_transmittance"] * row["length"] for row in v["bridges"]]
    added = sum(losses) / v["area"]
    mean = v["transmittance"] + added
    if mean <= 0.0:
        raise scope_error(CALC_ID, "the bridges make the mean coefficient negative.", "Check the signs of ψ.")
    out = {
        "mean_transmittance": mean,
        "bridge_transmittance": added,
        "bridge_share": added / mean,
        "mean_resistance": 1.0 / mean,
        "worst_bridge": max(range(len(losses)), key=losses.__getitem__) + 1,
    }
    if v["indoor_temperature"] is not None and v["outdoor_temperature"] is not None:
        out["heat_flow"] = mean * v["area"] * (v["indoor_temperature"] - v["outdoor_temperature"])
    if added > v["transmittance"]:
        ctx.warn("bridges_dominate", "The bridges lose more heat than the wall itself: improve them first.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Mean heat transfer coefficient of a wall with thermal bridges (GB 50176)",
        version="1.0.0",
        summary=(
            "Mean coefficient K_m of a wall unit from the K of its flat part and the linear bridges at corners, "
            "slabs, windows and balconies, with the share each kind of loss has."
        ),
        keywords=(
            "GB 50176 thermal bridge",
            "linear thermal transmittance",
            "mean K value wall",
            "psi value",
            "thermal bridge correction",
            "平均传热系数",
            "线传热系数",
            "结构性热桥",
            "热桥修正",
            "外墙平均K值",
        ),
        inputs=(
            coefficient("transmittance", "Coefficient K of the flat part, from mechanical/H-7001.", "K"),
            positive("area", "Area of the wall unit without its openings.", "m**2", "A"),
            Param(
                "bridges",
                "Linear bridges of the unit.",
                kind="table",
                fields=(
                    Param(
                        "linear_transmittance",
                        "Linear transmittance of the bridge; negative values occur at inner corners.",
                        unit="W/(m*K)",
                        symbol="ψ_j",
                    ),
                    positive("length", "Length of the bridge.", "m", "l_j"),
                ),
                min_rows=1,
                max_rows=50,
            ),
            temperature("indoor_temperature", "Indoor temperature, for the heat flow.", "t_i", required=False),
            temperature("outdoor_temperature", "Outdoor temperature, for the heat flow.", "t_e", required=False),
        ),
        outputs=(
            Output("mean_transmittance", "Mean coefficient K_m.", "W/(m**2*K)", "K_m"),
            Output("bridge_transmittance", "Part of K_m caused by the bridges.", "W/(m**2*K)", "ΔK"),
            Output("bridge_share", "Share of the bridges in the heat loss.", "1", "x_b"),
            Output("mean_resistance", "Total resistance that belongs to K_m.", "m**2*K/W", "R_m"),
            Output("worst_bridge", "Number of the bridge with the greatest loss.", "1", "j_m"),
            Output("heat_flow", "Heat flow through the unit.", "W", "Q"),
        ),
        formulas=(
            "ΔK = Σ ψ_j·l_j/A",
            "K_m = K + ΔK (3.4.6), R_m = 1/K_m",
            "x_b = ΔK/K_m",
            "Q = K_m·A·(t_i − t_e)",
        ),
        assumptions=("The linear transmittances belong to the same system of areas and lengths as K and A.",),
        limitations=(
            (
                "Linear transmittances come from a two dimensional calculation or a tested catalogue (annex C.2). "
                "Bridges closer together than their zones of influence must be calculated as one (C.2.3)."
            ),
        ),
        sources=(GB_BRIDGE,),
        related=(
            "mechanical/H-7001",
            "mechanical/H-7002",
            "mechanical/H-7301",
        ),
        formula=_formula,
    )
)
