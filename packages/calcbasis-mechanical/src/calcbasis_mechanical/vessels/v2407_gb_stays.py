"""mechanical/V-2407 — stayed plates and stays: plate thickness, stay load and stay area (GB/T 150.3 clause 7.12)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-2407"
ARRANGEMENTS = ("regular", "irregular")
# attachment -> stay constant K of the standard's table of typical stay structures
CONSTANTS = {
    "stay_tube_in_jacket": 2.2,
    "welded_stay": 2.2,
    "welded_stay_recessed": 2.0,
    "threaded_nuts_washers_both_sides": 3.2,
    "threaded_nuts_washer_outside": 2.8,
}
WELDED = ("stay_tube_in_jacket", "welded_stay", "welded_stay_recessed")
JACKET_PRESSURE_LIMIT = 1.6
JACKET_PLATE_LIMIT = 12.0
WELDED_PLATE_LIMIT = 30.0
BOLTED_MINIMUM = 8.0
LOAD_FACTOR = 1.1
WELD_FACTOR = 1.4
PITCH_DIAMETERS = 30.0
TOL = 1e-9

GB1503 = Source(
    title="GB/T 150.3-2024, Pressure vessels, Part 3: Design, clause 7.12 (stayed structures)",
    publisher="SAC (Standardization Administration of China)",
    license_status="method_cited",
    note="Read from the standard: clauses 7.12.3 to 7.12.6 with formulas (7-58) and (7-59), the stay constants "
    "and conditions of table 7-13, and the rule for irregular patterns in 7.12.3.3. The verification cases are "
    "separate arithmetic on these formulas; no published worked example was found to compare with. For an "
    "irregular pattern whose support points are of different kinds the standard averages the constants of its "
    "table 7-14; give that average as stay_constant. The standard's text is not reproduced here.",
)


def _formula(v, ctx):
    p, s_plate = v["pressure"], v["allowable_stress_plate"]
    attachment, k_given = v["attachment"], v["stay_constant"]
    if v["arrangement"] == "regular":
        l1, l2 = v["horizontal_pitch"], v["vertical_pitch"]
        if l1 is None or l2 is None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a regular pattern needs horizontal_pitch and vertical_pitch.",
                hint="Give the two centre distances, and diagonal_pitch for a staggered pattern.",
            )
        pitch = max(l1, l2, v["diagonal_pitch"] or 0.0)
        area = v["support_area"] if v["support_area"] is not None else l1 * l2
    else:
        d_c = v["circle_diameter"]
        if d_c is None or v["support_area"] is None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: an irregular pattern needs circle_diameter and support_area.",
                hint="Give the largest circle through three neighbouring support points with no stay inside, "
                "and the plate area carried by the stay.",
            )
        pitch = d_c / math.sqrt(2.0)
        area = v["support_area"]
    k = k_given if k_given is not None else CONSTANTS[attachment]
    t_plate = pitch * math.sqrt(p / (s_plate * k))
    out = {"stay_constant_used": k, "calculation_pitch": pitch}
    if attachment not in WELDED and t_plate < BOLTED_MINIMUM:
        t_plate = BOLTED_MINIMUM
        ctx.warn(
            "minimum_thickness_governs",
            f"The {BOLTED_MINIMUM:g} mm minimum for plates with stays that are not welded governs.",
        )
    out["plate_thickness"] = t_plate
    if attachment == "stay_tube_in_jacket" and k_given is None:
        if p > JACKET_PRESSURE_LIMIT * (1.0 + TOL) or t_plate > JACKET_PLATE_LIMIT * (1.0 + TOL):
            ctx.warn(
                "outside_stay_tube_conditions",
                f"The constant 2.2 for stay tubes in a jacket is given for a jacket pressure up to "
                f"{JACKET_PRESSURE_LIMIT:g} MPa and a jacket plate up to {JACKET_PLATE_LIMIT:g} mm.",
            )
    if attachment == "welded_stay" and k_given is None and t_plate > WELDED_PLATE_LIMIT * (1.0 + TOL):
        ctx.warn(
            "outside_welded_stay_conditions",
            f"The constant 2.2 for welded bar or plate stays is given for plates up to {WELDED_PLATE_LIMIT:g} mm.",
        )
    holes = v["hole_area"] or 0.0
    if holes >= area:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the hole area {holes:g} mm² is not below the supported "
            f"area {area:g} mm².",
            hint="Check the two areas.",
        )
    load = p * (area - holes)
    a_req = LOAD_FACTOR * load / v["allowable_stress_stay"]
    out.update(stay_load=load, stay_area=a_req, weld_shear_area=WELD_FACTOR * a_req)
    if v["stay_section_area"] is not None:
        out["stay_area_ratio"] = a_req / v["stay_section_area"]
        if a_req > v["stay_section_area"] * (1.0 + TOL):
            ctx.warn("stay_too_small", f"The stay needs {a_req:.4g} mm² but has {v['stay_section_area']:g} mm².")
    if v["stay_diameter"] is not None:
        out["pitch_to_diameter"] = pitch / v["stay_diameter"]
        if pitch > PITCH_DIAMETERS * v["stay_diameter"] * (1.0 + TOL):
            ctx.warn("pitch_above_limit", f"The pitch is above {PITCH_DIAMETERS:g} stay diameters.")
    return out


def _pos(name, text, unit, symbol, required=True):
    return Param(name, text, unit=unit, symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Stayed plates and stays (GB/T 150.3)",
        version="1.0.0",
        summary=(
            "Required thickness of a flat or shell plate supported by stays, the load on one stay, its required "
            "cross-section and the weld shear area, to GB/T 150.3-2024 clause 7.12, for regular and irregular "
            "stay patterns and the standard's typical stay attachments."
        ),
        keywords=(
            "stayed plate",
            "stay bolt",
            "stay rod area",
            "stay pitch",
            "GB/T 150.3 7.12",
            "拉撑结构",
            "拉撑杆",
            "拉杆截面积",
            "拉撑间距",
            "受拉撑的平板",
        ),
        inputs=(
            _pos("pressure", "Calculation pressure on the stayed plate.", "MPa", "p_c"),
            Param(
                "arrangement",
                "regular: stays in rows, square or staggered. irregular: the pitch follows from the largest "
                "circle through three neighbouring support points. No default.",
                kind="choice",
                choices=ARRANGEMENTS,
            ),
            Param(
                "attachment",
                "stay_tube_in_jacket: stay tube or plate welded between vessel and jacket. welded_stay: bar or "
                "plate stay welded through the plate with a fillet or full-penetration weld. "
                "welded_stay_recessed: bar stay set into a recess and fillet welded. "
                "threaded_nuts_washers_both_sides: threaded stay through the plate with nut and washer inside "
                "and outside. threaded_nuts_washer_outside: nuts on both sides, washer outside only. No default.",
                kind="choice",
                choices=tuple(CONSTANTS),
            ),
            _pos("allowable_stress_plate", "Allowable stress of the plate at design temperature.", "MPa", "[σ]_p^t"),
            _pos("allowable_stress_stay", "Allowable stress of the stay at design temperature.", "MPa", "[σ]_g^t"),
            _pos("horizontal_pitch", "Centre distance of the stays in a row. For regular.", "mm", "L_1", False),
            _pos("vertical_pitch", "Distance between rows. For regular.", "mm", "L_2", False),
            _pos("diagonal_pitch", "Diagonal centre distance of a staggered pattern (optional).", "mm", "L_3", False),
            _pos(
                "circle_diameter",
                "Largest circle through three neighbouring support points with no stay inside. For irregular.",
                "mm",
                "d_c",
                False,
            ),
            _pos(
                "support_area",
                "Plate area carried by one stay, bounded by the perpendicular bisectors to its neighbours. "
                "Needed for irregular; for regular it is taken as L_1·L_2 unless given.",
                "mm^2",
                "A_s",
                False,
            ),
            Param(
                "hole_area",
                "Total area of holes inside the support area, for perforated plates (optional).",
                unit="mm^2",
                symbol="A_h",
                required=False,
                hard_min=0.0,
            ),
            _pos(
                "stay_constant",
                "Stay constant to use instead of the attachment's value, for irregular patterns whose support "
                "points are of different kinds (optional).",
                "1",
                "K",
                False,
            ),
            _pos("stay_section_area", "Cross-section of the stay as built (optional).", "mm^2", "a_act", False),
            _pos("stay_diameter", "Diameter of the stay (optional), for the pitch limit.", "mm", "d", False),
        ),
        outputs=(
            Output("plate_thickness", "Required thickness of the stayed plate, without allowances.", "mm", "δ_p"),
            Output("stay_area", "Required cross-section of one stay.", "mm^2", "a"),
            Output("stay_load", "Load carried by one stay.", "N", "W"),
            Output("weld_shear_area", "Least shear area of the stay's fillet welds.", "mm^2", "A_w"),
            Output("stay_area_ratio", "Required over actual stay cross-section; 1 or less passes.", "1", "a/a_act"),
            Output("calculation_pitch", "Pitch used for the plate thickness.", "mm", "L", True),
            Output("stay_constant_used", "Stay constant used.", "1", "K", True),
            Output("pitch_to_diameter", "Pitch over stay diameter; normally at most 30.", "1", "L/d", True),
        ),  # fmt: skip
        formulas=(
            "L = max(L_1, L_2, L_3)   (regular);   L = d_c/√2   (irregular)",
            "δ_p = L·√(p_c/([σ]_p^t·K))",
            "W = p_c·(A_s − A_h)",
            "a = 1.1·W/[σ]_g^t;   A_w ≥ 1.4·a",
        ),
        assumptions=(
            "K by attachment: 2.2 for stay tubes in a jacket and for welded bar or plate stays, 2.0 for welded "
            "stays set in a recess, 3.2 for threaded stays with nuts and washers on both sides, 2.8 with the "
            "washer outside only.",
            "For a regular pattern the plate area carried by one stay is the product of the two pitches.",
        ),
        limitations=(
            "Stays that are not welded need a plate of at least 8 mm; the result is raised to that.",
            "The conditions of the constants (jacket pressure up to 1.6 MPa and jacket plate up to 12 mm for "
            "stay tubes, plate up to 30 mm for welded stays, washer size and thickness for threaded stays) are "
            "only partly checked; see the warnings.",
            "A jacketed vessel's walls also have to meet the internal-pressure and external-pressure rules.",
            "Diagonal stays and their weld geometry are not covered beyond the weld shear area.",
        ),
        sources=(GB1503,),
        related=("mechanical/V-2406", "mechanical/V-2505", "mechanical/V-2501"),
        formula=_formula,
    )
)
