"""mechanical/G-2204 — elastic critical forces for torsional and torsional-flexural buckling, EN 1993-1-3 6.2.3."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2204"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_3 = Source(
    title="EN 1993-1-3, Eurocode 3: Design of steel structures — Part 1-3: Supplementary rules for cold-formed "
    "members and sheeting",
    publisher="CEN",
    license_status="method_cited",
    section="6.2.3(5) to (9), expressions (6.33a) to (6.35) (2006 edition with AC:2009)",
    note="N_cr,T = (G·I_t + π²E·I_w/l_T²)/i_0² (6.33a), i_0² = i_y² + i_z² + y_0² + z_0² (6.33b). Doubly "
    "symmetric sections: N_cr = min(N_cr,y, N_cr,z, N_cr,T) (6.34). Sections symmetric about y-y (z_0 = 0): "
    "N_cr,TF = N_cr,y/(2β)·[1 + N_cr,T/N_cr,y − √((1 − N_cr,T/N_cr,y)² + 4(y_0/i_0)²·N_cr,T/N_cr,y)] with "
    "β = 1 − (y_0/i_0)² (6.35), valid only when l_y = l_T. l_T/L_T = 1.0 for partial and 0.7 for significant "
    "torsional and warping restraint at both ends (6.2.3(9)). Method cited; text not reproduced. Checked "
    "against a public copy of EN 1993-1-3:2006 (PDF pages 60 and 61) on 2026-12-20.",
)
EN_1993_1_1 = Source(
    title="EN 1993-1-1, Eurocode 3: Design of steel structures — General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="6.3.1.4 (2005 edition)",
    note="λ̄_T = √(A·f_y/N_cr) for class 1 to 3 and √(A_eff·f_y/N_cr) for class 4 sections, with "
    "N_cr = N_cr,TF but N_cr < N_cr,T; buckling curve for the z-axis. Method cited; text not reproduced. "
    "Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-20.",
)


def torsional_force(g: float, it: float, e: float, iw: float, lt: float, i0sq: float) -> float:
    """N_cr,T in N by (6.33a)."""
    return (g * it + math.pi**2 * e * iw / lt**2) / i0sq


def torsional_flexural_force(ncry: float, ncrt: float, y0: float, i0: float) -> float:
    """N_cr,TF by (6.35); same unit as the inputs."""
    beta = 1.0 - (y0 / i0) ** 2
    r = ncrt / ncry
    return ncry / (2.0 * beta) * (1.0 + r - math.sqrt((1.0 - r) ** 2 + 4.0 * (y0 / i0) ** 2 * r))


def _formula(v, ctx):
    a, iy, iz, it, iw = v["area"], v["inertia_y"], v["inertia_z"], v["torsion_constant"], v["warping_constant"]
    y0, z0, e, g = v["shear_centre_y"], v["shear_centre_z"], v["elastic_modulus"], v["shear_modulus"]
    ly, lz, lt = v["length_y"], v["length_z"], v["torsional_length"]
    if y0 != 0.0 and z0 != 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the shear centre is off both axes, so the section has "
            "no axis of symmetry and EN 1993-1-3 gives no closed form. No result is returned.",
            hint="Use a buckling analysis, or G-2304 for the cubic equation of GB 50017.",
        )
    i0sq = (iy + iz) / a + y0**2 + z0**2
    ncry = math.pi**2 * e * iy / ly**2 / 1000.0
    ncrz = math.pi**2 * e * iz / lz**2 / 1000.0
    ncrt = torsional_force(g, it, e, iw, lt, i0sq) / 1000.0
    out = {"polar_radius": math.sqrt(i0sq), "flexural_force_y": ncry, "flexural_force_z": ncrz,
           "torsional_force": ncrt}  # fmt: skip
    # (6.35) couples torsion with flexure about the axis that holds the shear centre
    offset, n_coupled, n_other, l_coupled = (y0, ncry, ncrz, ly) if z0 == 0.0 else (z0, ncrz, ncry, lz)
    if z0 != 0.0:
        ctx.warn("axes_swapped", "The shear centre lies on z; (6.35) is applied with the axes interchanged.")
    if offset == 0.0:
        ncr = min(ncrt, ncry, ncrz)
        torsional_mode = ncrt
    else:
        if abs(l_coupled - lt) > 1e-9 * max(l_coupled, lt):
            ctx.warn("unequal_lengths", "(6.35) is valid only when l_y = l_T; the result is approximate.")
        ncrtf = torsional_flexural_force(n_coupled, ncrt, offset, math.sqrt(i0sq))
        out["torsional_flexural_force"] = ncrtf
        out["beta"] = 1.0 - offset**2 / i0sq
        torsional_mode = min(ncrtf, ncrt)
        ncr = min(torsional_mode, n_other)
    out["critical_force"] = ncr
    out["torsional_mode_force"] = torsional_mode
    if v["yield_strength"] is not None:
        area = v["effective_area"] if v["effective_area"] is not None else a
        out["torsional_slenderness"] = math.sqrt(area * v["yield_strength"] / (torsional_mode * 1000.0))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Torsional and torsional-flexural critical forces (EN 1993-1-3 6.2.3)",
        version="1.0.0",
        summary=(
            "Elastic critical forces of a compression member with an open section: torsional N_cr,T by (6.33), "
            "torsional-flexural N_cr,TF for sections symmetric about one axis by (6.35), and the flexural "
            "Euler forces, with the governing N_cr and, if f_y is given, the slenderness λ̄_T of EN 1993-1-1 "
            "6.3.1.4."
        ),
        keywords=(
            "torsional buckling",
            "torsional-flexural buckling",
            "flexural-torsional buckling",
            "Ncr,T",
            "Ncr,TF",
            "elastic critical force",
            "shear centre",
            "EN 1993-1-3",
            "EN 1993-1-1",
            "channel column",
            "欧标",
            "扭转屈曲",
            "弯扭屈曲",
            "临界力",
            "剪心",
        ),
        inputs=(
            Param("area", "Gross area A.", unit="mm**2", symbol="A", **_POS),
            Param("inertia_y", "Second moment of area I_y of the gross section.", unit="mm**4", symbol="I_y", **_POS),
            Param("inertia_z", "Second moment of area I_z of the gross section.", unit="mm**4", symbol="I_z", **_POS),
            Param("torsion_constant", "Torsion constant I_t of the gross section.", unit="mm**4", symbol="I_t", **_POS),
            Param(
                "warping_constant",
                "Warping constant I_w of the gross section.",
                unit="mm**6",
                symbol="I_w",
                hard_min=0.0,
            ),
            Param(
                "shear_centre_y",
                "Shear centre coordinate y_0 from the centroid.",
                unit="mm",
                symbol="y_0",
                default=0.0,
                default_reason="doubly symmetric section",
            ),
            Param(
                "shear_centre_z",
                "Shear centre coordinate z_0 from the centroid.",
                unit="mm",
                symbol="z_0",
                default=0.0,
                default_reason="section symmetric about y-y, as in (6.35)",
            ),
            Param("length_y", "Buckling length l_y for flexure about y-y.", unit="mm", symbol="l_y", **_POS),
            Param("length_z", "Buckling length l_z for flexure about z-z.", unit="mm", symbol="l_z", **_POS),
            Param(
                "torsional_length",
                "Buckling length l_T for torsion (1.0 or 0.7 L_T by 6.2.3(9)).",
                unit="mm",
                symbol="l_T",
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity E.",
                unit="MPa",
                symbol="E",
                default=210000.0,
                default_reason="EN 1993-1-1 3.2.6 value for steel",
                **_POS,
            ),
            Param(
                "shear_modulus",
                "Shear modulus G.",
                unit="MPa",
                symbol="G",
                default=81000.0,
                default_reason="EN 1993-1-1 3.2.6 value for steel",
                **_POS,
            ),
            Param(
                "yield_strength",
                "Yield strength f_y, for λ̄_T (optional).",
                unit="MPa",
                symbol="f_y",
                required=False,
                **_POS,
            ),
            Param(
                "effective_area",
                "Effective area A_eff for class 4 sections (optional; A otherwise).",
                unit="mm**2",
                symbol="A_eff",
                required=False,
                **_POS,
            ),
        ),  # fmt: skip
        outputs=(
            Output("critical_force", "Lowest critical force of all modes.", "kN", "N_cr"),
            Output(
                "torsional_mode_force",
                "N_cr for λ̄_T: N_cr,TF but not above N_cr,T (N_cr,T if y_0 = 0).",
                "kN",
                "N_cr,T/TF",
            ),
            Output("torsional_force", "N_cr,T by (6.33a).", "kN", "N_cr,T"),
            Output("torsional_flexural_force", "N_cr,TF by (6.35).", "kN", "N_cr,TF"),
            Output("torsional_slenderness", "λ̄_T = √(A·f_y/N_cr).", "1", "λ̄_T"),
            Output("flexural_force_y", "π²E·I_y/l_y².", "kN", "N_cr,y", intermediate=True),
            Output("flexural_force_z", "π²E·I_z/l_z².", "kN", "N_cr,z", intermediate=True),
            Output("polar_radius", "i_0.", "mm", "i_0", intermediate=True),
            Output("beta", "β = 1 − (y_0/i_0)².", "1", "β", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "i_0² = i_y² + i_z² + y_0² + z_0²   (6.33b)",
            "N_cr,T = (G·I_t + π²E·I_w/l_T²)/i_0²   (6.33a)",
            "N_cr,y = π²E·I_y/l_y²; N_cr,z = π²E·I_z/l_z²",
            "β = 1 − (y_0/i_0)²",
            "N_cr,TF = N_cr,y/(2β)·[1 + N_cr,T/N_cr,y",
            "    − √((1 − N_cr,T/N_cr,y)² + 4(y_0/i_0)²·N_cr,T/N_cr,y)]   (6.35)",
            "Doubly symmetric: N_cr = min(N_cr,y, N_cr,z, N_cr,T)   (6.34)",
            "λ̄_T = √(A_eff·f_y/N_cr), N_cr = N_cr,TF ≤ N_cr,T   (EN 1993-1-1 6.52, 6.53)",
        ),
        assumptions=(
            "Simply supported member with buckling lengths given by the user.",
            "A shear centre on the z axis is handled by interchanging the axes.",
        ),
        limitations=(
            "Sections without an axis of symmetry are refused.",
            "(6.35) assumes l_y = l_T; a warning is given otherwise.",
        ),
        sources=(EN_1993_1_3, EN_1993_1_1),
        related=("mechanical/G-2202", "mechanical/G-2304", "mechanical/G-7010"),
        formula=_formula,
    )
)
