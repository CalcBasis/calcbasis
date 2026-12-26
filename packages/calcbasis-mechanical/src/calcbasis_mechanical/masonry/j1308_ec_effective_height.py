"""mechanical/J-1308 — effective height, thickness and slenderness of a masonry wall (Eurocode 6)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC_SCOPE, between, en1996, missing, scope_error

CALC_ID = "mechanical/J-1308"


_PIERS = ((6.0, (1.0, 1.4, 2.0)), (10.0, (1.0, 1.2, 1.4)), (20.0, (1.0, 1.0, 1.0)))  # Table 5.1


def _pier_factor(spacing, depth):
    spacing, depth = min(max(spacing, 6.0), 20.0), min(max(depth, 1.0), 3.0)
    row, column = (0 if spacing <= 10.0 else 1), (0 if depth <= 2.0 else 1)
    (low, first), (high, second) = _PIERS[row], _PIERS[row + 1]
    right = depth - 1.0 - column
    return between(
        between(first[column], first[column + 1], right),
        between(second[column], second[column + 1], right),
        (spacing - low) / (high - low),
    )


def _height_factor(v):
    height, length, sides = v["height"], v["wall_length"], v["held_sides"]
    factor = 0.75 if v["floors"] == "concrete" and v["large_eccentricity"] == "no" else 1.0
    if sides == "0":
        return factor
    if length is None:
        raise missing(CALC_ID, "a wall with held sides needs wall_length.", "Give the length to the cross wall.")
    if 1000.0 * length >= (15.0 if sides == "1" else 30.0) * v["wall_thickness"]:
        return factor
    if sides == "1":
        if height <= 3.5 * length:
            return factor / (1.0 + (factor * height / (3.0 * length)) ** 2)
        return max(1.5 * length / height, 0.3)
    if height <= 1.15 * length:
        return factor / (1.0 + (factor * height / length) ** 2)
    return 0.5 * length / height


def _formula(v, ctx):
    thickness = effective = v["wall_thickness"]
    if v["wall_type"] == "piers":
        if None in (v["pier_spacing"], v["pier_width"], v["pier_depth"]):
            raise missing(CALC_ID, "piers need pier_spacing, pier_width and pier_depth.", "Give all three.")
        if v["pier_depth"] < thickness or v["pier_width"] > v["pier_spacing"]:
            raise scope_error(CALC_ID, "the piers do not fit the wall.", "The pier depth includes the wall.")
        effective *= _pier_factor(v["pier_spacing"] / v["pier_width"], v["pier_depth"] / thickness)
    elif v["wall_type"] == "cavity":
        if v["outer_leaf"] is None:
            raise missing(CALC_ID, "a cavity wall needs outer_leaf.", "Give the thickness of the unloaded leaf.")
        outer = min(v["outer_leaf"], thickness)
        effective = (min(v["stiffness_ratio"], 2.0) * outer**3 + thickness**3) ** (1.0 / 3.0)
    factor = _height_factor(v)
    ratio = 1000.0 * factor * v["height"] / effective
    if ratio > 27.0:
        ctx.warn("too_slender", "The slenderness ratio is above 27, the limit for walls under vertical load.")
    return {
        "effective_height": factor * v["height"],
        "effective_thickness": effective,
        "slenderness": ratio,
        "height_factor": factor,
        "thickness_factor": effective / thickness,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Effective height, thickness and slenderness of a masonry wall (Eurocode 6)",
        version="1.0.0",
        summary="Effective height of a masonry wall held by floors and cross walls, effective thickness with piers or as a cavity wall, and the slenderness ratio.",
        keywords=(
            "effective height",
            "effective thickness",
            "slenderness ratio",
            "cavity wall",
            "piers",
            "stiffened wall",
            "有效高度",
            "有效厚度",
            "长细比",
            "空腔墙",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
        ),
        inputs=(
            Param(
                "height",
                "Clear storey height of the wall.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness",
                "Thickness of the wall; for a cavity wall of the loaded leaf.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "floors",
                "concrete: concrete floors from both sides, or from one side with a bearing of at least 2/3 of the wall. timber: timber floors with a bearing of 2/3 of the wall and 85 mm or more.",
                kind="choice",
                choices=("concrete", "timber"),
            ),
            Param(
                "large_eccentricity",
                "yes: the load at the top of the wall is off centre by more than a quarter of the thickness.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="the load sits near the middle of the wall",
            ),
            Param(
                "held_sides",
                "Upright edges held by cross walls: 0, 1 or 2.",
                kind="choice",
                choices=("0", "1", "2"),
                required=False,
                default="0",
                default_reason="no cross walls count",
            ),
            Param(
                "wall_length",
                "Length between the cross walls, or from the cross wall to the free edge.",
                unit="m",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_type",
                "single: one leaf. piers: with piers at equal distance. cavity: two leaves joined by ties.",
                kind="choice",
                choices=("single", "piers", "cavity"),
                required=False,
                default="single",
                default_reason="a wall of one leaf",
            ),
            Param(
                "pier_spacing",
                "Distance between the piers, centre to centre.",
                unit="mm",
                symbol="s_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pier_width",
                "Width of a pier along the wall.",
                unit="mm",
                symbol="b_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pier_depth",
                "Depth of a pier with the wall.",
                unit="mm",
                symbol="t_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outer_leaf",
                "Thickness of the other, unloaded leaf of a cavity wall.",
                unit="mm",
                symbol="t_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stiffness_ratio",
                "Elastic modulus of the unloaded leaf over that of the loaded leaf; more than 2 counts as 2.",
                symbol="k_tef",
                required=False,
                default=1.0,
                default_reason="both leaves equally stiff",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("effective_height", "Effective height.", "m", "h_ef"),
            Output("effective_thickness", "Effective thickness.", "mm", "t_ef"),
            Output("slenderness", "Slenderness ratio, at most 27.", "1", "λ"),
            Output("height_factor", "Factor for the effective height.", "1", "ρ_n"),
            Output("thickness_factor", "Effective thickness over the thickness.", "1", "ρ_t"),
        ),
        formulas=(
            "λ = h_ef/t_ef ≤ 27, h_ef = ρ_n·h",
            "ρ_2 = 0.75 (concrete floors), 1.0 (timber floors or large eccentricity)",
            "one side: ρ_3 = ρ_2/(1 + (ρ_2·h/(3·l))²) for h ≤ 3.5·l, else 1.5·l/h ≥ 0.3",
            "two sides: ρ_4 = ρ_2/(1 + (ρ_2·h/l)²) for h ≤ 1.15·l, else 0.5·l/h",
            "cavity: t_ef = (k_tef·t_1³ + t³)^(1/3); piers: t_ef = ρ_t·t with ρ_t from Table 5.1",
            "sides do not count for l ≥ 15·t (one) or 30·t (two)",
        ),
        assumptions=(
            "Floors or roof hold the wall at the top and at the bottom.",
            "Cross walls are at least h/5 long and 0.3 times as thick as the wall, and are bonded or tied to it.",
            "An unloaded leaf thicker than the loaded leaf counts with the thickness of the loaded one.",
            "Piers closer than 6 times their width count like 6; deeper than 3 times the wall like 3.",
        ),
        limitations=(
            EC_SCOPE,
            "An opening higher than h/4, wider than l/4 or larger than a tenth of the wall makes a free edge at the opening.",
            "Not for walls with a free top.",
        ),
        sources=(en1996("5.5.1.2 to 5.5.1.4, Table 5.1", "Effective height and thickness, slenderness limit."),),
        related=(
            "mechanical/J-2401",
            "mechanical/J-2407",
            "mechanical/J-1403",
            "mechanical/J-1401",
        ),
        formula=_formula,
    )
)
