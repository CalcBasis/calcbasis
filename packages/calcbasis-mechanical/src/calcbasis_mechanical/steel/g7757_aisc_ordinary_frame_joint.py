"""mechanical/G-7757 — beam joint of ordinary and intermediate moment frames, AISC 341-22 sections E1.6 and E2.6."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7757"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    kind, strength = v["joint"], v["connection_strength"]
    plastic = v["yield_strength"] * v["plastic_modulus"] / 1e3
    out = {"plastic_moment": plastic}
    if kind == "ordinary_pr":
        if strength is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a partially restrained joint needs its nominal moment strength. No result is returned.",
                hint="Enter connection_strength.",
            )
        member = plastic if v["column_plastic_moment"] is None else v["column_plastic_moment"]
        out["least_strength"] = 0.5 * member
        moment = 1.1 * v["ry"] * strength
    else:
        if v["column_plastic_moment"] is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the column moment only counts for partially restrained joints of one-storey frames. No result is returned.",
                hint="Leave out column_plastic_moment.",
            )
        moment = 1.1 * v["ry"] * plastic
        out["least_strength"] = moment if kind == "ordinary_fr" else 0.8 * plastic
    out["seismic_shear"] = 2.0 * moment / v["length"]
    out["joint_shear"] = out["seismic_shear"] + v["gravity_shear"]
    out["end_moment"] = moment
    if strength is not None:
        out["strength_ratio"] = strength / out["least_strength"]
        if out["strength_ratio"] < 1.0 - 1e-9:
            ctx.warn("joint_too_weak", "The moment strength of the joint is below the least value.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Beam joint of ordinary and intermediate moment frames: least strength and shear (AISC 341-22)",
        version="1.0.0",
        summary="Moment strength and shear that a beam-to-column joint needs in ordinary moment frames, with rigid or partially restrained joints, and in intermediate moment frames.",
        keywords=(
            "AISC 341",
            "seismic provisions",
            "抗震 美标 AISC 341",
            "ordinary moment frame connection",
            "intermediate moment frame connection",
            "OMF IMF",
            "1.1RyMp connection",
            "partially restrained moment connection seismic",
            "普通抗弯框架 节点",
            "中等抗弯框架 节点",
            "半刚性节点 抗震 美标",
            "AISC 341 E1 E2",
        ),
        inputs=(
            Param(
                "joint",
                "ordinary_fr: ordinary moment frame, rigid joint. ordinary_pr: ordinary moment frame, partially restrained joint. intermediate: intermediate moment frame.",
                kind="choice",
                choices=("ordinary_fr", "ordinary_pr", "intermediate"),
            ),
            Param("plastic_modulus", "Plastic modulus of the beam.", unit="cm^3", symbol="Z_b", **_POS),
            Param("yield_strength", "Specified minimum yield stress of the beam.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "ry",
                "Expected over specified minimum yield stress, from Table A3.2 of AISC 341.",
                unit="1",
                symbol="R_y",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "length",
                "Ordinary frame: clear length of the beam between the columns. Intermediate frame: distance between the plastic hinges.",
                unit="m",
                symbol="L_c",
                **_POS,
            ),
            Param(
                "gravity_shear",
                "Shear at the joint from the gravity loads of the seismic load combination, factored.",
                unit="kN",
                symbol="V_g",
                default=0.0,
                default_reason="No gravity load.",
                hard_min=0.0,
            ),
            Param(
                "connection_strength",
                "Moment strength of the joint: design strength for ordinary_fr, nominal strength for ordinary_pr, measured strength at a drift of 0.02 rad for intermediate.",
                unit="kN*m",
                symbol="M_n",
                required=False,
                **_POS,
            ),
            Param(
                "column_plastic_moment",
                "Plastic moment of the column, only for partially restrained joints of one-storey frames. It then replaces that of the beam.",
                unit="kN*m",
                symbol="M_pc",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("least_strength", "Least moment strength of the joint.", "kN*m", "M_min"),
            Output("joint_shear", "Required shear of the joint.", "kN", "V_r"),
            Output("strength_ratio", "Moment strength of the joint over the least value. It must reach 1.", "1", "R"),
            Output("seismic_shear", "Shear from the end moments alone.", "kN", "E_cl", intermediate=True),
            Output("end_moment", "End moment that sets the shear.", "kN*m", "M_e", intermediate=True),
            Output("plastic_moment", "Plastic moment of the beam.", "kN*m", "M_p", intermediate=True),
        ),
        formulas=(
            "M_p = F_y·Z_b",
            "ordinary_fr: M_min = M_e = 1.1·R_y·M_p",
            "ordinary_pr: M_min = 0.5·M_p (one storey: 0.5·M_pc), M_e = 1.1·R_y·M_n",
            "intermediate: M_min = 0.8·M_p at 0.02 rad, M_e = 1.1·R_y·M_p",
            "E_cl = 2·M_e/L_c, V_r = E_cl + V_g",
            "R = M_n/M_min ≥ 1",
        ),
        assumptions=(
            "Strength design (LRFD) only.",
            "The same moment acts at both ends of the beam, in the same direction of rotation.",
        ),
        limitations=(
            "A rigid joint of an ordinary frame may also follow the standard details of section E1.6b(c), or be designed for the largest moment that the system can deliver. Those ways are not covered.",
            "Joints of intermediate frames need a prequalified type of AISC 358 or tests. This page does not replace that.",
            "Continuity plates, the panel zone and lateral bracing need their own checks.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 341-22, Seismic Provisions for Structural Steel Buildings, September 26, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections E1.6b, E1.6c, E2.6b and E2.6d, equations E1-1 and E2-1",
                note="Required strength of beam-to-column joints. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7729",
            "mechanical/G-7758",
            "mechanical/G-7748",
            "mechanical/G-6001",
        ),
        formula=_formula,
    )
)
