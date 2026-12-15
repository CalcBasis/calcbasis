"""mechanical/B-55 — design strengths, bolt pretension and slip coefficients of GB 50017."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/B-55"

GB_50017_DATA = Source(
    title="GB 50017-2017, Standard for design of steel structures: design strengths of steel, welds and bolted "
    "connections (section 4.4), pretension of high-strength bolts and slip coefficients (section 11.4)",
    publisher="Ministry of Housing and Urban-Rural Development of the People's Republic of China",
    year=2017,
    license_status="method_cited",
    note="Individual design values entered as data; no text or complete table is reproduced. The steel strengths, "
    "end-bearing and tensile strengths, bolt strengths, bearing strengths and slip coefficients were compared "
    "with the text of the standard as published by a municipal construction authority (machine-read scan); "
    "bolt pretension and fillet weld strengths with a software vendor's description of the standard. Not "
    "confirmed from the scan: the fillet weld strength of electrode E60 and the absence of a slip coefficient "
    "for wire-brushed Q420 and Q460 surfaces.",
)

# grade: fu, end-bearing strength fce, then (upper thickness limit, f, fv) per thickness range   [mm, MPa]
STEEL: dict[str, tuple[float, float, tuple[tuple[float, float, float], ...]]] = {
    "Q235": (370.0, 320.0, ((16.0, 215.0, 125.0), (40.0, 205.0, 120.0), (100.0, 200.0, 115.0))),
    "Q355": (
        470.0,
        400.0,
        ((16.0, 305.0, 175.0), (40.0, 295.0, 170.0), (63.0, 290.0, 165.0), (80.0, 280.0, 160.0), (100.0, 270.0, 155.0)),
    ),
    "Q390": (490.0, 415.0, ((16.0, 345.0, 200.0), (40.0, 330.0, 190.0), (63.0, 310.0, 180.0), (100.0, 295.0, 170.0))),
    "Q420": (520.0, 440.0, ((16.0, 375.0, 215.0), (40.0, 355.0, 205.0), (63.0, 320.0, 185.0), (100.0, 305.0, 175.0))),
    "Q460": (550.0, 470.0, ((16.0, 410.0, 235.0), (40.0, 390.0, 225.0), (63.0, 355.0, 205.0), (100.0, 340.0, 195.0))),
}
STEEL["Q345"] = STEEL["Q355"]  # the 2017 edition calls this grade Q345; the design values are the same
GRADES = ("Q235", "Q345", "Q355", "Q390", "Q420", "Q460")

# electrode series: fillet weld design strength, and the steel grades it is tabulated with   [MPa]
FILLET = {
    "E43": (160.0, ("Q235",)),
    "E50": (200.0, ("Q345", "Q355", "Q390")),
    "E55": (220.0, ("Q390", "Q420", "Q460")),
    "E60": (240.0, ("Q420", "Q460")),
}

# bolt type: tension, shear, and bearing strength as a column of BEARING   [MPa]
BOLTS = {
    "C-4.6": (170.0, 140.0, "C"),
    "C-4.8": (170.0, 140.0, "C"),
    "AB-5.6": (210.0, 190.0, "AB"),
    "AB-8.8": (400.0, 320.0, "AB"),
    "HS-8.8": (400.0, 250.0, "HS"),
    "HS-10.9": (500.0, 310.0, "HS"),
}
# bearing strength of the connected steel, by kind of bolt   [MPa]
BEARING = {
    "Q235": {"C": 305.0, "AB": 405.0, "HS": 470.0},
    "Q355": {"C": 385.0, "AB": 510.0, "HS": 590.0},
    "Q390": {"C": 400.0, "AB": 530.0, "HS": 615.0},
    "Q420": {"C": 425.0, "AB": 560.0, "HS": 655.0},
    "Q460": {"C": 450.0, "AB": 595.0, "HS": 695.0},
}
BEARING["Q345"] = BEARING["Q355"]

SIZES = ("M16", "M20", "M22", "M24", "M27", "M30")
# design pretension of one high-strength bolt   [kN]
PRETENSION = {
    "8.8": dict(zip(SIZES, (80.0, 125.0, 150.0, 175.0, 230.0, 280.0), strict=True)),
    "10.9": dict(zip(SIZES, (100.0, 155.0, 190.0, 225.0, 290.0, 355.0), strict=True)),
}
# faying surface: slip coefficient for (Q235, Q345/Q355/Q390, Q420/Q460); None = not tabulated
SLIP = {
    "grit_blasted": (0.45, 0.45, 0.45),
    "shot_blasted": (0.40, 0.40, 0.40),
    "wire_brushed_or_clean_mill_scale": (0.30, 0.35, None),
}
_SLIP_COLUMN = {"Q235": 0, "Q345": 1, "Q355": 1, "Q390": 1, "Q420": 2, "Q460": 2}


def _reject(problem: str, hint: str) -> CalcError:
    return CalcError(
        "out_of_scope",
        f"{CALC_ID} does not apply to these inputs: {problem}. No result is returned.",
        hint=hint,
    )


def steel_strengths(grade: str, thickness: float) -> tuple[float, float, float, float]:
    """(f, fv, fce, fu) in MPa for a steel grade and a thickness in mm."""
    ultimate, end_bearing, ranges = STEEL[grade]
    for limit, strength, shear in ranges:
        if thickness <= limit:
            return strength, shear, end_bearing, ultimate
    raise _reject(
        f"thickness {thickness:g} mm is above the {ranges[-1][0]:g} mm covered for {grade}",
        "Take the design strength of thicker material from the standard or from tests.",
    )


def _formula(v, ctx):
    grade = v["steel_grade"]
    strength, shear, end_bearing, ultimate = steel_strengths(grade, v["thickness"])
    out = {
        "design_strength": strength,
        "design_shear_strength": shear,
        "end_bearing_strength": end_bearing,
        "tensile_strength": ultimate,
        "butt_weld_compression_strength": strength,
        "butt_weld_tension_strength_grade_1_2": strength,
        # quality grade 3: 0.85 f, which the standard lists rounded to 5 MPa
        "butt_weld_tension_strength_grade_3": 5.0 * round(0.85 * strength / 5.0),
        "butt_weld_shear_strength": shear,
    }
    if grade == "Q345":
        ctx.warn("grade_renamed", "Q345 is the name used in the 2017 edition; the grade is now called Q355.")
    electrode = v["electrode"]
    if electrode is not None:
        fillet, grades = FILLET[electrode]
        if grade not in grades:
            fitting = ", ".join(name for name, (_, allowed) in FILLET.items() if grade in allowed)
            raise _reject(
                f"electrode series {electrode} is not tabulated with steel {grade}",
                f"For {grade} use {fitting}.",
            )
        out["fillet_weld_strength"] = fillet
    bolt = v["bolt_type"]
    if bolt is not None:
        tension, bolt_shear, column = BOLTS[bolt]
        out["bolt_tension_strength"] = tension
        out["bolt_shear_strength"] = bolt_shear
        out["bolt_bearing_strength"] = BEARING[grade][column]
    size = v["bolt_size"]
    if size is not None:
        if bolt not in ("HS-8.8", "HS-10.9"):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: bolt_size is used for the pretension of a high-strength bolt, so bolt_type must be "
                "HS-8.8 or HS-10.9.",
                hint="Give bolt_type HS-8.8 or HS-10.9, or leave bolt_size out.",
            )
        out["bolt_pretension"] = PRETENSION[bolt.split("-")[1]][size] * 1000.0
    surface = v["faying_surface"]
    if surface is not None:
        slip = SLIP[surface][_SLIP_COLUMN[grade]]
        if slip is None:
            raise _reject(
                f"no slip coefficient is tabulated for a {surface} surface on {grade}",
                "Blast the faying surfaces, or determine the slip coefficient by test.",
            )
        out["slip_coefficient"] = slip
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Design strengths, bolt pretension and slip coefficients (GB 50017 data)",
        version="1.0.0",
        summary=(
            "Looks up the design values that the GB 50017 checks need: design strength of the steel in tension, "
            "compression and bending, in shear and in end bearing for grades Q235 to Q460 by thickness; design "
            "strengths of butt welds and fillet welds; tension, shear and bearing design strengths of ordinary "
            "and bearing-type high-strength bolts; the design pretension of high-strength bolts M16 to M30; and "
            "the slip coefficient of the faying surface. These are the inputs of mechanical/B-28, B-29, W-16 "
            "and W-24."
        ),
        keywords=(
            "GB 50017",
            "design strength",
            "Q235",
            "Q355",
            "Q345",
            "weld design strength",
            "bolt design strength",
            "pretension",
            "slip coefficient",
            "钢材强度设计值",
            "焊缝强度设计值",
            "螺栓强度设计值",
            "预拉力",
            "抗滑移系数",
        ),
        inputs=(
            Param(
                "steel_grade",
                "Steel grade of the connected parts: Q235, Q355 (Q345 in the 2017 edition), Q390, Q420 or Q460.",
                kind="choice",
                choices=GRADES,
            ),
            Param(
                "thickness",
                "Thickness of the part (for a section, of the element considered). The design strength drops in "
                "steps with thickness.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "electrode",
                "Electrode series of the weld metal for manual welding (E43, E50, E55, E60). Optional: if given, "
                "the fillet weld design strength is returned.",
                kind="choice",
                choices=tuple(FILLET),
                required=False,
            ),
            Param(
                "bolt_type",
                "Kind of bolt. C-4.6 or C-4.8: ordinary bolt of product grade C. AB-5.6 or AB-8.8: ordinary bolt "
                "of product grade A or B. HS-8.8 or HS-10.9: high-strength bolt (the strengths apply to the "
                "bearing-type connection). Optional: if given, the bolt design strengths are returned.",
                kind="choice",
                choices=tuple(BOLTS),
                required=False,
            ),
            Param(
                "bolt_size",
                "Size of the high-strength bolt, M16 to M30. Optional: if given with bolt_type HS-8.8 or "
                "HS-10.9, the design pretension is returned.",
                kind="choice",
                choices=SIZES,
                required=False,
            ),
            Param(
                "faying_surface",
                "Treatment of the faying surfaces of a slip-critical joint: grit_blasted (hard quartz sand or "
                "angular cast steel grit), shot_blasted (shot or sand blasting), or "
                "wire_brushed_or_clean_mill_scale. Optional: if given, the slip coefficient is returned.",
                kind="choice",
                choices=tuple(SLIP),
                required=False,
            ),
        ),
        outputs=(
            Output("design_strength", "Design strength of the steel in tension, compression and bending.", "MPa", "f"),
            Output("design_shear_strength", "Design shear strength of the steel.", "MPa", "f_v"),
            Output("end_bearing_strength", "Design end-bearing strength (planed and fitted end).", "MPa", "f_ce"),
            Output("tensile_strength", "Minimum tensile strength of the steel.", "MPa", "f_u"),
            Output("fillet_weld_strength", "Design strength of fillet welds (only with electrode).", "MPa", "f_f^w"),
            Output("butt_weld_compression_strength", "Design compressive strength of butt welds.", "MPa", "f_c^w"),
            Output(
                "butt_weld_tension_strength_grade_1_2",
                "Design tensile strength of butt welds of quality grade 1 or 2.",
                "MPa",
                "f_t^w",
            ),
            Output(
                "butt_weld_tension_strength_grade_3", "Design tensile strength of butt welds of quality grade 3.", "MPa"
            ),
            Output("butt_weld_shear_strength", "Design shear strength of butt welds.", "MPa", "f_v^w"),
            Output(
                "bolt_tension_strength", "Design tensile strength of the bolt (only with bolt_type).", "MPa", "f_t^b"
            ),
            Output("bolt_shear_strength", "Design shear strength of the bolt (only with bolt_type).", "MPa", "f_v^b"),
            Output(
                "bolt_bearing_strength",
                "Design bearing strength of the connected steel at the bolt (only with bolt_type).",
                "MPa",
                "f_c^b",
            ),
            Output("bolt_pretension", "Design pretension of one high-strength bolt (only with bolt_size).", "N", "P"),
            Output("slip_coefficient", "Slip coefficient of the faying surfaces (only with faying_surface).", "1", "μ"),
        ),
        formulas=(
            "table look-up by steel grade and thickness",
            "f_t^w (grade 3) = 0.85 · f, rounded to 5 MPa",
        ),
        assumptions=(
            "Steel, welding consumables and bolts conform to the product standards that GB 50017 refers to.",
            "Butt welds are full penetration welds; for quality grade 3 only the tensile strength is reduced.",
            "The thickness of the thicker connected part governs the weld values.",
        ),
        limitations=(
            "Grades Q235, Q355 (Q345), Q390, Q420 and Q460 up to 100 mm. No Q345GJ, cast steel, rivets, anchor "
            "bolts or bolts in space-grid joints.",
            "Fillet weld strengths are returned only for the electrode and steel combinations listed here; "
            "automatic and semi-automatic welding with matching wire and flux uses the same values.",
            "Slip coefficients for coated or otherwise treated surfaces must be determined by test.",
            "The values were compared with a published scan of the standard, read by machine. Two items "
            "could not be read from it and rest on memory: the fillet weld strength for electrode E60, and "
            "that no slip coefficient is tabulated for wire-brushed Q420 and Q460 surfaces.",
        ),
        sources=(GB_50017_DATA,),
        related=("mechanical/B-28", "mechanical/B-29", "mechanical/W-16", "mechanical/W-24"),
        formula=_formula,
    )
)
