"""mechanical/G-7119 — flexural strength of a cold-formed steel beam, AISI S100-16 F2 to F4."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import E_STEEL, G_STEEL, available, basis_param, s100
from ._dsm import distortional_strength, local_strength
from .g7118_aisi_column import torsional_stress

CALC_ID = "mechanical/G-7119"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
BENDING = (0.90, 1.67, 0.90)
TUBE = (0.95, 1.67, 0.90)
NEEDS = {
    "symmetric": (
        "area",
        "radius_x",
        "radius_y",
        "torsion_constant",
        "warping_constant",
        "effective_length_y",
        "effective_length_t",
    ),
    "closed_box": ("inertia_y", "torsion_constant", "effective_length_y"),
    "round_tube": ("tube_diameter", "tube_thickness"),
}
NEEDS["point_symmetric"] = NEEDS["symmetric"]


def beam_stress(fy: float, fcre: float) -> float:
    """F_n of Eq. F2.1-3 to F2.1-5."""
    if fcre >= 2.78 * fy:
        return fy
    if fcre > 0.56 * fy:
        return 10.0 / 9.0 * fy * (1.0 - 10.0 * fy / (36.0 * fcre))
    return fcre


def tube_stress(ratio: float, fy: float) -> float:
    """F_n of section F2.3 for D/t = ratio."""
    x = E_STEEL / fy
    if ratio <= 0.0714 * x:
        return 1.25 * fy
    if ratio <= 0.318 * x:
        return (0.970 + 0.020 * x / ratio) * fy
    return 0.328 * E_STEEL / ratio


def _open_section(v, sf):
    xo = v["shear_centre_distance"]
    if v["section"] == "point_symmetric" and xo > 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the shear centre of a Z-section is at its centroid. No result is returned.",
            hint="Leave shear_centre_distance out.",
        )
    ro2 = v["radius_x"] ** 2 + v["radius_y"] ** 2 + xo**2
    sey = math.pi**2 * E_STEEL * (v["radius_y"] / v["effective_length_y"]) ** 2
    st = torsional_stress(v["area"], ro2, v["torsion_constant"], v["warping_constant"], v["effective_length_t"])
    fcre = v["moment_factor"] * math.sqrt(ro2) * v["area"] / sf * math.sqrt(sey * st)
    if v["section"] == "point_symmetric":
        fcre /= 2.0
    return fcre, {"flexural_stress_y": sey, "torsional_stress": st}


def _formula(v, ctx):
    section, sf, fy, basis = v["section"], v["section_modulus"] * 1e3, v["yield_strength"], v["design_basis"]
    for name in NEEDS[section]:
        if v[name] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: {name} is needed for this section. No result is returned.",
                hint=f"Enter {name}.",
            )
    out, factors = {}, BENDING
    my = sf * fy
    se, mcrl, mcrd = (
        None if v[name] is None else v[name] * scale
        for name, scale in (
            ("effective_section_modulus", 1e3),
            ("local_buckling_moment", 1e6),
            ("distortional_buckling_moment", 1e6),
        )
    )
    if section == "round_tube":
        ratio = v["tube_diameter"] / v["tube_thickness"]
        if ratio > 0.441 * E_STEEL / fy:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: D/t = {ratio:.0f} is above 0.441·E/F_y = {0.441 * E_STEEL / fy:.0f}. "
                "No result is returned.",
                hint="Use a thicker tube.",
            )
        if se is not None or mcrl is not None or mcrd is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: round tubes have no separate local or distortional check. No result is returned.",
                hint="Leave the effective section modulus and the buckling moments out.",
            )
        fn, factors = tube_stress(ratio, fy), TUBE
    else:
        if section == "closed_box":
            stiffness = math.sqrt(E_STEEL * G_STEEL * v["torsion_constant"] * v["inertia_y"])
            free = 0.36 * v["moment_factor"] * math.pi / (fy * sf) * stiffness
            fcre = v["moment_factor"] * math.pi / (v["effective_length_y"] * sf) * stiffness
            out["free_length"] = free / 1e3
            fn = fy if v["effective_length_y"] <= free else beam_stress(fy, fcre)
        else:
            fcre, extra = _open_section(v, sf)
            out |= extra
            fn = beam_stress(fy, fcre)
        out["elastic_buckling_stress"] = fcre
    mne = sf * fn
    modes = {"global_strength": mne}
    if se is not None and mcrl is not None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_section_modulus and local_buckling_moment are two methods. No result is returned.",
            hint="Enter one of them: effective width method or direct strength method.",
        )
    if se is not None:
        if se > sf:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: effective_section_modulus is above section_modulus. No result is returned.",
                hint="Take it from the effective widths at the stress F_n.",
            )
        modes["local_strength"] = se * fn
    elif mcrl is not None:
        modes["local_strength"] = local_strength(mne, mcrl)
        out["local_slenderness"] = math.sqrt(mne / mcrl)
    elif section != "round_tube":
        ctx.warn(
            "local_not_checked",
            "Neither effective_section_modulus nor local_buckling_moment is given, so local buckling is not in the "
            "result.",
        )
    if mcrd is not None:
        modes["distortional_strength"] = distortional_strength(my, mcrd, limit=0.673, factor=0.22, power=0.5)
        out["distortional_slenderness"] = math.sqrt(my / mcrd)
    elif section in ("symmetric", "point_symmetric"):
        ctx.warn(
            "distortional_not_checked",
            "No distortional buckling moment. Sections with lipped flanges need that check of section F4 as well.",
        )
    nominal = min(modes.values())
    ma = available(nominal, basis, factors)
    out |= {name: value / 1e6 for name, value in modes.items()}
    out |= {
        "available_moment": ma / 1e6,
        "nominal_moment": nominal / 1e6,
        "yield_moment": my / 1e6,
        "beam_stress": fn,
    }
    if v["bending_moment"] is not None:
        use = v["bending_moment"] * 1e6 / ma
        out["utilisation"] = use
        if use > 1.0 and not math.isclose(use, 1.0, rel_tol=1e-9):
            ctx.warn("strength_exceeded", f"The utilisation is {use:.2f}. The beam is not strong enough.")
    return out


def _opt(name, text, unit, symbol):
    return Param(name, text, unit=unit, symbol=symbol, required=False, **_POS)


register(
    Calculation(
        id=CALC_ID,
        name="Cold-formed steel beam strength (AISI S100)",
        version="1.0.0",
        summary=(
            "Moment strength of a cold-formed C-, Z- or I-section, closed box or round tube by AISI S100-16: yielding, "
            "lateral-torsional, local and distortional buckling."
        ),
        keywords=(
            "AISI S100 flexural strength",
            "cold-formed steel beam lateral-torsional buckling",
            "purlin C-section Z-section bending strength",
            "Mne Fcre cold-formed beam",
            "round tube bending cold-formed 1.25 Fy",
            "美标冷弯型钢 受弯 侧扭屈曲",
            "AISI S100 檩条 抗弯承载力",
            "冷弯薄壁 圆管 受弯 美标",
        ),
        inputs=(
            basis_param(),
            Param(
                "section",
                "Section: symmetric about the bending axis (C, I or hat), point-symmetric (Z, bending about the axis "
                "across the web), closed box, or round tube.",
                kind="choice",
                choices=("symmetric", "point_symmetric", "closed_box", "round_tube"),
            ),
            Param(
                "section_modulus",
                "Elastic modulus of the gross section for the extreme compression fibre, S_f.",
                unit="cm^3",
                symbol="S_f",
                **_POS,
            ),
            Param("yield_strength", "Design yield strength.", unit="MPa", symbol="F_y", hard_min=150.0, hard_max=655.0),
            Param(
                "moment_factor",
                "Factor C_b for the shape of the moment diagram.",
                symbol="C_b",
                default=1.0,
                default_reason="Uniform moment, always on the safe side.",
                hard_min=1.0,
                hard_max=3.0,
            ),
            _opt("effective_length_y", "Effective length K·L for bending about y.", "mm", "KL_y"),
            _opt("effective_length_t", "Effective length K·L for twisting.", "mm", "KL_t"),
            _opt("area", "Gross area.", "mm^2", "A"),
            _opt("radius_x", "Radius of gyration about the bending axis.", "mm", "r_x"),
            _opt("radius_y", "Radius of gyration about the axis along the web.", "mm", "r_y"),
            Param(
                "shear_centre_distance",
                "Distance from the centroid to the shear centre, without its sign.",
                unit="mm",
                symbol="x_o",
                default=0.0,
                default_reason="Zero for I- and Z-sections. Enter it for C-sections.",
                hard_min=0.0,
            ),
            _opt("torsion_constant", "Torsion constant.", "mm^4", "J"),
            _opt("warping_constant", "Warping constant.", "mm^6", "C_w"),
            _opt("inertia_y", "Second moment of area about the axis along the webs. For a closed box.", "mm^4", "I_y"),
            _opt("tube_diameter", "Outside diameter of a round tube.", "mm", "D"),
            _opt("tube_thickness", "Wall thickness of a round tube.", "mm", "t"),
            _opt(
                "effective_section_modulus",
                "Effective modulus at the stress F_n, for the effective width method.",
                "cm^3",
                "S_e",
            ),
            _opt(
                "local_buckling_moment",
                "Elastic local buckling moment, for the direct strength method.",
                "kN*m",
                "M_crl",
            ),
            _opt("distortional_buckling_moment", "Elastic distortional buckling moment.", "kN*m", "M_crd"),
            Param("bending_moment", "Required moment.", unit="kN*m", symbol="M", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("available_moment", "Available moment strength.", "kN*m", "M_a"),
            Output("nominal_moment", "Nominal moment strength.", "kN*m", "M_n"),
            Output("utilisation", "Moment over the available strength.", "1", "U"),
            Output("yield_moment", "Moment at first yield.", "kN*m", "M_y"),
            Output("global_strength", "Nominal strength for yielding and lateral buckling.", "kN*m", "M_ne"),
            Output("local_strength", "Nominal strength with local buckling.", "kN*m", "M_nl"),
            Output("distortional_strength", "Nominal strength for distortional buckling.", "kN*m", "M_nd"),
            Output("beam_stress", "Stress F_n. Use it for the effective widths.", "MPa", "F_n"),
            Output("elastic_buckling_stress", "Elastic lateral-torsional buckling stress.", "MPa", "F_cre"),
            Output("free_length", "Unbraced length of a closed box without lateral buckling.", "m", "L_u"),
            Output(
                "flexural_stress_y", "Elastic stress for flexural buckling about y.", "MPa", "σ_ey", intermediate=True
            ),
            Output("torsional_stress", "Elastic stress for torsional buckling.", "MPa", "σ_t", intermediate=True),
            Output("local_slenderness", "Slenderness for local buckling.", "1", "λ_l", intermediate=True),
            Output("distortional_slenderness", "Slenderness for distortional buckling.", "1", "λ_d", intermediate=True),
        ),
        formulas=(
            "F_cre = C_b·r_o·A/S_f·√(σ_ey·σ_t) (symmetric), half of it for Z-sections",
            "σ_ey = π²·E/(KL_y/r_y)²",
            "σ_t = [G·J + π²·E·C_w/KL_t²]/(A·r_o²), r_o² = r_x² + r_y² + x_o²",
            "F_cre = C_b·π/(KL_y·S_f)·√(E·G·J·I_y) (closed box)",
            "L_u = 0.36·C_b·π/(F_y·S_f)·√(E·G·J·I_y); F_n = F_y up to L_u",
            "F_n = F_y for F_cre ≥ 2.78·F_y; F_cre for F_cre ≤ 0.56·F_y",
            "F_n = 10/9·F_y·[1 − 10·F_y/(36·F_cre)] in between",
            "F_n = 1.25·F_y for D/t ≤ 0.0714·E/F_y (round tube)",
            "F_n = [0.970 + 0.020·(E/F_y)/(D/t)]·F_y for D/t ≤ 0.318·E/F_y",
            "F_n = 0.328·E/(D/t) for D/t ≤ 0.441·E/F_y",
            "M_ne = S_f·F_n, M_nl = S_e·F_n (effective width method)",
            "M_nl = [1 − 0.15·(M_crl/M_ne)^0.4]·(M_crl/M_ne)^0.4·M_ne for λ_l > 0.776",
            "M_nd = [1 − 0.22·(M_crd/M_y)^0.5]·(M_crd/M_y)^0.5·M_y for λ_d > 0.673",
            "M_a = φ_b·M_n or M_n/Ω_b, φ_b = 0.90 (round tube LRFD 0.95), Ω_b = 1.67",
        ),
        assumptions=(
            "E = 203 000 MPa and G = 78 000 MPa.",
            "First yield is in compression: S_f is not larger than the modulus for the tension fibre.",
            "The load passes through the shear centre, or the beam is held against twist.",
            "The section is inside the limits of table B4.1-1, so Ω_b and φ_b of chapter F apply.",
        ),
        limitations=(
            "The inelastic reserve strength of F2.4 is not used.",
            "Bending of a C-section about the axis along its web (F2.1.2) and sections with holes are not covered.",
            "Shear, web crippling and their interaction with bending are separate checks.",
        ),
        sources=(s100("F2.1.1, F2.1.3, F2.1.4, F2.3, F3.1, F3.2.1, F4.1"),),
        related=("mechanical/G-7117", "mechanical/G-7106", "mechanical/G-7111", "mechanical/G-7115"),
        formula=_formula,
    )
)
