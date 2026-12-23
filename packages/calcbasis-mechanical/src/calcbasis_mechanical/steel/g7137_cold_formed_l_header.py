"""mechanical/G-7137 — L-header of cold-formed steel angles over a wall opening, AISI S240-20 B3.3.3 to B3.3.5."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import available, basis_param, s240

CALC_ID = "mechanical/G-7137"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
LIMITS = {"double": (254.0, 1.829, 4.88), "single": (203.2, 1.448, 1.2192)}  # leg mm, thickness mm, span m


def uplift_factor(ratio):
    """R of Eq. B3.3.3.1.2-2 for the leg over the thickness."""
    return min(0.25, max(0.20, 0.25 - 0.0025 * (ratio - 150.0)))


def _formula(v, ctx):
    double, basis = v["angles"] == "double", v["design_basis"]
    leg, t, span = v["leg"], v["thickness"], v["span"]
    leg_max, t_max, span_max = LIMITS[v["angles"]]
    if leg > leg_max * 1.0005 or t > t_max * 1.0005 or span > span_max * 1.0005:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a {v['angles']} L-header is limited to a leg of {leg_max:.0f} mm, {t_max:.3f} mm thickness and a "
            f"span of {span_max:.2f} m. No result is returned.",
            hint="Take a box or back-to-back header, mechanical/G-7136 or mechanical/G-7111.",
        )
    plain = v["section_modulus"] * v["yield_strength"] / 1e3
    slender = span * 1e3 / leg
    if double:
        deep = leg > 203.2 * 1.0005
        gravity = plain * (0.9 if deep and slender < 10.0 else 1.0)
        factors = (0.70, 2.25, 0.65) if deep else (0.90, 1.67, 0.85)
        r = uplift_factor(leg / t)
        uplift = r * gravity
        if v["inverted_header"] == "yes":
            gravity_n = uplift_n = gravity + uplift
            up = (0.80, 2.0, 0.75)
            factors = (min(factors[0], up[0]), max(factors[1], up[1]), min(factors[2], up[2]))
            gravity_a = uplift_a = available(gravity_n, basis, factors)
        else:
            gravity_n, uplift_n = gravity, uplift
            gravity_a = available(gravity, basis, factors)
            uplift_a = available(uplift, basis, (0.80, 2.0, 0.75))
    else:
        r = None
        gravity_n = plain * (1.0 if leg <= 152.4 * 1.0005 else 0.9)
        gravity_a = available(gravity_n, basis, (0.90, 1.67, 0.85))
        uplift_n = uplift_a = None
    out = {
        "gravity_moment_strength": gravity_a,
        "gravity_line_load": 8.0 * gravity_a / span**2,
        "nominal_gravity_moment": gravity_n,
        "section_moment": plain,
        "span_ratio": slender,
    }
    ratios = []
    if uplift_a is not None:
        out |= {
            "uplift_moment_strength": uplift_a,
            "uplift_line_load": 8.0 * uplift_a / span**2,
            "nominal_uplift_moment": uplift_n,
            "uplift_factor": r,
        }
    if v["gravity_moment"] is not None:
        ratios.append(v["gravity_moment"] / gravity_a)
    if v["uplift_moment"]:
        if uplift_a is None:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the standard gives no uplift strength for a single L-header. No result is returned.",
                hint="Take a double L-header, or a box header.",
            )
        ratios.append(v["uplift_moment"] / uplift_a)
    if ratios:
        out["utilisation"] = max(ratios)
    if slender < 3.0:
        ctx.warn("short_header", "The span is less than three times the leg. Check shear as well.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="L-header of cold-formed steel angles: moment strength (AISI S240)",
        version="1.0.0",
        summary=(
            "Moment strength under gravity load and uplift of a single or double L-header over a door or window, with or "
            "without inverted angles below, and the uniform load it carries."
        ),
        keywords=(
            "L-header cold-formed steel",
            "double L-header steel stud wall opening",
            "single L-header light gauge angle lintel",
            "inverted L-header uplift AISI S240",
            "轻钢龙骨 L形过梁",
            "冷弯薄壁型钢 角形过梁 门窗洞口",
            "AISI S240 双L过梁 上吸",
        ),
        inputs=(
            basis_param(),
            Param("angles", "One angle or two angles over the opening.", kind="choice", choices=("double", "single")),
            Param(
                "inverted_header",
                "Yes when the same angles are also placed inverted at the bottom of the header.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="The plain L-header.",
            ),
            Param("leg", "Vertical leg of the angle.", unit="mm", symbol="L_h", **_POS),
            Param("flange", "Top flange of the angle.", unit="mm", symbol="b", hard_min=38.1),
            Param("thickness", "Design thickness of the angle.", unit="mm", symbol="t", hard_min=0.838),
            Param("span", "Span of the header.", unit="m", symbol="L", **_POS),
            Param("yield_strength", "Yield stress.", unit="MPa", symbol="F_y", hard_min=227.0, hard_max=345.0),
            Param(
                "section_modulus",
                "Effective section modulus for the top flange at the yield stress, all angles of the L-header together "
                "(without the inverted ones).",
                unit="cm^3",
                symbol="S_xc",
                **_POS,
            ),
            Param(
                "gravity_moment", "Moment from gravity load.", unit="kN*m", symbol="M_g", required=False, hard_min=0.0
            ),
            Param("uplift_moment", "Moment from uplift.", unit="kN*m", symbol="M_u", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("gravity_moment_strength", "Available moment under gravity load.", "kN*m", "M_ag"),
            Output("uplift_moment_strength", "Available moment under uplift.", "kN*m", "M_au"),
            Output("gravity_line_load", "Uniform gravity load on a simple span.", "kN/m", "q_g"),
            Output("uplift_line_load", "Uniform uplift on a simple span.", "kN/m", "q_u"),
            Output("utilisation", "Greatest moment over its strength.", "1", "U"),
            Output("nominal_gravity_moment", "Nominal gravity moment.", "kN*m", "M_ng", intermediate=True),
            Output("nominal_uplift_moment", "Nominal uplift moment.", "kN*m", "M_nu", intermediate=True),
            Output("section_moment", "Moment of the effective section.", "kN*m", "M_no", intermediate=True),
            Output("uplift_factor", "Uplift factor.", "1", "R", intermediate=True),
            Output("span_ratio", "Span over leg.", "1", "L/L_h", intermediate=True),
        ),
        formulas=(
            "M_no = S_xc·F_y",
            "Double: M_ng = M_no; 0.9·M_no for L_h > 203 mm and L/L_h < 10",
            "Double: M_nu = R·M_ng, R = 0.25 − 0.0025·(L_h/t − 150), 0.20 ≤ R ≤ 0.25",
            "Single: M_ng = M_no for L_h ≤ 152 mm, else 0.9·M_no",
            "Gravity: φ = 0.90, 0.85 (LSD), Ω = 1.67; double with L_h > 203 mm: 0.70, 0.65, 2.25",
            "Uplift: φ = 0.80, 0.75 (LSD), Ω = 2.0",
            "Double with inverted angles: M_n = M_ng + M_nu for both directions",
            "q = 8·M_a/L²",
        ),
        assumptions=(
            "The section modulus is that of the effective section with the top flange at F_y.",
            "With inverted double angles the standard gives only the sum of the nominal moments. This calculation applies the "
            "more severe of the gravity and uplift factors to that sum.",
            "Shear and web crippling need no check when the header is built after the standard.",
        ),
        limitations=(
            "Top flange at least 38.1 mm, base steel at least 0.838 mm, F_y 230 to 345 MPa (33 to 50 ksi).",
            "Double: leg up to 254 mm, t up to 1.829 mm, span up to 4.88 m. Single: 203 mm, 1.448 mm, 1.22 m.",
            "A cripple stud stands at every load point with at least 38.1 mm bearing, and the wall is at least 88.9 mm wide.",
            "The deflection of an L-header has no calculation method in the standard.",
        ),
        sources=(s240("B3.3.3, B3.3.4, B3.3.5 and commentary"),),
        related=("mechanical/G-7136", "mechanical/G-7114", "mechanical/G-7117"),
        formula=_formula,
    )
)
