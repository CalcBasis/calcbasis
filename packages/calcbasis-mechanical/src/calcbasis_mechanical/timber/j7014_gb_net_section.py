"""mechanical/J-7014 — net section of a timber tie with holes (GB 50005, GB/T 50708)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005, gb50708, missing, wrong

CALC_ID = "mechanical/J-7014"


def _covered(spans: list[tuple[float, float]]) -> float:
    """Length that intervals cover together."""
    total, end = 0.0, -math.inf
    for low, high in sorted(spans):
        total += max(high - max(low, end), 0.0)
        end = max(end, high)
    return total


def _formula(v, ctx):
    width, thick, plate, groove = v["width"], v["thickness"], v["plate_diameter"], v["groove_depth"]
    holes = [(row["along"], row["across"], row["diameter"]) for row in v["holes"]]
    if (plate is None) != (groove is None):
        raise missing(CALC_ID, "shear plates need both plate_diameter and groove_depth.", "Give both or none.")
    faces = int(v["plate_faces"])
    if plate is not None and (plate <= max(hole[2] for hole in holes) or groove * faces >= thick):
        raise wrong(CALC_ID, "the shear plates do not fit the holes or the member.", "Check their sizes.")
    if any(y - d / 2.0 < -1e-9 or y + d / 2.0 > width * (1.0 + 1e-9) for _, y, d in holes):
        raise wrong(CALC_ID, "a hole lies outside the width.", "Measure across from one edge to the centre.")
    if v["rule"] == "gb50005":
        window = 150.0
    else:
        window = 4.0 * max(hole[2] for hole in holes) if plate is None else plate

    def together(gap: float) -> bool:
        if v["rule"] == "glulam" and plate is None:
            return gap < window * (1.0 - 1e-9)
        return gap <= window * (1.0 + 1e-9)

    worst = (0.0, 0.0)
    for start, _, _ in holes:
        near = [hole for hole in holes if hole[0] >= start and together(hole[0] - start)]
        bores = [(y - d / 2.0, y + d / 2.0) for _, y, d in near]
        cut = _covered(bores)
        lost = cut * thick
        if plate is not None:
            rings = [(max(y - plate / 2.0, 0.0), min(y + plate / 2.0, width)) for _, y, _ in near]
            lost += (_covered(rings) - cut) * groove * faces
        worst = max(worst, (lost, cut))
    net = width * thick - worst[0]
    if net <= 0.0:
        raise wrong(CALC_ID, "the holes take the whole section.", "Check their positions.")
    capacity = net * v["tensile_strength"] / 1000.0
    if v["force"] > capacity * (1.0 + 1e-9):
        ctx.warn("overloaded", "The net section is not strong enough.")
    return {
        "net_area": net,
        "removed_area": worst[0],
        "removed_width": worst[1],
        "net_ratio": net / (width * thick),
        "capacity": capacity,
        "utilization": v["force"] / capacity,
        "window": window,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Net section of a timber tie with holes (GB 50005, GB/T 50708)",
        version="1.0.0",
        summary="Takes the holes of bolts and shear plates off a timber tie, staggered ones too, and checks the tension on what is left.",
        keywords=(
            "net section",
            "bolt holes",
            "staggered holes",
            "tension member",
            "净截面",
            "缺孔",
            "交错布置",
            "受拉构件",
            "螺栓孔",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param(
                "rule",
                "gb50005: holes within 150 mm of length count together. glulam: GB/T 50708, holes closer than 4 diameters along the grain, shear plates up to one plate diameter.",
                kind="choice",
                choices=("gb50005", "glulam"),
            ),
            Param("width", "Width of the section.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "thickness",
                "Thickness of the member in the direction of the holes.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "holes",
                "Holes by their place in the member.",
                kind="table",
                fields=(
                    Param("along", "Position along the grain.", unit="mm", symbol="x", hard_min=0.0),
                    Param(
                        "across",
                        "Distance of the centre from one edge.",
                        unit="mm",
                        symbol="y",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "diameter",
                        "Diameter of the hole.",
                        unit="mm",
                        symbol="d_0",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=60,
            ),
            Param(
                "plate_diameter",
                "Diameter of the shear plates on the bolts.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "groove_depth",
                "Depth of the groove for one shear plate.",
                unit="mm",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "plate_faces",
                "Faces with shear plates.",
                kind="choice",
                choices=("1", "2"),
                required=False,
                default="2",
                default_reason="plates on both faces",
            ),
            Param(
                "tensile_strength",
                "Design tensile strength along the grain.",
                unit="MPa",
                symbol="f_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "force",
                "Design tension. Brings the utilization.",
                unit="kN",
                symbol="N",
                required=False,
                default=0.0,
                default_reason="only the capacity is wanted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("net_area", "Smallest net area.", "mm**2", "A_n"),
            Output("removed_area", "Area that the holes take away.", "mm**2", "A_h"),
            Output("removed_width", "Width that the holes take away together.", "mm", "b_h"),
            Output("net_ratio", "Net over gross area.", "1", "r"),
            Output("capacity", "Design tension that the net section carries.", "kN", "N_u"),
            Output("utilization", "Utilization.", "1", "U"),
            Output("window", "Length along the grain within which holes count together.", "mm", "s_0"),
        ),
        formulas=(
            "A_n = b·t - A_h, N ≤ A_n·f_t",
            "A_h = b_h·t + (b_D - b_h)·a·n_f",
            "b_h, b_D: width of all holes and of all plates within s_0, seen along the grain, overlaps once",
            "s_0 = 150 mm (GB 50005), < 4·d_0 (glulam), D (shear plates)",
        ),
        assumptions=(
            "The tension runs through the centre of the section. Holes behind each other along the grain take their width only once.",
            "For glulam with holes of different sizes the largest diameter sets the length s_0.",
        ),
        limitations=(
            GB_SCOPE,
            "The Chinese standards have no equation for plugs of timber that tear out at the end of a tie. Check that with mechanical/J-7506 or mechanical/J-7211.",
            "The concentration of stress at the holes is part of the tensile strength of the standard.",
        ),
        sources=(
            gb50005("5.1.1", "Holes within 150 mm count together."),
            gb50708("5.1.2, 5.4.1", "Staggered holes and shear plates."),
        ),
        related=(
            "mechanical/J-6001",
            "mechanical/J-7009",
            "mechanical/J-7506",
            "mechanical/J-7211",
        ),
        formula=_formula,
    )
)
