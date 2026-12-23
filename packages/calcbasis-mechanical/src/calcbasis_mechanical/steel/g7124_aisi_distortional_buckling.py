"""mechanical/G-7124 — elastic distortional buckling of lipped C- and Z-sections, AISI S100-16 appendix 2."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import E_STEEL, G_STEEL, s100, s240

CALC_ID = "mechanical/G-7124"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
MU = 0.3


def flange_properties(b: float, d: float, t: float, theta: float) -> dict[str, float]:
    """Table 2.3.1.3-1 for the flange with its lip, centre-line dimensions, θ in radians."""
    c, s, w = math.cos(theta), math.sin(theta), b + d
    return {
        "a": w * t,
        "j": w * t**3 / 3.0,
        "ix": t * (t**2 * b**2 + 4 * b * d**3 * (1 - c**2) + t**2 * b * d + d**4 * (1 - c**2)) / (12 * w),
        "iy": t * (b**4 + 4 * d * b**3 + 6 * d**2 * b**2 * c + 4 * d**3 * b * c**2 + d**4 * c**2) / (12 * w),
        "ixy": t * b * d**2 * s * (b + d * c) / (4 * w),
        "x": (b**2 - d**2 * c) / (2 * w),
        "h": -(b**2 + 2 * d * b + d**2 * c) / (2 * w),
        "y": -(d**2) * s / (2 * w),
    }


def _stress(p, h, t, length, bending, xi, spring):
    """F_crd without β and the four stiffness terms."""
    wave = (math.pi / length) ** 2
    arm = p["x"] - p["h"]
    ke_f = wave**2 * E_STEEL * arm**2 * (p["ix"] - p["ixy"] ** 2 / p["iy"]) + wave * G_STEEL * p["j"]
    skew = p["ixy"] / p["iy"]
    kg_f = wave * (
        p["a"] * (arm**2 * skew**2 - 2 * p["y"] * arm * skew + p["h"] ** 2 + p["y"] ** 2) + p["ix"] + p["iy"]
    )
    if bending:
        ke_w = E_STEEL * t**3 / (12 * (1 - MU**2)) * (3 / h + wave * 19 * h / 60 + wave**2 * h**3 / 240)
        r = (length / h) ** 2
        top = (45360 * (1 - xi) + 62160) * r + 448 * math.pi**2 + (53 + 3 * (1 - xi)) * math.pi**4 / r
        kg_w = h * t * math.pi**2 / 13440 * top / (math.pi**4 + 28 * math.pi**2 * r + 420 * r**2)
    else:
        ke_w = E_STEEL * t**3 / (6 * h * (1 - MU**2))
        kg_w = wave * t * h**3 / 60
    return (ke_f + ke_w + spring) / (kg_f + kg_w), ke_f, ke_w, kg_f, kg_w


def _spring(v):
    """k_φ of S240 appendix 1, or 0."""
    parts = (v["sheathing_rigidity"], v["member_spacing"], v["connection_stiffness"])
    if all(x is None for x in parts):
        return 0.0
    if any(x is None for x in parts):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: sheathing_rigidity, member_spacing and connection_stiffness go together. No result is returned.",
            hint="Leave all three out for a flange without sheathing.",
        )
    rigidity, spacing, joint = parts
    sides = 2.0 if v["sheathing_sides"] == "both" else 1.0
    return 1.0 / (spacing / (2.0 * rigidity * sides) + 1.0 / joint)


def _formula(v, ctx):
    t, depth = v["thickness"], v["depth"]
    b, d = v["flange_width"] - t, v["lip_length"] - t / 2.0
    if min(b, d) <= 0.0 or depth <= 2.0 * t:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the outside dimensions are too small for the thickness. No result is returned.",
            hint="Enter overall dimensions in mm.",
        )
    bending = v["loading"] == "bending"
    p = flange_properties(b, d, t, math.radians(v["lip_angle"]))
    core = p["ix"] * (p["x"] - p["h"]) ** 2 * (1.0 - p["ixy"] ** 2 / (p["iy"] * p["ix"]))
    factor = (4.0 if bending else 6.0) * math.pi**4 * depth * (1.0 - MU**2) / t**3
    wave = (factor * core + (math.pi**4 * depth**4 / 720.0 if bending else 0.0)) ** 0.25
    lm = v["restraint_distance"]
    length = wave if lm is None else min(wave, lm)
    spring = _spring(v)
    xi = v["web_stress_gradient"]
    stress, ke_f, ke_w, kg_f, kg_w = _stress(p, depth, t, length, bending, xi, spring)
    beta = 1.0
    if bending and lm is not None and v["end_moment_ratio"] is not None:
        beta = min(1.0 + 0.4 * (length / lm) ** 0.7 * (1.0 + v["end_moment_ratio"]) ** 0.7, 1.3)
    stress *= beta
    out = {
        "distortional_stress": stress,
        "half_wavelength": wave,
        "used_length": length,
        "gradient_factor": beta,
        "rotational_restraint": spring,
        "flange_elastic_stiffness": ke_f,
        "web_elastic_stiffness": ke_w,
        "flange_geometric_stiffness": kg_f,
        "web_geometric_stiffness": kg_w,
    }
    if v["area"] is not None and not bending:
        out["distortional_load"] = stress * v["area"] / 1e3
    if v["section_modulus"] is not None and bending:
        out["distortional_moment"] = stress * v["section_modulus"] / 1e3
    if v["yield_strength"] is not None:
        out["distortional_slenderness"] = math.sqrt(v["yield_strength"] / stress)
    if ke_f + ke_w <= 0.0:
        ctx.warn("no_stiffness", "The section has no stiffness of its own against this mode.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Elastic distortional buckling of lipped C- and Z-sections (AISI S100 appendix 2)",
        version="1.0.0",
        summary=(
            "Elastic distortional buckling stress, load or moment of a cold-formed C- or Z-section by the hand method of "
            "AISI S100-16 appendix 2, with the restraint of sheathing."
        ),
        keywords=(
            "distortional buckling stress Fcrd",
            "AISI S100 appendix 2 distortional buckling",
            "rotational stiffness k phi sheathing",
            "Pcrd Mcrd lipped channel hand calculation",
            "Lcrd distortional half-wavelength",
            "畸变屈曲应力 解析公式",
            "卷边槽钢 Z 型钢 畸变屈曲 美标",
            "AISI S100 附录 2 弹性屈曲",
        ),
        inputs=(
            Param(
                "loading",
                "Uniform compression, or bending about the axis across the web.",
                kind="choice",
                choices=("compression", "bending"),
            ),
            Param("depth", "Overall depth of the web.", unit="mm", symbol="h_o", **_POS),
            Param("flange_width", "Overall width of the flange.", unit="mm", symbol="b_o", **_POS),
            Param("lip_length", "Overall length of the lip.", unit="mm", symbol="d_o", **_POS),
            Param("thickness", "Base steel thickness.", unit="mm", symbol="t", **_POS),
            Param(
                "lip_angle",
                "Angle of the lip to the flange line. 90° for C-sections, often 50° for Z-sections.",
                unit="deg",
                symbol="θ",
                default=90.0,
                default_reason="A lip at a right angle.",
                hard_min=40.0,
                hard_max=90.0,
            ),
            Param(
                "restraint_distance",
                "Distance between braces that stop the rotation of the flange.",
                unit="mm",
                symbol="L_m",
                required=False,
                **_POS,
            ),
            Param(
                "end_moment_ratio",
                "Smaller over larger end moment between those braces, positive in reverse curvature.",
                symbol="M_1/M_2",
                required=False,
                hard_min=-1.0,
                hard_max=1.0,
            ),
            Param(
                "web_stress_gradient",
                "ξ = (f_1 − f_2)/f_1 of the web in bending, compression positive.",
                symbol="ξ",
                default=2.0,
                default_reason="Equal compression and tension, as in a symmetric section.",
                hard_min=0.0,
                hard_max=4.0,
            ),
            Param(
                "sheathing_rigidity",
                "Bending rigidity of the sheathing per width, for example 90 000 N·mm²/mm for OSB 24/0 across.",
                unit="N*mm",
                symbol="EI_w",
                required=False,
                **_POS,
            ),
            Param(
                "member_spacing",
                "Distance between members under the sheathing.",
                unit="mm",
                symbol="s",
                required=False,
                **_POS,
            ),
            Param(
                "connection_stiffness",
                "Rotational stiffness of the screwed joint per length, for example 419 N·mm/mm/rad for a 1.09 mm flange.",
                unit="N",
                symbol="k_φc",
                required=False,
                **_POS,
            ),
            Param(
                "sheathing_sides",
                "Sheathing that runs past the member on both sides, or an edge member.",
                kind="choice",
                choices=("both", "one"),
                default="one",
                default_reason="Lower stiffness, on the safe side.",
            ),
            Param("area", "Gross area, to get the buckling load.", unit="mm^2", symbol="A_g", required=False, **_POS),
            Param(
                "section_modulus",
                "Gross modulus, to get the buckling moment.",
                unit="cm^3",
                symbol="S_f",
                required=False,
                **_POS,
            ),
            Param(
                "yield_strength",
                "Yield strength, to get the slenderness.",
                unit="MPa",
                symbol="F_y",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("distortional_stress", "Elastic distortional buckling stress.", "MPa", "F_crd"),
            Output("distortional_load", "Elastic distortional buckling load.", "kN", "P_crd"),
            Output("distortional_moment", "Elastic distortional buckling moment.", "kN*m", "M_crd"),
            Output("distortional_slenderness", "Slenderness for distortional buckling.", "1", "λ_d"),
            Output("half_wavelength", "Half-wavelength of the mode.", "mm", "L_crd"),
            Output(
                "used_length",
                "Length used: the half-wavelength or the distance of braces.",
                "mm",
                "L",
                intermediate=True,
            ),
            Output("gradient_factor", "Factor for the moment gradient.", "1", "β", intermediate=True),
            Output("rotational_restraint", "Rotational stiffness of the sheathing.", "N", "k_φ", intermediate=True),
            Output("flange_elastic_stiffness", "Elastic stiffness of the flange.", "N", "k_φfe", intermediate=True),
            Output("web_elastic_stiffness", "Elastic stiffness of the web.", "N", "k_φwe", intermediate=True),
            Output(
                "flange_geometric_stiffness", "Geometric stiffness of the flange.", "mm^2", "k_φfg", intermediate=True
            ),
            Output("web_geometric_stiffness", "Geometric stiffness of the web.", "mm^2", "k_φwg", intermediate=True),
        ),
        formulas=(
            "F_crd = β·(k_φfe + k_φwe + k_φ)/(k_φfg + k_φwg)",
            "k_φfe = (π/L)⁴·E·(x − h)²·(I_x − I_xy²/I_y) + (π/L)²·G·J",
            "k_φfg = (π/L)²·{A·[(x − h)²·c² − 2·y·(x − h)·c + h² + y²] + I_x + I_y}, c = I_xy/I_y",
            "k_φwe = E·t³/[6·h_o·(1 − μ²)], k_φwg = (π/L)²·t·h_o³/60 (compression)",
            "k_φwe = E·t³/[12·(1 − μ²)]·[3/h_o + (π/L)²·19·h_o/60 + (π/L)⁴·h_o³/240] (bending)",
            "k_φwg = h_o·t·π²/13440·N/D (bending), r = (L/h_o)²",
            "N = [45360·(1 − ξ) + 62160]·r + 448·π² + [53 + 3·(1 − ξ)]·π⁴/r",
            "D = π⁴ + 28·π²·r + 420·r²",
            "L_crd⁴ = 6·π⁴·h_o·(1 − μ²)/t³·(x − h)²·(I_x − I_xy²/I_y) (compression)",
            "L_crd⁴ = 4·π⁴·h_o·(1 − μ²)/t³·(x − h)²·(I_x − I_xy²/I_y) + π⁴·h_o⁴/720 (bending)",
            "β = 1 + 0.4·(L/L_m)^0.7·(1 + M_1/M_2)^0.7 ≤ 1.3",
            "1/k_φ = 1/k_φw + 1/k_φc, k_φw = 2·EI_w/s per side",
        ),
        assumptions=(
            "E = 203 000 MPa, G = 78 000 MPa, μ = 0.3.",
            "A, J, I_x, I_y, I_xy, x, y and h are those of the flange with its lip, on the centre line without corners. "
            "As in the printed table, I_xy leaves out the product of inertia of a sloping lip about its own centre.",
            "In compression both flanges are equal, and k_φ is that of the flange with less restraint.",
        ),
        limitations=(
            "Members with web holes need a reduced web thickness by section 2.3.2.3, which is not covered.",
            "The stiffness of gypsum board counts only for serviceability by S240.",
            "The finite strip method of mechanical/G-7107 also gives local buckling. For three C-sections this method was "
            "about 10 % lower in bending, and 18 to 22 % higher in compression, where the curve had no clear minimum.",
        ),
        sources=(
            s100("appendix 2, sections 2.3.1.3 and 2.3.3.3, table 2.3.1.3-1"),
            s240("appendix 1, tables 1-1 and 1-2"),
        ),
        related=("mechanical/G-7107", "mechanical/G-7118", "mechanical/G-7119", "mechanical/G-7004"),
        formula=_formula,
    )
)
