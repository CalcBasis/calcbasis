"""mechanical/P-211 — ASME B31.3 wall thickness of pipe bends and elbows."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p201_b313_wall_thickness import (
    ALLOWABLE,
    ALLOWANCES,
    COEFFICIENT_Y,
    OUTSIDE_DIAMETER,
    PRESSURE,
    QUALITY,
    WELD_REDUCTION,
    thin_wall_checks,
)

CALC_ID = "mechanical/P-211"

B313_BEND = Source(
    title="ASME B31.3, Process Piping, para. 304.2.1, pipe bends",
    license_status="method_cited",
    note="t = P·D/(2·(S·E·W/I + P·Y)) with I = (4·(R1/D) − 1)/(4·(R1/D) − 2) at the intrados, "
    "(4·(R1/D) + 1)/(4·(R1/D) + 2) at the extrados and 1 at the side on the bend centreline. Restated from "
    "general knowledge of the code, not read against the current edition.",
)


def _formula(v, ctx):
    p, od, s, e, w, y = (
        v["design_pressure"],
        v["outside_diameter"],
        v["allowable_stress"],
        v["quality_factor"],
        v["weld_strength_reduction"],
        v["coefficient_y"],
    )
    ratio = v["bend_radius"] / od
    if ratio <= 0.5:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: a bend radius of {v['bend_radius']:g} mm is not more "
            f"than half the outside diameter ({od / 2:g} mm), so the intrados factor is undefined. No result is "
            "returned.",
            hint="bend_radius is measured to the pipe centreline: 1.5 x NPS for a long-radius elbow.",
        )
    i_in = (4.0 * ratio - 1.0) / (4.0 * ratio - 2.0)
    i_out = (4.0 * ratio + 1.0) / (4.0 * ratio + 2.0)

    def thickness(factor: float) -> float:
        return p * od / (2.0 * (s * e * w / factor + p * y))

    t_in, t_out, t_side = thickness(i_in), thickness(i_out), thickness(1.0)
    thin_wall_checks(t_in, od, p, s, e, CALC_ID, ctx)
    c = v["allowances"]
    if ratio < 1.0:
        ctx.warn(
            "tight_bend",
            f"R1/D = {ratio:.2f} is below 1; the intrados factor rises steeply and forming limits usually govern.",
        )
    return {
        "intrados_required_thickness": t_in + c,
        "extrados_required_thickness": t_out + c,
        "side_required_thickness": t_side + c,
        "intrados_factor": i_in,
        "extrados_factor": i_out,
        "intrados_design_thickness": t_in,
        "extrados_design_thickness": t_out,
        "radius_ratio": ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="ASME B31.3 wall thickness of pipe bends and elbows",
        version="1.0.0",
        summary=(
            "Minimum wall thickness of a pipe bend after bending, by ASME B31.3 para. 304.2.1. The straight-pipe "
            "equation is modified by the factor I, which raises the required thickness on the inside of the "
            "bend (intrados) and lowers it on the outside (extrados). Returns the required thickness at the "
            "intrados, the extrados and the side, including allowances."
        ),
        keywords=(
            "pipe bend wall thickness",
            "elbow thickness",
            "intrados extrados",
            "B31.3 304.2.1",
            "bend thinning",
            "induction bend",
            "弯管壁厚",
            "弯头壁厚",
            "内侧外侧",
            "弯管减薄",
        ),
        inputs=(
            PRESSURE,
            OUTSIDE_DIAMETER,
            Param(
                "bend_radius",
                "Bend radius R1 to the pipe centreline (1.5 x nominal size for a long-radius elbow).",
                unit="mm",
                symbol="R_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            ALLOWABLE,
            QUALITY,
            ALLOWANCES,
            WELD_REDUCTION,
            COEFFICIENT_Y,
        ),
        outputs=(
            Output(
                "intrados_required_thickness",
                "Minimum thickness at the inside of the bend, with allowances.",
                "mm",
                "t_mi",
            ),
            Output(
                "extrados_required_thickness",
                "Minimum thickness at the outside of the bend, with allowances.",
                "mm",
                "t_me",
            ),
            Output(
                "side_required_thickness",
                "Minimum thickness at the side (as straight pipe), with allowances.",
                "mm",
                "t_ms",
            ),
            Output("intrados_factor", "Factor I at the intrados.", "1", "I_i"),
            Output("extrados_factor", "Factor I at the extrados.", "1", "I_e"),
            Output("intrados_design_thickness", "Pressure design thickness at the intrados.", "mm", intermediate=True),
            Output("extrados_design_thickness", "Pressure design thickness at the extrados.", "mm", intermediate=True),
            Output("radius_ratio", "R1/D.", "1", intermediate=True),
        ),
        formulas=(
            "I_i = (4·(R_1/D) − 1)/(4·(R_1/D) − 2)",
            "I_e = (4·(R_1/D) + 1)/(4·(R_1/D) + 2)",
            "t = P·D/(2·(S·E·W/I + P·Y))",
            "t_m = t + c",
        ),
        assumptions=(
            "Internal pressure only; thicknesses are those after bending.",
            "S, E, W and Y as for the straight pipe (mechanical/P-201).",
        ),
        limitations=(
            "The thickness before bending must allow for thinning at the extrados, which depends on the "
            "bending process and is not computed here.",
            "Not for mitre bends, which have their own rules (para. 304.2.3).",
            "Equation restated from general knowledge of the code; confirm against the governing edition.",
        ),
        sources=(B313_BEND,),
        related=("mechanical/P-201", "mechanical/P-126", "mechanical/P-202"),
        formula=_formula,
    )
)
