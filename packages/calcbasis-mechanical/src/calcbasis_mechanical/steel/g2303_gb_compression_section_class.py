"""mechanical/G-2303 — section classes a to d of axially compressed members, GB 50017 tables 7.2.1-1 and 7.2.1-2."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g2302_gb_axial_stability import stability_factor

CALC_ID = "mechanical/G-2303"

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures",
    publisher="MOHURD",
    license_status="method_cited",
    section="7.2.1, tables 7.2.1-1 (t < 40 mm) and 7.2.1-2 (t ≥ 40 mm) with their notes; appendix D",
    note="t < 40 mm: rolled round tube a/a; rolled I or H section b/h ≤ 0.8 a/b, b/h > 0.8 a*/b*; rolled equal angle "
    "a*/a*; welded I or T with flame-cut flanges, welded tube, rolled channel, T, double angle and cross sections, "
    "rolled or welded box with plate width-to-thickness ratio > 20, other welded built-up and lattice sections b/b; "
    "welded I or T with rolled or sheared flange edges b/c; welded cross with rolled or sheared plate edges and "
    "rolled or welded box with ratio ≤ 20 c/c. a* is b for Q235 and a for Q345 to Q460; b* is c for Q235 and b for "
    "Q345 to Q460. t ≥ 40 mm: rolled I or H b/c (t < 80 mm), c/d (t ≥ 80 mm); welded I with flame-cut flanges b/b, "
    "with rolled or sheared flanges c/d; welded box b/b (ratio > 20), c/c (ratio ≤ 20). Checked against a public "
    "online copy of the text of GB 50017-2017 on 2026-12-19.",
)

GRADE_FY = {"Q235": 235.0, "Q345": 345.0, "Q355": 355.0, "Q390": 390.0, "Q420": 420.0, "Q460": 460.0}
CODE = {"a": 1.0, "b": 2.0, "c": 3.0, "d": 4.0}
SECTIONS = (
    "rolled_round_tube",
    "rolled_i_or_h",
    "rolled_equal_angle",
    "welded_i_or_t",
    "welded_round_tube",
    "rolled_channel_t_angles_cross",
    "box",
    "welded_cross",
    "welded_built_up_other",
    "lattice",
)


def classes(section, thickness, grade, depth_ratio=None, edges="flame_cut", plate_ratio=None):
    """(class about x, class about y) as letters; raises CalcError when the table has no row for the case."""

    def star(c):
        if c == "a*":
            return "b" if grade == "Q235" else "a"
        if c == "b*":
            return "c" if grade == "Q235" else "b"
        return c

    def need(name, value):
        if value is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: this section needs {name}. No result is returned.",
                hint="See the input descriptions.",
            )
        return value

    if thickness < 40.0:
        if section == "rolled_round_tube":
            pair = ("a", "a")
        elif section == "rolled_i_or_h":
            pair = ("a", "b") if need("depth_ratio", depth_ratio) <= 0.8 else ("a*", "b*")
        elif section == "rolled_equal_angle":
            pair = ("a*", "a*")
        elif section == "welded_i_or_t":
            pair = ("b", "b") if edges == "flame_cut" else ("b", "c")
        elif section == "welded_cross":
            pair = ("b", "b") if edges == "flame_cut" else ("c", "c")
        elif section == "box":
            pair = ("b", "b") if need("plate_ratio", plate_ratio) > 20.0 else ("c", "c")
        else:
            pair = ("b", "b")
        return star(pair[0]), star(pair[1])
    if section == "rolled_i_or_h":
        return ("b", "c") if thickness < 80.0 else ("c", "d")
    if section == "welded_i_or_t":
        return ("b", "b") if edges == "flame_cut" else ("c", "d")
    if section == "box":
        return ("b", "b") if need("plate_ratio", plate_ratio) > 20.0 else ("c", "c")
    raise CalcError(
        "out_of_scope",
        f"{CALC_ID}: table 7.2.1-2 (t ≥ 40 mm) has no row for {section}. No result is returned.",
        hint="Table 7.2.1-2 covers rolled I or H sections, welded I sections and welded box sections only.",
    )


def _formula(v, ctx):
    section, t = v["section_type"], v["thickness"]
    if section == "welded_i_or_t" and t >= 40.0:
        ctx.warn("welded_i_thick", "For t ≥ 40 mm table 7.2.1-2 gives the row for welded I sections.")
    cx, cy = classes(section, t, v["steel_grade"], v["depth_ratio"], v["flange_edges"], v["plate_ratio"])
    out = {"class_x": CODE[cx], "class_y": CODE[cy]}
    lx, ly = v["slenderness_x"], v["slenderness_y"]
    if lx is not None or ly is not None:
        fy = v["yield_strength"] if v["yield_strength"] is not None else GRADE_FY[v["steel_grade"]]
        k = math.sqrt(fy / v["elastic_modulus"]) / math.pi
        phis = []
        if lx is not None:
            out["stability_factor_x"] = stability_factor(lx * k, cx)
            phis.append(out["stability_factor_x"])
        if ly is not None:
            out["stability_factor_y"] = stability_factor(ly * k, cy)
            phis.append(out["stability_factor_y"])
        out["stability_factor"] = min(phis)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Section class a, b, c, d of axially compressed members (GB 50017 tables 7.2.1-1, 7.2.1-2)",
        version="1.0.0",
        summary=(
            "Section class a, b, c or d about each axis of an axially compressed member to GB 50017 tables 7.2.1-1 "
            "and 7.2.1-2, from the section type, plate thickness, steel grade, b/h of rolled I sections, flange edge "
            "preparation and box plate width-to-thickness ratio, with the stability factor φ about each axis when "
            "the slenderness is given."
        ),
        keywords=(
            "GB 50017 section classification compression a b c d",
            "column curve class table 7.2.1",
            "buckling curve selection Chinese code",
            "国标",
            "轴心受压构件截面分类",
            "截面类别 a b c d",
            "稳定系数",
            "表7.2.1",
        ),
        inputs=(
            Param(
                "section_type",
                "rolled_round_tube, rolled_i_or_h, rolled_equal_angle, welded_i_or_t, welded_round_tube, "
                "rolled_channel_t_angles_cross, box (rolled or welded), welded_cross, welded_built_up_other or lattice.",
                kind="choice",
                choices=SECTIONS,
            ),
            Param(
                "thickness",
                "Plate thickness t (the thickest plate of the section).",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "steel_grade",
                "Steel grade, for the a* and b* classes (Q355 is treated as Q345).",
                kind="choice",
                choices=tuple(GRADE_FY),
            ),
            Param(
                "depth_ratio",
                "b/h of a rolled I or H section (flange width over depth).",
                symbol="b/h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flange_edges",
                "Edges of the flanges or plates of welded sections: flame_cut, or rolled_or_sheared.",
                kind="choice",
                choices=("flame_cut", "rolled_or_sheared"),
                default="flame_cut",
                default_reason="flame-cut edges, the more common case for welded plates",
            ),
            Param(
                "plate_ratio",
                "Plate width-to-thickness ratio of a box section.",
                symbol="b/t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("slenderness_x", "Slenderness λ_x about x, for φ_x.", symbol="λ_x", required=False, hard_min=0.0),
            Param("slenderness_y", "Slenderness λ_y about y, for φ_y.", symbol="λ_y", required=False, hard_min=0.0),
            Param(
                "yield_strength",
                "Yield strength f_y for λ_n; the nominal value of the grade when not given.",
                unit="MPa",
                symbol="f_y",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus E.",
                unit="MPa",
                symbol="E",
                default=206000.0,
                default_reason="206 × 10³ MPa, GB 50017 table 4.4.8",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("class_x", "Section class about x: 1 = a, 2 = b, 3 = c, 4 = d.", "1", "class_x"),
            Output("class_y", "Section class about y: 1 = a, 2 = b, 3 = c, 4 = d.", "1", "class_y"),
            Output("stability_factor", "Smaller of φ_x and φ_y.", "1", "φ"),
            Output("stability_factor_x", "φ_x from appendix D for class_x.", "1", "φ_x", intermediate=True),
            Output("stability_factor_y", "φ_y from appendix D for class_y.", "1", "φ_y", intermediate=True),
        ),
        formulas=(
            "class from table 7.2.1-1 (t < 40 mm) or 7.2.1-2 (t ≥ 40 mm), about x and about y",
            "a* = b for Q235, a for Q345 to Q460;   b* = c for Q235, b for Q345 to Q460",
            "λ_n = (λ/π)·√(f_y/E),   φ from appendix D (see mechanical/G-2302)",
        ),
        assumptions=(
            "Q355 (GB/T 1591-2018) is treated as Q345, the name used in the notes of table 7.2.1-1.",
            "Without f_y the nominal yield strength of the grade is used for λ_n; thick plates have a lower f_y.",
            "The class code is numeric: 1 = a, 2 = b, 3 = c, 4 = d.",
        ),
        limitations=(
            "Sections without an axis of symmetry and with the shear centre off the centroid take the class of a "
            "similar symmetric section (unequal angles as equal angles), else class c (note 2); choose the type "
            "accordingly.",
            "The figures of the tables are summarised by section_type; check the row against the standard.",
            "Members that may use post-buckling strength are not covered (7.2.1).",
        ),
        sources=(GB_50017,),
        formula=_formula,
    )
)
