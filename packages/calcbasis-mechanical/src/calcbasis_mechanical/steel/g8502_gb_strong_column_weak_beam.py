"""mechanical/G-8502 — strong column, weak beam check at a steel frame joint, GB 50011 clause 8.2.5 item 1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8502"
ETA = {"grade_1": 1.15, "grade_2": 1.10, "grade_3": 1.05}
AXIAL_EXEMPTION = 0.4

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


def _column(w, fy, n, area, label):
    stress = n * 1e3 / area
    if stress >= fy:
        raise CalcError(
            "out_of_scope",
            f"N/A_c of the {label} column ({stress:.1f} MPa) is not below its yield strength.",
            hint="Check the axial force and the column area: the column has no flexural capacity left.",
        )
    return w * (fy - stress) / 1e6


def _formula(v, ctx):
    eta = ETA[v["seismic_grade"]]
    lower = _column(v["lower_column_modulus"], v["column_yield"], v["lower_axial"], v["lower_area"], "lower")
    upper = 0.0
    if v["upper_column_modulus"] is not None:
        area = v["upper_area"] if v["upper_area"] is not None else v["lower_area"]
        upper = _column(v["upper_column_modulus"], v["column_yield"], v["upper_axial"], area, "upper")
    columns = lower + upper
    beams = eta * v["beam_modulus"] * v["beam_yield"] / 1e6
    hinge = 0.0
    if v["beam_type"] == "reduced_ends":
        if v["hinge_shear_moment"] is None:
            raise CalcError(
                "missing_input",
                "Beams with reduced or enlarged flanges need Σ V_pb·s, the hinge shear times its distance to the column face.",
                hint="Enter hinge_shear_moment, or use beam_type constant if the beams have constant section.",
            )
        hinge = v["hinge_shear_moment"]
    demand = beams + hinge
    out = {
        "ratio": columns / demand,
        "column_capacity": columns,
        "beam_demand": demand,
        "strong_column_factor": eta,
        "lower_column_capacity": lower,
    }
    if v["upper_column_modulus"] is not None:
        out["upper_column_capacity"] = upper
    exempt = v["exemption"] != "none"
    if v["axial_ratio"] is not None and v["axial_ratio"] <= AXIAL_EXEMPTION:
        exempt = True
        ctx.warn(
            "axial_exemption",
            f"The axial compression ratio {v['axial_ratio']:.2f} is not above 0.4, so clause 8.2.5 does not require this check.",
        )
    elif v["exemption"] != "none":
        ctx.warn("exempt_joint", "The joint is in one of the cases that clause 8.2.5 exempts from this check.")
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
        name="Strong column, weak beam check at a steel frame joint (GB 50011)",
        version="1.0.0",
        summary=(
            "Checks the strong column, weak beam rule of GB 50011 clause 8.2.5 at a steel moment frame joint: the "
            "plastic moment capacity of the columns, reduced for axial force, against η times that of the beams, with "
            "η = 1.15, 1.10 or 1.05 for seismic grades 1 to 3. Beams with reduced or enlarged flanges add the hinge "
            "shear times its offset from the column face. The exemptions of the clause are flagged."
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
        ),
        inputs=(
            Param(
                "seismic_grade",
                "Seismic grade (抗震等级) of the frame.",
                kind="choice",
                choices=tuple(ETA),
            ),
            Param("column_yield", "Yield strength of the column steel.", unit="MPa", symbol="f_yc", **_POS),
            Param(
                "lower_column_modulus",
                "Plastic section modulus of the column below the joint.",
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
                "Other exemption of clause 8.2.5: a storey 25 % stronger in shear than the storey above, N2 ≤ φ·A_c·f, "
                "or a joint connected to braces.",
                kind="choice",
                choices=("none", "strong_storey", "low_double_seismic_axial", "braced_joint"),
                default="none",
                default_reason="the check applies",
            ),
        ),  # fmt: skip
        outputs=(
            Output("ratio", "Column capacity over the required beam capacity; at least 1.", "1"),
            Output("column_capacity", "ΣW_pc(f_yc − N/A_c).", "kN*m", "M_c"),
            Output("beam_demand", "η·ΣW_pb·f_yb, plus ΣV_pb·s for reduced ends.", "kN*m", "M_b"),
            Output("strong_column_factor", "η for the seismic grade.", "1", "η"),
            Output("exempt", "1 if the joint is exempt from the check.", "1"),
            Output("lower_column_capacity", "Lower column term.", "kN*m", intermediate=True),
            Output("upper_column_capacity", "Upper column term.", "kN*m", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "ΣW_pc·(f_yc − N/A_c) ≥ η·ΣW_pb·f_yb",
            "reduced or enlarged ends:  ΣW_pc·(f_yc − N/A_c) ≥ Σ(η·W_pb1·f_yb + V_pb·s)",
            "η = 1.15 (grade 1),  1.10 (grade 2),  1.05 (grade 3)",
        ),
        assumptions=(
            "Each column term uses its own axial force from the seismic combination.",
            "The beam moduli are summed over the beams on both sides of the joint.",
        ),
        limitations=(
            "Seismic grade 4 is not covered; clause 8.2.5 gives η only for grades 1 to 3.",
            "Appendix H.2.7 for multi-storey factory buildings uses other factors and is not covered.",
            "The panel zone checks of clause 8.2.5 items 2 and 3 are in G-6008.",
        ),
        sources=(GB_50011,),
        related=("mechanical/G-6008", "mechanical/G-8506"),
        formula=_formula,
    )
)
