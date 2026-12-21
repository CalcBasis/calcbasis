"""mechanical/G-8502 — strong column, weak beam check at a steel frame joint, GB 50011 8.2.5 and GB 50017 17.2.5."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g8510_gb_performance_coefficient import OVERSTRENGTH

CALC_ID = "mechanical/G-8502"
ETA = {"grade_1": 1.15, "grade_2": 1.10, "grade_3": 1.05}
AXIAL_EXEMPTION = 0.4
CLASS_FACTOR = {"S1": 1.0, "S2": 1.0, "S3": 1.1, "S4": 1.1}
EXEMPTIONS = {
    "gb50011": ("strong_storey", "low_double_seismic_axial", "braced_joint"),
    "gb50017": ("top_storey", "strong_storey", "weak_columns_20pct", "braced_joint", "ductility_v"),
}

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50011 = Source(
    title="GB/T 50011-2010 (2024 edition), Standard for seismic design of buildings (建筑抗震设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="8.2.5 item 1, expressions (8.2.5-1) and (8.2.5-2)",
    note="Full plastic capacities at a frame joint: ΣW_pc(f_yc − N/A_c) ≥ η·ΣW_pb·f_yb for beams of constant "
    "section, and ΣW_pc(f_yc − N/A_c) ≥ Σ(η·W_pb1·f_yb + V_pb·s) for beams with reduced or enlarged flanges at the "
    "ends, where s is the distance from the plastic hinge to the column face. Strong column factor η = 1.15, 1.10 "
    "and 1.05 for seismic grades 1, 2 and 3. Exempt: a storey whose shear capacity is 25 % above the storey above; "
    "a column with axial compression ratio not above 0.4, or with N2 ≤ φ·A_c·f where N2 is the combined axial force "
    "under twice the seismic action; joints connected to braces. Method cited; text not reproduced. Checked against "
    "a public online copy of GB/T 50011-2010 (2024 edition) on 2026-12-21.",
)

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="17.2.5 items 1 and 2, expressions (17.2.5-1) to (17.2.5-4); table 17.2.2-3",
    note="Seismic performance-based design: ΣW_Ec(f_yc − N_p/A_c) ≥ η_y·ΣW_Eb·f_yb for column sections of width-to-"
    "thickness class S1 or S2 and ≥ 1.1·η_y·ΣW_Eb·f_yb for S3 or S4; beams with changed flanges at the ends: "
    "η_y·(ΣW_Eb1·f_yb + V_pb·s), times 1.1 for S3 or S4. W_E by table 17.2.2-2; N_p is the column axial force of "
    "the performance combination (17.2.3-1). η_y by table 17.2.2-3 with the beam as the plastic zone and the column "
    "as the elastic zone: plastic Q235 with elastic Q235 1.15, with Q345 or higher 1.2; plastic Q345 or Q345GJ "
    "with elastic Q235 1.05, with Q345 or higher 1.1; tubes in the plastic zone × 1.1. Exempt (item 2): single-storey frames and top-storey columns; "
    "regular frames whose storey shear capacity is 25 % above the storey above; columns failing the rule that "
    "together give at most 20 % of the storey shear capacity; columns connected to braces; axial ratio N_p/N_y not "
    "above 0.4 with sections of class S3 or better; columns meeting the capacity of member ductility class V. "
    "Method cited; text not reproduced. Checked against a public online copy of GB 50017-2017 on 2026-12-21.",
)


def _column(w, fy, n, area, label):
    stress = n * 1e3 / area
    if stress >= fy:
        raise CalcError(
            "out_of_scope",
            f"N/A_c of the {label} column ({stress:.1f} MPa) is not below its yield strength.",
            hint="Check the axial force and the column area: the column has no flexural capacity left.",
        )
    return w * (fy - stress) / 1e6


def _factor(v):
    """Strong column factor and overstrength for the chosen standard."""
    if v["code"] == "gb50011":
        if v["seismic_grade"] is None:
            raise CalcError(
                "missing_input",
                "GB 50011 needs the seismic grade of the frame.",
                hint="Enter seismic_grade grade_1, grade_2 or grade_3.",
            )
        return ETA[v["seismic_grade"]], None
    if v["column_class"] is None:
        raise CalcError(
            "missing_input",
            "GB 50017 needs the width-to-thickness class of the column section.",
            hint="Enter column_class S1, S2, S3 or S4.",
        )
    if v["overstrength"] is not None:
        eta_y = v["overstrength"]
    else:
        eta_y = OVERSTRENGTH[(v["column_steel"], v["beam_steel"])]
    return CLASS_FACTOR[v["column_class"]] * eta_y, eta_y


def _formula(v, ctx):
    code = v["code"]
    if v["exemption"] != "none" and v["exemption"] not in EXEMPTIONS[code]:
        raise CalcError(
            "invalid_value",
            f"Exemption {v['exemption']} is not one of the cases of the chosen standard.",
            hint="GB 50011: "
            + ", ".join(EXEMPTIONS["gb50011"])
            + ". GB 50017: "
            + ", ".join(EXEMPTIONS["gb50017"])
            + ".",
        )
    eta, eta_y = _factor(v)
    lower = _column(v["lower_column_modulus"], v["column_yield"], v["lower_axial"], v["lower_area"], "lower")
    upper = 0.0
    if v["upper_column_modulus"] is not None:
        area = v["upper_area"] if v["upper_area"] is not None else v["lower_area"]
        upper = _column(v["upper_column_modulus"], v["column_yield"], v["upper_axial"], area, "upper")
    columns = lower + upper
    beams = v["beam_modulus"] * v["beam_yield"] / 1e6
    hinge = 0.0
    if v["beam_type"] == "reduced_ends":
        if v["hinge_shear_moment"] is None:
            raise CalcError(
                "missing_input",
                "Beams with reduced or enlarged flanges need Σ V_pb·s, the hinge shear times its distance to the column face.",
                hint="Enter hinge_shear_moment, or use beam_type constant if the beams have constant section.",
            )
        hinge = v["hinge_shear_moment"]
    demand = eta * (beams + hinge) if code == "gb50017" else eta * beams + hinge
    out = {
        "ratio": columns / demand,
        "column_capacity": columns,
        "beam_demand": demand,
        "strong_column_factor": eta,
        "lower_column_capacity": lower,
    }
    if v["upper_column_modulus"] is not None:
        out["upper_column_capacity"] = upper
    if eta_y is not None:
        out["overstrength"] = eta_y
    clause = "8.2.5" if code == "gb50011" else "17.2.5"
    exempt = v["exemption"] != "none"
    low_axial = v["axial_ratio"] is not None and v["axial_ratio"] <= AXIAL_EXEMPTION
    if low_axial and code == "gb50017" and v["column_class"] == "S4":
        low_axial = False
        ctx.warn(
            "axial_exemption_needs_s3",
            "GB 50017 exempts columns with axial ratio up to 0.4 only when the section is class S3 or better.",
        )
    if low_axial:
        exempt = True
        ctx.warn(
            "axial_exemption",
            f"The axial compression ratio {v['axial_ratio']:.2f} is not above 0.4, so clause {clause} does not require this check.",
        )
    elif v["exemption"] != "none":
        ctx.warn("exempt_joint", f"The joint is in one of the cases that clause {clause} exempts from this check.")
    out["exempt"] = 1.0 if exempt else 0.0
    if out["ratio"] < 1.0 and not exempt:
        ctx.warn(
            "weak_column",
            f"The columns reach only {out['ratio']:.2f} of the required capacity: the joint is not strong column, weak beam.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Strong column, weak beam check at a steel frame joint (GB 50011, GB 50017)",
        version="1.1.0",
        summary=(
            "Checks the strong column, weak beam rule of GB 50011 clause 8.2.5 at a steel moment frame joint: the "
            "plastic moment capacity of the columns, reduced for axial force, against η times that of the beams, with "
            "η = 1.15, 1.10 or 1.05 for seismic grades 1 to 3. Beams with reduced or enlarged flanges add the hinge "
            "shear times its offset from the column face. The exemptions of the clause are flagged. Option gb50017 "
            "applies GB 50017 clause 17.2.5 instead: the factor is the steel overstrength η_y, times 1.1 for column "
            "sections of class S3 or S4."
        ),
        keywords=(
            "strong column weak beam",
            "column beam moment ratio",
            "GB 50011 steel frame",
            "seismic steel moment frame joint",
            "强柱弱梁",
            "强柱系数",
            "钢框架 抗震 节点",
            "柱梁全塑性承载力",
            "GB 50017 17.2.5",
            "超强系数 柱端",
        ),
        inputs=(
            Param(
                "code",
                "Standard: GB 50011 clause 8.2.5, or GB 50017 clause 17.2.5 (performance-based seismic design).",
                kind="choice",
                choices=("gb50011", "gb50017"),
                default="gb50011",
                default_reason="the check of version 1.0.0",
            ),
            Param(
                "seismic_grade",
                "Seismic grade (抗震等级) of the frame; GB 50011 only.",
                kind="choice",
                choices=tuple(ETA),
                required=False,
            ),
            Param(
                "column_class",
                "Width-to-thickness class of the column section, S1 to S4; GB 50017 only.",
                kind="choice",
                choices=tuple(CLASS_FACTOR),
                required=False,
            ),
            Param(
                "column_steel",
                "Steel of the column (elastic zone) for η_y; Q345 stands for Q345 and higher.",
                kind="choice",
                choices=("Q235", "Q345"),
                default="Q345",
                default_reason="the common column steel",
            ),
            Param(
                "beam_steel",
                "Steel of the beam (plastic zone) for η_y; Q345 stands for Q345 and Q345GJ.",
                kind="choice",
                choices=("Q235", "Q345"),
                default="Q345",
                default_reason="the common beam steel",
            ),
            Param(
                "overstrength",
                "Steel overstrength factor η_y, to override table 17.2.2-3, for example f_y,act/f_y from tests.",
                symbol="η_y",
                required=False,
                **_POS,
            ),
            Param("column_yield", "Yield strength of the column steel.", unit="MPa", symbol="f_yc", **_POS),
            Param(
                "lower_column_modulus",
                "Plastic section modulus of the column below the joint (W_E of table 17.2.2-2 for GB 50017).",
                unit="mm**3",
                symbol="W_pc,l",
                **_POS,
            ),
            Param(
                "lower_axial",
                "Axial compression of the column below the joint in the seismic combination.",
                unit="kN",
                symbol="N_l",
                hard_min=0.0,
            ),
            Param("lower_area", "Section area of the column below the joint.", unit="mm**2", symbol="A_c,l", **_POS),
            Param(
                "upper_column_modulus",
                "Plastic section modulus of the column above the joint; leave out at a roof joint.",
                unit="mm**3",
                symbol="W_pc,u",
                required=False,
                **_POS,
            ),
            Param(
                "upper_axial",
                "Axial compression of the column above the joint in the seismic combination.",
                unit="kN",
                symbol="N_u",
                default=0.0,
                default_reason="zero when there is no column above",
                hard_min=0.0,
            ),
            Param(
                "upper_area",
                "Section area of the column above the joint.",
                unit="mm**2",
                symbol="A_c,u",
                required=False,
                default=None,
                default_reason="the area of the column below",
                **_POS,
            ),
            Param(
                "beam_type",
                "Beams of constant section, or beams with reduced or enlarged flanges at the ends.",
                kind="choice",
                choices=("constant", "reduced_ends"),
                default="constant",
                default_reason="expression (8.2.5-1) for beams of constant section",
            ),
            Param(
                "beam_modulus",
                "Sum of the plastic section moduli of the beams framing into the joint; at the plastic hinge section "
                "for beams with reduced or enlarged ends.",
                unit="mm**3",
                symbol="ΣW_pb",
                **_POS,
            ),
            Param("beam_yield", "Yield strength of the beam steel.", unit="MPa", symbol="f_yb", **_POS),
            Param(
                "hinge_shear_moment",
                "Sum over the beams of the plastic hinge shear times the distance from the hinge to the column face.",
                unit="kN*m",
                symbol="ΣV_pb·s",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "axial_ratio",
                "Axial compression ratio of the column, to test the exemption at 0.4.",
                symbol="n",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "exemption",
                "Other exemption. GB 50011 8.2.5: strong_storey, low_double_seismic_axial (N2 ≤ φ·A_c·f) or "
                "braced_joint. GB 50017 17.2.5: top_storey (also single-storey frames), strong_storey, "
                "weak_columns_20pct, braced_joint or ductility_v.",
                kind="choice",
                choices=(
                    "none",
                    "strong_storey",
                    "low_double_seismic_axial",
                    "braced_joint",
                    "top_storey",
                    "weak_columns_20pct",
                    "ductility_v",
                ),
                default="none",
                default_reason="the check applies",
            ),
        ),  # fmt: skip
        outputs=(
            Output("ratio", "Column capacity over the required beam capacity; at least 1.", "1"),
            Output("column_capacity", "ΣW_pc(f_yc − N/A_c).", "kN*m", "M_c"),
            Output("beam_demand", "η·ΣW_pb·f_yb, plus ΣV_pb·s for reduced ends.", "kN*m", "M_b"),
            Output("strong_column_factor", "η for the seismic grade; for GB 50017 η_y or 1.1·η_y.", "1", "η"),
            Output("overstrength", "η_y (GB 50017).", "1", "η_y", intermediate=True),
            Output("exempt", "1 if the joint is exempt from the check.", "1"),
            Output("lower_column_capacity", "Lower column term.", "kN*m", intermediate=True),
            Output("upper_column_capacity", "Upper column term.", "kN*m", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "ΣW_pc·(f_yc − N/A_c) ≥ η·ΣW_pb·f_yb",
            "reduced or enlarged ends:  ΣW_pc·(f_yc − N/A_c) ≥ Σ(η·W_pb1·f_yb + V_pb·s)",
            "η = 1.15 (grade 1),  1.10 (grade 2),  1.05 (grade 3)",
            "GB 50017:  ΣW_Ec·(f_yc − N_p/A_c) ≥ k·η_y·ΣW_Eb·f_yb",
            "changed ends:  ΣW_Ec·(f_yc − N_p/A_c) ≥ k·η_y·(ΣW_Eb1·f_yb + V_pb·s)",
            "k = 1.0 (S1, S2),  1.1 (S3, S4)",
        ),
        assumptions=(
            "Each column term uses its own axial force from the seismic combination.",
            "The beam moduli are summed over the beams on both sides of the joint.",
            "For GB 50017, η_y takes the beam as the plastic zone and the column as the elastic zone of table "
            "17.2.2-3, as clause 17.2.2 directs.",
        ),
        limitations=(
            "Seismic grade 4 is not covered; clause 8.2.5 gives η only for grades 1 to 3.",
            "For tube beams the 1.1 factor of table 17.2.2-3 is not applied; enter η_y as overstrength instead.",
            "For GB 50017 the section moduli W_E and the axial force N_p of the performance combination are inputs.",
            "Appendix H.2.7 for multi-storey factory buildings uses other factors and is not covered.",
            "The panel zone checks of clause 8.2.5 items 2 and 3 are in G-6008.",
        ),
        sources=(GB_50011, GB_50017),
        related=("mechanical/G-6008", "mechanical/G-8506", "mechanical/G-8510"),
        formula=_formula,
    )
)
