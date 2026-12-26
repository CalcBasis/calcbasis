"""mechanical/L-7009 — elastic response spectrum of the second generation of Eurocode 8, EN 1998-1-1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-7009"
G = 9.81
T_A, F_A, CHI = 0.02, 2.5, 4.0
DEFAULTS = {  # factor and slope of the default amplification, short and intermediate periods
    "A": (1.0, 0.0, 1.0, 0.0),
    "B": (1.3, 0.1, 1.6, 0.2),
    "C": (1.6, 0.2, 2.3, 0.3),
    "D": (1.8, 0.4, 3.2, 1.0),
    "E": (2.2, 0.5, 3.2, 1.0),
    "F": (1.7, 0.4, 4.0, 1.0),
}
TOPOGRAPHY = {"flat": 1.0, "slope_above_15": 1.2, "ridge_15_to_30": 1.2, "ridge_above_30": 1.4}


def _category(speed: float, depth: float) -> str:
    column = 0 if speed >= 400.0 else 1 if speed >= 250.0 else 2
    row = 0 if depth <= 5.0 else 1 if depth <= 30.0 else 2 if depth <= 100.0 else 3
    return ("AAE", "BEE", "BCD", "BFF")[row][column]


def _amplification(v, ctx, a: float, b: float):
    speed, depth, category = v["shear_wave_speed"], v["bedrock_depth"], v["site_category"]
    if (speed is None) != (depth is None):
        raise CalcError("missing_input", f"{CALC_ID}: the site factors need shear_wave_speed and bedrock_depth.", hint="Without one of them give site_category and use the default factors.")  # fmt: skip
    if speed is None:
        if category is None:
            raise CalcError("missing_input", f"{CALC_ID}: give site_category, or shear_wave_speed and bedrock_depth.", hint="Site categories run from A to F.")  # fmt: skip
        ctx.warn("default_factors", "The default site factors are used; they are on the safe side.")
        fa, sa, fb, sb = DEFAULTS[category]
        return category, fa * (1.0 - sa * a / G), fb * (1.0 - sb * b / G)
    found = _category(speed, depth)
    if category is not None and category != found:
        raise CalcError("conflicting_inputs", f"{CALC_ID}: the shear wave speed and depth give site category {found}, not {category}.", hint="Leave site_category out.")  # fmt: skip
    if found == "A":
        return found, 1.0, 1.0
    ra = 1.0 - (a / G) / (speed / 150.0)
    rb = 1.0 - (b / G) / (speed / 150.0)
    share, power = speed / 800.0, 1.0
    first = second = 1.0
    depth_a = depth_b = 1.0
    if found == "E":
        h = min(depth, 30.0)
        depth_a, depth_b = h / 30.0 * (4.0 - h / 10.0), h / 30.0
    elif found == "F":
        first, second = 0.90, 1.25
    return found, first * share ** (-0.40 * ra * depth_a * power), second * share ** (-0.70 * rb * depth_b * power)


def _formula(v, ctx):
    a, b = v["s_alpha"], v["s_beta"]
    if b >= a:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: s_beta must be below s_alpha.",
            hint="S_α is the plateau of the spectrum on rock and S_β its value at 1 s.",
        )
    category, fa, fb = _amplification(v, ctx, a, b)
    if v["topography"] != "flat" and category not in ("A", "B"):
        ctx.warn("no_topography_factor", "The topography factor applies to site categories A and B only.")
    ft = TOPOGRAPHY[v["topography"]] if category in ("A", "B") else 1.0
    sa, sb = ft * fa * a, ft * fb * b
    tc = sb * 1.0 / sa
    tb = min(max(tc / CHI, 0.05), 0.10)
    td = 2.0 if b <= 1.0 else 1.0 + b
    if tc <= tb or tc >= td:
        raise CalcError("out_of_scope", f"{CALC_ID}: the corner periods T_B = {tb:.3g} s, T_C = {tc:.3g} s, T_D = {td:.3g} s do not rise.", hint="Check S_α and S_β: S_β at 1 s is the smaller one.")  # fmt: skip
    t = v["period"]
    if t <= T_A:
        se = sa / F_A
    elif t < tb:
        se = sa / (tb - T_A) * ((t - T_A) + (tb - t) / F_A)
    elif t <= tc:
        se = sa
    elif t <= td:
        se = sb / t
    else:
        se = td * sb / t**2
    names = "ABCDEF"
    return {
        "spectral_acceleration": se,
        "plateau_acceleration": sa,
        "one_second_acceleration": sb,
        "ground_acceleration": sa / F_A,
        "corner_period_b": tb,
        "corner_period_c": tc,
        "corner_period_d": td,
        "site_factor_alpha": fa,
        "site_factor_beta": fb,
        "topography_factor": ft,
        "site_category_number": float(names.index(category) + 1),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Elastic response spectrum, second generation of Eurocode 8",
        version="1.0.0",
        summary="Horizontal elastic response spectrum of EN 1998-1-1 of the second generation from S_α and S_β, with the new site categories A to F, site factors, topography factor and corner periods.",
        keywords=(
            "EN 1998-1-1 2024",
            "second generation Eurocode 8",
            "S alpha S beta spectrum",
            "new Eurocode 8 site category F",
            "site amplification F alpha F beta",
            "vs,H H800",
            "二代欧标 反应谱",
            "新版欧标8 地震",
            "EN 1998-1-1 场地类别",
        ),
        inputs=(
            Param(
                "s_alpha",
                "Largest spectral acceleration (5 % damping) on site category A for the return period of the limit state.",
                unit="m/s^2",
                symbol="S_α,RP",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=30.0,
            ),
            Param(
                "s_beta",
                "Spectral acceleration at a period of 1 s on site category A for the same return period.",
                unit="m/s^2",
                symbol="S_β,RP",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param("period", "Vibration period.", unit="s", symbol="T", hard_min=0.0),
            Param(
                "site_category",
                "Site category A to F, when the shear wave speed or the depth is not known: the default factors are used.",
                kind="choice",
                choices=tuple(DEFAULTS),
                required=False,
            ),
            Param(
                "shear_wave_speed",
                "Equivalent shear wave speed over the upper 30 m, or down to the bedrock when that is less deep.",
                unit="m/s",
                symbol="v_s,H",
                required=False,
                hard_min=150.0,
                hard_max=800.0,
                range_reason="The table of site categories runs from 150 to 800 m/s.",
            ),
            Param(
                "bedrock_depth",
                "Depth of the ground with a shear wave speed above 800 m/s.",
                unit="m",
                symbol="H_800",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "topography",
                "Ground form higher than 30 m: flat or gentle, slope steeper than 15°, or narrow ridge of 15° to 30° or steeper than 30°; value at the top.",
                kind="choice",
                choices=tuple(TOPOGRAPHY),
                default="flat",
                default_reason="Slopes below 15° or lower than 30 m.",
            ),
        ),
        outputs=(
            Output(
                "spectral_acceleration", "Elastic spectral acceleration at the period, 5 % damping.", "m/s^2", "S_e"
            ),
            Output("plateau_acceleration", "Acceleration of the plateau with site effects.", "m/s^2", "S_α"),
            Output("one_second_acceleration", "Acceleration at 1 s with site effects.", "m/s^2", "S_β"),
            Output("ground_acceleration", "Acceleration at zero period.", "m/s^2", "S_α/F_A"),
            Output("corner_period_b", "Start of the plateau.", "s", "T_B"),
            Output("corner_period_c", "End of the plateau.", "s", "T_C"),
            Output("corner_period_d", "Start of the constant displacement range.", "s", "T_D"),
            Output("site_factor_alpha", "Site factor for short periods.", "1", "F_α"),
            Output("site_factor_beta", "Site factor for a period of 1 s.", "1", "F_β"),
            Output("topography_factor", "Topography factor.", "1", "F_T"),
            Output("site_category_number", "Site category used: 1 is A, 6 is F.", "1", "n_s"),
        ),
        formulas=(
            "S_α = F_T F_α S_α,RP, S_β = F_T F_β S_β,RP",
            "T_A = 0.02 s, T_C = S_β T_β/S_α, T_β = 1 s, T_B = T_C/4 within 0.05 s and 0.10 s",
            "T_D = 2 s for S_β,RP ≤ 1 m/s², else 1 + S_β,RP",
            "T ≤ T_A: S_e = S_α/2.5",
            "T_A < T < T_B: S_e = S_α/(T_B − T_A) [(T − T_A) + (T_B − T)/2.5]",
            "T_B ≤ T ≤ T_C: S_e = S_α; T_C < T ≤ T_D: S_e = S_β T_β/T; T > T_D: S_e = T_D S_β T_β/T²",
            "B, C, D: F_α = (v_s,H/800)^(−0.40 r_α), F_β = (v_s,H/800)^(−0.70 r_β)",
            "r_α = 1 − (S_α,RP/g)/(v_s,H/150), r_β = 1 − (S_β,RP/g)/(v_s,H/150)",
            "E: exponents times (H/30)(4 − H/10) and H/30; F: factors times 0.90 and 1.25",
        ),
        assumptions=(
            "Damping of 5 %.",
            "The recommended values apply; a National Annex can change T_A, F_A, χ and T_D.",
        ),
        limitations=(
            "The method was read from published lecture notes and a paper, not from the standard itself. Check the standard and the National Annex.",
            "The vertical spectrum, other damping, the behaviour factors and sites with a shear wave speed below 150 m/s are not included.",
            "Do not mix these site categories with the ground types A to E of EN 1998-1:2004.",
        ),
        sources=(
            Source(
                title="EN 1998-1-1: design elastic spectra and site effects, lecture notes, Pavia, 5 June 2025",
                publisher="R. Paolucci, Politecnico di Milano, for ReLUIS",
                license_status="method_cited",
                year=2025,
                section="slides 4, 5, 11, 12, 17",
                note="Site categories, site factors with their default values, topography factors, recommended T_A, F_A, χ and T_D.",
            ),
            Source(
                title="Comparison of the elastic response spectra of the current and the new Eurocode 8",
                publisher="Istraživanja i projektovanja za privredu (Journal of Applied Engineering Science)",
                license_status="method_cited",
                section="equation (1) and the corner periods",
                note="The branches of the spectrum and the limits of T_B (www.engineeringscience.rs, article 50730).",
            ),
        ),
        related=("mechanical/L-7003", "mechanical/L-7001", "mechanical/L-8307"),
        formula=_formula,
    )
)
