"""mechanical/T-2201 — reinforcement of an opening in a tank shell (API 650, 5.7.2)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import OTHER_EDITIONS, api650, optional_zero, positive

CALC_ID = "mechanical/T-2201"


def _fail(message, hint):
    raise CalcError("invalid_value", f"{CALC_ID}: {message}", hint=hint)


def _formula(v, ctx):
    hole, shell, needed = v["hole_diameter"], v["shell_thickness"], v["required_shell_thickness"]
    if needed is not None and needed > shell * (1.0 + 1e-9):
        _fail("the shell is thinner than it has to be without the opening.", "Compare the two shell thicknesses.")
    plate, width = v["plate_thickness"], v["plate_width"]
    plate_hole = v["plate_hole"] if v["plate_hole"] is not None else hole
    if (plate > 0.0) != (width > 0.0):
        _fail("a reinforcing plate needs plate_thickness and plate_width.", "Leave out both if there is no plate.")
    if width > 0.0 and width <= plate_hole:
        _fail("the reinforcing plate is not wider than its hole.", "plate_width is the full vertical dimension.")
    counted = shell if needed is None else needed
    required = hole * counted
    span = max(min(width, 2.0 * hole) - plate_hole, 0.0)
    if width > 2.0 * hole * (1.0 + 1e-9):
        ctx.warn("plate_beyond_limit", "Only the part of the plate within one hole diameter of the centre counts.")
    neck = v["neck_thickness"]
    if 2.0 * neck >= hole:
        _fail("the neck does not fit into the hole.", "neck_thickness is the wall of the pipe.")
    reach = min(v["neck_outside"], 4.0 * neck) + min(v["neck_inside"], 4.0 * neck) + shell
    neck_area = 2.0 * neck * reach * v["neck_stress_ratio"] if v["neck_counts"] == "yes" else 0.0
    excess = hole * (shell - counted)
    available = span * plate + neck_area + excess
    result = {
        "required_area": required,
        "plate_area": span * plate,
        "neck_area": neck_area,
        "excess_shell_area": excess,
        "available_area": available,
    }
    if available > 0.0:
        result["utilization"] = 100.0 * required / available
    if span > 0.0:
        result["required_plate_thickness"] = max(required - neck_area - excess, 0.0) / span
        result["outer_weld_size"] = min(shell, plate, 40.0)
    if available < required * (1.0 - 1e-9):
        ctx.warn("not_enough", f"{required - available:.4g} mm² of reinforcement are missing.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 650 shell opening reinforcement",
        version="1.0.0",
        summary="Reinforcement of a nozzle or manhole in a tank shell by API 650, 5.7.2: needed area, and the area found in the reinforcing plate, the nozzle neck and the spare thickness of the shell.",
        keywords=(
            "API 650 nozzle reinforcement",
            "tank shell opening reinforcement",
            "tank manhole reinforcing plate",
            "reinforcing pad area storage tank",
            "罐壁开孔补强",
            "储罐人孔补强板",
            "储罐接管补强",
        ),
        inputs=(
            positive("hole_diameter", "Vertical dimension of the hole in the shell plate.", "mm", "D_h"),
            positive("shell_thickness", "Nominal thickness of the shell plate.", "mm", "t"),
            positive(
                "required_shell_thickness",
                "Thickness the shell needs here for all loads, with corrosion allowance. Left out, the nominal thickness counts.",
                "mm",
                "t_r",
                required=False,
            ),
            optional_zero(
                "plate_thickness", "Thickness of the reinforcing plate.", "mm", "T_p", "no reinforcing plate"
            ),
            optional_zero(
                "plate_width", "Full vertical dimension of the reinforcing plate.", "mm", "W_p", "no reinforcing plate"
            ),
            positive(
                "plate_hole",
                "Hole in the reinforcing plate, vertical. Left out, it is as large as the hole in the shell.",
                "mm",
                "D_p",
                required=False,
            ),
            optional_zero(
                "neck_thickness", "Wall thickness of the nozzle neck.", "mm", "t_n", "the neck is not counted"
            ),
            optional_zero(
                "neck_outside",
                "Length of the neck with this wall outside the shell.",
                "mm",
                "l_o",
                "the neck is not counted outside",
            ),
            optional_zero(
                "neck_inside", "Length of the neck inside the shell.", "mm", "l_i", "the neck ends at the shell"
            ),
            Param(
                "neck_stress_ratio",
                "Allowable stress of the neck over that of the shell, at most 1.",
                symbol="f",
                unit="1",
                default=1.0,
                default_reason="neck at least as strong as the shell",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "neck_counts",
                "Neck with at least 70 % of the yield strength and 80 % of the tensile strength of the shell.",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="usual pipe steels; check it for high-strength shells",
            ),
        ),
        outputs=(
            Output("required_area", "Area of reinforcement that is needed.", "mm**2", "A_r"),
            Output("available_area", "Area of reinforcement that is there.", "mm**2", "A_a"),
            Output("utilization", "Needed over available area.", "percent", "η"),
            Output("plate_area", "Area in the reinforcing plate.", "mm**2", "A_p"),
            Output("neck_area", "Area in the nozzle neck.", "mm**2", "A_n"),
            Output("excess_shell_area", "Area in the spare thickness of the shell.", "mm**2", "A_s"),
            Output("required_plate_thickness", "Thickness this plate needs.", "mm", "T_req"),
            Output("outer_weld_size", "Size of the fillet weld around the reinforcing plate.", "mm", "w"),
        ),
        formulas=(
            "A_r = D_h·t, or D_h·t_r where the needed shell thickness is known",
            "A_p = (min(W_p, 2·D_h) − D_p)·T_p",
            "A_n = 2·t_n·(min(l_o, 4·t_n) + t + min(l_i, 4·t_n))·f",
            "A_s = D_h·(t − t_r), A_a = A_p + A_n + A_s, η = A_r/A_a",
            "T_req = (A_r − A_n − A_s)/(min(W_p, 2·D_h) − D_p), w = min(t, T_p, 40 mm)",
        ),
        assumptions=(
            "The area is measured on the vertical line through the centre of the hole. Metal counts up to one hole diameter above and below the centre.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "The attachment welds also have to carry the forces of plate and neck (5.7.2.5 to 5.7.2.8). That is not checked here.",
            "Not for flush-type cleanouts and flush-type shell connections. Openings up to NPS 2 need no reinforcement.",
            "Piping loads and the rotation of the shell near the bottom are not included.",
        ),
        sources=(
            api650(
                "5.7.2.1 to 5.7.2.4 and 5.7.2.7",
                "Needed area, the limits above and below the hole, what counts in the neck, spare shell thickness and the size of the outer weld.",
            ),
        ),
        related=("mechanical/T-2001", "mechanical/T-2203", "mechanical/V-4002", "mechanical/T-7009"),
        formula=_formula,
    )
)
