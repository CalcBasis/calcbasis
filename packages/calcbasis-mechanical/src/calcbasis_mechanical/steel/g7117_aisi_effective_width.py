"""mechanical/G-7117 — effective width of a compression element of a cold-formed section, AISI S100-16 appendix 1."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import E_STEEL, s100

CALC_ID = "mechanical/G-7117"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
POISSON = 0.3
LIMITS = {
    "stiffened": 500.0,
    "stiffened_with_hole": 70.0,
    "stress_gradient": 300.0,
    "unstiffened": 60.0,
    "lip_stiffened": 90.0,
}


def reduction(w: float, t: float, k: float, f: float) -> tuple[float, float]:
    """ρ and λ of section 1.1(a)."""
    fcr = k * math.pi**2 * E_STEEL / (12.0 * (1.0 - POISSON**2)) * (t / w) ** 2
    lam = math.sqrt(f / fcr)
    return (1.0 if lam <= 0.673 else (1.0 - 0.22 / lam) / lam), lam


def _refuse(text, hint):
    return CalcError("out_of_scope", f"{CALC_ID}: {text} No result is returned.", hint=hint)


def _need(v, *names):
    for name in names:
        if v[name] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: {name} is needed for this element. No result is returned.",
                hint=f"Enter {name}.",
            )


def _hole(v, w, t, f):
    _need(v, "hole_diameter")
    dh = v["hole_diameter"]
    if dh / w > 0.5:
        raise _refuse(f"d_h/w = {dh / w:.2f} is above 0.5.", "Use a smaller hole.")
    _, lam = reduction(w, t, 4.0, f)
    b = w - dh
    if lam > 0.673:
        b = min(b, w * (1.0 - 0.22 / lam - 0.8 * dh / w + 0.085 * dh / (w * lam)) / lam)
    return {"plate_coefficient": 4.0, "slenderness": lam, "effective_width": b}


def _gradient(v, w, t, f):
    _need(v, "second_edge_stress")
    f2 = v["second_edge_stress"]
    if f2 > f:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: second_edge_stress is above stress. No result is returned.",
            hint="stress is the larger compression.",
        )
    psi = abs(f2 / f)
    if f2 >= 0.0:
        k = 4.0 + 2.0 * (1.0 - psi) ** 3 + 2.0 * (1.0 - psi)
        rho, lam = reduction(w, t, k, f)
        first = rho * w / (3.0 - psi)
        return {
            "plate_coefficient": k,
            "slenderness": lam,
            "effective_width": rho * w,
            "first_part": first,
            "second_part": rho * w - first,
        }
    _need(v, "depth_to_flange_ratio")
    k = 4.0 + 2.0 * (1.0 + psi) ** 3 + 2.0 * (1.0 + psi)
    rho, lam = reduction(w, t, k, f)
    be, compressed = rho * w, w / (1.0 + psi)
    first = be / (3.0 + psi)
    if v["depth_to_flange_ratio"] > 4.0:
        second = be / (1.0 + psi) - first
    else:
        second = be / 2.0 if psi > 0.236 else be - first
    if first + second >= compressed:
        second = compressed - first
    return {
        "plate_coefficient": k,
        "slenderness": lam,
        "effective_width": first + second,
        "compressed_width": compressed,
        "first_part": first,
        "second_part": second,
    }


def _lip(v, w, t, f):
    _need(v, "lip_flat_width", "lip_overall_width")
    d, overall, theta = v["lip_flat_width"], v["lip_overall_width"], math.radians(v["lip_angle"])
    if overall < d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: lip_overall_width is below lip_flat_width. No result is returned.",
            hint="The overall width includes the corner.",
        )
    rho_lip, _ = reduction(d, t, 0.43, f)
    s = 1.28 * math.sqrt(E_STEEL / f)
    x = w / t / s
    inertia = d**3 * t * math.sin(theta) ** 2 / 12.0
    out = {"lip_inertia": inertia / 1e4}
    if x <= 0.328:
        return out | {
            "effective_width": w,
            "first_part": w / 2.0,
            "second_part": w / 2.0,
            "effective_lip": rho_lip * d,
            "adequate_inertia": 0.0,
        }
    adequate = t**4 * min(399.0 * (x - 0.328) ** 3, 115.0 * x + 5.0)
    ri = min(inertia / adequate, 1.0)
    if ri < 1.0 and w / t > 60.0:
        raise _refuse(
            f"w/t = {w / t:.0f}, but table B4.1-1 ends at 60 when the lip is not adequate.",
            "Use a larger lip or a narrower flange.",
        )
    if overall / w > 0.8:
        raise _refuse(f"D/w = {overall / w:.2f} is above 0.8, the end of table 1.3-1.", "Use a shorter lip.")
    n = max(0.582 - x / 4.0, 1.0 / 3.0)
    factor = 3.57 if overall / w <= 0.25 else 4.82 - 5.0 * overall / w
    k = min(factor * ri**n + 0.43, 4.0)
    rho, lam = reduction(w, t, k, f)
    b = rho * w
    return out | {
        "plate_coefficient": k,
        "slenderness": lam,
        "effective_width": b,
        "first_part": b / 2.0 * ri,
        "second_part": b - b / 2.0 * ri,
        "effective_lip": rho_lip * d * ri,
        "adequate_inertia": adequate / 1e4,
        "inertia_ratio": ri,
    }


def _formula(v, ctx):
    w, t, f, element = v["flat_width"], v["thickness"], v["stress"], v["element"]
    if w / t > LIMITS[element]:
        raise _refuse(
            f"w/t = {w / t:.0f} is above {LIMITS[element]:g}, the limit for this element.", "Use a thicker sheet."
        )
    if element == "stiffened_with_hole":
        out = _hole(v, w, t, f)
    elif element == "stress_gradient":
        out = _gradient(v, w, t, f)
    elif element == "lip_stiffened":
        out = _lip(v, w, t, f)
    else:
        k = 4.0 if element == "stiffened" else 0.43
        rho, lam = reduction(w, t, k, f)
        out = {"plate_coefficient": k, "slenderness": lam, "effective_width": rho * w}
    out["width_to_thickness"] = w / t
    out["effective_ratio"] = out["effective_width"] / out.get("compressed_width", w)
    visible = {"stiffened": 250.0, "unstiffened": 30.0}.get(element)
    if visible is not None and w / t > visible:
        ctx.warn(
            "visible_waves",
            f"w/t is above {visible:g}. The element is likely to show buckles before it reaches its strength.",
        )
    if element == "stress_gradient" and w / t >= 200.0:
        ctx.warn("web_stiffeners", "h/t of 200 or more needs bearing stiffeners, and above 260 also intermediate ones.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Effective width of a cold-formed steel element (AISI S100)",
        version="1.0.0",
        summary=(
            "Effective width of a stiffened, unstiffened or lip-stiffened element, or of a web under bending, by "
            "appendix 1 of AISI S100-16."
        ),
        keywords=(
            "AISI S100 effective width",
            "cold-formed steel local buckling effective width",
            "Winter formula 0.22 lambda",
            "lip stiffener adequate moment of inertia",
            "web under stress gradient effective width b1 b2",
            "美标冷弯型钢 有效宽度",
            "AISI S100 卷边 有效宽度",
            "冷弯薄壁 局部屈曲 折减系数 美标",
        ),
        inputs=(
            Param(
                "element",
                "Element: stiffened by a web on both edges, the same with circular holes, a web or flange with a stress "
                "gradient, unstiffened (one free edge), or a flange with a simple lip.",
                kind="choice",
                choices=tuple(LIMITS),
            ),
            Param(
                "flat_width", "Flat width without the corners. The flat depth for a web.", unit="mm", symbol="w", **_POS
            ),
            Param("thickness", "Design thickness without coating.", unit="mm", symbol="t", **_POS),
            Param(
                "stress",
                "Largest compression in the element: F_n for a strength, the service stress for a deflection.",
                unit="MPa",
                symbol="f",
                hard_max=655.0,
                **_POS,
            ),
            Param(
                "second_edge_stress",
                "Stress at the other edge, tension negative. For stress_gradient.",
                unit="MPa",
                symbol="f_2",
                required=False,
            ),
            Param(
                "depth_to_flange_ratio",
                "Overall web depth over the overall width of the compression flange. For a web with a tension edge.",
                symbol="h_o/b_o",
                required=False,
                **_POS,
            ),
            Param("hole_diameter", "Diameter of circular holes.", unit="mm", symbol="d_h", required=False, **_POS),
            Param("lip_flat_width", "Flat width of the lip.", unit="mm", symbol="d", required=False, **_POS),
            Param("lip_overall_width", "Overall width of the lip.", unit="mm", symbol="D", required=False, **_POS),
            Param(
                "lip_angle",
                "Angle between the lip and the flange.",
                unit="deg",
                symbol="θ",
                default=90.0,
                default_reason="A lip at a right angle.",
                hard_min=40.0,
                hard_max=140.0,
            ),
        ),
        outputs=(
            Output("effective_width", "Effective width. For a web, of the compressed part.", "mm", "b"),
            Output("effective_ratio", "Effective width over the full compressed width.", "1", "ρ"),
            Output("first_part", "Part next to the edge with the larger stress, or next to the lip.", "mm", "b_1"),
            Output(
                "second_part",
                "Other part: next to the neutral axis, or to the web of a flange with a lip.",
                "mm",
                "b_2",
            ),
            Output("compressed_width", "Compressed width of the web.", "mm", "w_c"),
            Output("effective_lip", "Reduced effective width of the lip.", "mm", "d_s"),
            Output("lip_inertia", "Second moment of area of the lip.", "cm^4", "I_s"),
            Output("adequate_inertia", "Second moment of area that a fully adequate lip needs.", "cm^4", "I_a"),
            Output("inertia_ratio", "Ratio of the two, at most 1.", "1", "R_I", intermediate=True),
            Output("width_to_thickness", "Flat width over thickness.", "1", "w/t", intermediate=True),
            Output("plate_coefficient", "Plate buckling coefficient.", "1", "k", intermediate=True),
            Output("slenderness", "Slenderness of the element.", "1", "λ", intermediate=True),
        ),
        formulas=(
            "b = ρ·w, ρ = 1 for λ ≤ 0.673, (1 − 0.22/λ)/λ above",
            "λ = √(f/F_cr), F_cr = k·π²·E/[12·(1 − μ²)]·(t/w)²",
            "k = 4 (stiffened), 0.43 (unstiffened)",
            "k = 4 + 2·(1 + ψ)³ + 2·(1 + ψ), ψ = |f_2/f| (f_2 in tension)",
            "k = 4 + 2·(1 − ψ)³ + 2·(1 − ψ) (f_2 in compression)",
            "b_1 = b_e/(3 + ψ), b_2 = b_e/2 (h_o/b_o ≤ 4, ψ > 0.236)",
            "b_2 = b_e/(1 + ψ) − b_1 (h_o/b_o > 4)",
            "b = w·[1 − 0.22/λ − 0.8·d_h/w + 0.085·d_h/(w·λ)]/λ ≤ w − d_h (circular hole)",
            "S = 1.28·√(E/f), I_a = 399·t⁴·[(w/t)/S − 0.328]³ ≤ t⁴·[115·(w/t)/S + 5]",
            "k = 3.57·R_I^n + 0.43 ≤ 4 (D/w ≤ 0.25), (4.82 − 5·D/w)·R_I^n + 0.43 ≤ 4 (D/w ≤ 0.8)",
            "n = 0.582 − (w/t)/(4·S) ≥ 1/3, R_I = I_s/I_a ≤ 1, I_s = d³·t·sin²θ/12",
        ),
        assumptions=(
            "E = 203 000 MPa and μ = 0.3.",
            "The edge stresses of a web come from the effective section, so its neutral axis may need iteration.",
            "The lip is taken with uniform compression, which is on the safe side in bending.",
            "Holes are spaced at least 0.5·w and 3·d_h apart.",
        ),
        limitations=(
            "Intermediate stiffeners, noncircular holes and unstiffened elements with a stress gradient are not covered.",
            "Only one element is treated. Add up all elements for the effective area or section modulus.",
            "The improved deflection procedure II of section 1.1(b) is not used.",
        ),
        sources=(s100("appendix 1, sections 1.1, 1.1.1, 1.1.2, 1.2.1 and 1.3, table B4.1-1"),),
        related=("mechanical/G-7101", "mechanical/G-7118", "mechanical/G-7119", "mechanical/G-7006"),
        formula=_formula,
    )
)
