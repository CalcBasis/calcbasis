"""mechanical/R-2509 — Crack width of a beam or tie (EN 1992-1-1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._abroad import (
    CYLINDER,
    ES,
    SCOPE_EN,
    TEE_WIDTHS,
    beam_section,
    check_range,
    cracked_section,
    en1992,
    en_mean_tension,
    en_modulus,
)

CALC_ID = "mechanical/R-2509"


def _formula(v, ctx):
    f, bar, cover = v["concrete_strength"], v["bar_diameter"], v["cover"]
    check_range("en1992", f, None, CALC_ID)
    modulus = en_modulus(f)
    tension = v["tension_strength"] if v["tension_strength"] is not None else en_mean_tension(f)
    s = beam_section(v, CALC_ID)
    if s.height - s.depth < cover + bar / 2.0 - 1e-9:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bars do not fit between effective_depth and the edge.",
            hint="height − effective_depth must be at least cover + bar_diameter/2.",
        )
    if v["loading"] == "bending":
        if v["moment"] is None or v["force"] is not None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: bending needs moment, and no force.",
                hint="Use loading = tension for a tie.",
            )
        ratio = ES * (1.0 + v["creep_coefficient"]) / modulus
        x, inertia = cracked_section(s, ratio)
        stress = ratio * v["moment"] * 1e6 * (s.depth - x) / inertia
        depth = min(2.5 * (s.height - s.depth), (s.height - x) / 3.0, s.height / 2.0)
        share, spread = s.steel / (s.web * depth), 0.5
    else:
        if v["force"] is None or v["moment"] is not None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: tension needs force, and no moment.",
                hint="Use loading = bending for a beam.",
            )
        if s.flange > s.web or s.top > 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a tie is a rectangle, and steel_area counts all its bars.",
                hint="Leave the flange and the compression steel out.",
            )
        x = 0.0
        stress = v["force"] * 1e3 / s.steel
        depth = min(2.5 * (s.height - s.depth), s.height / 2.0)
        share, spread = s.steel / 2.0 / (s.web * depth), 1.0
    lasting = 0.4 if v["duration"] == "long" else 0.6
    free = stress - lasting * tension / share * (1.0 + ES / modulus * share)
    strain = max(free, 0.6 * stress) / ES
    k1 = 0.8 if v["bar_surface"] == "ribbed" else 1.6
    gap = 3.4 * cover + k1 * spread * 0.425 * bar / share
    if v["bar_spacing"] is not None and v["bar_spacing"] > 5.0 * (cover + bar / 2.0) * (1.0 + 1e-9):
        gap = max(gap, 1.3 * (s.height - x))
        ctx.warn(
            "wide_spacing", "The bars are farther apart than 5·(c + φ/2), so the crack spacing is taken as 1.3·(h − x)."
        )
    width = gap * strain
    if width > v["allowed_width"] * (1.0 + 1e-9):
        ctx.warn(
            "crack_too_wide",
            f"The crack width of {width:.3g} mm is above the limit of {v['allowed_width']:.3g} mm. Use more or thinner bars.",
        )
    if v["yield_strength"] is not None and stress > 0.8 * v["yield_strength"] * (1.0 + 1e-9):
        ctx.warn(
            "steel_stress_high", "The steel stress is above 0.8 of the yield strength. Wide cracks must be expected."
        )
    result = {
        "crack_width": width,
        "utilization": 100.0 * width / v["allowed_width"],
        "crack_spacing": gap,
        "steel_stress": stress,
        "mean_strain": 1000.0 * strain,
        "effective_height": depth,
        "steel_ratio": 100.0 * share,
    }
    if v["loading"] == "bending":
        result["neutral_axis"] = x
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Crack width of a beam or tie (EN 1992-1-1)",
        version="1.0.0",
        summary="Crack width of a rectangular or T-shaped beam in bending, or of a tie in tension, to EN 1992-1-1, 7.3.4.",
        keywords=(
            "crack width",
            "crack spacing",
            "serviceability",
            "tension stiffening",
            "cracked section",
            "tie",
            "EN 1992",
            "Eurocode 2",
            "欧标裂缝宽度",
            "梁裂缝",
            "受拉构件裂缝",
        ),
        inputs=(
            Param(
                "loading",
                "bending: a beam with cracks on one side. tension: a tie with equal bars near both faces.",
                kind="choice",
                choices=("bending", "tension"),
            ),
            positive("moment", "Moment under the service load, as a rule the quasi-permanent one.", "kN*m", "M", False),
            positive("force", "Tension under this load, for a tie.", "kN", "N", False),
            positive("width", "Width of the web, or of a rectangular section.", "mm", "b_w"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive(
                "effective_depth",
                "Depth to the centre of the tension bars. For a tie, to the bars at the far face.",
                "mm",
                "d",
            ),
            positive("steel_area", "Area of the tension bars. For a tie, of all bars together.", "mm**2", "A_s"),
            positive(
                "bar_diameter",
                "Diameter of the bars. For n_1 and n_2 bars of two sizes: (n_1·φ_1² + n_2·φ_2²)/(n_1·φ_1 + n_2·φ_2).",
                "mm",
                "φ",
            ),
            positive("cover", "Cover to these bars.", "mm", "c"),
            positive(
                "bar_spacing",
                "Distance between the bars, centre to centre, to see if they are close enough.",
                "mm",
                "s",
                False,
            ),
            *TEE_WIDTHS,
            zero(
                "compression_steel", "Area of steel near the compressed edge.", "mm**2", "A_s2", "no compression steel"
            ),
            positive(
                "compression_cover",
                "Distance from the compressed edge to the centre of this steel.",
                "mm",
                "d_2",
                False,
            ),
            CYLINDER,
            positive(
                "tension_strength",
                "Mean tensile strength of the concrete when it cracks. Without it, f_ctm at 28 days.",
                "MPa",
                "f_ct",
                False,
            ),
            zero(
                "creep_coefficient",
                "Creep coefficient of the concrete for this load, about 2 in dry rooms.",
                "1",
                "φ_c",
                "no creep, which mostly gives a slightly higher crack width",
            ),
            Param(
                "duration",
                "Duration of the load.",
                kind="choice",
                choices=("long", "short"),
                default="long",
                default_reason="service load of a building",
            ),
            Param(
                "bar_surface",
                "Surface of the bars.",
                kind="choice",
                choices=("ribbed", "plain"),
                default="ribbed",
                default_reason="ribbed bars",
            ),
            Param(
                "allowed_width",
                "Largest allowed crack width. Table 7.1N: 0.4 mm in dry rooms, 0.3 mm in other cases.",
                unit="mm",
                symbol="w_max",
                default=0.3,
                default_reason="reinforced concrete outside dry rooms",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength",
                "Characteristic yield strength of the bars, to check their stress.",
                unit="MPa",
                symbol="f_yk",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("crack_width", "Crack width.", "mm", "w_k"),
            Output("utilization", "Crack width over the limit.", "percent", "η"),
            Output("crack_spacing", "Largest distance between cracks.", "mm", "s_r"),
            Output("steel_stress", "Stress of the bars in the crack.", "MPa", "σ_s"),
            Output("mean_strain", "Mean strain of the steel less that of the concrete, in 1/1000.", "1", "Δε"),
            Output("effective_height", "Height of the concrete that works with the bars, at each face.", "mm", "h_ef"),
            Output("steel_ratio", "Steel over this concrete.", "percent", "ρ_p"),
            Output("neutral_axis", "Depth of the neutral axis of the cracked section.", "mm", "x"),
        ),
        formulas=(
            "w_k = s_r·Δε, η = w_k/w_max",
            "Δε = max{σ_s − k_t·f_ct/ρ_p·[1 + (E_s/E_cm)·ρ_p], 0.6·σ_s}/E_s, k_t = 0.4 (long) or 0.6 (short)",
            "s_r = 3.4·c + k_1·k_2·0.425·φ/ρ_p, k_1 = 0.8 (ribbed) or 1.6 (plain), k_2 = 0.5 (bending) or 1.0 (tension)",
            "s > 5·(c + φ/2): s_r is at least 1.3·(h − x)",
            "bending: ρ_p = A_s/(b_w·h_ef), h_ef = min[2.5·(h − d), (h − x)/3, h/2]",
            "tension: ρ_p = 0.5·A_s/(b_w·h_ef), h_ef = min[2.5·(h − d), h/2]",
            "bending: σ_s = α_e·M·(d − x)/I with x and I of the cracked section, α_e = E_s·(1 + φ_c)/E_cm",
            "tension: σ_s = N/A_s",
            "E_cm = 22000·[(f_ck + 8)/10]^0.3, E_s = 200000 MPa, f_ct = f_ctm if not given",
        ),
        assumptions=("The concrete is elastic in compression and takes no tension in the crack.",),
        limitations=(
            SCOPE_EN,
            "Cracks from loads. For cracks from restraint, as in a wall cast on an old footing, the strain is another one.",
            "For pure bending or pure tension. Between the two, k_2 lies between 0.5 and 1.0.",
            "For slabs per metre of width see mechanical/C-1415.",
        ),
        sources=(
            en1992("7.3.4", "Crack width, crack spacing and strain."),
            en1992("7.3.1", "Limits of the crack width, Table 7.1N."),
        ),
        related=(
            "mechanical/R-2510",
            "mechanical/R-2511",
            "mechanical/C-1415",
            "mechanical/R-2401",
        ),
        formula=_formula,
    )
)
