"""mechanical/G-7136 — box header of two C-sections in a cold-formed steel wall, AISI S240-20 B3.3.2."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import available, basis_param, s100, s240

CALC_ID = "mechanical/G-7136"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
TRACK = 0.879  # mm, 0.0346 in


def track_factor(v):
    """α of B3.3.2.3 for an interior load over the track, 1.0 outside the limits."""
    fits = (
        v["track_position"] == "flanges_over_sections"
        and v["track_thickness"] >= TRACK
        and v["track_flange"] >= 25.4
        and v["section_depth"] <= 305.0
        and v["section_thickness"] >= TRACK
    )
    return max(1.0, 2.3 * TRACK / v["section_thickness"]) if fits else 1.0


def _formula(v, ctx):
    basis, tested = v["design_basis"], v["track_position"] == "flanges_over_sections"
    moment_n = v["section_modulus"] * v["yield_strength"] / 1e3
    moment_a = available(moment_n, basis, (0.90, 1.67, 0.90))
    alpha = track_factor(v)
    web_n = alpha * v["web_strength"]
    if tested:
        web_a = available(web_n, basis, (0.85, 1.80, 0.80))
        limit = 1.5 * available(1.0, basis, (0.85, 1.85, 0.80))
        both = (v["point_load"] / web_n + v["moment"] / moment_n) / limit
    else:
        if v["web_strength_available"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: web_strength_available is needed when the track has its flanges up. No result is returned.",
                hint="Take it from mechanical/G-7116 for both webs, with the factor of its table.",
            )
        web_a = v["web_strength_available"]
        limit = 1.33 * available(1.0, basis, (0.90, 1.70, 0.75))
        both = (0.91 * v["point_load"] / web_n + v["moment"] / moment_n) / limit
    ratios = {
        "moment_ratio": v["moment"] / moment_a,
        "web_ratio": v["point_load"] / web_a,
        "moment_web_ratio": both,
        "shear_ratio": v["shear_force"] / v["shear_strength"],
    }
    ratios["moment_shear_ratio"] = math.hypot(ratios["moment_ratio"], ratios["shear_ratio"])
    worst = max(ratios.values())
    if worst > 1.0:
        ctx.warn("not_enough", "At least one check is above 1. Take a deeper or thicker section.")
    return {
        "utilisation": worst,
        **ratios,
        "moment_strength": moment_a,
        "web_strength_with_track": web_a,
        "nominal_moment": moment_n,
        "track_factor": alpha,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Box header of cold-formed steel C-sections: bending, shear and web crippling (AISI S240)",
        version="1.0.0",
        summary=(
            "Checks a box header over an opening in a stud wall: bending, shear, web crippling with the help of the track, and "
            "the two interactions."
        ),
        keywords=(
            "box header cold-formed steel framing",
            "header beam steel stud wall opening",
            "web crippling box header track AISI S240",
            "light gauge steel lintel C-section",
            "轻钢龙骨 门窗洞口 过梁 箱形",
            "冷弯薄壁型钢 箱形过梁 腹板压屈",
            "AISI S240 过梁",
        ),
        inputs=(
            basis_param(),
            Param(
                "section_modulus",
                "Effective section modulus at the yield stress, both C-sections together.",
                unit="cm^3",
                symbol="S_e",
                **_POS,
            ),
            Param("yield_strength", "Yield stress of the C-sections.", unit="MPa", symbol="F_y", **_POS),
            Param("section_depth", "Depth of the C-sections.", unit="mm", symbol="d", **_POS),
            Param("section_thickness", "Design thickness of the C-sections.", unit="mm", symbol="t_c", **_POS),
            Param("track_thickness", "Design thickness of the track.", unit="mm", symbol="t_t", **_POS),
            Param("track_flange", "Flange width of the track.", unit="mm", symbol="b_t", **_POS),
            Param(
                "track_position",
                "Top track with its flanges down over the C-sections, or with its flanges up.",
                kind="choice",
                choices=("flanges_over_sections", "flanges_up"),
            ),
            Param(
                "web_strength",
                "Nominal web crippling strength of both webs, interior one-flange loading, from mechanical/G-7116.",
                unit="kN",
                symbol="P_n",
                **_POS,
            ),
            Param(
                "web_strength_available",
                "Available web crippling strength of both webs. Only for a track with its flanges up.",
                unit="kN",
                symbol="P_a0",
                required=False,
                **_POS,
            ),
            Param(
                "shear_strength",
                "Available shear strength of both webs, from mechanical/G-7119.",
                unit="kN",
                symbol="V_a",
                **_POS,
            ),
            Param("moment", "Moment at the point load.", unit="kN*m", symbol="M", hard_min=0.0),
            Param("point_load", "Load of the stud on the header.", unit="kN", symbol="P", hard_min=0.0),
            Param("shear_force", "Shear force at the same section.", unit="kN", symbol="V", hard_min=0.0),
        ),
        outputs=(
            Output("utilisation", "Greatest of the five checks.", "1", "U"),
            Output("moment_ratio", "Bending alone.", "1", "U_M"),
            Output("web_ratio", "Web crippling alone.", "1", "U_P"),
            Output("moment_web_ratio", "Bending with web crippling.", "1", "U_MP"),
            Output("shear_ratio", "Shear alone.", "1", "U_V"),
            Output("moment_shear_ratio", "Bending with shear.", "1", "U_MV"),
            Output("moment_strength", "Available moment.", "kN*m", "M_a"),
            Output("web_strength_with_track", "Available web crippling strength used.", "kN", "P_a"),
            Output("nominal_moment", "Nominal moment.", "kN*m", "M_n", intermediate=True),
            Output("track_factor", "Factor for the help of the track.", "1", "α", intermediate=True),
        ),
        formulas=(
            "M_n = S_e·F_y, M_a = 0.90·M_n or M_n/1.67",
            "α = 2.3·0.879/t_c ≥ 1 within the limits of the standard, else 1",
            "P_a = α·P_n·φ or α·P_n/Ω, φ = 0.85 (LRFD), 0.80 (LSD), Ω = 1.80",
            "U_MP = (P/(α·P_n) + M/M_n)/(1.5·φ) or ·Ω/1.5, Ω = 1.85",
            "Flanges up: U_MP = (0.91·P/P_n + M/M_n)/(1.33·φ) or ·Ω/1.33",
            "Flanges up: φ = 0.90 (LRFD), 0.75 (LSD), Ω = 1.70",
            "U_M = M/M_a, U_P = P/P_a, U_V = V/V_a, U_MV = √(U_M² + U_V²)",
        ),
        assumptions=(
            "The C-sections alone carry the moment. The compression flange is held against lateral buckling.",
            "Limits for α: t_t and t_c at least 0.879 mm, b_t at least 25.4 mm, d at most 305 mm, flanges of the track down.",
            "The web crippling input is for two webs: twice the value of one web.",
        ),
        limitations=(
            "Two C-sections with the same thickness. Back-to-back headers go to mechanical/G-7111 and mechanical/G-7128.",
            "The studs beside the opening and the clips at the ends need their own check.",
            "Deflection is not checked.",
        ),
        sources=(s240("B3.3.2 and commentary"), s100("F3, H2, H3")),
        related=(
            "mechanical/G-7116",
            "mechanical/G-7119",
            "mechanical/G-7111",
            "mechanical/G-7137",
            "mechanical/G-7114",
        ),
        formula=_formula,
    )
)
