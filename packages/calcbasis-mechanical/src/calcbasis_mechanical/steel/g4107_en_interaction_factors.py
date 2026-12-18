"""mechanical/G-4107 — interaction factors k_ij by method 2, EN 1993-1-1 Annex B."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4107"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993 = Source(
    title="EN 1993-1-1:2005, Eurocode 3: Design of steel structures, Part 1-1: General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="Annex B, tables B.1 and B.2",
    note="Interaction factors k_yy, k_yz, k_zy and k_zz of method 2 for members not susceptible (table B.1) and "
    "susceptible (table B.2) to torsional deformations, for plastic (class 1 and 2) and elastic (class 3 and 4) "
    "cross-section properties. Method cited; text not reproduced. "
    "Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-18.",
)


def factors(section, plastic, susceptible, ny, nz, lam_y, lam_z, cmy, cmz, cmlt):
    """k_yy, k_yz, k_zy, k_zz."""
    if plastic:
        kyy = cmy * (1.0 + (min(lam_y, 1.0) - 0.2) * ny)
        if section == "i_section":
            kzz = cmz * (1.0 + (2.0 * min(lam_z, 1.0) - 0.6) * nz)
        else:
            kzz = cmz * (1.0 + (min(lam_z, 1.0) - 0.2) * nz)
        kyz, kzy = 0.6 * kzz, 0.6 * kyy
    else:
        kyy = cmy * (1.0 + 0.6 * min(lam_y, 1.0) * ny)
        kzz = cmz * (1.0 + 0.6 * min(lam_z, 1.0) * nz)
        kyz, kzy = kzz, 0.8 * kyy
    if susceptible:
        if plastic:
            kzy = 1.0 - 0.1 * min(lam_z, 1.0) * nz / (cmlt - 0.25)
            if lam_z < 0.4:
                kzy = min(0.6 + lam_z, kzy)
        else:
            kzy = 1.0 - 0.05 * min(lam_z, 1.0) * nz / (cmlt - 0.25)
    return kyy, kyz, kzy, kzz


def _formula(v, ctx):
    susceptible = v["torsion"] == "susceptible"
    if susceptible and v["c_mlt"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID} needs c_mlt for a member susceptible to torsional deformations. No result is returned.",
            hint="Give C_mLT from table B.3 (G-4108) for the moment diagram between lateral restraints.",
        )
    n_rd = v["axial_resistance"] / v["gamma_m1"]
    ny = v["design_axial"] / (v["chi_y"] * n_rd)
    nz = v["design_axial"] / (v["chi_z"] * n_rd)
    kyy, kyz, kzy, kzz = factors(
        v["section"],
        v["properties"] == "plastic",
        susceptible,
        ny,
        nz,
        v["slenderness_y"],
        v["slenderness_z"],
        v["c_my"],
        v["c_mz"],
        v["c_mlt"],
    )
    if max(ny, nz) > 1.0:
        ctx.warn(
            "axial_resistance_exceeded",
            f"N_Ed exceeds the buckling resistance (ratios {ny:.2f} about y-y and {nz:.2f} about z-z); the member "
            "fails under the axial force alone.",
        )
    return {"k_yy": kyy, "k_yz": kyz, "k_zy": kzy, "k_zz": kzz, "axial_ratio_y": ny, "axial_ratio_z": nz}


register(
    Calculation(
        id=CALC_ID,
        name="Interaction factors k_ij, method 2 (EN 1993-1-1 Annex B)",
        version="1.0.0",
        summary=(
            "Interaction factors k_yy, k_yz, k_zy and k_zz for the beam-column formulae of EN 1993-1-1 clause 6.3.3 "
            "by method 2 (Annex B). Table B.1 covers members not susceptible to torsional deformations (hollow "
            "sections, or I sections restrained against twist); table B.2 changes k_zy for members that are. The "
            "factors depend on the equivalent moment factors C_m (G-4108), the non-dimensional slendernesses and "
            "the ratios N_Ed/(χ·N_Rk/γ_M1)."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "Annex B",
            "method 2",
            "interaction factors",
            "kyy",
            "kzy",
            "beam-column",
            "欧标",
            "相互作用系数",
            "压弯构件",
            "方法二",
        ),
        inputs=(
            Param(
                "section",
                "i_section: I or H section. rectangular_hollow: rectangular hollow section.",
                kind="choice",
                choices=("i_section", "rectangular_hollow"),
            ),
            Param(
                "properties",
                "plastic: class 1 and 2 cross-sections. elastic: class 3 and 4 cross-sections.",
                kind="choice",
                choices=("plastic", "elastic"),
            ),
            Param(
                "torsion",
                "not_susceptible: table B.1, for hollow sections and members restrained against twist. susceptible: "
                "table B.2, for open sections that can buckle laterally.",
                kind="choice",
                choices=("not_susceptible", "susceptible"),
            ),
            Param("design_axial", "Design axial compression.", unit="kN", symbol="N_Ed", hard_min=0.0),
            Param(
                "axial_resistance",
                "Characteristic resistance to axial force, N_Rk = A·f_y.",
                unit="kN",
                symbol="N_Rk",
                **_POS,
            ),
            Param(
                "chi_y", "Flexural buckling reduction factor about y-y (G-2202).", symbol="χ_y", hard_max=1.0, **_POS
            ),
            Param(
                "chi_z", "Flexural buckling reduction factor about z-z (G-2202).", symbol="χ_z", hard_max=1.0, **_POS
            ),
            Param("slenderness_y", "Non-dimensional slenderness about y-y.", symbol="λ̄_y", hard_min=0.0),
            Param("slenderness_z", "Non-dimensional slenderness about z-z.", symbol="λ̄_z", hard_min=0.0),
            Param(
                "c_my",
                "Equivalent uniform moment factor for bending about y-y (G-4108).",
                symbol="C_my",
                hard_min=0.4,
                hard_max=1.0,
            ),
            Param(
                "c_mz",
                "Equivalent uniform moment factor for bending about z-z (G-4108).",
                symbol="C_mz",
                default=1.0,
                default_reason="uniform moment, the most severe case; it only matters when there is a moment about z-z",
                hard_min=0.4,
                hard_max=1.0,
            ),
            Param(
                "c_mlt",
                "Equivalent uniform moment factor for lateral-torsional buckling (G-4108). Needed when the member "
                "is susceptible to torsional deformations.",
                symbol="C_mLT",
                required=False,
                hard_min=0.4,
                hard_max=1.0,
            ),
            Param(
                "gamma_m1",
                "Partial factor for member buckling resistance.",
                symbol="γ_M1",
                default=1.0,
                default_reason="the recommended value of EN 1993-1-1; the National Annex may set another",
                hard_min=1.0,
                hard_max=1.5,
            ),
        ),
        outputs=(
            Output("k_yy", "Interaction factor k_yy.", "1", "k_yy"),
            Output("k_yz", "Interaction factor k_yz.", "1", "k_yz"),
            Output("k_zy", "Interaction factor k_zy.", "1", "k_zy"),
            Output("k_zz", "Interaction factor k_zz.", "1", "k_zz"),
            Output("axial_ratio_y", "n_y = N_Ed/(χ_y·N_Rk/γ_M1).", "1", "n_y", intermediate=True),
            Output("axial_ratio_z", "n_z = N_Ed/(χ_z·N_Rk/γ_M1).", "1", "n_z", intermediate=True),
        ),
        formulas=(
            "n_y = N_Ed/(χ_y·N_Rk/γ_M1),   n_z = N_Ed/(χ_z·N_Rk/γ_M1);   λ̄_y and λ̄_z are capped at 1.0 below",
            "plastic: k_yy = C_my·(1 + (λ̄_y − 0.2)·n_y),   k_zy = 0.6·k_yy,   k_yz = 0.6·k_zz",
            "plastic, I section: k_zz = C_mz·(1 + (2·λ̄_z − 0.6)·n_z)",
            "plastic, hollow section: k_zz = C_mz·(1 + (λ̄_z − 0.2)·n_z)",
            "elastic: k_yy = C_my·(1 + 0.6·λ̄_y·n_y),   k_zz = C_mz·(1 + 0.6·λ̄_z·n_z)",
            "elastic: k_yz = k_zz,   k_zy = 0.8·k_yy",
            "susceptible, plastic: k_zy = 1 − 0.1·λ̄_z·n_z/(C_mLT − 0.25)",
            "susceptible, plastic, λ̄_z < 0.4: k_zy = 0.6 + λ̄_z ≤ 1 − 0.1·λ̄_z·n_z/(C_mLT − 0.25)",
            "susceptible, elastic: k_zy = 1 − 0.05·λ̄_z·n_z/(C_mLT − 0.25)",
        ),
        assumptions=("Capping the slenderness at 1.0 reproduces the upper and lower bounds written in the tables.",),
        limitations=(
            "Method 1 (Annex A) is not covered.",
            "For I and H sections and rectangular hollow sections under axial compression and uniaxial bending "
            "M_y,Ed, the standard allows k_zy = 0; this calculation returns the general value.",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-4105", "mechanical/G-4108", "mechanical/G-2202"),
        formula=_formula,
    )
)
