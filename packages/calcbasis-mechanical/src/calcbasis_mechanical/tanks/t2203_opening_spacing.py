"""mechanical/T-2203 — distances between openings and welds of a tank shell (API 650, 5.7.3)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import OTHER_EDITIONS, api650, positive

CALC_ID = "mechanical/T-2203"
THIN = 12.5  # mm, Figure 5-6
GAPS = {
    "vertical": ("vertical_joint_distance", 1.0),
    "horizontal": ("horizontal_joint_distance", 2.0),
    "bottom": ("bottom_distance", 3.0),
    "between": ("opening_distance", 4.0),
}


def _formula(v, ctx):
    t, weld = v["shell_thickness"], v["weld_size"]
    if t <= THIN * (1.0 + 1e-9) or v["stress_relieved"] == "yes":
        near = max(75.0, 2.5 * t)
        limits = {"vertical": 150.0, "horizontal": near, "bottom": near, "between": near}
    else:
        far = max(250.0, 8.0 * weld)
        limits = {"vertical": far, "horizontal": far, "bottom": far, "between": max(150.0, 8.0 * weld)}
    if v["reinforced"] == "no":
        limits["bottom"] = 75.0
    result = {f"{key}_limit": value for key, value in limits.items()}
    result["shared_plate_limit"] = max(150.0, 8.0 * weld)
    worst = 0.0
    for key, (name, number) in GAPS.items():
        gap = v[name]
        if gap is None:
            continue
        use = 100.0 * limits[key] / gap
        if use > worst:
            worst = use
            result |= {"utilization": use, "governing": number}
        if gap < limits[key] * (1.0 - 1e-9):
            ctx.warn(f"{key}_too_close", f"{name} has to be at least {limits[key]:.4g} mm.")
    gap = v["opening_distance"]
    if gap is not None and v["reinforced"] == "yes" and gap < result["shared_plate_limit"] * (1.0 - 1e-9):
        ctx.warn("shared_plate", "So close together both openings need one common reinforcing plate (5.7.2.9).")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 650 spacing of openings and welds in a tank shell",
        version="1.0.0",
        summary="Smallest distances between the welds of a nozzle or manhole and the shell joints, the bottom and the next opening, by API 650, 5.7.3 and Figure 5-6.",
        keywords=(
            "API 650 Figure 5-6",
            "minimum distance nozzle to weld seam tank",
            "tank shell opening weld spacing",
            "reinforcing plate distance to shell joint",
            "罐壁开孔焊缝间距",
            "储罐接管与焊缝距离",
            "开孔间距",
        ),
        inputs=(
            positive("shell_thickness", "Nominal thickness of the shell plate.", "mm", "t"),
            positive("weld_size", "Largest weld size around the reinforcing plate, insert plate or neck.", "mm", "W"),
            Param(
                "stress_relieved",
                "Weld around the opening heat-treated before the next shell joint is welded.",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="as welded",
            ),
            Param(
                "reinforced",
                "Opening with reinforcing plate or thickened insert plate.",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="needed for openings above NPS 2",
            ),
            positive(
                "vertical_joint_distance", "Distance to the next vertical shell joint.", "mm", "A", required=False
            ),
            positive(
                "horizontal_joint_distance", "Distance to the next horizontal shell joint.", "mm", "B", required=False
            ),
            positive("bottom_distance", "Distance to the weld of shell and bottom.", "mm", "C", required=False),
            positive("opening_distance", "Distance between the welds of two openings.", "mm", "E", required=False),
        ),
        outputs=(
            Output("vertical_limit", "Smallest distance to a vertical shell joint.", "mm", "A_min"),
            Output("horizontal_limit", "Smallest distance to a horizontal shell joint.", "mm", "B_min"),
            Output("bottom_limit", "Smallest distance to the weld of shell and bottom.", "mm", "C_min"),
            Output("between_limit", "Smallest distance between two openings.", "mm", "E_min"),
            Output(
                "shared_plate_limit", "Below this distance two reinforced openings need one common plate.", "mm", "E_g"
            ),
            Output("utilization", "Largest ratio of needed to given distance.", "percent", "η"),
            Output("governing", "1 = vertical joint, 2 = horizontal joint, 3 = bottom, 4 = next opening.", "1", "i"),
        ),
        formulas=(
            "t ≤ 12.5 mm, or heat-treated: A_min = 150 mm, B_min = C_min = E_min = max(75 mm, 2.5·t)",
            "t > 12.5 mm, as welded: A_min = B_min = C_min = max(250 mm, 8·W), E_min = max(150 mm, 8·W)",
            "C_min = 75 mm for openings without reinforcement",
            "E_g = max(150 mm, 8·W)",
            "η = max(A_min/A, B_min/B, C_min/C, E_min/E)",
        ),
        assumptions=("Distances run from the toe of the weld to the centreline of a butt weld, or from toe to toe.",),
        limitations=(
            OTHER_EDITIONS,
            "The text of 5.7.3 says 13 mm and Figure 5-6 says 12.5 mm for the limit between thin and thick plates. The stricter 12.5 mm is used.",
            "Not for openings set into a shell joint, nor for low-type nozzles whose plate runs down to the bottom.",
        ),
        sources=(
            api650(
                "5.7.2.9, 5.7.3 and Figure 5-6",
                "Distances for thin and thick, heat-treated and as-welded plates, and the rule for one common plate.",
            ),
        ),
        related=("mechanical/T-2201", "mechanical/T-3001", "mechanical/T-7009"),
        formula=_formula,
    )
)
