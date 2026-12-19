"""mechanical/G-2007 — tie plates and connector spacing of built-up tension members, AISC 360 section D4."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2007"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_D4 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter D, section D4 (built-up members)",
    publisher="AISC",
    license_status="method_cited",
    section="D4",
    note="Tie plates on open sides of built-up tension members: length not less than two-thirds of the distance "
    "between the lines of welds or fasteners connecting them to the components; thickness not less than "
    "one-fiftieth of that distance; longitudinal spacing of intermittent welds or fasteners at tie plates not "
    "more than 6 in. (150 mm). User Note: the spacing of connectors between components should preferably "
    "limit the slenderness of any component between connectors to 300. Spacing of connectors between "
    "elements in continuous contact is in J3.5 (not covered). Method cited; text not reproduced. Checked "
    "against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-19; the 2022 edition was not "
    "read.",
)
MAX_SPACING = 150.0


def _formula(v, ctx):
    g = v["line_distance"]
    min_length, min_thickness = 2.0 * g / 3.0, g / 50.0
    out = {"min_length": min_length, "min_thickness": min_thickness, "max_spacing": MAX_SPACING}
    failed = []
    if v["plate_length"] < min_length - 1e-9:
        failed.append(f"length {v['plate_length']:g} mm < 2/3 of {g:g} mm = {min_length:.1f} mm")
    if v["plate_thickness"] < min_thickness - 1e-9:
        failed.append(f"thickness {v['plate_thickness']:g} mm < {g:g}/50 = {min_thickness:.2f} mm")
    if v["connector_spacing"] > MAX_SPACING + 1e-9:
        failed.append(f"connector spacing {v['connector_spacing']:g} mm > 150 mm")
    out["requirements_met"] = 0.0 if failed else 1.0
    if failed:
        ctx.warn("tie_plate_rule_not_met", "D4 limits not met: " + "; ".join(failed) + ".")
    given = [v[n] is not None for n in ("component_length", "component_radius")]
    if all(given):
        slender = v["component_length"] / v["component_radius"]
        out["component_slenderness"] = slender
        if slender > 300.0:
            ctx.warn(
                "component_slenderness_above_300",
                f"L/r of a component between connectors is {slender:.0f}, above the 300 the User Note prefers.",
            )
    elif any(given):
        ctx.warn(
            "component_check_skipped",
            "Give both component_length and component_radius to check the component slenderness.",
        )
    return out


def _p(name, description, unit, symbol, **k):
    return Param(name, description, unit=unit, symbol=symbol, **_POS, **k)


register(
    Calculation(
        id=CALC_ID,
        name="Tie plates of built-up tension members (AISC 360 D4)",
        version="1.0.0",
        summary=(
            "Checks the tie plates on the open sides of a built-up tension member by AISC 360 section D4: length "
            "at least two-thirds of the distance between the lines of welds or fasteners, thickness at least "
            "one-fiftieth of it, and connectors at the tie plates no more than 150 mm apart. Optionally checks "
            "that each component's slenderness between connectors stays within 300."
        ),
        keywords=(
            "AISC 360",
            "D4",
            "built-up tension member",
            "tie plate",
            "batten plate tension",
            "connector spacing",
            "美标",
            "组合受拉构件",
            "缀板",
            "连接件间距",
        ),
        inputs=(
            _p(
                "line_distance",
                "Distance between the lines of welds or fasteners that connect the tie plate to the components.",
                "mm",
                "g",
            ),
            _p("plate_length", "Length of the tie plate along the member.", "mm", "l_p"),
            _p("plate_thickness", "Thickness of the tie plate.", "mm", "t_p"),
            _p(
                "connector_spacing",
                "Longitudinal spacing of the intermittent welds or fasteners at the tie plates.",
                "mm",
                "s",
            ),
            _p(
                "component_length",
                "Distance between connectors along one component. Optional.",
                "mm",
                "L",
                required=False,
            ),
            _p("component_radius", "Least radius of gyration of one component. Optional.", "mm", "r_i", required=False),
        ),
        outputs=(
            Output("requirements_met", "1 when the D4 tie plate limits are met, otherwise 0.", "1"),
            Output("min_length", "Least tie plate length, 2g/3.", "mm"),
            Output("min_thickness", "Least tie plate thickness, g/50.", "mm"),
            Output("max_spacing", "Largest connector spacing at tie plates, 150 mm.", "mm"),
            Output(
                "component_slenderness", "L/r of one component between connectors.", "1", "L/r_i", intermediate=True
            ),
        ),
        formulas=(
            "l_p ≥ 2·g/3",
            "t_p ≥ g/50",
            "s ≤ 150 mm (6 in.)",
            "preferably L/r_i ≤ 300",
        ),
        assumptions=("The 150 mm limit is the SI value the Specification gives beside 6 in.",),
        limitations=(
            "The strength of the member is checked separately (section D2).",
            "Lacing and perforated cover plates are not covered; connector spacing between elements in "
            "continuous contact (J3.5) is not covered.",
            "AISC 360-22 was not read; check the edition your project uses.",
        ),
        sources=(AISC_D4,),
        related=("mechanical/G-2005", "mechanical/G-2408"),
        formula=_formula,
    )
)
