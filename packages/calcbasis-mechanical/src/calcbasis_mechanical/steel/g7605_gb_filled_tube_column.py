"""mechanical/G-7605 — resistance of circular and rectangular concrete-filled steel tube columns, JGJ 138-2016."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7605"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
STEEL_MODULUS = 206000.0
ULTIMATE_STRAIN = 0.003
GAMMA_COMPRESSION, GAMMA_TENSION, GAMMA_SHEAR = 0.80, 0.85, 0.85

JGJ_138 = Source(
    title="JGJ 138-2016, Code for design of composite structures (组合结构设计规范)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="4.3.3; 5.1.1 item 3; 7.1.1, 7.1.2, 7.2.2 to 7.2.5, 7.2.7, 7.2.8; 8.1.1 to 8.1.4, 8.2.1 to 8.2.10",
    note=(
        "Circular tubes: confinement index and limit equilibrium strength with separate factors for slenderness "
        "and eccentricity. Rectangular tubes: rectangular concrete stress block with yielded walls. Method cited; "
        "text not reproduced. Read from a public online copy on 2026-12-22."
    ),
)
SOLUTION = Source(
    title="Axial resistance at constant eccentricity from the two equilibrium equations of clause 7.2.3",
    publisher="CalcBasis",
    license_status="own_derivation",
    note=(
        "The compression depth x is found by bisection so that both equations give the same axial force. The web "
        "length in compression x/β_1 is held at h_c, and x at h_c, once the whole section is in compression."
    ),
)


def confinement_strength(area_c: float, fc: float, theta: float, grade: float) -> float:
    """N_0 of (8.2.8-5) and (8.2.8-6), including the factor 0.9."""
    alpha = 2.0 if grade <= 50 else 1.8
    limit = 1.0 / (alpha - 1.0) ** 2
    confined = alpha * theta if theta <= limit else math.sqrt(theta) + theta
    return 0.9 * fc * area_c * (1.0 + confined)


def slenderness_factor(ratio: float) -> float:
    """φ_l of 8.2.2 and 8.2.5 for L_e/D."""
    return 1.0 if ratio <= 4.0 else 1.0 - 0.115 * math.sqrt(ratio - 4.0)


def eccentricity_factor(ratio: float, phi_l: float) -> float:
    """φ_e of 8.2.4 for e_0/r_c."""
    if ratio <= 1.55:
        return 1.0 / (1.0 + 1.85 * ratio)
    return 1.0 / (3.92 - 5.16 * phi_l + phi_l * ratio / 0.3)


def block_factors(grade: float) -> tuple[float, float]:
    """(α_1, β_1) of 5.1.1 item 3."""
    share = max(0.0, grade - 50.0) / 30.0
    return 1.0 - 0.06 * share, 0.8 - 0.1 * share


def rectangular_forces(x: float, b: float, hc: float, t: float, fa: float, fc: float, grade: float):
    """Axial force and moment about the far flange, (7.2.3-1) to (7.2.3-11), in N and N·mm."""
    alpha_1, beta_1 = block_factors(grade)
    bc = b - 2.0 * t
    xi_b = beta_1 / (1.0 + fa / (STEEL_MODULUS * ULTIMATE_STRAIN))
    sigma = fa if x <= xi_b * hc else max(-fa, fa * (x / hc - beta_1) / (xi_b - beta_1))
    c = min(x / beta_1, hc)
    concrete = alpha_1 * fc * bc * x
    force = concrete + fa * b * t + 2.0 * fa * t * c - 2.0 * sigma * t * (hc - c) - sigma * b * t
    web = fa * t * c * (2.0 * hc + t - c) - sigma * t * (hc - c) * (hc + t - c)
    moment = concrete * (hc + 0.5 * t - 0.5 * x) + fa * b * t * (hc + t) + web
    return force, moment


def rectangular_resistance(e: float, b: float, hc: float, t: float, fa: float, fc: float, grade: float):
    """(N, x) that satisfy both equations of 7.2.3 for a load at the distance e from the far flange."""
    force, moment = rectangular_forces(hc, b, hc, t, fa, fc, grade)
    if force * e <= moment:
        return force, hc
    low, high = 0.0, hc
    for _ in range(200):
        x = 0.5 * (low + high)
        force, moment = rectangular_forces(x, b, hc, t, fa, fc, grade)
        if force * e < moment:
            low = x
        else:
            high = x
    return force, x


def _need(v, names, reason):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {reason} needs {', '.join(missing)}. No result is returned.",
            hint=f"Enter {' and '.join(missing)}.",
        )


def _wall_limit(ratio, limit, label):
    if ratio > limit * (1.0 + 1e-12):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: {label} = {ratio:.1f} is above the limit {limit:.1f}. No result is returned.",
            hint="Use a thicker wall; the resistance assumes that the wall does not buckle locally.",
        )


def _circular(v, ctx, out, seismic):
    _need(v, ("diameter", "length", "effective_length_factor"), "a circular column")
    d, t, fa, fc, grade = v["diameter"], v["wall_thickness"], v["steel_strength"], v["concrete_strength"], v["grade"]
    if 2.0 * t >= d:
        raise CalcError("invalid_value", "The wall is too thick for the diameter.", hint="Check wall_thickness.")
    _wall_limit(d / t, 135.0 * 235.0 / v["steel_yield"], "D/t")
    rc = d / 2.0 - t
    ac = math.pi * rc**2
    aa = math.pi * d**2 / 4.0 - ac
    theta = fa * aa / (fc * ac)
    n0 = confinement_strength(ac, fc, theta, grade)
    n, m = v["axial_force"] * 1.0e3, v["moment"] * 1.0e6
    out.update({"steel_area": aa, "concrete_area": ac, "confinement_index": theta, "short_column_strength": n0 / 1.0e3})
    if not 0.5 <= theta <= 2.5:
        ctx.warn("confinement_outside_range", f"The confinement index {theta:.2f} is outside 0.5 to 2.5.")
    if d < 400.0 or t < 8.0:
        ctx.warn("small_section", "Diameters under 400 mm and walls under 8 mm are below the recommended sizes.")
    gamma_c = GAMMA_COMPRESSION if seismic else 1.0
    gamma_t = GAMMA_TENSION if seismic else 1.0
    m_u = 0.3 * rc * n0
    out["bending_resistance"] = m_u / gamma_c / 1.0e6
    if n < 0.0:
        n_ut = fa * aa
        out["axial_resistance"] = 1.0 / (1.0 / n_ut + m / -n / m_u) / gamma_t / 1.0e3
        out["axial_utilization"] = -v["axial_force"] / out["axial_resistance"]
    elif n == 0.0:
        out["axial_utilization"] = m / 1.0e6 / out["bending_resistance"]
    else:
        ratio = m / n / rc
        beta = v["end_moment_ratio"]
        if m == 0.0:
            k = 1.0
        elif v["frame"] == "sway":
            k = 1.0 - 0.625 * ratio if ratio <= 0.8 else 0.5
        else:
            k = 0.5 + 0.3 * beta + 0.2 * beta**2
        length = v["effective_length_factor"] * v["length"] * 1.0e3 / d
        if length > (50.0 if grade <= 50 else 20.0):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: μ·L/D = {length:.1f} is beyond the tests behind the slenderness factor (50 up to "
                "C50, 20 above). No result is returned.",
                hint="Use a larger diameter or brace the column.",
            )
        if length > 20.0:
            ctx.warn("slender_column", f"μ·L/D = {length:.1f} is above the recommended 20.")
        phi_0, phi_l = slenderness_factor(length), slenderness_factor(k * length)
        phi_e = eccentricity_factor(ratio, phi_l)
        product = min(phi_l * phi_e, phi_0)
        out.update(
            {
                "equivalent_length_factor": k,
                "slenderness_factor": phi_l,
                "axial_slenderness_factor": phi_0,
                "eccentricity_factor": phi_e,
                "axial_resistance": product * n0 / gamma_c / 1.0e3,
            }
        )
        out["axial_utilization"] = v["axial_force"] / out["axial_resistance"]
    shear = v["shear"]
    if shear is not None and shear > 0.0:
        if n < 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the shear rule for circular columns is for columns in compression. No result is returned.",
                hint="Leave shear out for a circular column in tension.",
            )
        if m == 0.0:
            _shear_needs_moment()
        span = m / (shear * 1.0e3)
        if span >= 2.0 * d:
            ctx.warn(
                "shear_not_governing", f"The shear span M/V = {span:.0f} mm is at least 2·D: no shear check needed."
            )
        else:
            first = 0.8 if seismic else 1.0
            v_u = (0.2 * fc * ac * (first + 3.0 * theta) + 0.1 * n) * (1.0 - 0.45 * math.sqrt(span / d))
            out["shear_resistance"] = v_u / (GAMMA_SHEAR if seismic else 1.0) / 1.0e3
            out["shear_utilization"] = shear / out["shear_resistance"]


def _shear_needs_moment():
    raise CalcError(
        "invalid_value",
        f"{CALC_ID}: the shear check needs the end moment that goes with the shear. No result is returned.",
        hint="Enter moment, the larger end moment, with shear.",
    )


def _rectangular(v, ctx, out, seismic):
    _need(v, ("width", "height"), "a rectangular column")
    b, h, t = v["width"], v["height"], v["wall_thickness"]
    fa, fc, grade = v["steel_strength"], v["concrete_strength"], v["grade"]
    if 2.0 * t >= min(b, h):
        raise CalcError("invalid_value", "The wall is too thick for the section.", hint="Check wall_thickness.")
    limit = 60.0 * math.sqrt(235.0 / v["steel_yield"])
    _wall_limit(b / t, limit, "b/t")
    _wall_limit(h / t, limit, "h/t")
    bc, hc = b - 2.0 * t, h - 2.0 * t
    aa, ac = 2.0 * t * (b + hc), bc * hc
    n, m = v["axial_force"] * 1.0e3, v["moment"] * 1.0e6
    out.update({"steel_area": aa, "concrete_area": ac})
    if min(b, h) < 400.0 or t < 8.0 or max(b, h) / min(b, h) > 2.0:
        ctx.warn("small_section", "The sides should be at least 400 mm, the wall 8 mm and h/b not more than 2.")
    if max(b, h) >= 1000.0:
        ctx.warn("wall_stiffeners", "Sides of 1000 mm or more need vertical stiffeners inside the tube.")
    if n > 0.0:
        _need(v, ("stability_factor",), "a rectangular column in compression")
        gamma = GAMMA_COMPRESSION if seismic else 1.0
        axial = 0.9 * v["stability_factor"] * (block_factors(grade)[0] * fc * ac + fa * aa) / gamma
        out["pure_axial_resistance"] = axial / 1.0e3
        resistance = axial
        if m > 0.0:
            e_i = m / n + max(20.0, h / 30.0)
            force, x = rectangular_resistance(e_i + (h - t) / 2.0, b, hc, t, fa, fc, grade)
            out["eccentric_resistance"] = force / gamma / 1.0e3
            out["compression_depth"] = x
            resistance = min(axial, force / gamma)
        out["axial_resistance"] = resistance / 1.0e3
        out["axial_utilization"] = n / resistance
    elif n < 0.0 and m == 0.0:
        out["axial_resistance"] = fa * aa / (GAMMA_TENSION if seismic else 1.0) / 1.0e3
        out["axial_utilization"] = -n / 1.0e3 / out["axial_resistance"]
    else:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} covers rectangular columns in compression, with or without a moment, and in pure tension. "
            "No result is returned.",
            hint="Bending without compression and tension with a moment are not covered for rectangular tubes.",
        )
    shear = v["shear"]
    if shear is not None and shear > 0.0:
        _need(v, ("concrete_tensile_strength",), "the shear check of a rectangular column")
        if m == 0.0:
            _shear_needs_moment()
        ratio = min(3.0, max(1.0, m / (shear * 1.0e3 * h)))
        steel = 1.16 / ratio * fa * t * h
        concrete = (1.05 if seismic else 1.75) / (ratio + 1.0) * v["concrete_tensile_strength"] * ac
        v_u = steel + concrete + (0.056 if seismic else 0.07) * min(n, 0.3 * fc * ac)
        out["shear_span_ratio"] = ratio
        out["shear_resistance"] = v_u / (GAMMA_SHEAR if seismic else 1.0) / 1.0e3
        out["shear_utilization"] = shear / out["shear_resistance"]


def _formula(v, ctx):
    if v["steel_strength"] > v["steel_yield"]:
        raise CalcError(
            "invalid_value",
            "The design strength of the steel is above its yield strength.",
            hint="f_a is the yield strength divided by the partial factor.",
        )
    if v["axial_force"] == 0.0 and v["moment"] == 0.0:
        raise CalcError("invalid_value", "There is no load on the column.", hint="Enter axial_force or moment.")
    out: dict[str, float] = {}
    (_circular if v["section"] == "circular" else _rectangular)(v, ctx, out, v["situation"] == "seismic")
    out["utilization"] = max(out["axial_utilization"], out.get("shear_utilization", 0.0))
    if out["utilization"] > 1.0:
        ctx.warn("resistance_exceeded", f"The column is overloaded: utilization {out['utilization']:.2f}.")
    return out


def _opt(name, description, unit, symbol, **extra):
    return Param(name, description, unit=unit, symbol=symbol, required=False, **_POS, **extra)


register(
    Calculation(
        id=CALC_ID,
        name="Concrete-filled steel tube column resistance (JGJ 138)",
        version="1.0.0",
        summary=(
            "Resistance of a circular or rectangular steel tube column filled with concrete by the Chinese code for "
            "composite structures JGJ 138-2016: axial compression with slenderness, compression with bending, tension "
            "and shear, for persistent and seismic design situations. Circular tubes use the confinement index; "
            "rectangular tubes use a concrete stress block with yielded walls."
        ),
        keywords=(
            "concrete filled tube column",
            "concrete filled steel tube",
            "CFST column",
            "JGJ 138",
            "GB 50936",
            "confinement index",
            "composite column China",
            "钢管混凝土柱",
            "圆形钢管混凝土",
            "矩形钢管混凝土",
            "方钢管混凝土柱",
            "套箍指标",
            "组合结构设计规范",
            "钢管混凝土承载力",
        ),
        inputs=(
            Param("section", "Shape of the tube.", kind="choice", choices=("circular", "rectangular")),
            _opt("diameter", "Outside diameter of a circular tube.", "mm", "D"),
            _opt("width", "Outside width of a rectangular tube, across the plane of bending.", "mm", "b"),
            _opt("height", "Outside height of a rectangular tube, in the plane of bending.", "mm", "h"),
            Param("wall_thickness", "Wall thickness of the tube.", unit="mm", symbol="t", **_POS),
            Param("steel_strength", "Design strength of the tube.", unit="MPa", symbol="f_a", **_POS),
            Param("steel_yield", "Characteristic (yield) strength of the tube.", unit="MPa", symbol="f_ak", **_POS),
            Param(
                "concrete_strength", "Design compressive strength of the concrete.", unit="MPa", symbol="f_c", **_POS
            ),
            Param(
                "grade",
                "Concrete grade as a number: 40 for C40.",
                unit="1",
                symbol="C",
                hard_min=30.0,
                hard_max=80.0,
            ),
            Param(
                "axial_force",
                "Design axial force that goes with the moment; compression is positive, tension negative.",
                unit="kN",
                symbol="N",
            ),
            Param(
                "moment",
                "Larger design end moment. For rectangular tubes it must include second-order effects.",
                unit="kN*m",
                symbol="M",
                hard_min=0.0,
                default=0.0,
                default_reason="Axial load only.",
            ),
            Param(
                "situation",
                "Design situation: persistent or transient, or seismic.",
                kind="choice",
                choices=("persistent", "seismic"),
                default="persistent",
                default_reason="No earthquake combination.",
            ),
            _opt("length", "Length of a circular column.", "m", "L"),
            _opt("effective_length_factor", "Effective length factor of a circular column.", "1", "μ"),
            Param(
                "frame",
                "Circular columns: braced (no sidesway) or sway frame.",
                kind="choice",
                choices=("braced", "sway"),
                default="braced",
                default_reason="Column of a frame without sidesway.",
            ),
            Param(
                "end_moment_ratio",
                "Circular columns in braced frames: smaller over larger end moment, positive for single curvature and "
                "negative for double curvature.",
                unit="1",
                symbol="β",
                hard_min=-1.0,
                hard_max=1.0,
                default=1.0,
                default_reason="Equal end moments in single curvature, the most severe case.",
            ),
            Param(
                "stability_factor",
                "Rectangular columns in compression: stability factor φ from table 6.2.1 of the code, for the more "
                "slender axis.",
                unit="1",
                symbol="φ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "shear", "Design shear force, for a shear check.", unit="kN", symbol="V", required=False, hard_min=0.0
            ),
            _opt(
                "concrete_tensile_strength",
                "Design tensile strength of the concrete, for shear of rectangular tubes.",
                "MPa",
                "f_t",
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization of the checks made.", "1", "η"),
            Output("axial_resistance", "Axial resistance at the eccentricity M/N.", "kN", "N_u"),
            Output("axial_utilization", "Axial force over axial resistance, or M/M_u without axial force.", "1", "η_N"),
            Output("bending_resistance", "Bending resistance of a circular tube without axial force.", "kN*m", "M_u"),
            Output("shear_resistance", "Shear resistance.", "kN", "V_u"),
            Output("shear_utilization", "Shear force over shear resistance.", "1", "η_V"),
            Output("confinement_index", "Confinement index of a circular tube.", "1", "θ"),
            Output("steel_area", "Area of the tube.", "mm**2", "A_a", intermediate=True),
            Output("concrete_area", "Area of the concrete core.", "mm**2", "A_c", intermediate=True),
            Output(
                "short_column_strength", "Axial strength of the short circular column.", "kN", "N_0", intermediate=True
            ),
            Output("equivalent_length_factor", "Factor for the moment gradient.", "1", "k", intermediate=True),
            Output("slenderness_factor", "Slenderness factor with the moment gradient.", "1", "φ_l", intermediate=True),
            Output(
                "axial_slenderness_factor", "Slenderness factor for pure compression.", "1", "φ_0", intermediate=True
            ),
            Output("eccentricity_factor", "Eccentricity factor.", "1", "φ_e", intermediate=True),
            Output("pure_axial_resistance", "Rectangular tube under pure compression.", "kN", "N_c", intermediate=True),
            Output(
                "eccentric_resistance", "Rectangular tube under eccentric compression.", "kN", "N_e", intermediate=True
            ),
            Output("compression_depth", "Depth of the concrete stress block.", "mm", "x", intermediate=True),
            Output("shear_span_ratio", "Shear span ratio of a rectangular column.", "1", "λ", intermediate=True),
        ),
        formulas=(
            "θ = f_a·A_a/(f_c·A_c)",
            "N_0 = 0.9·f_c·A_c·(1 + α·θ) for θ ≤ 1/(α − 1)²",
            "N_0 = 0.9·f_c·A_c·(1 + √θ + θ) above it",
            "N_u = φ_l·φ_e·N_0, φ_l·φ_e ≤ φ_0",
            "φ_l = 1 − 0.115·√(μ·k·L/D − 4)",
            "φ_e = 1/(1 + 1.85·e_0/r_c) for e_0/r_c ≤ 1.55",
            "Rectangular: N_c = 0.9·φ·(α_1·f_c·A_c + f_a·A_a)",
        ),
        assumptions=(
            "The concrete fills the tube and both act together.",
            "In the seismic situation the resistances are divided by 0.80 for compression and bending and by 0.85 for "
            "tension and shear; the lower value the code allows at small axial force ratios is not used.",
            "The forces already include the importance factor and, in the seismic situation, the capacity design factors.",
            "Rectangular columns get the additional eccentricity of 20 mm or h/30, whichever is larger.",
        ),
        limitations=(
            "Bending about two axes, long-term load effects, column bases and beam joints are not covered.",
            "Rectangular tubes with bending and no compression, or with tension and a moment, are refused.",
            "The axial force ratio limit for earthquake design is not checked.",
            "Walls thinner than the local buckling limits of the code are refused.",
        ),
        sources=(JGJ_138, SOLUTION),
        related=("mechanical/G-7601", "mechanical/G-2503", "mechanical/G-7606"),
        formula=_formula,
    )
)
