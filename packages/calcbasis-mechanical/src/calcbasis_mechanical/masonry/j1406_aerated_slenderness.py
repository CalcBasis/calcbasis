"""mechanical/J-1406 — slenderness check of walls of aerated concrete blocks (JGJ/T 17)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import gb50003, jgj17, missing, wrong

CALC_ID = "mechanical/J-1406"


def _formula(v, ctx):
    height, spacing, opening = v["height"], v["wall_spacing"], v["opening_width"]
    if opening > 0.0 and spacing is None:
        raise missing(CALC_ID, "openings need the length of wall that they are in.", "Give wall_spacing.")
    if spacing is not None and opening >= spacing:
        raise wrong(CALC_ID, "the openings are as wide as the wall.", "Check opening_width and wall_spacing.")
    if spacing is not None and spacing <= height:
        effective = 0.6 * spacing
        if v["top"] == "free":
            ctx.warn(
                "free_top",
                "The top is free, and H_0 = 0.6·S counts on cross walls or columns that hold both ends of the wall over its full height. Without them the wall is a cantilever with H_0 = 2·H: leave wall_spacing out.",
            )
    elif v["top"] == "free":
        effective = 2.0 * height
    elif spacing is not None and spacing <= 2.0 * height:
        effective = 0.4 * spacing + 0.2 * height
    else:
        effective = height
    duty = 1.3 if v["duty"] == "self_bearing" else 1.0
    holes = max(1.0 - 0.4 * opening / spacing, 0.7) if opening > 0.0 else 1.0
    limit = duty * holes * (26.0 if v["joints"] == "thin" else 24.0)
    slender = 1000.0 * effective / v["thickness"]
    if slender > limit * (1.0 + 1e-9):
        ctx.warn(
            "too_slender",
            "The wall is above the permitted ratio. Make it thicker, or add columns or a beam at mid-height.",
        )
    return {
        "slenderness": slender,
        "limit": limit,
        "utilization": slender / limit,
        "effective_height": effective,
        "duty_factor": duty,
        "opening_factor": holes,
        "highest_wall": limit * v["thickness"] / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Slenderness check of walls of aerated concrete blocks (JGJ/T 17)",
        version="1.0.1",
        summary="Ratio of effective height to thickness of a wall of aerated concrete blocks against the permitted value, with the factors for walls that carry only themselves and for openings.",
        keywords=(
            "autoclaved aerated concrete",
            "slenderness ratio",
            "infill wall height",
            "permitted height",
            "加气混凝土",
            "高厚比",
            "允许高厚比",
            "填充墙高度",
            "masonry",
            "砌体结构",
            "JGJ/T 17",
        ),
        inputs=(
            Param("height", "Height H of the wall.", unit="m", symbol="H", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "thickness", "Thickness h of the wall.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "top",
                "held: slabs or fittings hold the top against moving sideways. free: they do not.",
                kind="choice",
                choices=("held", "free"),
                required=False,
                default="held",
                default_reason="walls with fittings below the beam",
            ),
            Param(
                "wall_spacing",
                "Distance S between the cross walls or columns that hold the wall.",
                unit="m",
                symbol="S",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opening_width",
                "Width of all openings within S.",
                unit="m",
                symbol="b_s",
                required=False,
                default=0.0,
                default_reason="no openings",
                hard_min=0.0,
            ),
            Param(
                "duty",
                "self_bearing: carries only its own weight. load_bearing: carries floors.",
                kind="choice",
                choices=("self_bearing", "load_bearing"),
                required=False,
                default="self_bearing",
                default_reason="infill walls",
            ),
            Param(
                "joints",
                "normal: common joints. thin: thin joints of mortar for aerated concrete.",
                kind="choice",
                choices=("normal", "thin"),
                required=False,
                default="normal",
                default_reason="the lower limit",
            ),
        ),
        outputs=(
            Output("slenderness", "Ratio of effective height to thickness.", "1", "β"),
            Output("limit", "Permitted ratio with its factors.", "1", "β_lim"),
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("effective_height", "Effective height.", "m", "H_0"),
            Output("duty_factor", "Factor for walls that carry only themselves.", "1", "μ_1"),
            Output("opening_factor", "Factor for openings.", "1", "μ_2"),
            Output("highest_wall", "Largest effective height that this wall may have.", "m", "H_0m"),
        ),
        formulas=(
            "β = H_0/h ≤ μ_1·μ_2·[β], [β] = 24, or 26 with thin joints",
            "μ_1 = 1.3 for self-bearing walls",
            "μ_2 = 1 - 0.4·b_s/S ≥ 0.7",
            "held: H_0 = 0.6·S for H ≥ S; 0.4·S + 0.2·H for H < S ≤ 2·H; H for S > 2·H",
            "free: H_0 = 2·H",
        ),
        assumptions=(
            "Mortar of at least M5 or Ma5.",
            "For a wall held at the top the effective height follows the rigid scheme of GB 50003, Table 5.1.3.",
        ),
        limitations=(
            "The strength for wind and earthquakes is a separate check (mechanical/J-2303).",
            "A wall between cross walls no further apart than its height takes H_0 = 0.6·S also with a free top, as 5.5.1 prints it.",
        ),
        sources=(
            jgj17("5.5.1, 5.5.2", "Equations 5.5.1 and 5.5.2, Table 5.5.1; the notes give 2·H for a free top."),
            gb50003("5.1.3", "Effective height for the rigid scheme."),
        ),
        related=(
            "mechanical/J-1401",
            "mechanical/J-1403",
            "mechanical/J-2303",
            "mechanical/J-1009",
        ),
        formula=_formula,
    )
)
