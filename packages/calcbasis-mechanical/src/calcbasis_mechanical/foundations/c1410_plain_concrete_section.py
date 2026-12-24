"""mechanical/C-1410 — Plain concrete section: bending, axial load and shear."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._codes import INCH, PSI, aci318, en1992, en_mean_tension, root_psi
from ._concrete import CONCRETE, gb50010
from ._concrete import SCOPE_CONCRETE as SCOPE
from ._gb import positive, zero

CALC_ID = "mechanical/C-1410"

SLENDER = (4.0, 6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0, 22.0, 24.0, 26.0, 28.0, 30.0)
STABLE = (0.98, 0.96, 0.91, 0.86, 0.82, 0.77, 0.72, 0.68, 0.63, 0.59, 0.55, 0.51, 0.47, 0.44)
OUTSIDE = "The load lies outside the part of the section that the code allows."


def _stability(ratio):
    """φ of Table D.2.1 of GB/T 50010."""
    if ratio < SLENDER[0]:
        return 1.0
    if ratio > SLENDER[-1] * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the member is too slender (length over depth {ratio:.4g}, above 30).",
            hint="Make the section thicker, or reinforce it.",
        )
    for x1, x2, y1, y2 in zip(SLENDER, SLENDER[1:], STABLE, STABLE[1:], strict=False):
        if ratio <= x2:
            return y1 + (y2 - y1) * (ratio - x1) / (x2 - x1)
    return STABLE[-1]


def _gb(v, ctx, b, h, e):
    grade = f"C{v['concrete_strength']:.0f}"
    if grade not in CONCRETE or abs(v["concrete_strength"] - float(grade[1:])) > 1e-6:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: for gb50010 the strength must be a grade from 20 to 80 in steps of 5.",
            hint="30 MPa stands for C30.",
        )
    fc, ft, _ = CONCRETE[grade]
    fcc, fct = 0.85 * fc, 0.55 * ft
    gamma = (0.7 + 120.0 / min(max(h, 400.0), 1600.0)) * 1.55
    result = {"moment_capacity": gamma * fct * b * h**2 / 6.0, "compression_strength": fcc, "tension_strength": fct}
    if v["shear"] > 0.0:
        ctx.warn(
            "no_shear_rule",
            "Appendix D of GB/T 50010 has no rule for shear. Check the shear by the code for the member, for footings by mechanical/C-4002.",
        )
    if v["axial_load"] == 0.0:
        return result, v["moment"] * 1e6 / result["moment_capacity"]
    if e > 0.45 * h * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the load is {e:.4g} mm off the middle, above 0.9 times half the depth.",
            hint=OUTSIDE,
        )
    length = v["effective_length"] * 1000.0
    phi = _stability(length / (h if e > 0.0 else min(b, h)))
    result["compression_capacity"] = min(phi * fcc * b * (h - 2.0 * e), _stability(length / b) * fcc * b * h)
    result["stability_factor"] = phi
    if e >= 0.225 * h * (1.0 - 1e-9):
        crack = phi * gamma * fct * b * h / (6.0 * e / h - 1.0)
        result["uncracked_capacity"] = crack
        if v["axial_load"] * 1e3 > crack * (1.0 + 1e-9):
            ctx.warn(
                "tension_side_cracks",
                "The tension side may crack. Put in bars of at least 0.05 % of the section there (D.2.1), and do not use the section where cracks are not allowed.",
            )
    return result, v["axial_load"] * 1e3 / result["compression_capacity"]


def _aci(v, ctx, b, h, e):
    if v["cast_against_soil"] == "yes":
        h -= 2.0 * INCH
        if h <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: nothing is left of the section after the 2 in. that ACI takes off.",
                hint="Make the section deeper.",
            )
    if v["concrete_strength"] < 2500.0 * PSI * (1.0 - 1e-6):
        ctx.warn("weak_concrete", "ACI 318-95, 22.2.4, asks for at least 2500 psi (17.2 MPa).")
    fc, phi = v["concrete_strength"], 0.65
    root = root_psi(fc) * PSI
    modulus = b * h**2 / 6.0
    slender = v["effective_length"] * 1000.0 / (32.0 * h)
    if slender >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the member is longer than 32 times its depth.",
            hint="Make the section deeper, or reinforce it.",
        )
    squash = phi * 0.60 * fc * (1.0 - slender**2) * b * h
    bending, shear = phi * 5.0 * root * modulus, phi * 4.0 / 3.0 * root * b * h
    n, m = v["axial_load"] * 1e3, v["moment"] * 1e6
    use = max(
        n / squash + m / (phi * 0.85 * fc * modulus),
        (m / modulus - n / (b * h)) / (phi * 5.0 * root),
        v["shear"] * 1e3 / shear,
    )
    return {
        "compression_capacity": squash,
        "moment_capacity": bending,
        "shear_capacity": shear,
        "compression_strength": phi * 0.60 * fc,
        "tension_strength": phi * 5.0 * root,
    }, use


def _en(v, ctx, b, h, e):
    fck = v["concrete_strength"]
    if not 12.0 * (1 - 1e-9) <= fck <= 90.0 * (1 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: with en1992 the concrete strength must be 12 to 90 MPa.",
            hint="Give the cylinder strength.",
        )
    eta = 1.0 if fck <= 50.0 else 1.0 - (fck - 50.0) / 200.0
    fcd, fctd = 0.8 * fck / 1.5, 0.8 * 0.7 * en_mean_tension(fck) / 1.5
    n = v["axial_load"] * 1e3
    result = {"moment_capacity": fctd * b * h**2 / 6.0, "compression_strength": eta * fcd, "tension_strength": fctd}
    area = b * h
    if n > 0.0:
        area = b * (h - 2.0 * e)
        if area <= 0.0:
            raise CalcError(
                "out_of_scope", f"{CALC_ID}: the load is {e:.4g} mm off the middle, outside the section.", hint=OUTSIDE
            )
        result["compression_capacity"] = eta * fcd * area
        use = n / result["compression_capacity"]
        if e > 0.3 * h:
            ctx.warn(
                "large_cracks",
                "The load is far from the middle. EN 1992-1-1, 12.6.2, asks to limit this so that no wide crack opens.",
            )
    else:
        use = v["moment"] * 1e6 / result["moment_capacity"]
    pressure = n / area
    limit = fcd - 2.0 * math.sqrt(fctd * (fctd + fcd))
    square = fctd**2 + pressure * fctd - (max(pressure - limit, 0.0) / 2.0) ** 2
    result["shear_capacity"] = math.sqrt(max(square, 0.0)) * area / 1.5
    if v["shear"] > 0.0:
        if result["shear_capacity"] <= 0.0:
            raise CalcError(
                "out_of_scope", f"{CALC_ID}: the compression leaves no shear strength.", hint="Make the section larger."
            )
        use = max(use, v["shear"] * 1e3 / result["shear_capacity"])
    if v["effective_length"] > 0.0:
        ctx.warn(
            "buckling_not_checked",
            "The strength for en1992 is that of the section. Check buckling by EN 1992-1-1, 12.6.5.",
        )
    return result, use


RULES = {"gb50010": _gb, "aci318_95": _aci, "en1992": _en}


def _formula(v, ctx):
    n, m = v["axial_load"], v["moment"]
    if n == 0.0 and m == 0.0 and v["shear"] == 0.0:
        raise CalcError(
            "missing_input", f"{CALC_ID}: there is no load on the section.", hint="Give axial_load, moment or shear."
        )
    e = m / n * 1000.0 if n > 0.0 else 0.0
    found, use = RULES[v["code"]](v, ctx, v["width"], v["height"], e)
    scale = {"compression_capacity": 1e-3, "uncracked_capacity": 1e-3, "shear_capacity": 1e-3, "moment_capacity": 1e-6}
    result = {name: value * scale.get(name, 1.0) for name, value in found.items()}
    result["utilization"] = 100.0 * use
    result["eccentricity"] = e
    if use > 1.0 + 1e-9:
        ctx.warn(
            "section_too_weak", "The load is above the strength of the plain section. Make it larger or reinforce it."
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Plain concrete section: bending, axial load and shear",
        version="1.0.0",
        summary="Strength of a rectangular section without reinforcement, to GB/T 50010 Appendix D, ACI 318-95 Chapter 22 or EN 1992-1-1 Section 12.",
        keywords=(
            "concrete block without rebar moment",
            "没有配筋的混凝土块弯矩",
            "plain concrete",
            "unreinforced concrete",
            "mass concrete section",
            "flexure of plain concrete",
            "modulus of rupture",
            "eccentric compression",
            "素混凝土",
            "素混凝土受弯",
            "素混凝土受压承载力",
            "无筋混凝土",
            "截面抵抗矩塑性影响系数",
            "GB 50010 附录D",
            "ACI 318 Chapter 22",
            "EN 1992-1-1 Section 12",
        ),
        inputs=(
            Param(
                "code",
                "Design code: Appendix D of GB/T 50010, Chapter 22 of ACI 318-95, or Section 12 of EN 1992-1-1 with its recommended values.",
                kind="choice",
                choices=("gb50010", "aci318_95", "en1992"),
            ),
            positive("width", "Width of the section.", "mm", "b"),
            positive("height", "Depth of the section in the plane of the moment.", "mm", "h"),
            positive(
                "concrete_strength",
                "Strength of the concrete: grade for GB/T 50010 (30 MPa for C30), cylinder strength for ACI and EN.",
                "MPa",
                "f_ck",
            ),
            zero("axial_load", "Design compression in the middle of the section.", "kN", "N", "bending only"),
            zero("moment", "Design moment.", "kN*m", "M", "load in the middle"),
            zero("shear", "Design shear.", "kN", "V", "no shear"),
            zero("effective_length", "Effective length of a member in compression.", "m", "l_0", "a stocky block"),
            Param(
                "cast_against_soil",
                "Only for ACI: concrete cast against the soil counts with a depth of 2 in. less.",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="the smaller section, on the safe side",
            ),
        ),
        outputs=(
            Output("utilization", "Largest ratio of load to strength.", "percent", "η"),
            Output("moment_capacity", "Design moment that the section carries without axial load.", "kN*m", "M_u"),
            Output(
                "compression_capacity",
                "Design compression at this place of the load; for ACI in the middle.",
                "kN",
                "N_u",
            ),
            Output("shear_capacity", "Design shear strength. GB/T 50010 has no rule.", "kN", "V_u"),
            Output(
                "uncracked_capacity",
                "GB/T 50010: compression up to which the tension side stays uncracked.",
                "kN",
                "N_cr",
            ),
            Output("eccentricity", "Distance of the compression from the middle.", "mm", "e_0"),
            Output("compression_strength", "Design stress in compression.", "MPa", "f_cc"),
            Output("tension_strength", "Design stress in tension.", "MPa", "f_ct"),
            Output("stability_factor", "GB/T 50010: factor for slender members.", "1", "φ"),
        ),
        formulas=(
            "GB: N_u = φ·0.85·f_c·b·(h − 2·e_0), e_0 = M/N ≤ 0.45·h",
            "GB: M_u = γ·0.55·f_t·b·h²/6, γ = 1.55·(0.7 + 120/h), h from 400 to 1600 mm",
            "GB, e_0 ≥ 0.225·h: N_cr = φ·γ·0.55·f_t·b·h/(6·e_0/h − 1)",
            "ACI: M_u = 0.65·5·√f_c'·b·h²/6, V_u = 0.65·4/3·√f_c'·b·h (psi)",
            "ACI: N_u = 0.65·0.60·f_c'·(1 − (l_0/(32·h))²)·b·h",
            "ACI: η = max(N/N_u + M/(0.65·0.85·f_c'·S), (M/S − N/(b·h))/f_ct, V/V_u)",
            "EN: f_cc = 0.8·f_ck/1.5, f_ct = 0.8·f_ctk,0.05/1.5, N_u = f_cc·b·(h − 2·e_0)",
            "EN: V_u = √(f_ct² + σ·f_ct − (σ − σ_lim)²/4)·b·(h − 2·e_0)/1.5, σ_lim = f_cc − 2·√(f_ct·(f_ct + f_cc))",
        ),
        assumptions=(
            "Plane sections; tension is carried only as far as the formulas say.",
            "The axial load acts on the middle line of the width.",
        ),
        limitations=(
            SCOPE,
            "Follows the edition named for each code. GB/T 50010 allows plain concrete in bending only for members on the ground and without live load (D.1.1).",
            "EN: bending without axial load uses the elastic section with the design tensile strength, as 12.3.1 (2) allows. For concrete above C50 the factor η of 3.1.7 lowers the compression strength.",
            "The numbers for ACI are from the public 1995 edition; newer editions use other factors.",
            "Restraint of shrinkage and temperature can crack plain concrete without any load.",
        ),
        sources=(
            gb50010("Appendix D and 7.2.4", "Compression, bending and the plastic factor of the section."),
            aci318("9.3.5, 22.2 to 22.5", "Bending, compression, both together, and shear."),
            en1992("12.3, 12.6.1 and 12.6.3", "Strengths, compression off the middle, and shear."),
        ),
        related=(
            "mechanical/C-4002",
            "mechanical/C-4003",
            "mechanical/C-4004",
            "mechanical/C-1408",
        ),
        formula=_formula,
    )
)
