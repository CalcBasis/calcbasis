"""mechanical/G-4105 — members in bending and axial compression, EN 1993-1-1 clause 6.3.3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4105"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993 = Source(
    title="EN 1993-1-1:2005, Eurocode 3: Design of steel structures, Part 1-1: General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="6.3.3, equations (6.61) and (6.62)",
    note="Interaction formulae for uniform members in bending and axial compression, with the reduction factors "
    "χ_y, χ_z, χ_LT and the interaction factors k_yy, k_yz, k_zy, k_zz of Annex A or B. Method cited; text not "
    "reproduced. "
    "Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-18.",
)


def _formula(v, ctx):
    g = v["gamma_m1"]
    n, n_rk = v["design_axial"], v["axial_resistance"]
    my, my_rk = v["design_moment_y"], v["moment_resistance_y"]
    mz = v["design_moment_z"] or 0.0
    y_minor = z_minor = 0.0
    if mz > 0.0:
        missing = [k for k in ("moment_resistance_z", "k_yz", "k_zz") if v[k] is None]
        if missing:
            raise CalcError(
                "missing_input",
                f"{CALC_ID} needs {', '.join(missing)} when design_moment_z is given. No result is returned.",
                hint="Give M_z,Rk and the interaction factors k_yz and k_zz.",
            )
        mz_rd = v["moment_resistance_z"] / g
        y_minor, z_minor = v["k_yz"] * mz / mz_rd, v["k_zz"] * mz / mz_rd
    my_rd = v["chi_lt"] * my_rk / g
    u_y = n / (v["chi_y"] * n_rk / g) + v["k_yy"] * my / my_rd + y_minor
    u_z = n / (v["chi_z"] * n_rk / g) + v["k_zy"] * my / my_rd + z_minor
    out = {"utilization": max(u_y, u_z), "utilization_y": u_y, "utilization_z": u_z}
    if out["utilization"] > 1.0:
        ctx.warn(
            "stability_exceeded", f"The member check fails: the larger of the two formulae gives {max(u_y, u_z):.2f}."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Beam-column buckling interaction (EN 1993-1-1 6.3.3)",
        version="1.0.0",
        summary=(
            "Buckling check of a uniform steel member under axial compression and bending by EN 1993-1-1 clause "
            "6.3.3, equations (6.61) and (6.62): N_Ed/(χ_y·N_Rk/γ_M1) + k_yy·M_y,Ed/(χ_LT·M_y,Rk/γ_M1) + "
            "k_yz·M_z,Ed/(M_z,Rk/γ_M1) ≤ 1 and the same with χ_z, k_zy and k_zz. The reduction factors come from "
            "clauses 6.3.1 and 6.3.2 (G-2202, G-3104) and the interaction factors from Annex B (G-4107)."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "6.3.3",
            "6.61",
            "6.62",
            "beam-column",
            "interaction formula",
            "interaction factors",
            "欧标",
            "压弯构件",
            "压弯构件稳定",
            "相关公式",
            "相互作用系数",
        ),
        inputs=(
            Param("design_axial", "Design axial compression.", unit="kN", symbol="N_Ed", hard_min=0.0),
            Param(
                "design_moment_y",
                "Largest design moment about the y-y axis along the member.",
                unit="kN*m",
                symbol="M_y,Ed",
                hard_min=0.0,
            ),
            Param(
                "axial_resistance",
                "Characteristic resistance to axial force, N_Rk = A·f_y (class 1 to 3).",
                unit="kN",
                symbol="N_Rk",
                **_POS,
            ),
            Param(
                "moment_resistance_y",
                "Characteristic moment resistance about y-y, M_y,Rk = W_y·f_y with the plastic modulus for class 1 "
                "and 2 and the elastic modulus for class 3.",
                unit="kN*m",
                symbol="M_y,Rk",
                **_POS,
            ),
            Param(
                "chi_y", "Flexural buckling reduction factor about y-y (G-2202).", symbol="χ_y", hard_max=1.0, **_POS
            ),
            Param(
                "chi_z", "Flexural buckling reduction factor about z-z (G-2202).", symbol="χ_z", hard_max=1.0, **_POS
            ),
            Param("k_yy", "Interaction factor k_yy (G-4107).", symbol="k_yy", **_POS),
            Param("k_zy", "Interaction factor k_zy (G-4107).", symbol="k_zy", **_POS),
            Param(
                "chi_lt",
                "Lateral-torsional buckling reduction factor (G-3104 or G-3105).",
                symbol="χ_LT",
                default=1.0,
                default_reason="members not susceptible to lateral-torsional buckling, such as hollow sections",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "design_moment_z",
                "Largest design moment about the z-z axis. Optional.",
                unit="kN*m",
                symbol="M_z,Ed",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "moment_resistance_z",
                "Characteristic moment resistance about z-z. Needed with design_moment_z.",
                unit="kN*m",
                symbol="M_z,Rk",
                required=False,
                **_POS,
            ),
            Param(
                "k_yz", "Interaction factor k_yz. Needed with design_moment_z.", symbol="k_yz", required=False, **_POS
            ),
            Param(
                "k_zz", "Interaction factor k_zz. Needed with design_moment_z.", symbol="k_zz", required=False, **_POS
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
            Output("utilization", "The larger of the two formulae; at most 1.0 to pass.", "1"),
            Output("utilization_y", "Value of equation (6.61).", "1"),
            Output("utilization_z", "Value of equation (6.62).", "1"),
        ),
        formulas=(
            "(6.61): N_Ed/(χ_y·N_Rk/γ_M1) + k_yy·M_y,Ed/(χ_LT·M_y,Rk/γ_M1) + k_yz·M_z,Ed/(M_z,Rk/γ_M1) ≤ 1",
            "(6.62): N_Ed/(χ_z·N_Rk/γ_M1) + k_zy·M_y,Ed/(χ_LT·M_y,Rk/γ_M1) + k_zz·M_z,Ed/(M_z,Rk/γ_M1) ≤ 1",
        ),
        assumptions=("Uniform member of doubly symmetric section, class 1, 2 or 3.",),
        limitations=(
            "Class 4 sections, with effective properties and the extra moments from the shift of the centroid, "
            "are not covered.",
            "The resistance of the cross-sections at the member ends is a separate check (G-4101).",
        ),
        sources=(EN_1993,),
        related=(
            "mechanical/G-4107",
            "mechanical/G-4108",
            "mechanical/G-2202",
            "mechanical/G-3104",
            "mechanical/G-4101",
        ),
        formula=_formula,
    )
)
