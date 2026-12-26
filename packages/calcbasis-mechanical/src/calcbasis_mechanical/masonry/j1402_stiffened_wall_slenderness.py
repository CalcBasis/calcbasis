"""mechanical/J-1402 — slenderness check of walls with pilasters or tie columns (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SCHEME, SCOPE, SPANS, gb50003, missing, scope_error, wall_height_factor, wrong

CALC_ID = "mechanical/J-1402"


_PERMITTED = {"M2.5": 22.0, "M5": 24.0, "M7.5_or_more": 26.0}
_COLUMN = {"brick": 1.5, "block_or_stone": 1.0, "rubble": 1.0, "fine_stone": 0.0}


def _formula(v, ctx):
    height, s, spacing, h = v["wall_height"], v["cross_wall_spacing"], v["stiffener_spacing"], v["wall_thickness"]
    if spacing > s:
        raise wrong(
            CALC_ID, "the stiffeners are further apart than the cross walls.", "Swap or check the two distances."
        )
    if v["opening_width"] >= s or v["panel_opening_width"] >= spacing:
        raise wrong(CALC_ID, "the openings are as wide as the wall.", "Check the widths of the openings.")
    permitted = _PERMITTED[v["mortar"]] * (0.8 if v["masonry"] == "rubble" else 1.0)
    columns = 1.0
    if v["stiffener"] == "pilaster":
        if v["equivalent_thickness"] is None:
            raise missing(
                CALC_ID, "a wall with pilasters needs its equivalent thickness.", "Take it from mechanical/J-1305."
            )
        if v["column_width"] is not None:
            raise wrong(CALC_ID, "column_width belongs to tie columns.", "Leave it out for pilasters.")
        thick = v["equivalent_thickness"]
    else:
        if v["column_width"] is None:
            raise missing(CALC_ID, "tie columns need their width.", "Give column_width.")
        if v["equivalent_thickness"] is not None:
            raise wrong(CALC_ID, "equivalent_thickness belongs to pilasters.", "Leave it out for tie columns.")
        if v["column_width"] < h:
            raise scope_error(
                CALC_ID,
                "tie columns narrower than the wall is thick do not count.",
                "Check the wall with J-1401 instead.",
            )
        thick = h
        part = min(v["column_width"] / 1000.0 / spacing, 0.25)
        columns = 1.0 + _COLUMN[v["masonry"]] * (part if part >= 0.05 else 0.0)
    whole = wall_height_factor(v["scheme"], v["spans"], height, s, CALC_ID) * height
    panel = height
    if (v["ring_beam_width"] is None) != (v["panel_height"] is None):
        raise missing(CALC_ID, "a ring beam needs its width and the height below it.", "Give both or none.")
    if v["panel_height"] is not None:
        if v["ring_beam_width"] / 1000.0 < spacing / 30.0:
            raise scope_error(
                CALC_ID,
                "the ring beam is narrower than 1/30 of the distance of the stiffeners and does not hold the panel.",
                "Make it wider, or leave it out.",
            )
        panel = v["panel_height"]
    between = wall_height_factor("rigid", "single", panel, spacing, CALC_ID) * panel
    open_whole = max(1.0 - 0.4 * v["opening_width"] / s, 0.7)
    open_panel = max(1.0 - 0.4 * v["panel_opening_width"] / spacing, 0.7)
    first, second = 1000.0 * whole / thick, 1000.0 * between / h
    limit_1, limit_2 = open_whole * columns * permitted, open_panel * permitted
    used = max(first / limit_1, second / limit_2)
    if used > 1.0:
        ctx.warn("too_slender", "The whole wall or the panel is above the permitted ratio.")
    return {
        "wall_slenderness": first,
        "wall_limit": limit_1,
        "panel_slenderness": second,
        "panel_limit": limit_2,
        "utilization": used,
        "wall_effective_height": whole,
        "panel_effective_height": between,
        "column_factor": columns,
        "wall_opening_factor": open_whole,
        "panel_opening_factor": open_panel,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Slenderness check of walls with pilasters or tie columns (GB 50003)",
        version="1.0.0",
        summary="Slenderness of a masonry wall that is stiffened by pilasters or by cast concrete tie columns: once for the whole wall between the cross walls and once for the panel between two stiffeners.",
        keywords=(
            "pilaster wall",
            "tie column",
            "construction column",
            "slenderness ratio",
            "ring beam",
            "masonry panel",
            "带壁柱墙",
            "构造柱",
            "高厚比",
            "壁柱间墙",
            "构造柱间墙",
            "圈梁",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "stiffener",
                "pilaster: masonry pilasters. tie_column: columns of reinforced concrete cast into the wall.",
                kind="choice",
                choices=("pilaster", "tie_column"),
            ),
            Param(
                "wall_height",
                "Height H of the wall between its supports.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cross_wall_spacing",
                "Distance between the cross walls.",
                unit="m",
                symbol="s_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stiffener_spacing",
                "Distance between the axes of the pilasters or tie columns.",
                unit="m",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness",
                "Thickness of the wall between the stiffeners.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "equivalent_thickness",
                "Equivalent thickness of the wall with its pilasters, from mechanical/J-1305.",
                unit="mm",
                symbol="h_T",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "column_width",
                "Width of the tie columns along the wall.",
                unit="mm",
                symbol="b_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "masonry",
                "fine_stone: dressed stone with smooth faces. rubble: undressed stone. block_or_stone: concrete blocks, perforated concrete bricks, stone with rough faces. brick: all other masonry.",
                kind="choice",
                choices=("brick", "block_or_stone", "fine_stone", "rubble"),
                required=False,
                default="brick",
                default_reason="the usual wall",
            ),
            Param("mortar", "Grade of the mortar, M, Mb or Ms.", kind="choice", choices=("M7.5_or_more", "M5", "M2.5")),
            SCHEME,
            SPANS,
            Param(
                "opening_width",
                "Total width of openings between the cross walls.",
                unit="m",
                symbol="b_s",
                required=False,
                default=0.0,
                default_reason="no openings",
                hard_min=0.0,
            ),
            Param(
                "panel_opening_width",
                "Width of openings between two stiffeners.",
                unit="m",
                symbol="b_sp",
                required=False,
                default=0.0,
                default_reason="no openings",
                hard_min=0.0,
            ),
            Param(
                "ring_beam_width",
                "Width of a concrete ring beam that holds the panels at a lower height.",
                unit="mm",
                symbol="b_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "panel_height",
                "Height of the panel up to this ring beam.",
                unit="m",
                symbol="H_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("wall_slenderness", "Slenderness of the whole wall.", "1", "β_w"),
            Output("wall_limit", "Permitted ratio of the whole wall.", "1", "β_1"),
            Output("panel_slenderness", "Slenderness of the panel between two stiffeners.", "1", "β_n"),
            Output("panel_limit", "Permitted ratio of the panel.", "1", "β_2"),
            Output("utilization", "Larger one of the two ratios over their limits.", "1", "u"),
            Output("wall_effective_height", "Effective height of the whole wall.", "m", "H_0w"),
            Output("panel_effective_height", "Effective height of the panel.", "m", "H_0n"),
            Output("column_factor", "Factor for the tie columns.", "1", "μ_c"),
            Output("wall_opening_factor", "Factor for openings, whole wall.", "1", "μ_2w"),
            Output("panel_opening_factor", "Factor for openings, panel.", "1", "μ_2n"),
        ),
        formulas=(
            "whole wall: β_w = H_0w/h_T ≤ μ_2w·β_p, with tie columns β_w = H_0w/h ≤ μ_2w·μ_c·β_p",
            "μ_c = 1 + γ·b_c/l, b_c/l at most 0.25, and taken as 0 below 0.05",
            "γ = 1.5 for brick, 1.0 for block_or_stone and rubble, 0 for fine stone",
            "panel: β_n = H_0n/h ≤ μ_2n·β_p, H_0n with s = l",
            "β_p = 22, 24, 26 for M2.5, M5, M7.5 and more; rubble 0.8·β_p; μ_2 = 1 − 0.4·b_s/s ≥ 0.7",
        ),
        assumptions=(
            "The stiffeners hold the panel at both sides like cross walls, so its effective height follows the rigid scheme with s = l.",
            "The factor for tie columns is used for the whole wall only, not for the panel.",
        ),
        limitations=(
            SCOPE,
            "Tie columns help the finished wall only. While they are not cast yet, check the wall with mechanical/J-1401 and stage construction.",
            "Openings are taken as higher than 1/5 and lower than 4/5 of the wall.",
            "A ring beam that is too narrow may be made higher until it is as stiff (6.1.2); this is not calculated.",
        ),
        sources=(
            gb50003(
                "6.1.2, 6.1.4, 5.1.3",
                "Whole wall and panel, Eq. 6.1.2 for tie columns, ring beam as support, and effective heights of Table 5.1.3.",
            ),
        ),
        related=(
            "mechanical/J-1305",
            "mechanical/J-1401",
            "mechanical/J-1403",
        ),
        formula=_formula,
    )
)
