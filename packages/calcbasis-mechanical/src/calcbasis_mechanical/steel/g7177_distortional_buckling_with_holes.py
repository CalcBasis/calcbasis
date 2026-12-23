"""mechanical/G-7177 — distortional buckling of C- and Z-sections with web holes, AISI S100-16 2.3.2.3 and 2.3.4.3."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import s100
from .g7124_aisi_distortional_buckling import MU, _stress, flange_properties

CALC_ID = "mechanical/G-7177"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _wave(p, h, t, bending):
    """L_crd of equations 2.3.1.3-7 and 2.3.3.3-4."""
    core = p["ix"] * (p["x"] - p["h"]) ** 2 * (1.0 - p["ixy"] ** 2 / (p["iy"] * p["ix"]))
    factor = (4.0 if bending else 6.0) * math.pi**4 * h * (1.0 - MU**2) / t**3
    return (factor * core + (math.pi**4 * h**4 / 720.0 if bending else 0.0)) ** 0.25


def _missing(name):
    return CalcError(
        "missing_input",
        f"{CALC_ID}: {name} is needed for these holes. No result is returned.",
        hint="Enter hole_length for single holes, net_web_ratio for a pattern.",
    )


def _formula(v, ctx):
    t, h = v["thickness"], v["depth"]
    b, d = v["flange_width"] - t, v["lip_length"] - t / 2.0
    if min(b, d) <= 0.0 or h <= 2.0 * t:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the outside dimensions are too small for the thickness. No result is returned.",
            hint="Enter overall dimensions in mm.",
        )
    bending, pattern = v["loading"] == "bending", v["holes"] == "pattern"
    p = flange_properties(b, d, t, math.radians(v["lip_angle"]))
    gross_wave = _wave(p, h, t, bending)
    if pattern:
        if v["net_web_ratio"] is None:
            raise _missing("net_web_ratio")
        reduced = t * v["net_web_ratio"] ** (1.0 / 3.0)
        wave = _wave(p, h, reduced, bending)
    else:
        if v["hole_length"] is None:
            raise _missing("hole_length")
        if v["hole_length"] >= gross_wave:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the hole is longer than the half-wavelength of {gross_wave:.0f} mm. No result is returned.",
                hint="Use a numerical analysis, or treat the holes as a pattern.",
            )
        reduced = t * (1.0 - v["hole_length"] / gross_wave) ** (1.0 / 3.0)
        wave = gross_wave
    lm, xi, spring = v["restraint_distance"], v["web_stress_gradient"], v["rotational_restraint"]
    length = wave if lm is None else min(wave, lm)
    solid_length = gross_wave if lm is None else min(gross_wave, lm)
    stress, ke_f, ke_w, kg_f, kg_w = _stress(p, h, reduced, length, bending, xi, spring)
    solid = _stress(p, h, t, solid_length, bending, xi, spring)[0]
    out = {
        "distortional_stress": stress,
        "ratio_to_solid": stress / solid,
        "reduced_web_thickness": reduced,
        "half_wavelength": wave,
        "used_length": length,
        "solid_stress": solid,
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
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Elastic distortional buckling of C- and Z-sections with web holes (AISI S100 appendix 2)",
        version="1.0.0",
        summary=(
            "Elastic distortional buckling stress, load or moment of a lipped C- or Z-section with single holes or a pattern "
            "of holes in the web, by the reduced web thickness of AISI S100-16 appendix 2."
        ),
        keywords=(
            "distortional buckling web holes cold-formed",
            "punched stud distortional buckling reduced web thickness",
            "AISI S100 2.3.2.3 2.3.4.3 holes",
            "perforated rack column distortional buckling Pcrd",
            "slotted stud web Mcrd",
            "腹板开孔 畸变屈曲 折减厚度",
            "开孔墙骨 冷弯 畸变屈曲应力",
            "货架立柱 开孔 畸变屈曲 AISI S100",
        ),
        inputs=(
            Param(
                "loading",
                "Uniform compression, or bending about the axis across the web.",
                kind="choice",
                choices=("compression", "bending"),
            ),
            Param(
                "holes",
                "Single holes at a distance, or a pattern of holes along the whole web.",
                kind="choice",
                choices=("single", "pattern"),
            ),
            Param("depth", "Overall depth of the web.", unit="mm", symbol="h_o", **_POS),
            Param("flange_width", "Overall width of the flange.", unit="mm", symbol="b_o", **_POS),
            Param("lip_length", "Overall length of the lip.", unit="mm", symbol="d_o", **_POS),
            Param("thickness", "Base steel thickness.", unit="mm", symbol="t", **_POS),
            Param(
                "hole_length",
                "Length of a single hole along the member.",
                unit="mm",
                symbol="L_h",
                required=False,
                **_POS,
            ),
            Param(
                "net_web_ratio",
                "Web surface without the holes over the whole web surface, for a pattern.",
                symbol="r_w",
                required=False,
                hard_max=1.0,
                **_POS,
            ),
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
                "web_stress_gradient",
                "ξ = (f_1 − f_2)/f_1 of the web in bending, compression positive.",
                symbol="ξ",
                default=2.0,
                default_reason="Equal compression and tension, as in a symmetric section.",
                hard_min=0.0,
                hard_max=4.0,
            ),
            Param(
                "rotational_restraint",
                "Rotational stiffness of sheathing per length, for example from mechanical/G-7124.",
                unit="N",
                symbol="k_φ",
                default=0.0,
                default_reason="No sheathing, on the safe side.",
                hard_min=0.0,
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
            Output("distortional_stress", "Elastic distortional buckling stress on the gross section.", "MPa", "F_crd"),
            Output("distortional_load", "Elastic distortional buckling load.", "kN", "P_crd"),
            Output("distortional_moment", "Elastic distortional buckling moment.", "kN*m", "M_crd"),
            Output("distortional_slenderness", "Slenderness for distortional buckling.", "1", "λ_d"),
            Output("ratio_to_solid", "Stress over that of the section without holes.", "1", "F_crd/F_0"),
            Output("reduced_web_thickness", "Reduced thickness of the web.", "mm", "t_r"),
            Output("half_wavelength", "Half-wavelength of the mode.", "mm", "L_crd"),
            Output("used_length", "Half-wavelength or distance of braces.", "mm", "L", intermediate=True),
            Output("solid_stress", "Stress without holes.", "MPa", "F_0", intermediate=True),
            Output("flange_elastic_stiffness", "Elastic stiffness of the flange.", "N", "k_φfe", intermediate=True),
            Output("web_elastic_stiffness", "Elastic stiffness of the web.", "N", "k_φwe", intermediate=True),
            Output(
                "flange_geometric_stiffness", "Geometric stiffness of the flange.", "mm^2", "k_φfg", intermediate=True
            ),
            Output("web_geometric_stiffness", "Geometric stiffness of the web.", "mm^2", "k_φwg", intermediate=True),
        ),
        formulas=(
            "F_crd = (k_φfe + k_φwe + k_φ)/(k_φfg + k_φwg), L = min(L_crd, L_m)",
            "Single holes: t_r = t·(1 − L_h/L_crd)^(1/3), L_crd with t",
            "Pattern: t_r = t·r_w^(1/3), L_crd with t_r",
            "k_φwe = E·t_r³/[6·h_o·(1 − μ²)], k_φwg = (π/L)²·t_r·h_o³/60 (compression)",
            "k_φwe = E·t_r³/[12·(1 − μ²)]·[3/h_o + (π/L)²·19·h_o/60 + (π/L)⁴·h_o³/240] (bending)",
            "k_φwg in bending, k_φfe and k_φfg as in mechanical/G-7124, with t_r for the web only",
        ),
        assumptions=(
            "Flat-punched holes without stiffened edges, in the web only. The flange keeps its full thickness.",
            "The increase for a moment gradient is not applied, on the safe side.",
        ),
        limitations=(
            "C- and Z-sections with simple lips and equal flanges that meet the geometric criteria of appendix 2.",
            "Single holes must be shorter than the half-wavelength.",
            "Local and global buckling, and the net section, are separate. See mechanical/G-7155 and mechanical/G-7156.",
        ),
        sources=(s100("appendix 2, 2.3.1.3, 2.3.2.3, 2.3.3.3, 2.3.4.3 and commentary to 2.3.2.3"),),
        related=("mechanical/G-7124", "mechanical/G-7155", "mechanical/G-7156", "mechanical/G-7161"),
        formula=_formula,
    )
)
