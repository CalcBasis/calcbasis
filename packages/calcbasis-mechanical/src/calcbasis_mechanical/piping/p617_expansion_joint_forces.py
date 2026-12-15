"""mechanical/P-617 — pressure thrust and spring force of a bellows expansion joint."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-617"

BELLOWS = Source(
    title="Pressure thrust of an unrestrained bellows on its effective area, and the bellows spring force",
    license_status="own_derivation",
    note="An untied bellows cannot carry the pressure end load, so the anchors take F_p = p·A_e, with the "
    "effective area taken on the mean diameter of the convolutions, A_e = π·d_m²/4. Deflecting the bellows "
    "adds the spring force k·x. This is the treatment in the Standards of the Expansion Joint Manufacturers "
    "Association (EJMA) and in ASME B31.3 Appendix X; neither was read. The effective area and spring rate "
    "should come from the bellows maker's data sheet.",
)


def _formula(v, ctx):
    area, d_m = v["effective_area"], v["mean_diameter"]
    if (area is None) == (d_m is None):
        raise CalcError(
            "missing_input" if area is None else "invalid_value",
            "Give exactly one of effective_area and mean_diameter.",
            hint="Use the effective area from the bellows data sheet, or the mean convolution diameter.",
        )
    if area is None:
        area = math.pi / 4.0 * d_m**2 / 100.0  # cm²
    thrust = v["pressure"] * area / 10.0  # kPa·cm² → N
    out = {"pressure_thrust": thrust / 1e3, "effective_area_used": area}
    rate, move = v["axial_spring_rate"], v["axial_movement"]
    if (rate is None) != (move is None):
        raise CalcError(
            "missing_input",
            "axial_spring_rate and axial_movement must be given together.",
            hint="Give both for the spring force, or neither for the pressure thrust alone.",
        )
    spring = 0.0
    if rate is not None:
        spring = rate * move
        out["spring_force"] = spring / 1e3
    out["anchor_force"] = (thrust + spring) / 1e3
    test = v["test_pressure"]
    if test is not None:
        out["test_pressure_thrust"] = test * area / 10.0 / 1e3
        if test < v["pressure"]:
            ctx.warn("test_below_design_pressure", "The test pressure is lower than the design pressure.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Expansion joint pressure thrust and spring force",
        version="1.0.0",
        summary=(
            "Force an untied bellows expansion joint puts on the main anchors: pressure thrust p·A_e on the "
            "bellows effective area (from the data sheet, or π·d_m²/4 on the mean convolution diameter) plus "
            "the spring force k·x from compressing or extending the bellows."
        ),
        keywords=(
            "expansion joint pressure thrust",
            "bellows effective area",
            "bellows spring force",
            "main anchor load",
            "unrestrained expansion joint",
            "膨胀节压力推力",
            "波纹管有效面积",
            "主固定支架载荷",
        ),
        inputs=(
            Param(
                "pressure",
                "Design gauge pressure in the line.",
                unit="kPa",
                symbol="p",
                hard_min=0.0,
            ),
            Param(
                "effective_area",
                "Effective (thrust) area of the bellows from the maker's data sheet. Give this or mean_diameter.",
                unit="cm**2",
                symbol="A_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mean_diameter",
                "Mean diameter of the convolutions: bellows inside diameter plus one convolution height. Used "
                "for the effective area when the data sheet value is not available.",
                unit="mm",
                symbol="d_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "axial_spring_rate",
                "Axial spring rate of the whole bellows from the data sheet. Optional, with axial_movement.",
                unit="N/mm",
                symbol="k",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "axial_movement",
                "Axial compression or extension the bellows takes up (mechanical/P-601 gives the expansion).",
                unit="mm",
                symbol="x",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "test_pressure",
                "Hydrostatic or pneumatic test pressure. Optional: when given, the thrust at test is returned, "
                "which usually governs the anchor design.",
                unit="kPa",
                symbol="p_t",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("anchor_force", "Pressure thrust plus spring force at design pressure.", "kN", "F"),
            Output("pressure_thrust", "Pressure thrust at design pressure.", "kN", "F_p"),
            Output("spring_force", "Force to deflect the bellows.", "kN", "F_s"),
            Output("test_pressure_thrust", "Pressure thrust at the test pressure.", "kN", "F_pt"),
            Output("effective_area_used", "Effective area used.", "cm**2", "A_e", intermediate=True),
        ),
        formulas=(
            "A_e = π·d_m²/4",
            "F_p = p·A_e",
            "F_s = k·x",
            "F = F_p + F_s",
        ),
        assumptions=(
            "The joint has no tie rods, hinges or gimbals, so the pressure thrust goes to the main anchors.",
            "The spring rate is constant over the movement.",
            "Both forces act along the pipe axis and add at the anchor.",
        ),
        limitations=(
            "Tied, hinged, gimbal and pressure-balanced joints carry the pressure thrust in their own hardware; "
            "the anchors then see only spring and friction forces.",
            "Guide friction, the weight of the pipe and the centrifugal thrust at bends are not included.",
            "At an anchor between two different pipe sizes or at a bend, the thrusts from each side must be "
            "combined as vectors.",
            "Lateral and angular spring forces and bellows squirm are not covered.",
        ),
        sources=(BELLOWS,),
        related=("mechanical/P-601", "mechanical/P-603", "mechanical/P-711"),
        formula=_formula,
    )
)
