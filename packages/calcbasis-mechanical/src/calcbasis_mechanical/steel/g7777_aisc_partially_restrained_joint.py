"""mechanical/G-7777 — riveted or bolted partially restrained beam joints, AISC 342-22 section C5."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7777"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _need(v, names, what):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {what} needs {', '.join(missing)}. No result is returned.",
            hint="Enter the values.",
        )


def _formula(v, ctx):
    kind, depth, thick = v["joint"], v["beam_depth"], v["plate_thickness"]
    out = {}
    out["fastener_shear_moment"] = v["shear_strength"] * depth / 1e3
    pull = min(v["yield_strength"] * v["gross_area"], v["tensile_strength"] * v["net_area"]) * 1e2 / 1e3
    if v["net_area"] > v["gross_area"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the net area is above the gross area. No result is returned.",
            hint="Check the two areas.",
        )
    out["plate_tension_moment"] = pull * (depth + thick) / 1e3
    if kind != "flange_plate":
        _need(v, ("tension_strength", "fastener_distance", "fitting_length"), "an angle or a tee")
        gap, width = v["fastener_distance"], v["fitting_length"]
        if gap <= thick / 2.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the fasteners sit inside the leg or the stem. No result is returned.",
                hint="Check fastener_distance.",
            )
        if kind == "flange_angle":
            out["fastener_tension_moment"] = v["tension_strength"] * (depth + gap) / 1e3
            out["bending_moment"] = (
                width * thick**2 * v["yield_strength"] / (2.0 * (gap - thick / 2.0)) * (depth + gap) / 1e6
            )
        else:
            _need(v, ("tee_flange_thickness",), "a split tee")
            out["fastener_tension_moment"] = v["tension_strength"] * (depth + thick) / 1e3
            out["bending_moment"] = (
                width
                * v["tee_flange_thickness"] ** 2
                * v["yield_strength"]
                / (gap - thick / 2.0)
                * (depth + thick)
                / 1e6
            )
    names = [
        n
        for n in ("fastener_shear_moment", "plate_tension_moment", "fastener_tension_moment", "bending_moment")
        if n in out
    ]
    least = min(names, key=lambda n: out[n])
    out["joint_moment"] = out[least]
    text = {
        "fastener_shear_moment": "shear of the fasteners in the beam flange",
        "plate_tension_moment": "tension in the leg, stem or plate",
        "fastener_tension_moment": "tension in the fasteners to the column",
        "bending_moment": "bending of the angle leg or tee flange",
    }
    ctx.warn(
        "governing_limit_state",
        f"The weakest part is {text[least]}. It sets the factor m and the permitted rotation of the joint.",
    )
    if v["beam_moment"] is not None:
        out["moment_ratio"] = out["joint_moment"] / v["beam_moment"]
    if v["rotational_stiffness"] is not None:
        _need(v, ("beam_inertia", "beam_length"), "the adjusted beam stiffness")
        beam = 200000.0 * v["beam_inertia"] * 1e4
        spring = v["rotational_stiffness"] * 1e6
        out["adjusted_inertia"] = 1.0 / (6.0 / (v["beam_length"] * 1e3 * spring) + 1.0 / beam) / 200000.0 / 1e4
        out["stiffness_ratio"] = out["adjusted_inertia"] / v["beam_inertia"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Riveted or bolted beam joint with flange angles, split tees or flange plates (AISC 342-22)",
        version="1.0.0",
        summary="Expected moment strength of a partially restrained beam-to-column joint in an old steel frame, for each way it can fail, and the reduced beam stiffness that counts the soft joint.",
        keywords=(
            "AISC 342",
            "existing building seismic evaluation",
            "既有结构 抗震评估 AISC 342",
            "riveted clip angle moment connection",
            "top and bottom flange angle connection strength",
            "split tee connection expected strength",
            "partially restrained joint existing frame",
            "PR connection effective beam stiffness",
            "semi-rigid riveted joint",
            "铆接 角钢节点 抗弯",
            "半刚性节点 既有钢框架",
            "T 形件 节点 弯矩",
            "上下翼缘角钢 连接",
        ),
        inputs=(
            Param(
                "joint",
                "flange_angle: angles on the top and bottom flange. split_tee: cut tees on both flanges. flange_plate: plates welded to the column and bolted to the beam.",
                kind="choice",
                choices=("flange_angle", "split_tee", "flange_plate"),
            ),
            Param("beam_depth", "Depth of the beam.", unit="mm", symbol="d_b", **_POS),
            Param(
                "shear_strength",
                "Expected shear strength of all fasteners between one beam flange and its angle, tee or plate.",
                unit="kN",
                symbol="R_v",
                **_POS,
            ),
            Param(
                "plate_thickness",
                "Thickness of the angle, of the tee stem or of the flange plate.",
                unit="mm",
                symbol="t",
                **_POS,
            ),
            Param(
                "gross_area",
                "Gross area of the horizontal leg, stem or plate at one flange.",
                unit="cm^2",
                symbol="A_g",
                **_POS,
            ),
            Param("net_area", "Effective net area of the same part.", unit="cm^2", symbol="A_e", **_POS),
            Param(
                "yield_strength", "Expected yield stress of the angle, tee or plate.", unit="MPa", symbol="F_ye", **_POS
            ),
            Param(
                "tensile_strength",
                "Expected tensile strength of the angle, tee or plate.",
                unit="MPa",
                symbol="F_ue",
                **_POS,
            ),
            Param(
                "tension_strength",
                "Expected tensile strength of all fasteners between the column flange and one angle or tee, less the effect of prying.",
                unit="kN",
                symbol="R_t",
                required=False,
                **_POS,
            ),
            Param(
                "fastener_distance",
                "Angle: distance from the outside of the beam flange to the fasteners in the column. Tee: distance from the middle of the stem to the nearest row of fasteners.",
                unit="mm",
                symbol="b",
                required=False,
                **_POS,
            ),
            Param(
                "fitting_length",
                "Length of the angle or tee along the column flange.",
                unit="mm",
                symbol="w",
                required=False,
                **_POS,
            ),
            Param(
                "tee_flange_thickness",
                "Thickness of the flange of the tee.",
                unit="mm",
                symbol="t_f",
                required=False,
                **_POS,
            ),
            Param(
                "beam_moment",
                "Expected plastic moment of the beam, to compare.",
                unit="kN*m",
                symbol="M_be",
                required=False,
                **_POS,
            ),
            Param(
                "rotational_stiffness",
                "Elastic stiffness of the joint, from tests or analysis.",
                unit="kN*m/rad",
                symbol="K_θ",
                required=False,
                **_POS,
            ),
            Param("beam_inertia", "Moment of inertia of the beam.", unit="cm^4", symbol="I_b", required=False, **_POS),
            Param(
                "beam_length",
                "Length of the beam between the joint centres.",
                unit="m",
                symbol="L",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("joint_moment", "Expected moment strength of the joint.", "kN*m", "M_CE"),
            Output("fastener_shear_moment", "Limit from shear of the fasteners in the beam flange.", "kN*m", "M_1"),
            Output("plate_tension_moment", "Limit from tension in the leg, stem or plate.", "kN*m", "M_2"),
            Output("fastener_tension_moment", "Limit from tension in the fasteners to the column.", "kN*m", "M_3"),
            Output("bending_moment", "Limit from bending of the angle leg or tee flange.", "kN*m", "M_4"),
            Output("moment_ratio", "Strength of the joint over strength of the beam.", "1", "M_CE/M_be"),
            Output("adjusted_inertia", "Moment of inertia of the beam that counts both soft joints.", "cm^4", "I_adj"),
            Output("stiffness_ratio", "Adjusted over real moment of inertia.", "1", "I_adj/I_b", intermediate=True),
        ),
        formulas=(
            "M_CE = min(M_1, M_2, M_3, M_4)",
            "M_1 = R_v·d_b",
            "M_2 = min(F_ye·A_g, F_ue·A_e)·(d_b + t)",
            "angle: M_3 = R_t·(d_b + b), M_4 = w·t²·F_ye/(2·(b − t/2))·(d_b + b)",
            "tee: M_3 = R_t·(d_b + t), M_4 = w·t_f²·F_ye/(b − t/2)·(d_b + t)",
            "I_adj = 1/(6·E/(L·K_θ) + 1/I_b), E = 200000 MPa",
        ),
        assumptions=(
            "The joint is the same at the top and bottom flange.",
            "Both ends of the beam have the same joint.",
            "The web connection carries the shear and adds no moment.",
        ),
        limitations=(
            "AISC 342 works together with ASCE/SEI 41, which sets the seismic hazard, the analysis and the demands. These are inputs.",
            "Use the lower-bound material values and 0.85 of the nominal fastener or weld strength for limit states that are force-controlled.",
            "Welds of flange plates and end plates need their own check. A flange plate or end plate joint counts as rigid if it is at least as strong as the beam.",
            "Prying is not in the bending formula. Take it off the strength of the fasteners in tension.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 342-22, Seismic Provisions for Evaluation and Retrofit of Existing Structural Steel Buildings, August 1, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections C5.2a.2, C5.3a.2 and C5.3b, equations C5-1 and C5-4 to C5-11",
                note="Adjusted beam stiffness and the limit states of flange angles, split tees and flange plates. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7772",
            "mechanical/G-7771",
            "mechanical/G-7776",
        ),
        formula=_formula,
    )
)
