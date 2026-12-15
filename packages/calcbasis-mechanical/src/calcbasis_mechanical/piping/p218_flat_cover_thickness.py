"""mechanical/P-218 — thickness of flat closures and bolted flat covers (ASME VIII-1 UG-34 form)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p201_b313_wall_thickness import ALLOWABLE, ALLOWANCES, PRESSURE, QUALITY

CALC_ID = "mechanical/P-218"

UG34 = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII Division 1, UG-34, unstayed flat heads and covers",
    license_status="method_cited",
    note="t = d·√(C·P/(S·E)) for welded and integral circular flat heads, and t = d·√(C·P/(S·E) + 1.9·W·h_G/"
    "(S·E·d³)) for a circular cover bolted on with a gasket inside the bolt circle, where W is the total bolt "
    "load and h_G the radial distance from the bolt circle to the gasket reaction. The factor C depends on "
    "the attachment detail (about 0.17 for an integral forged head with a generous corner radius, 0.33·m but "
    "not less than 0.20 for the common welded details, 0.3 for a bolted cover); it is a required input here "
    "because it must be read from the code figure for the actual detail. The first formula was checked on "
    "2026-12-15 against a university summary of the code rules (University of Washington ME 356, Table 9.3); "
    "the bolted form and the C values are restated from general knowledge of the code and were not read "
    "against the current edition.",
    url="https://faculty.washington.edu/vkumar/me356/pv_rules.pdf",
)
B313_CLOSURE = Source(
    title="ASME B31.3, Process Piping, para. 304.4 (closures) and 304.5.2 (blind flanges)",
    license_status="method_cited",
    note="The piping code sends closures that are not listed components to the pressure vessel code rules for "
    "flat heads, with the piping allowable stress and the allowances added. Restated from general knowledge "
    "of the code, not read against the current edition.",
)


def _formula(v, ctx):
    p, d, c_att = v["design_pressure"], v["cover_diameter"], v["attachment_factor"]
    se = v["allowable_stress"] * v["quality_factor"]
    w, hg = v["bolt_load"], v["gasket_moment_arm"]
    if (w is None) != (hg is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: bolt_load and gasket_moment_arm go together; give both for a bolted cover or neither "
            "for a welded or integral flat head.",
            hint="h_G is half the difference between the bolt circle diameter and the gasket reaction diameter.",
        )
    term = c_att * p / se
    if w is not None:
        bolting = 1.9 * w * hg / (se * d**3)
        term += bolting
    t = d * math.sqrt(term)
    if t > d / 4.0:
        ctx.warn(
            "thick_plate",
            f"The thickness ({t:.1f} mm) is more than a quarter of the diameter; thin-plate bending no longer "
            "describes the cover and the result is conservative at best.",
        )
    out = {"pressure_design_thickness": t, "minimum_required_thickness": t + v["allowances"]}
    if w is not None:
        out["bolting_share"] = 100.0 * bolting / term
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flat closure and bolted flat cover thickness",
        version="1.0.0",
        summary=(
            "Minimum thickness of a circular flat end closure by the ASME VIII-1 UG-34 formula "
            "t = d·√(C·P/(S·E)), and of a bolted flat cover or non-standard blind flange with the edge moment "
            "of the bolt load added, t = d·√(C·P/(S·E) + 1.9·W·h_G/(S·E·d³))."
        ),
        keywords=(
            "flat head thickness",
            "flat end cap",
            "blind flange thickness",
            "bolted cover",
            "UG-34",
            "closure thickness",
            "平盖厚度",
            "盲法兰厚度",
            "平封头",
        ),
        inputs=(
            PRESSURE,
            Param(
                "cover_diameter",
                "d: inside diameter of the shell for a welded or integral flat head; diameter of the gasket load "
                "reaction for a bolted cover.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "attachment_factor",
                "Factor C for the way the head is attached, from the code figure for the actual detail (0.17 "
                "integral forged with corner radius, 0.20 to 0.33 welded details, 0.3 bolted cover). No default.",
                symbol="C",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=0.1,
                soft_max=0.75,
                range_reason="the code figure gives values between 0.10 and 0.75.",
            ),
            ALLOWABLE,
            QUALITY,
            ALLOWANCES,
            Param(
                "bolt_load",
                "Total bolt load W for a bolted cover (the larger of the operating and gasket seating loads, "
                "each with its own allowable stress in a full check).",
                unit="N",
                symbol="W",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "gasket_moment_arm",
                "h_G: radial distance from the bolt circle to the gasket load reaction.",
                unit="mm",
                symbol="h_G",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("minimum_required_thickness", "Minimum required thickness including allowances.", "mm", "t_m"),
            Output("pressure_design_thickness", "Thickness before allowances.", "mm", "t", intermediate=True),
            Output(
                "bolting_share",
                "Share of the term under the root that comes from the bolt load moment.",
                "percent",
                intermediate=True,
            ),
        ),
        formulas=(
            "t = d·√(C·P/(S·E))   (welded or integral flat head)",
            "t = d·√(C·P/(S·E) + 1.9·W·h_G/(S·E·d³))   (bolted cover)",
            "t_m = t + c",
        ),
        assumptions=(
            "Circular, unstayed flat plate of uniform thickness under uniform pressure.",
            "E is the joint efficiency of a weld within the plate itself; 1.0 for a cover cut from one plate.",
        ),
        limitations=(
            "C must come from the code figure for the actual attachment; the weld sizes and corner radii that "
            "figure requires are not checked.",
            "One bolt load only: the code checks operating and gasket seating conditions separately, each with "
            "its own allowable stress. Run it for both and take the thicker.",
            "Not for noncircular covers, covers with openings, or standard blind flanges, which are used at "
            "their pressure-temperature rating (mechanical/P-113). Blanks between flanges are in mechanical/P-217.",
        ),
        sources=(UG34, B313_CLOSURE),
        related=("mechanical/P-217", "mechanical/P-219", "mechanical/P-113", "mechanical/P-201"),
        formula=_formula,
    )
)
