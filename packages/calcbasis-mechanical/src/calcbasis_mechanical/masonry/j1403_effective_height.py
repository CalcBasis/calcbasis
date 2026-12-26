"""mechanical/J-1403 — effective height of masonry walls and columns (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SCHEME, SCOPE, SPANS, gb50003, missing, wall_height_factor, wrong

CALC_ID = "mechanical/J-1403"


def _formula(v, ctx):
    height, column = v["height"], v["member"] == "column"
    across = column and v["direction"] == "across"
    if v["free_top"] == "yes":
        if v["upper_height"] is not None or v["crane"] == "yes":
            raise wrong(
                CALC_ID, "a member with a free top carries no crane and has one section.", "Set free_top to no."
            )
        return {"effective_height": 2.0 * height, "height_factor": 2.0}
    loose = 1.25 if across and v["bracing"] == "no" else 1.0
    if across or (column and v["scheme"] == "rigid"):
        factor = loose
    else:
        factor = wall_height_factor(v["scheme"], v["spans"], height, v["wall_spacing"], CALC_ID)
    if v["upper_height"] is None:
        if v["crane"] == "yes":
            raise missing(CALC_ID, "a member that carries a crane has an upper and a lower part.", "Give upper_height.")
        return {"effective_height": factor * height, "height_factor": factor}
    upper = v["upper_height"]
    share = upper / height
    if share >= 1.0:
        raise wrong(CALC_ID, "the upper part is as high as the whole member.", "height is the whole height.")
    step = 1.0
    if 1.0 / 3.0 < share < 0.5:
        if v["upper_inertia"] is None or v["lower_inertia"] is None:
            raise missing(
                CALC_ID,
                "with an upper part of 1/3 to 1/2 of the height its stiffness counts.",
                "Give upper_inertia and lower_inertia.",
            )
        if v["upper_inertia"] > v["lower_inertia"]:
            raise wrong(CALC_ID, "the upper part is stiffer than the lower one.", "Swap or check the two values.")
        step = 1.3 - 0.3 * v["upper_inertia"] / v["lower_inertia"]
    elif share >= 0.5:
        ctx.warn(
            "use_upper_section",
            "The upper part is half of the height or more. Find the slenderness with the upper section.",
        )
    out = {
        "height_factor": factor,
        "upper_share": share,
        "step_factor": step,
        "lower_effective_height": step * factor * height,
        "upper_effective_height": (1.25 * loose if across else 2.5 if v["scheme"] == "elastic" else 2.0) * upper,
    }
    if v["crane"] == "yes":
        out["lower_crane_height"] = (0.8 * loose if across else 1.0) * (height - upper)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Effective height of masonry walls and columns (GB 50003)",
        version="1.0.0",
        summary="Effective height of masonry walls and columns from the static scheme, the bays, the distance of the cross walls and the kind of support, for constant sections and for columns whose section changes with the height, with and without a crane.",
        keywords=(
            "effective height",
            "masonry column",
            "masonry wall",
            "stepped column",
            "crane building",
            "buckling length",
            "计算高度",
            "H0",
            "变截面柱",
            "有吊车房屋",
            "独立砖柱",
            "受压构件",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "member",
                "wall: wall with pilasters or held at its sides. column: brick column.",
                kind="choice",
                choices=("wall", "column"),
            ),
            Param(
                "height",
                "Height of the member between its supports. In the ground storey it starts at the top of the footing, or 500 mm below ground if a stiff floor slab holds a deep footing.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            SCHEME,
            SPANS,
            Param(
                "wall_spacing",
                "Distance between the cross walls. Needed for walls in the rigid scheme.",
                unit="m",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "direction",
                "For columns. in_frame: in the plane of the frame. across: at right angles to it.",
                kind="choice",
                choices=("in_frame", "across"),
                required=False,
                default="in_frame",
                default_reason="the plane in which the frame bends",
            ),
            Param(
                "bracing",
                "For columns across the frame: yes if braces stand between the columns.",
                kind="choice",
                choices=("yes", "no"),
                required=False,
                default="no",
                default_reason="the longer effective height",
            ),
            Param(
                "free_top",
                "yes: the upper end is free.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="held at the top",
            ),
            Param(
                "upper_height",
                "Height of the upper part, if the section changes.",
                unit="m",
                symbol="H_u",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "crane",
                "yes: the building has a crane that the lower part carries.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="no crane",
            ),
            Param(
                "upper_inertia",
                "Second moment of area of the upper part.",
                unit="mm**4",
                symbol="I_u",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lower_inertia",
                "Second moment of area of the lower part.",
                unit="mm**4",
                symbol="I_l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("effective_height", "Effective height of a member with constant section.", "m", "H_0"),
            Output("height_factor", "Effective height over height, constant section and no crane.", "1", "k_0"),
            Output("upper_effective_height", "Effective height of the upper part.", "m", "H_0u"),
            Output(
                "lower_crane_height", "Effective height of the lower part in load cases with the crane.", "m", "H_0c"
            ),
            Output(
                "lower_effective_height",
                "Effective height of the lower part in load cases without the crane.",
                "m",
                "H_0l",
            ),
            Output("step_factor", "Factor for the lower part from the stiffness of the upper one.", "1", "μ"),
            Output("upper_share", "Height of the upper part over the whole height.", "1", "r_u"),
        ),
        formulas=(
            "elastic: H_0 = 1.5·H, several bays 1.25·H; semi_rigid: 1.2·H, several bays 1.1·H; columns across the frame: 1.0·H",
            "rigid: columns 1.0·H; walls 1.0·H for s > 2·H, 0.4·s + 0.2·H for H < s ≤ 2·H, 0.6·s for s ≤ H",
            "free top: H_0 = 2·H; columns across the frame without braces: times 1.25",
            "upper part: H_0u = 2.5·H_u (elastic), 2.0·H_u (rigid, semi_rigid), across the frame 1.25·H_u",
            "lower part with crane: H_0c = 1.0·H_l, across the frame 0.8·H_l, H_l = H − H_u",
            "lower part without crane: H_0l = μ·H_0, μ = 1.3 − 0.3·I_u/I_l for 1/3 < H_u/H < 1/2, else 1.0",
        ),
        assumptions=("The factor 1.25 for columns without braces is applied to every value across the frame.",),
        limitations=(
            SCOPE,
            "The height of a self-bearing wall depends on how it is tied at its edges; the values here suppose supports at top and bottom.",
            "For gable walls without pilasters add half of the height of the gable to the storey height.",
        ),
        sources=(
            gb50003(
                "5.1.3, 5.1.4", "Table 5.1.3 with its notes, height of the member, and Eq. 5.1.4 for stepped columns."
            ),
        ),
        related=(
            "mechanical/J-1301",
            "mechanical/J-1401",
            "mechanical/J-1402",
            "mechanical/J-2001",
        ),
        formula=_formula,
    )
)
