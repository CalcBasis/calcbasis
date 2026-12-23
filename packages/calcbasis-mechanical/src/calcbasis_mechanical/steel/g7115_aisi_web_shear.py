"""mechanical/G-7115 — shear strength of cold-formed webs and shear with bending, AISI S100-16 G2, G3 and H2."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import E_STEEL, available, basis_param, s100

CALC_ID = "mechanical/G-7115"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
SHEAR = (0.95, 1.60, 0.80)
BENDING = (0.90, 1.67, 0.90)
POISSON = 0.3


def buckling_coefficient(aspect: float | None) -> float:
    """k_v of G2.3 for a/h of the panel between stiffeners, or None without stiffeners."""
    if aspect is None:
        return 5.34
    return 4.0 + 5.34 / aspect**2 if aspect <= 1.0 else 5.34 + 4.0 / aspect**2


def nominal_shear(vy: float, vcr: float, tension_field: bool) -> float:
    """V_n of G2.1, or of G2.2 for webs with conforming stiffeners at a/h ≤ 2."""
    lam = math.sqrt(vy / vcr)
    if tension_field:
        ratio = (vcr / vy) ** 0.4
        return vy if lam <= 0.776 else (1.0 - 0.15 * ratio) * ratio * vy
    if lam <= 0.815:
        return vy
    return 0.815 * math.sqrt(vcr * vy) if lam <= 1.227 else vcr


def _refuse(text, hint):
    return CalcError("out_of_scope", f"{CALC_ID}: {text} No result is returned.", hint=hint)


def _hole_factor(v, h, t):
    """q_s of G3 for a hole at mid-depth of the web of a C-section."""
    dh = v["hole_depth"]
    if v["stiffener_spacing"] is not None:
        raise _refuse("a web with both holes and stiffeners is not covered here.", "Leave one of them out.")
    if h / t > 200.0 or dh / h > 0.7:
        raise _refuse(
            f"h/t = {h / t:.0f} and d_h/h = {dh / h:.2f}, but section G3 ends at 200 and 0.7.", "Use a smaller hole."
        )
    circular = v["hole_shape"] == "circular"
    largest = 152.0 if circular else 63.5
    if dh > largest:
        raise _refuse(
            f"section G3 allows a {v['hole_shape']} hole up to {largest:g} mm deep.", "Use a smaller hole or tests."
        )
    if dh <= 14.3:
        return 1.0
    c = h / 2.0 - dh / (2.83 if circular else 2.0)
    if c / t >= 54.0:
        return 1.0
    if c / t < 5.0:
        raise _refuse(f"c/t = {c / t:.1f} beside the hole is below 5.", "Use a smaller hole.")
    return c / (54.0 * t)


def _formula(v, ctx):
    h, t, fy = v["web_height"], v["thickness"], v["yield_strength"]
    slenderness = h / t
    a = v["stiffener_spacing"]
    aspect = None if a is None else a / h
    if slenderness > 300.0:
        raise _refuse(f"h/t = {slenderness:.0f} is above 300, the largest value of table B4.1-1.", "Use a thicker web.")
    if aspect is None and slenderness >= 200.0:
        ctx.warn(
            "slender_web",
            f"h/t = {slenderness:.0f}. The effective width method needs h/t below 200 without stiffeners, and concentrated "
            "loads need stiffeners above 200.",
        )
    out = {}
    if aspect is not None:
        largest = min((260.0 / slenderness) ** 2, 3.0)
        if aspect > largest:
            raise _refuse(
                f"a/h = {aspect:.2f} is above {largest:.2f}, the limit of G4.1 for stiffeners.",
                "Put the stiffeners closer together, or leave stiffener_spacing out.",
            )
        out["least_stiffener_inertia"] = max(5.0 * h * t**3 * (1.0 / aspect - 0.7 * aspect), (h / 50.0) ** 4) / 1e4
    webs, basis = v["web_count"], v["design_basis"]
    area = h * t
    kv = buckling_coefficient(aspect)
    fcr = math.pi**2 * E_STEEL * kv / (12.0 * (1.0 - POISSON**2) * slenderness**2)
    vy, vcr = 0.6 * area * fy, area * fcr
    q = 1.0 if v["hole_depth"] is None else _hole_factor(v, h, t)
    nominal = q * nominal_shear(vy, vcr, aspect is not None and aspect <= 2.0) * webs
    va = available(nominal, basis, SHEAR)
    out |= {
        "nominal_shear": nominal / 1e3,
        "available_shear": va / 1e3,
        "yield_shear": vy * webs / 1e3,
        "buckling_shear": vcr * webs / 1e3,
        "shear_slenderness": math.sqrt(vy / vcr),
        "buckling_coefficient": kv,
        "hole_factor": q,
    }
    force, moment = v["shear_force"], v["bending_moment"]
    if (moment > 0.0) != (v["nominal_moment"] is not None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: bending_moment and nominal_moment are needed together. No result is returned.",
            hint="M_no is the nominal moment strength for local buckling at yield, by section F3.",
        )
    use = force * 1e3 / va
    out["shear_utilisation"] = use
    if moment > 0.0:
        ratio = moment / available(v["nominal_moment"], basis, BENDING)
        out["bending_utilisation"] = ratio
        if aspect is None:
            out["combined_utilisation"] = math.hypot(ratio, use)
        elif ratio > 0.5 and use > 0.7:
            out["combined_utilisation"] = (0.6 * ratio + use) / 1.3
        use = max(use, ratio, out.get("combined_utilisation", 0.0))
    out["utilisation"] = use
    if use > 1.0 and not math.isclose(use, 1.0, rel_tol=1e-9):
        ctx.warn("strength_exceeded", f"The largest utilisation is {use:.2f}. The web is not strong enough.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shear strength of a cold-formed steel web, with bending (AISI S100)",
        version="1.0.0",
        summary=(
            "Shear strength of the flat web of a cold-formed steel beam by AISI S100-16, with or without transverse "
            "stiffeners or a web hole, and the interaction with bending."
        ),
        keywords=(
            "AISI S100 shear strength web",
            "cold-formed steel shear strength",
            "C-section web shear with hole",
            "stud web punchout shear",
            "combined bending and shear AISI",
            "shear buckling coefficient kv 5.34",
            "美标冷弯型钢 腹板抗剪",
            "冷弯薄壁 弯剪相互作用 AISI",
            "腹板开孔 抗剪 AISI S100",
        ),
        inputs=(
            basis_param(),
            Param("web_height", "Flat depth of the web, along its plane.", unit="mm", symbol="h", **_POS),
            Param("thickness", "Design thickness without coating.", unit="mm", symbol="t", **_POS),
            Param("yield_strength", "Design yield strength.", unit="MPa", symbol="F_y", hard_min=150.0, hard_max=655.0),
            Param(
                "web_count",
                "Number of webs that share the shear.",
                symbol="n",
                default=1.0,
                default_reason="One web, as in a C- or Z-section.",
                whole=True,
                hard_min=1.0,
            ),
            Param(
                "stiffener_spacing",
                "Clear distance between transverse stiffeners that meet section G4.1. Leave out without stiffeners.",
                unit="mm",
                symbol="a",
                required=False,
                **_POS,
            ),
            Param(
                "hole_depth",
                "Depth of a hole at mid-depth of the web of a C-section.",
                unit="mm",
                symbol="d_h",
                required=False,
                **_POS,
            ),
            Param(
                "hole_shape",
                "Shape of the hole.",
                kind="choice",
                choices=("circular", "noncircular"),
                default="noncircular",
                default_reason="The standard punchout of studs, and the lower strength.",
            ),
            Param(
                "shear_force",
                "Required shear strength.",
                unit="kN",
                symbol="V",
                default=0.0,
                default_reason="Only the strength is asked for.",
                hard_min=0.0,
            ),
            Param(
                "bending_moment",
                "Required moment at the same section, without its sign.",
                unit="kN*m",
                symbol="M",
                default=0.0,
                default_reason="No bending.",
                hard_min=0.0,
            ),
            Param(
                "nominal_moment",
                "Nominal moment strength for local buckling at yield, by section F3. Needed with a moment.",
                unit="kN*m",
                symbol="M_no",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("available_shear", "Available shear strength.", "kN", "V_a"),
            Output("nominal_shear", "Nominal shear strength.", "kN", "V_n"),
            Output("utilisation", "Largest utilisation.", "1", "U"),
            Output("shear_utilisation", "Shear over the available strength.", "1", "U_v"),
            Output("bending_utilisation", "Moment over the available moment.", "1", "U_m"),
            Output("combined_utilisation", "Interaction of shear and bending.", "1", "U_c"),
            Output("yield_shear", "Shear force at yield.", "kN", "V_y"),
            Output("buckling_shear", "Elastic shear buckling force.", "kN", "V_cr"),
            Output("least_stiffener_inertia", "Least second moment of area of a stiffener.", "cm^4", "I_smin"),
            Output("hole_factor", "Reduction for the hole.", "1", "q_s"),
            Output("buckling_coefficient", "Shear buckling coefficient.", "1", "k_v", intermediate=True),
            Output("shear_slenderness", "Slenderness of the web in shear.", "1", "λ_v", intermediate=True),
        ),
        formulas=(
            "V_y = 0.6·h·t·F_y",
            "V_cr = h·t·π²·E·k_v/[12·(1 − μ²)·(h/t)²]",
            "k_v = 5.34 (no stiffeners); 4.00 + 5.34/(a/h)² for a/h ≤ 1; 5.34 + 4.00/(a/h)² above",
            "V_n = V_y for λ_v ≤ 0.815; 0.815·√(V_cr·V_y) for λ_v ≤ 1.227; V_cr above",
            "V_n = [1 − 0.15·(V_cr/V_y)^0.4]·(V_cr/V_y)^0.4·V_y (stiffeners, a/h ≤ 2, λ_v > 0.776)",
            "q_s = c/(54·t) for 5 ≤ c/t < 54",
            "c = h/2 − d_h/2.83 (circular), h/2 − d_h/2 (noncircular)",
            "V_a = φ_v·V_n or V_n/Ω_v, φ_v = 0.95 (LRFD), 0.80 (LSD), Ω_v = 1.60",
            "(M/M_ao)² + (V/V_a)² ≤ 1 (no stiffeners)",
            "0.6·M/M_ao + V/V_a ≤ 1.3 (stiffeners, M/M_ao > 0.5, V/V_a > 0.7)",
        ),
        assumptions=(
            "E = 203 000 MPa and μ = 0.3.",
            "The section is inside the limits of table B4.1-1, so its Ω and φ apply.",
            "Holes are at least 457 mm apart. A noncircular hole is at most 114 mm long, with corner radii of 2·t or more.",
        ),
        limitations=(
            "The area that G4.1 asks for a stiffener is not calculated, only its second moment of area.",
            "Web crippling and lateral buckling are separate checks.",
            "The shear buckling force of the whole section, which appendix 2 allows for a higher strength, is not used.",
        ),
        sources=(s100("G2.1 to G2.3, G3, G4.1, H2, table B4.1-1"),),
        related=("mechanical/G-7110", "mechanical/G-7111", "mechanical/G-7106", "mechanical/G-7113"),
        formula=_formula,
    )
)
