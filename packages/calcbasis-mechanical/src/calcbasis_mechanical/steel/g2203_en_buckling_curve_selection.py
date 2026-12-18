"""mechanical/G-2203 — choice of the buckling curve for flexural buckling, EN 1993-1-1 table 6.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2203"

CURVES = ("a0", "a", "b", "c", "d")
ALPHA = {"a0": 0.13, "a": 0.21, "b": 0.34, "c": 0.49, "d": 0.76}
SECTIONS = (
    "rolled_i",
    "welded_i",
    "hollow_hot_finished",
    "hollow_cold_formed",
    "welded_box",
    "welded_box_thick_welds",
    "channel_tee_solid",
    "angle",
)

EN_1993 = Source(
    title="EN 1993-1-1, Eurocode 3: Design of steel structures — General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="6.3.1.2, tables 6.1 and 6.2 (2005 edition)",
    note="Selection of the buckling curve by cross-section type, axis of buckling, flange thickness and steel "
    "grade, and the imperfection factor of each curve. Method cited; the table is not reproduced. "
    "Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-18.",
)


def _missing(name: str, why: str) -> CalcError:
    return CalcError("missing_input", f"{CALC_ID}: this section type needs {name} ({why}).", hint=f"Give {name}.")


def select(section: str, axis: str | None, ratio: float | None, tf: float | None, s460: bool) -> str:
    if section in ("rolled_i", "welded_i"):
        if axis is None:
            raise _missing("axis", "the curve differs between the y-y and z-z axes")
        if tf is None:
            raise _missing("flange_thickness", "the curve depends on the flange thickness")
    if section == "rolled_i":
        if ratio is None:
            raise _missing("depth_to_width", "the curve depends on h/b")
        if ratio > 1.2:
            if tf <= 40.0:
                return "a0" if s460 else ("a" if axis == "y" else "b")
            if tf <= 100.0:
                return "a" if s460 else ("b" if axis == "y" else "c")
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: table 6.2 has no curve for a rolled section with "
                f"h/b > 1.2 and a flange thicker than 100 mm ({tf:g} mm). No result is returned.",
                hint="Such sections are outside the table; use test-based or conservative values (curve d).",
            )
        if tf <= 100.0:
            return "a" if s460 else ("b" if axis == "y" else "c")
        return "c" if s460 else "d"
    if section == "welded_i":
        if tf <= 40.0:
            return "b" if axis == "y" else "c"
        return "c" if axis == "y" else "d"
    if section == "hollow_hot_finished":
        return "a0" if s460 else "a"
    if section in ("hollow_cold_formed", "welded_box_thick_welds", "channel_tee_solid"):
        return "c"
    return "b"  # welded_box, angle


def _formula(v, ctx):
    curve = select(v["section_type"], v["axis"], v["depth_to_width"], v["flange_thickness"], v["steel_grade"] == "S460")
    return {"curve_index": float(CURVES.index(curve)), "imperfection_factor": ALPHA[curve]}


register(
    Calculation(
        id=CALC_ID,
        name="Buckling curve selection for columns (EN 1993-1-1 table 6.2)",
        version="1.0.0",
        summary=(
            "Buckling curve (a0, a, b, c or d) and imperfection factor α for flexural buckling of a steel "
            "column by EN 1993-1-1 table 6.2, from the type of cross-section, the axis of buckling, the depth "
            "to width ratio, the flange thickness and whether the steel is S460. It covers rolled and welded I "
            "sections, hot-finished and cold-formed hollow sections, welded boxes, channels, tees, solid "
            "sections and angles. The curve goes into the buckling resistance N_b,Rd (G-2202)."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "buckling curve selection",
            "table 6.2",
            "imperfection factor alpha",
            "curve a0 a b c d",
            "column buckling",
            "欧标",
            "屈曲曲线",
            "屈曲曲线选用",
            "缺陷系数",
            "压杆稳定",
            "柱子曲线",
        ),
        inputs=(
            Param(
                "section_type",
                "rolled_i: rolled I or H section. welded_i: welded I or H section. hollow_hot_finished and "
                "hollow_cold_formed: circular, square or rectangular hollow sections. welded_box: welded box "
                "section in general. welded_box_thick_welds: welded box with weld throat a > 0.5·t_f, "
                "b/t_f < 30 and h/t_w < 30. channel_tee_solid: channels, tees and solid sections. angle: angles.",
                kind="choice",
                choices=SECTIONS,
            ),
            Param(
                "steel_grade",
                "S235_to_S420: grades S235, S275, S355 and S420. S460: grade S460, which gets a more favourable "
                "curve for rolled and hot-finished sections. No default: it depends on the steel.",
                kind="choice",
                choices=("S235_to_S420", "S460"),
            ),
            Param(
                "axis",
                "Axis about which the section buckles: y (major axis) or z (minor axis). Needed for I and H sections.",
                kind="choice",
                choices=("y", "z"),
                required=False,
            ),
            Param(
                "depth_to_width",
                "h/b, overall depth over flange width. Needed for rolled I and H sections.",
                symbol="h/b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flange_thickness",
                "Flange thickness. Needed for I and H sections.",
                unit="mm",
                symbol="t_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("curve_index", "Buckling curve: 0 for a0, 1 for a, 2 for b, 3 for c, 4 for d.", "1"),
            Output("imperfection_factor", "Imperfection factor of the curve.", "1", "α"),
        ),
        formulas=(
            "rolled I, h/b > 1.2, t_f ≤ 40 mm: y-y a, z-z b;   S460: a0, a0",
            "rolled I, h/b > 1.2, 40 < t_f ≤ 100 mm: y-y b, z-z c;   S460: a, a",
            "rolled I, h/b ≤ 1.2, t_f ≤ 100 mm: y-y b, z-z c;   S460: a, a",
            "rolled I, h/b ≤ 1.2, t_f > 100 mm: d, d;   S460: c, c",
            "welded I, t_f ≤ 40 mm: y-y b, z-z c;   t_f > 40 mm: y-y c, z-z d",
            "hollow sections: hot finished a (S460: a0); cold formed c",
            "welded box: b in general; c with thick welds (a > 0.5·t_f, b/t_f < 30, h/t_w < 30)",
            "channels, tees and solid sections: c;   angles: b",
            "α = 0.13 (a0), 0.21 (a), 0.34 (b), 0.49 (c), 0.76 (d)",
        ),
        assumptions=("The member is of uniform section and the table's section families apply as described.",),
        limitations=(
            "Flexural buckling only; lateral-torsional buckling has its own curve tables (6.4 and 6.5).",
            "Rolled sections with h/b > 1.2 and flanges thicker than 100 mm are outside the table.",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-2202", "mechanical/G-2201", "mechanical/G-1403"),
        formula=_formula,
    )
)
