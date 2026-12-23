"""mechanical/A-3106 — shear lag in wide aluminium flanges (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, bad, choice, en1999, load, positive

CALC_ID = "mechanical/A-3106"


def _formula(v, ctx):
    width, span, region = v["flange_width"], v["effective_length"], v["region"]
    kappa = sqrt(1.0 + v["stiffener_area"] / (width * v["plate_thickness"])) * width / span

    def sagging(k):
        return 1.0 if k <= 0.02 else 1.0 / (1.0 + 6.4 * k**2) if k <= 0.7 else 1.0 / (5.9 * k)

    if region in ("sagging", "end_support"):
        share = sagging(kappa)
        if region == "end_support":
            share *= min(1.0, 0.55 + 0.025 / kappa)
    elif kappa <= 0.02:
        share = 1.0
    else:
        share = 1.0 / (1.0 + 6.0 * (kappa - 0.0004 / kappa) + 1.6 * kappa**2) if kappa <= 0.7 else 1.0 / (8.6 * kappa)
    free = max(0.0, 1.25 * (share - 0.2))
    out = {
        "effective_width": share * width,
        "width_factor": share,
        "edge_stress_ratio": min(1.0, free),
        "shear_lag_parameter": kappa,
        "width_ratio": span / width,
        "negligible": 1.0 if width < span / 50.0 else 0.0,
        "negligible_ultimate": 1.0 if width < span / (15.0 if region == "sagging" else 25.0) else 0.0,
    }
    if v["stress_distance"] is not None:
        place = v["stress_distance"]
        if place > width * (1.0 + EPS):
            raise bad("The point lies outside the flange.", "Measure from the web.")
        reach = width if share > 0.2 else 5.0 * share * width
        out["stress_ratio"] = (
            out["edge_stress_ratio"] + (1.0 - out["edge_stress_ratio"]) * max(0.0, 1.0 - place / reach) ** 4
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shear lag in wide aluminium flanges (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Effective width of a wide aluminium flange at spans and supports, and how the stress falls "
            "away from the web, by annex K of Eurocode 9."
        ),
        keywords=(
            "shear lag effective width aluminium flange",
            "beta s kappa annex K aluminum",
            "wide flange box girder aluminium effective width",
            "铝合金 剪力滞 有效宽度",
            "EN 1999 附录 K 宽翼缘",
        ),
        inputs=(
            choice(
                "region",
                "sagging: in the span; hogging: at an inner support; end_support; cantilever.",
                "sagging",
                "hogging",
                "end_support",
                "cantilever",
            ),
            positive("flange_width", "Outstand, or half the width between two webs.", "mm", "b_0"),
            positive(
                "effective_length",
                (
                    "Length between points of zero moment: 0.85·L of an end span, 0.70·L of an inner span, "
                    "0.25·(L_1 + L_2) at a support, 2·L of a cantilever."
                ),
                "mm",
                "L_e",
            ),
            positive("plate_thickness", "Thickness of the flange plate.", "mm", "t"),
            load(
                "stiffener_area",
                "Area of all lengthwise stiffeners within b_0.",
                "mm**2",
                "A_st",
                default=0.0,
                default_reason="Plain flange plate.",
            ),
            load("stress_distance", "Distance from the web, to get the stress there.", "mm", "y", required=False),
        ),
        outputs=(
            Output("effective_width", "Effective width.", "mm", "b_eff"),
            Output("width_factor", "Effective over real width.", "1", "β_s"),
            Output("edge_stress_ratio", "Stress at the far edge over that at the web.", "1", "σ_2/σ_1"),
            Output("stress_ratio", "Stress at the distance y over that at the web.", "1", "σ_y/σ_1"),
            Output("negligible", "1 if shear lag may be ignored in service and fatigue, otherwise 0.", "1", "s_50"),
            Output(
                "negligible_ultimate",
                "1 if it may be ignored at the ultimate limit state by the recommended limits.",
                "1",
                "s_u",
            ),
            Output("shear_lag_parameter", "Shear lag parameter.", "1", "κ"),
            Output("width_ratio", "Length over flange width.", "1", "L_e/b_0", intermediate=True),
        ),
        formulas=(
            "κ = √(1 + A_st/(b_0·t))·b_0/L_e, b_eff = β_s·b_0",
            "κ ≤ 0.02: β_s = 1",
            "sagging: β_1 = 1/(1 + 6.4·κ²), above κ = 0.7: 1/(5.9·κ)",
            "hogging, cantilever: 1/(1 + 6·(κ − 0.0004/κ) + 1.6·κ²), above 0.7: 1/(8.6·κ)",
            "end support: β_s = (0.55 + 0.025/κ)·β_1, at most β_1",
            "σ_2 = 1.25·(β_s − 0.2)·σ_1, at least 0",
            "σ_y = σ_2 + (σ_1 − σ_2)·(1 − y/b_1)⁴, b_1 = b_0 (β_s > 0.2), 5·β_s·b_0 (β_s ≤ 0.2)",
            "s_50: b_0 < L_e/50; s_u: b_0 < L_e/15 (sagging), L_e/25 (others)",
        ),
        assumptions=(("Elastic stresses. The recommended method uses the same width at the ultimate limit state."),),
        limitations=(
            EN_NOTE,
            (
                "The lengths L_e hold if neighbouring spans differ by at most half and a cantilever is at most "
                "half its neighbour."
            ),
            (
                "If the flange also buckles, use the slenderness of the effective width for the reduced "
                "thickness (A-1605)."
            ),
        ),
        sources=(en1999("annex K", "Shear lag effects in member design."),),
        related=(
            "mechanical/A-1605",
            "mechanical/A-3101",
            "mechanical/A-5201",
        ),
        formula=_formula,
    )
)
