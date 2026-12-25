"""mechanical/G-2106 — compressive strength of back-to-back double angles, AISC 360 sections E3, E4 and E6."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g2102_aisc_torsional_buckling import flexural_torsional_stress
from .g2104_aisc_built_up_slenderness import modified_slenderness

CALC_ID = "mechanical/G-2106"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, sections B4.1, E1, E3, E4, E6",
    publisher="AISC",
    license_status="method_cited",
    section="Table B4.1a case 3; E1; E3-2, E3-3; E4-3, E4-5 to E4-9 and the user note on tees and double angles; E6.1, E6.2",
    note="P_n = F_cr·A_g; F_cr = 0.658^(F_y/F_e)·F_y if F_y/F_e ≤ 2.25, else 0.877F_e. Singly symmetric "
    "members with y the axis of symmetry: F_e = (F_ey + F_ez)/(2H)·[1 − √(1 − 4F_ey·F_ez·H/(F_ey + "
    "F_ez)²)]; for double angles the C_w term of F_ez is omitted and x_o = 0: F_ez = G·J/(A_g·r̄_o²), "
    "r̄_o² = y_o² + (I_x + I_y)/A_g, H = 1 − y_o²/r̄_o², G = 77200 MPa. Built-up members: (L_c/r)_m "
    "replaces L_c/r for the mode that shears the connectors (E6.1), K_i = 0.50 for angles back-to-back; "
    "a/r_i ≤ 3/4 of the governing slenderness (E6.2). Angle legs are nonslender if b/t ≤ 0.45√(E/F_y). "
    "φ_c = 0.90, Ω_c = 1.67. Method cited; text not reproduced. The 2022 edition writes the nominal "
    "stress as F_n; F_cr is kept here. Checked against the text of AISC 360-22 (June 2019 print with "
    "commentary) on 2026-12-20.",
)

OWN = Source(
    title="CalcBasis note: section properties of two sharp-cornered angles",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="Each angle is two rectangles without root or toe radii: A = t(d + b − t); centroid, I_x, I_y and I_xy by "
    "parallel axes; r_z = √(I_min/A) from the principal axes. The pair: A_g = 2A, I_x = 2I_x1, I_y = 2(I_y1 + "
    "A(x̄ + s/2)²). J = 2(d + b − t)t³/3. The shear centre is on the axis of symmetry at the mid-thickness of the "
    "outstanding legs, so y_o = ȳ − t/2. Handbook values with radii differ slightly.",
)


def _angle(dv, bh, t):
    """Area, centroid (x̄ from the back face, ȳ from the outstanding-leg face), I_x, I_y, I_min of one angle."""
    parts = ((t, dv, t / 2.0, dv / 2.0), (bh - t, t, t + (bh - t) / 2.0, t / 2.0))  # (width, height, xc, yc)
    a = sum(w * h for w, h, _, _ in parts)
    xb = sum(w * h * xc for w, h, xc, _ in parts) / a
    yb = sum(w * h * yc for w, h, _, yc in parts) / a
    ix = sum(w * h**3 / 12.0 + w * h * (yc - yb) ** 2 for w, h, _, yc in parts)
    iy = sum(h * w**3 / 12.0 + w * h * (xc - xb) ** 2 for w, h, xc, _ in parts)
    ixy = sum(w * h * (xc - xb) * (yc - yb) for w, h, xc, yc in parts)
    imin = (ix + iy) / 2.0 - math.sqrt(((ix - iy) / 2.0) ** 2 + ixy**2)
    return a, xb, yb, ix, iy, imin


def _fcr(fy, fe):
    return 0.658 ** (fy / fe) * fy if fy / fe <= 2.25 else 0.877 * fe


def _formula(v, ctx):
    dv, bh, t, s = v["back_leg"], v["outstanding_leg"], v["thickness"], v["gap"]
    fy, e, g = v["yield_strength"], v["elastic_modulus"], v["shear_modulus"]
    if t >= min(dv, bh):
        raise CalcError(
            "invalid_value", "The thickness must be less than both leg lengths.", hint="Check the leg sizes."
        )
    limit = 0.45 * math.sqrt(e / fy)
    if max(dv, bh) / t > limit:
        raise CalcError(
            "out_of_scope",
            f"A leg has b/t = {max(dv, bh) / t:.1f} > 0.45√(E/F_y) = {limit:.1f}: slender element, section E7 applies.",
            hint="Use thicker angles, or check the member by E7.",
        )
    a1, xb, yb, ix1, iy1, imin = _angle(dv, bh, t)
    ag = 2.0 * a1
    ix = 2.0 * ix1
    iy = 2.0 * (iy1 + a1 * (xb + s / 2.0) ** 2)
    rx, ry, rz = math.sqrt(ix / ag), math.sqrt(iy / ag), math.sqrt(imin / a1)
    j = 2.0 * (dv + bh - t) * t**3 / 3.0
    yo = yb - t / 2.0
    ro2 = yo**2 + (ix + iy) / ag
    h = 1.0 - yo**2 / ro2
    lcx, lcy = v["length_x"], v["length_y"]
    sx = lcx / rx
    sy = lcy / ry
    a = v.get("connector_spacing")
    if a is not None:
        comp = a / rz
        sy = modified_slenderness(lcy / ry, comp, v["connectors"], "angles_back_to_back")
        governing = max(sx, sy)
        if comp > 0.75 * governing:
            ctx.warn(
                "connectors_too_far",
                f"a/r_i = {comp:.1f} exceeds 3/4 of the governing slenderness ({0.75 * governing:.1f}) (E6.2).",
            )
    else:
        ctx.warn("connectors_not_checked", "No connector spacing given: (L_c/r)_m taken equal to L_cy/r_y.")
    if max(sx, sy) > 200.0:
        ctx.warn("slender_member", "L_c/r exceeds 200, the limit suggested in the E2 user note.")
    fex = math.pi**2 * e / sx**2
    fey = math.pi**2 * e / sy**2
    fez = g * j / (ag * ro2)
    fe_ft = flexural_torsional_stress(fey, fez, h)
    fcr_x, fcr_ft = _fcr(fy, fex), _fcr(fy, fe_ft)
    fcr = min(fcr_x, fcr_ft)
    pn = fcr * ag / 1000.0
    lrfd = v["design_basis"] == "LRFD"
    avail = 0.90 * pn if lrfd else pn / 1.67
    out = {
        "gross_area": ag,
        "radius_x": rx,
        "radius_y": ry,
        "angle_radius_z": rz,
        "torsion_constant": j,
        "shear_centre_offset": yo,
        "polar_radius": math.sqrt(ro2),
        "flexural_constant": h,
        "slenderness_x": sx,
        "slenderness_y": sy,
        "flexural_stress_x": fex,
        "torsional_stress": fez,
        "flexural_torsional_stress": fe_ft,
        "critical_stress": fcr,
        "governing_mode": 1 if fcr_x <= fcr_ft else 2,
        "nominal_strength": pn,
        "available_strength": avail,
    }
    req = v.get("required_strength")
    if req is not None:
        out["utilization"] = req / avail
        if out["utilization"] > 1.0:
            ctx.warn("strength_exceeded", f"The required strength is {out['utilization']:.2f} times the available.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Double angles back-to-back in compression: flexural and flexural-torsional buckling (AISC 360 E3, E4, E6)",
        version="1.1.0",
        summary=(
            "Available compressive strength of two angles back-to-back by AISC 360-22: section properties of "
            "the pair from the leg sizes and gap, flexural buckling about the axis normal to the symmetry "
            "axis (E3), flexural-torsional buckling about the axis of symmetry with C_w omitted (E4), and "
            "the modified slenderness of built-up members with intermittent connectors (E6). Legs must be "
            "nonslender."
        ),
        keywords=(
            "AISC 360 E4",
            "double angle compression",
            "back-to-back angles",
            "flexural-torsional buckling",
            "built-up member E6",
            "2L strut",
            "美标",
            "双角钢受压",
            "背靠背双角钢",
            "弯扭屈曲",
            "组合构件",
        ),
        inputs=(
            Param(
                "back_leg",
                "Length d of the legs placed back-to-back (along the axis of symmetry).",
                unit="mm",
                symbol="d",
                **_POS,
            ),
            Param("outstanding_leg", "Length b of the outstanding legs.", unit="mm", symbol="b", **_POS),
            Param("thickness", "Angle thickness t.", unit="mm", symbol="t", **_POS),
            Param(
                "gap",
                "Gap s between the backs of the angles (gusset or filler thickness).",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                default=10.0,
                default_reason="A common gusset plate thickness; give the actual gap.",
            ),
            Param("yield_strength", "Specified minimum yield stress F_y.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="AISC 360-22 value for steel.",
                **_POS,
            ),
            Param(
                "shear_modulus",
                "Shear modulus.",
                unit="MPa",
                symbol="G",
                default=77200.0,
                default_reason="AISC 360-22 E4 value for steel.",
                **_POS,
            ),
            Param(
                "length_x",
                "Effective length L_cx for buckling about the x-axis (normal to symmetry).",
                unit="mm",
                symbol="L_cx",
                **_POS,
            ),
            Param(
                "length_y",
                "Effective length L_cy for buckling about the y-axis (axis of symmetry).",
                unit="mm",
                symbol="L_cy",
                **_POS,
            ),
            Param(
                "connector_spacing",
                "Distance a between connectors. Optional.",
                unit="mm",
                symbol="a",
                required=False,
                **_POS,
            ),
            Param(
                "connectors",
                "welded_or_pretensioned: welds or pretensioned bolts. snug_tight_bolts: snug-tight bolts.",
                kind="choice",
                choices=("welded_or_pretensioned", "snug_tight_bolts"),
                default="welded_or_pretensioned",
                default_reason="Welded or pretensioned connectors are the usual detail for struts.",
            ),
            Param(
                "design_basis",
                "LRFD: design strength. ASD: allowable strength.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            Param(
                "required_strength",
                "Required compressive strength. Optional.",
                unit="kN",
                symbol="P_r",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("gross_area", "Gross area A_g of the pair.", "mm**2", "A_g"),
            Output("radius_x", "r_x of the pair.", "mm", "r_x"),
            Output("radius_y", "r_y of the pair (about the axis of symmetry).", "mm", "r_y"),
            Output("angle_radius_z", "Least radius of gyration r_i = r_z of one angle.", "mm", "r_z"),
            Output("torsion_constant", "J of the pair.", "mm**4", "J"),
            Output("shear_centre_offset", "y_o, shear centre to centroid.", "mm", "y_o"),
            Output("polar_radius", "r̄_o.", "mm", "r̄_o"),
            Output("flexural_constant", "H = 1 − y_o²/r̄_o².", "1", "H"),
            Output("slenderness_x", "L_cx/r_x.", "1"),
            Output("slenderness_y", "L_cy/r_y, or (L_c/r)_m with connectors.", "1"),
            Output("flexural_stress_x", "F_ex.", "MPa", "F_ex"),
            Output("torsional_stress", "F_ez = G·J/(A_g·r̄_o²).", "MPa", "F_ez"),
            Output("flexural_torsional_stress", "F_e by (E4-3).", "MPa", "F_e"),
            Output("critical_stress", "Least F_cr of the two modes.", "MPa", "F_cr"),
            Output("governing_mode", "1 = flexural about x (E3), 2 = flexural-torsional (E4).", "1"),
            Output("nominal_strength", "P_n = F_cr·A_g.", "kN", "P_n"),
            Output("available_strength", "φ_c·P_n or P_n/Ω_c.", "kN", "P_c"),
            Output("utilization", "P_r over the available strength.", "1"),
        ),
        formulas=(
            "A_g = 2t(d + b − t); I_y = 2(I_y1 + A(x̄ + s/2)²); J = 2(d + b − t)t³/3",
            "y_o = ȳ − t/2; r̄_o² = y_o² + (I_x + I_y)/A_g; H = 1 − y_o²/r̄_o²",
            "(L_c/r)_m = √((L_cy/r_y)² + (0.50a/r_z)²) if a/r_z > 40 (welded)",
            "F_ex = π²E/(L_cx/r_x)²; F_ey = π²E/(L_c/r)_m²; F_ez = G·J/(A_g·r̄_o²)",
            "F_e = (F_ey + F_ez)/(2H)·[1 − √(1 − 4F_ey·F_ez·H/(F_ey + F_ez)²)]",
            "F_cr = 0.658^(F_y/F_e)·F_y (F_y/F_e ≤ 2.25), else 0.877F_e",
            "P_n = min F_cr·A_g; φ_c = 0.90, Ω_c = 1.67",
        ),
        assumptions=(
            "Angles without root or toe radii; handbook properties with radii differ slightly.",
            "The back-to-back legs lie along the axis of symmetry; the gap is constant.",
        ),
        limitations=(
            "Only nonslender legs (b/t ≤ 0.45√(E/F_y)); slender elements need E7.",
            "Single angles (E5), tees and starred angles are not covered.",
        ),
        sources=(AISC, OWN),
        related=("mechanical/G-2101", "mechanical/G-2102", "mechanical/G-2104"),
        formula=_formula,
    )
)
