"""mechanical/J-4102 — seismic shear of a ground-floor frame below masonry: increase and shares (JGJ 248)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import gb55002, jgj248, scope_error, wrong

CALC_ID = "mechanical/J-4102"


_LIMITS = {("1", "6_7"): 2.5, ("1", "8"): 2.0, ("2", "6_7"): 2.0, ("2", "8"): 1.5}  # GB 55002, 5.5.3


def _formula(v, ctx):
    ratio, limit = v["stiffness_ratio"], _LIMITS[v["frame_storeys"], v["intensity"]]
    walls = v["concrete_stiffness"] + v["masonry_stiffness"]
    if not 1.0 - 1e-9 <= ratio <= limit * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID, f"the stiffness ratio must lie between 1 and {limit:g}.", "Change the walls of the frame storey."
        )
    if walls <= 0.0:
        raise wrong(CALC_ID, "the frame storey has no walls.", "Give concrete_stiffness or masonry_stiffness.")
    if (v["one_wall"] or 0.0) > walls * (1.0 + 1e-9) or (v["one_frame"] or 0.0) > v["frame_stiffness"] * (1.0 + 1e-9):
        raise wrong(CALC_ID, "one member is stiffer than all together.", "Check one_wall, one_frame and the sums.")
    increase = 1.2 + 0.3 * (ratio - 1.0) / (limit - 1.0)
    if v["chosen_increase"] is not None:
        if v["chosen_increase"] < increase - 1e-9:
            ctx.warn("low_increase", f"The straight line between 1.2 and 1.5 gives {increase:.3g}.")
        increase = v["chosen_increase"]
    shear = increase * v["storey_shear"]
    share = v["frame_stiffness"] / (
        v["frame_stiffness"] + 0.30 * v["concrete_stiffness"] + 0.20 * v["masonry_stiffness"]
    )
    out = {"increase": increase, "design_shear": shear, "frame_shear": share * shear, "frame_share": share}
    if v["one_wall"] is not None:
        out["one_wall_shear"] = shear * v["one_wall"] / walls
    if v["one_frame"] is not None:
        out["one_frame_shear"] = share * shear * v["one_frame"] / v["frame_stiffness"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seismic shear of a ground-floor frame below masonry: increase and shares (JGJ 248)",
        version="1.0.0",
        summary="Increased seismic shear of the frame storey of a masonry building, and the parts of it for which a wall and a frame are designed.",
        keywords=(
            "seismic shear",
            "shear increase",
            "load share",
            "second line of defence",
            "地震剪力",
            "剪力增大系数",
            "剪力分配",
            "抗震墙",
            "第二道防线",
            "frame-supported masonry",
            "ground floor frame",
            "底部框架-抗震墙",
            "底框房屋",
            "底框结构",
            "JGJ 248",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "storey_shear",
                "Design seismic shear of the frame storey before the increase.",
                unit="kN",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stiffness_ratio",
                "Stiffness of the masonry storey above over that of the frame storey (mechanical/J-4101).",
                symbol="λ_K",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("intensity", "Seismic intensity: 6_7 for 6 and 7, 8 for 8.", kind="choice", choices=("6_7", "8")),
            Param(
                "frame_storeys",
                "Storeys with a frame at the bottom.",
                kind="choice",
                choices=("1", "2"),
                required=False,
                default="1",
                default_reason="ground floor only",
            ),
            Param(
                "chosen_increase",
                "Increase factor of your own, 1.2 to 1.5.",
                symbol="η_u",
                required=False,
                hard_min=1.2,
                hard_max=1.5,
            ),
            Param(
                "frame_stiffness",
                "Sum of the stiffness of all frames.",
                unit="kN/mm",
                symbol="K_cf",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "concrete_stiffness",
                "Sum of the stiffness of the concrete and reinforced block walls.",
                unit="kN/mm",
                symbol="K_cw",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "masonry_stiffness",
                "Sum of the stiffness of the confined masonry walls.",
                unit="kN/mm",
                symbol="K_b",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "one_wall",
                "Stiffness of the wall that is wanted.",
                unit="kN/mm",
                symbol="K_w1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "one_frame",
                "Stiffness of the frame or column that is wanted.",
                unit="kN/mm",
                symbol="K_f1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("increase", "Increase factor.", "1", "η"),
            Output("design_shear", "Increased shear. The walls together must carry all of it.", "kN", "V_1"),
            Output("frame_shear", "Shear for which all frames together are designed.", "kN", "V_f"),
            Output("frame_share", "Part of the frames.", "1", "r_f"),
            Output("one_wall_shear", "Shear of the wall that is wanted.", "kN", "V_w1"),
            Output("one_frame_shear", "Shear of the frame or column that is wanted.", "kN", "V_f1"),
        ),
        formulas=(
            "V_1 = η·V, η = 1.2 + 0.3·(λ_K - 1)/(λ_max - 1)",
            "walls: V_w1 = V_1·K_w1/(K_cw + K_b)",
            "frames: V_f = V_1·K_cf/(K_cf + 0.30·K_cw + 0.20·K_b), V_f1 = V_f·K_f1/K_cf",
            "λ_max = 2.5 (6, 7), 2.0 (8); two frame storeys: 2.0, 1.5",
        ),
        assumptions=(
            "The floor above the frame is stiff in its plane. JGJ 248 asks for extra care when walls stand more than 2.5 times the width of the floor apart.",
            "The increase grows in a straight line from 1.2 at a ratio of 1 to 1.5 at the largest ratio. The code gives only the range and says that a larger ratio takes a larger factor.",
        ),
        limitations=(
            "JGJ 248-2012, 4.1.8, prints a range of 1.0 to 1.5 that starts at a ratio of 1.3. GB 55002-2021, 5.5.7, has 1.2 to 1.5 for all ratios and goes first.",
            "With two frame storeys the same factor holds for both.",
            "Overturning moments of the storeys above add axial forces to columns and walls (4.1.10, 4.1.11) and are not included.",
            "Masonry walls between the columns push extra forces into the columns (4.1.12).",
        ),
        sources=(
            jgj248(
                "4.1.8, 4.1.9, 4.1.13",
                "All shear to the walls, and the reduced stiffness of cracked walls for the share of the frames.",
            ),
            gb55002("5.5.3, 5.5.7", "Range of the increase factor, and the limits of the stiffness ratio."),
        ),
        related=(
            "mechanical/J-4003",
            "mechanical/J-4010",
            "mechanical/J-4101",
        ),
        formula=_formula,
    )
)
