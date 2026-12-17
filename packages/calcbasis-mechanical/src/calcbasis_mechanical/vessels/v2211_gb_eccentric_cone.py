"""mechanical/V-2211 — eccentric conical shells under internal pressure, GB/T 150.3-2024 clause 7.7."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v2207_gb_conical_shell import _formula as concentric_cone

CALC_ID = "mechanical/V-2211"

GB_7_7 = Source(
    title="GB/T 150.3-2024 Pressure vessels, Part 3: Design, clause 7.7 (eccentric conical shells)",
    license_status="method_cited",
    note="Read on 2026-12-17 in the 2024 edition and restated here in our own words. An eccentric cone joins "
    "two cylinders with parallel axes; the distance between the axes is not above half the difference of the "
    "inside diameters, and under internal pressure the largest angle α_1 between cone and cylinder is not "
    "above 45° (7.7.1). The thickness is the largest of the cone, the large end and the small end found by "
    "the rules for a concentric cone without knuckles (7.6.3, 7.6.4.1, 7.6.4.2) with the half apex angle "
    "taken as α_1 (7.7.3). Above 30° both junctions need ground, fully examined full-penetration welds, and "
    "at 45° every meridian is at least 5·√(D_iL·δ_n) long with D_iL/D_is of at least 1.2. The angles are "
    "computed here from the two diameters, the offset and the axial length of the cone, which is plain "
    "geometry and not part of the clause. Q_1 and Q_2 come from the figures of clause 7.6, which are not "
    "reproduced. External pressure (7.7.4) is not included. The ASME and EN rules for eccentric cones were "
    "not used.",
)


def angles(large: float, small: float, offset: float, length: float) -> tuple[float, float]:
    """Largest and smallest angle between the cone and the cylinder axis, radians."""
    half = (large - small) / 2.0
    return math.atan((half + offset) / length), math.atan((half - offset) / length)


def _formula(v, ctx):
    large, small, offset = v["large_end_diameter"], v["small_end_diameter"], v["axis_offset"]
    if small >= large:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the small end is not smaller than the large end. No "
            "result is returned.",
            hint="Check the two diameters.",
        )
    if offset > (large - small) / 2.0 * (1.0 + 1.0e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the offset of the axes is above half the difference of "
            "the diameters, the limit of clause 7.7.1. No result is returned.",
            hint=f"The largest offset for these diameters is {(large - small) / 2.0:g} mm.",
        )
    steep, flat = angles(large, small, offset, v["axial_length"])
    if math.degrees(steep) > 45.0 * (1.0 + 1.0e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the largest angle is {math.degrees(steep):.1f}°, above "
            "the 45° allowed under internal pressure. No result is returned.",
            hint="Lengthen the cone or reduce the offset.",
        )
    inner = dict(v)
    inner.update(
        half_apex_angle=math.degrees(steep),
        large_end="plain",
        small_end="plain",
        large_knuckle_radius=None,
    )
    cone = concentric_cone(inner, ctx)
    keep = ("cone_thickness", "large_end_thickness", "small_end_thickness")
    out = {k: cone[k] for k in keep if k in cone}
    for k in ("large_chart_abscissa", "small_chart_abscissa"):
        if k in cone:
            out[k] = cone[k]
    out["required_thickness"] = max(out[k] for k in keep if k in out)
    out["maximum_angle"] = math.degrees(steep)
    out["minimum_angle"] = math.degrees(flat)
    out["shortest_meridian"] = v["axial_length"] / math.cos(flat)
    if math.degrees(steep) > 30.0:
        ctx.warn(
            "small_end_weld_requirements",
            "Above 30° the small-end junction also needs a ground, fully examined full-penetration weld (7.7.1).",
        )
    return out


def _mm(name: str, text: str, symbol: str, zero: bool = False) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, hard_min=0.0, hard_min_exclusive=not zero)


def _factor(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="1", symbol=symbol, required=False, hard_min=1.0, hard_max=7.0)


register(
    Calculation(
        id=CALC_ID,
        name="Eccentric conical shell under internal pressure (GB/T 150.3)",
        version="1.0.0",
        summary=(
            "Angles and thickness of an eccentric cone between two cylinders with parallel axes by GB/T "
            "150.3-2024 clause 7.7: the largest angle from the geometry, then the cone and both junctions as "
            "a concentric cone of that half apex angle."
        ),
        keywords=(
            "eccentric cone",
            "eccentric reducer",
            "GB/T 150.3",
            "offset cone",
            "flat-sided reducer",
            "偏心锥壳",
            "偏心异径段",
            "偏心大小头",
            "国标偏心锥壳",
        ),
        inputs=(
            Param(
                "design_pressure",
                "Calculation pressure p_c.",
                unit="MPa",
                symbol="p_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_stress",
                "Allowable stress [σ]^t at the design temperature (the lowest of cone and cylinders).",
                unit="MPa",
                symbol="[σ]^t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "joint_efficiency",
                "Welded joint efficiency φ.",
                unit="1",
                symbol="φ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            _mm("large_end_diameter", "Inside diameter D_iL of the large cylinder.", "D_iL"),
            _mm("small_end_diameter", "Inside diameter D_is of the small cylinder.", "D_is"),
            _mm("axis_offset", "Distance L between the two parallel axes (0 for a concentric cone).", "L", zero=True),
            _mm("axial_length", "Axial length of the cone.", "H"),
            _factor("factor_q1", "Q_1 read from figure 7-14 at α_1, where the large end needs it (optional).", "Q_1"),
            _factor("factor_q2", "Q_2 read from figure 7-16 at α_1, where the small end needs it (optional).", "Q_2"),
        ),
        outputs=(
            Output("required_thickness", "Calculation thickness of the eccentric cone.", "mm", "δ"),
            Output("maximum_angle", "Largest angle between cone and cylinder.", "deg", "α_1"),
            Output("minimum_angle", "Smallest angle between cone and cylinder.", "deg", "α_2"),
            Output("cone_thickness", "Cone by formula (7-14) at α_1.", "mm", "δ_c", intermediate=True),
            Output("large_end_thickness", "Large-end junction.", "mm", "δ_rL", intermediate=True),
            Output("small_end_thickness", "Small-end junction.", "mm", "δ_rs", intermediate=True),
            Output(
                "shortest_meridian", "Length of the shortest meridian of the cone.", "mm", "l_min", intermediate=True
            ),
            Output("large_chart_abscissa", "Abscissa for figures 7-13 and 7-14.", "1", "x_1", intermediate=True),
            Output("small_chart_abscissa", "Abscissa for figures 7-15 and 7-16.", "1", "x_2", intermediate=True),
        ),
        formulas=(
            "tan α_1 = [ (D_iL − D_is)/2 + L ] / H, tan α_2 = [ (D_iL − D_is)/2 − L ] / H",
            "δ = max(δ_c, δ_rL, δ_rs) of a concentric cone with half apex angle α_1",
        ),
        assumptions=(
            "Straight cone without knuckles between two cylinders with parallel axes.",
            "Internal pressure only; no added axial force or moment.",
        ),
        limitations=(
            "Q_1 and Q_2 and the judgement whether a junction needs a thicker section come from figures of the "
            "standard that are not included.",
            "The largest angle is limited to 45°; external pressure is not covered.",
            "The result is a calculation thickness: add corrosion allowance and tolerances.",
        ),
        sources=(GB_7_7,),
        related=("mechanical/V-2207", "mechanical/V-2212", "mechanical/V-2201"),
        formula=_formula,
    )
)
