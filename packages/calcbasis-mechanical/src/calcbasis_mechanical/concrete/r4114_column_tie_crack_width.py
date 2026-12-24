"""mechanical/R-4114 — Crack width of T- and I-section columns and ties (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    BOTTOM_FLANGE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    TOP_FLANGE,
    flanges,
    gb50010,
    strain_factor,
)

CALC_ID = "mechanical/R-4114"


def _formula(v, ctx):
    b, h, h0 = v["width"], v["height"], v["effective_depth"]
    if h0 >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="Take off the cover, the stirrup and half a bar.",
        )
    wide, thick, low_wide, low_thick = flanges(v, CALC_ID)
    grade, steel, area = v["concrete"], v["steel"], v["tension_steel"]
    force, moment = v["force"] * 1e3, v["moment"] * 1e6
    pieces = ((b, h, h / 2.0), (wide - b, thick, thick / 2.0), (low_wide - b, low_thick, h - low_thick / 2.0))
    whole = sum(p * q for p, q, _ in pieces)
    to_bars = h0 - sum(p * q * y for p, q, y in pieces) / whole
    start = moment / force
    result = {"eccentricity": start}
    if v["member"] == "compression":
        if start <= 0.55 * h0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: at an eccentricity up to 0.55 h0 the crack width need not be checked.",
                hint="Note 3 of 7.1.2. The cracks stay narrow.",
            )
        slender = v["effective_length"] / h if v["effective_length"] is not None else 0.0
        growth = 1.0 if slender <= 14.0 else 1.0 + slender**2 / (4000.0 * start / h0)
        e = growth * start + to_bars
        gamma = (wide - b) * min(thick, 0.2 * h0) / (b * h0)
        arm = min(0.87 - 0.12 * (1.0 - gamma) * (h0 / e) ** 2, 0.87) * h0
        stress = force * (e - arm) / (area * arm)
        member = 1.9
        result |= {"growth": growth, "lever_arm": arm}
    else:
        near = v["other_cover"] if v["other_cover"] is not None else h - h0
        if near >= h0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: other_cover must be below effective_depth.",
                hint="It is measured from the other edge.",
            )
        e = start + h0 - to_bars - near
        stress = force * e / (area * (h0 - near))
        member = 2.4
        if start <= to_bars:
            ctx.warn(
                "force_between_bars",
                "The force lies between the two layers of bars, so the whole section is in tension. Check the bars on the other side as well.",
            )
    zone = 0.5 * b * h + (low_wide - b) * low_thick
    ratio = max(area / zone, 0.01)
    uneven = strain_factor(grade, ratio, stress, v["repeated_load"] == "yes")
    cover = min(max(v["cover"], 20.0), 65.0)
    bond = 0.7 if steel == "HPB300" else 1.0
    crack = member * uneven * stress / STEEL[steel][2] * (1.9 * cover + 0.08 * v["bar_diameter"] / bond / ratio)
    if cover != v["cover"]:
        ctx.warn("cover_limited", "The formula uses a cover between 20 and 65 mm, so it does not follow your cover.")
    if crack > v["allowed_width"] * (1.0 + 1e-9):
        ctx.warn(
            "crack_too_wide",
            f"The crack width of {crack:.3g} mm is above the limit of {v['allowed_width']:.3g} mm. Use more or thinner bars.",
        )
    if stress > 400.0:
        ctx.warn(
            "steel_stress_high",
            "The steel stress is above 400 MPa under a service load. Check the strength of the section first.",
        )
    return {
        "crack_width": crack,
        "utilization": 100.0 * crack / v["allowed_width"],
        "steel_stress": stress,
        "strain_factor": uneven,
        "tension_ratio": 100.0 * ratio,
        "force_distance": e,
        "centroid_distance": to_bars,
        **result,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Crack width of T- and I-section columns and ties (GB/T 50010)",
        version="1.0.0",
        summary="Largest crack width of a column or a tie with flanges under compression or tension with a moment, to GB/T 50010, 7.1.2 and 7.1.4.",
        keywords=(
            "crack width",
            "I-section column",
            "eccentric compression",
            "eccentric tension",
            "T-section",
            "GB/T 50010",
            "裂缝宽度",
            "偏心受压裂缝",
            "偏心受拉裂缝",
            "I形截面",
            "最大裂缝宽度",
        ),
        inputs=(
            Param(
                "member",
                "compression: a column with a push and a moment. tension: a tie with a pull and a moment.",
                kind="choice",
                choices=("compression", "tension"),
            ),
            positive("force", "Axial force under the quasi-permanent loads.", "kN", "N_q"),
            positive("moment", "Moment under the quasi-permanent loads, about the centroid.", "kN*m", "M_q"),
            positive("width", "Width of the web.", "mm", "b"),
            positive("height", "Height of the section.", "mm", "h"),
            positive("effective_depth", "From the pressed edge to the centre of the tension bars.", "mm", "h_0"),
            *TOP_FLANGE,
            *BOTTOM_FLANGE,
            positive("tension_steel", "Area of the bars on the side with the larger tension.", "mm**2", "A_s"),
            positive("bar_diameter", "Diameter of these bars. For a mix, the equivalent diameter.", "mm", "d"),
            positive("cover", "Clear cover of these bars.", "mm", "c_s"),
            CONCRETE_GRADE,
            BARS,
            positive(
                "effective_length",
                "Effective length of a column. Left out: not above 14 times the height.",
                "mm",
                "l_0",
                False,
            ),
            positive(
                "other_cover",
                "From the other edge to the centre of the bars there, for tension. Left out: as on the tension side.",
                "mm",
                "a'_s",
                False,
            ),
            Param(
                "repeated_load",
                "Does the member carry repeated loads directly, such as crane loads?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="loads that stay in place",
            ),
            Param(
                "allowed_width",
                "Largest crack width allowed (Table 3.4.5).",
                unit="mm",
                symbol="w_lim",
                default=0.3,
                default_reason="dry rooms, class 1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("crack_width", "Largest crack width, with the effect of time.", "mm", "w_max"),
            Output("utilization", "Crack width over the limit.", "percent", "η"),
            Output("steel_stress", "Stress of the bars.", "MPa", "σ_sq"),
            Output("strain_factor", "Factor for the concrete between the cracks.", "1", "ψ"),
            Output("tension_ratio", "Bars over the effective tension area.", "percent", "ρ_te"),
            Output("eccentricity", "Eccentricity of the force from the centroid.", "mm", "e_0"),
            Output(
                "force_distance",
                "Distance of the force from the tension bars (compression) or from the other bars (tension).",
                "mm",
                "e",
            ),
            Output("centroid_distance", "From the centroid of the concrete to the tension bars.", "mm", "y_s"),
            Output("growth", "Growth of the eccentricity of a slender column.", "1", "η_s"),
            Output("lever_arm", "From the bars to the centre of the push.", "mm", "z"),
        ),
        formulas=(
            "compression: σ_sq = N_q·(e - z)/(A_s·z), e = η_s·e_0 + y_s, e_0 = M_q/N_q",
            "z = [0.87 - 0.12·(1 - γ'_f)·(h_0/e)²]·h_0 ≤ 0.87·h_0, γ'_f = (b'_f - b)·h'_f/(b·h_0), h'_f ≤ 0.2·h_0",
            "η_s = 1 + (l_0/h)²/(4000·e_0/h_0), 1 for l_0/h ≤ 14",
            "tension: σ_sq = N_q·e/(A_s·(h_0 - a'_s)), e = e_0 + h_0 - y_s - a'_s",
            "ρ_te = A_s/(0.5·b·h + (b_f - b)·h_f) ≥ 0.01, ψ = 1.1 - 0.65·f_tk/(ρ_te·σ_sq), from 0.2 to 1.0",
            "w_max = α_cr·ψ·σ_sq/E_s·(1.9·c_s + 0.08·d/(ν·ρ_te)), α_cr = 1.9 (compression), 2.4 (tension)",
        ),
        assumptions=(
            "The bars are in one layer or close together.",
            "ν = 1.0 for ribbed bars, 0.7 for HPB300.",
        ),
        limitations=(
            SCOPE,
            "For rectangles, T- and I-sections. The formulas of 7.1.2 do not cover round columns.",
            "C-1414 does the same for a rectangle.",
            "GB/T 50010 gives no crack check for a column with e_0 ≤ 0.55·h_0.",
        ),
        sources=(
            gb50010("7.1.2", "Crack width."),
            gb50010("7.1.4", "Steel stress."),
        ),
        related=(
            "mechanical/C-1414",
            "mechanical/R-2401",
            "mechanical/R-4106",
        ),
        formula=_formula,
    )
)
