"""mechanical/J-4501 — first-level seismic appraisal of a masonry building: wall spacing and width (GB 50023)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import gb50023, missing

CALC_ID = "mechanical/J-4501"


_FIXED = {  # Table 5.2.9-2: factor for the kind and the thickness of the wall
    ("solid", 180.0): 0.75,
    ("solid", 240.0): 1.0,
    ("solid", 370.0): 1.4,
    ("solid", 480.0): 1.8,
    ("rowlock", 240.0): 0.6,
    ("hollow", 300.0): 0.9,
    ("hollow", 420.0): 1.4,
    ("perforated", 190.0): 0.8,
}
_BLOCK = {"small_block": 0.8, "medium_block": 0.6}


def _wall_factor(v) -> float:
    kind, thick = v["wall"], v["thickness"]
    if kind in _BLOCK:
        return _BLOCK[kind] * thick / 240.0
    if (kind, thick) not in _FIXED:
        known = ", ".join(f"{t:.0f}" for k, t in _FIXED if k == kind)
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the table has no {kind} wall of {thick:g} mm.", hint=f"It has {known} mm."
        )
    return _FIXED[kind, thick]


def _openings(share: float, usual: float, name: str, ctx) -> float:
    """Factor for openings. The commentary asks for it only when the share is far from that of the table."""
    if share == 0.0 or usual / share > 2.0:
        ctx.warn(f"few_{name}", "Openings far below the share of the table. The factor is held at 2.")
        return 2.0
    return usual / share


def _formula(v, ctx):
    wall = _wall_factor(v)
    common = wall * {"bearing": 1.0, "self_bearing": 1.25, "roof_room": 1.0 / 3.0}[v["role"]] * 12.0 / v["gravity"]
    if v["weak_case"] == "yes":
        common *= 0.8
    if v["wooden_roof"] == "yes":
        common *= 0.7
    limit = v["table_spacing"] * common * _openings(v["cross_openings"], 0.25, "cross_openings", ctx)
    out = {
        "spacing_limit": limit,
        "spacing_use": v["wall_spacing"] / limit,
        "wall_factor": wall,
        "common_factor": common,
    }
    out["largest_use"] = out["spacing_use"]
    if (v["table_width"] is None) != (v["building_width"] is None):
        raise missing(CALC_ID, "the check of the width needs table_width and building_width.", "Give both or none.")
    if v["table_width"] is not None:
        inner = {"0": 1.0, "1": 1.4, "2": 1.8}[v["inner_long_walls"]]
        out["width_limit"] = (
            v["table_width"] * common * inner * _openings(v["long_openings"], 0.50, "long_openings", ctx)
        )
        out["width_use"] = v["building_width"] / out["width_limit"]
        out["largest_use"] = max(out["spacing_use"], out["width_use"])
    if out["largest_use"] > 1.0 + 1e-9:
        ctx.warn(
            "second_level",
            "The first level is not passed. The building needs the second-level appraisal, mechanical/J-4502.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="First-level seismic appraisal of a masonry building: wall spacing and width (GB 50023)",
        version="1.0.0",
        summary="Corrects the limits of cross wall spacing and building width from the table of the Chinese appraisal standard for wall type, weight, openings, storey and inner walls, and compares them with the building.",
        keywords=(
            "seismic appraisal",
            "existing building",
            "cross wall spacing",
            "building width",
            "first level",
            "第一级鉴定",
            "抗震鉴定",
            "抗震横墙间距",
            "房屋宽度限值",
            "简化验算",
            "masonry",
            "砌体结构",
            "GB 50023",
        ),
        inputs=(
            Param(
                "table_spacing",
                "Limit L of Table 5.2.9-1 for this intensity, number of storeys, storey and mortar.",
                unit="m",
                symbol="L_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "table_width",
                "Limit B of the same place in the table.",
                unit="m",
                symbol="B_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_spacing",
                "Spacing of the load-bearing cross walls: the mean for a rigid floor, the largest for a flexible one.",
                unit="m",
                symbol="L_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "building_width",
                "Width of the building. Needs table_width.",
                unit="m",
                symbol="B_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall",
                "Kind of wall. solid: solid brick of 180, 240, 370 or 480 mm. rowlock: brick cavity bond of 240 mm. hollow: hollow wall of 300 or 420 mm. perforated: perforated brick of 190 mm. small_block, medium_block: any thickness.",
                kind="choice",
                choices=("solid", "rowlock", "hollow", "perforated", "small_block", "medium_block"),
                required=False,
                default="solid",
                default_reason="ordinary brick wall",
            ),
            Param(
                "thickness",
                "Thickness of the wall.",
                unit="mm",
                symbol="t",
                required=False,
                default=240.0,
                default_reason="thickness of the table",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gravity",
                "Gravity load of a storey per floor area.",
                unit="kPa",
                symbol="g_E",
                required=False,
                default=12.0,
                default_reason="value behind the table",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cross_openings",
                "Share of doors and windows in the cross walls at half the storey height.",
                symbol="λ_c",
                required=False,
                default=0.25,
                default_reason="share behind the table",
                hard_min=0.0,
                hard_max=0.9,
            ),
            Param(
                "long_openings",
                "The same for the long walls.",
                symbol="λ_l",
                required=False,
                default=0.5,
                default_reason="share behind the table",
                hard_min=0.0,
                hard_max=0.9,
            ),
            Param(
                "inner_long_walls",
                "Inner long walls of the same thickness.",
                kind="choice",
                choices=("0", "1", "2"),
                required=False,
                default="1",
                default_reason="one corridor wall",
            ),
            Param(
                "role",
                "bearing: load-bearing wall. self_bearing: carries its own weight. roof_room: stair or tank room on the roof.",
                kind="choice",
                choices=("bearing", "self_bearing", "roof_room"),
                required=False,
                default="bearing",
                default_reason="the usual case",
            ),
            Param(
                "weak_case",
                "yes: the building is of the kind of 5.2.7, whose limits drop to 0.8.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="not of that kind",
            ),
            Param(
                "wooden_roof",
                "yes: top storey below a roof of wooden or steel-and-wood trusses on concrete floors.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="other storey or roof",
            ),
        ),
        outputs=(
            Output("largest_use", "Largest value over its limit. The first level is passed up to 1.", "1", "u"),
            Output("spacing_limit", "Limit of the cross wall spacing.", "m", "L_a"),
            Output("width_limit", "Limit of the building width.", "m", "B_a"),
            Output("spacing_use", "Spacing over its limit.", "1", "u_L"),
            Output("width_use", "Width over its limit.", "1", "u_B"),
            Output("wall_factor", "Factor for the kind of wall.", "1", "k_w"),
            Output("common_factor", "Factors that count for both limits.", "1", "k_g"),
        ),
        formulas=(
            "L_a = L_0·k_g·0.25/λ_c",
            "B_a = B_0·k_g·k_n·0.50/λ_l, k_n = 1, 1.4, 1.8 for 0, 1, 2 inner walls",
            "k_g = k_w·k_r·12/g_E",
        ),
        assumptions=(
            "Building with rigid scheme and storeys of about 3 m, as the table supposes.",
            "Between intensities with 0.15g and 0.30g, and between mortar grades, read the table with straight lines.",
        ),
        limitations=(
            "Follows GB 50023-2009. GB 55021-2021 goes first where the two differ. Look for a later edition before you report a result.",
            "You enter the two limits from Table 5.2.9-1. This tool does not repeat that table.",
            "The spacing must also stay below the limit of the rigid scheme in Table 5.2.2, and the building must pass the other checks of the first level.",
        ),
        sources=(
            gb50023(
                "5.2.9, Table 5.2.9-2 and commentary",
                "Factors for the limits of cross wall spacing and building width.",
            ),
        ),
        related=(
            "mechanical/J-4502",
            "mechanical/J-1301",
            "mechanical/J-4001",
        ),
        formula=_formula,
    )
)
