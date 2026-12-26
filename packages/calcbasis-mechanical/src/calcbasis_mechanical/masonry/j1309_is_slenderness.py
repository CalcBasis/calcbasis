"""mechanical/J-1309 — slenderness ratio of masonry walls and columns (IS 1905)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import IS_SCOPE, between, is1905, missing, nbc_masonry, scope_error, sp20

CALC_ID = "mechanical/J-1309"


_HEIGHT = {"full": 0.75, "full_partial": 0.85, "partial": 1.0, "free_top": 1.5}  # Table 4
_LENGTH = {  # Table 5
    "both_continuous": 0.8,
    "supported_continuous": 0.9,
    "both_supported": 1.0,
    "free_continuous": 1.5,
    "free_supported": 2.0,
}
_PIERS = (  # Table 6: spacing over width, then the coefficient for a pier 1, 2 and 3 times as thick as the wall
    (6.0, (1.0, 1.4, 2.0)),
    (8.0, (1.0, 1.3, 1.7)),
    (10.0, (1.0, 1.2, 1.4)),
    (15.0, (1.0, 1.1, 1.2)),
    (20.0, (1.0, 1.0, 1.0)),
)


def _stiffening(spacing, thickness):
    spacing, thickness = min(max(spacing, 6.0), 20.0), min(thickness, 3.0)
    row = next(i for i in range(1, 5) if spacing <= _PIERS[i][0])
    column = 0 if thickness <= 2.0 else 1
    (low, first), (high, second) = _PIERS[row - 1], _PIERS[row]
    right = thickness - 1.0 - column
    return between(
        between(first[column], first[column + 1], right),
        between(second[column], second[column + 1], right),
        (spacing - low) / (high - low),
    )


def _column(v):
    if v["width"] is None:
        raise missing(CALC_ID, "a column needs width.", "Give the other side of the section.")
    height, held = v["height"], v["column_held"]
    along_t = height if held in ("both", "thickness") else 2.0 * height
    along_b = height if held in ("both", "width") else 2.0 * height
    sides = [
        (1000.0 * along_t / v["thickness"], along_t, v["thickness"]),
        (1000.0 * along_b / v["width"], along_b, v["width"]),
    ]
    ratio, effective, side = max(sides, key=lambda s: s[0])
    return ratio, effective, 0.0, side, 1.0


def _wall(v):
    solid = effective = v["thickness"]
    factor = 1.0
    if v["wall_type"] == "piers":
        if None in (v["pier_spacing"], v["pier_width"], v["pier_thickness"]):
            raise missing(CALC_ID, "piers need pier_spacing, pier_width and pier_thickness.", "Give all three.")
        if v["pier_thickness"] < solid or v["pier_width"] > v["pier_spacing"]:
            raise scope_error(CALC_ID, "the piers do not fit the wall.", "The pier thickness includes the wall.")
        factor = _stiffening(v["pier_spacing"] / v["pier_width"], v["pier_thickness"] / solid)
        effective = factor * solid
    elif v["wall_type"] == "cavity":
        if v["second_leaf"] is None:
            raise missing(CALC_ID, "a cavity wall needs second_leaf.", "Give the thickness of the other leaf.")
        if min(solid, v["second_leaf"]) < 75.0:
            raise scope_error(CALC_ID, "a leaf of a cavity wall is thinner than 75 mm.", "Use a thicker leaf.")
        solid = effective = 2.0 / 3.0 * (solid + v["second_leaf"])
    height = _HEIGHT[v["supports"]] * v["height"]
    ratio, length = 1000.0 * height / effective, 0.0
    if v["ends"] != "none":
        if v["length"] is None:
            raise missing(CALC_ID, "ends other than none need length.", "Give the length between the cross walls.")
        length = _LENGTH[v["ends"]] * v["length"]
        ratio = min(ratio, 1000.0 * length / solid)
    return ratio, height, length, effective, factor


def _formula(v, ctx):
    if v["member"] == "column":
        ratio, height, length, thickness, factor = _column(v)
        limit = 12.0
    else:
        ratio, height, length, thickness, factor = _wall(v)
        limit = 27.0 if v["mortar_type"] == "cement" else 20.0 if v["storeys"] == "up_to_2" else 13.0
    if ratio > limit * (1.0 + 1e-9):
        ctx.warn("too_slender", "The slenderness ratio is above the limit of the code for a load bearing member.")
    return {
        "slenderness": ratio,
        "slenderness_limit": limit,
        "utilization": ratio / limit,
        "effective_height": height,
        "effective_length": length,
        "effective_thickness": thickness,
        "stiffening_factor": factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Slenderness ratio of masonry walls and columns (IS 1905)",
        version="1.0.0",
        summary="Effective height, length and thickness of a masonry wall or column, the slenderness ratio that governs and its limit.",
        keywords=(
            "slenderness ratio",
            "effective height",
            "effective length",
            "effective thickness",
            "stiffening coefficient",
            "masonry column",
            "cavity wall",
            "长细比",
            "有效高度",
            "有效长度",
            "加劲系数",
            "IS 1905",
            "Indian Standard",
            "印度标准砌体",
        ),
        inputs=(
            Param(
                "member",
                "wall or column. A piece of wall not longer than 4 times its thickness is a column, unless a cross wall holds it.",
                kind="choice",
                choices=("wall", "column"),
                required=False,
                default="wall",
                default_reason="a wall",
            ),
            Param(
                "height",
                "Height between the centres of the supports; at a footing from its top.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thickness",
                "Thickness of the wall without the raked part of the joints. For a column, one side of its section; for a cavity wall, one leaf.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "supports",
                "Wall at its top and bottom. full: a concrete floor or a footing, which also stops rotation. partial: only held sideways, as by an anchored timber floor. full_partial: one of each. free_top: full at the foot, no support at the top.",
                kind="choice",
                choices=("full", "full_partial", "partial", "free_top"),
                required=False,
                default="partial",
                default_reason="both ends only held sideways, the safe choice of the first three",
            ),
            Param(
                "ends",
                "Wall at its two upright ends. none: do not use the length. continuous: runs on past a cross wall. supported: stops at a cross wall. free: no cross wall.",
                kind="choice",
                choices=(
                    "none",
                    "both_continuous",
                    "supported_continuous",
                    "both_supported",
                    "free_continuous",
                    "free_supported",
                ),
                required=False,
                default="none",
                default_reason="only the height counts",
            ),
            Param(
                "length",
                "Length of the wall between the cross walls or piers, or from one of them to the free end.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_type",
                "solid; piers: solid wall bonded into piers or cross walls; cavity: two leaves with ties.",
                kind="choice",
                choices=("solid", "piers", "cavity"),
                required=False,
                default="solid",
                default_reason="a solid wall without piers",
            ),
            Param(
                "pier_spacing",
                "Distance between piers or cross walls, centre to centre.",
                unit="mm",
                symbol="S_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pier_width",
                "Width of a pier along the wall, or thickness of a cross wall.",
                unit="mm",
                symbol="w_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pier_thickness",
                "Thickness of a pier, wall included. For cross walls give 3 times the wall.",
                unit="mm",
                symbol="t_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "second_leaf",
                "Thickness of the other leaf of a cavity wall.",
                unit="mm",
                symbol="t_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Other side of the section of a column.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "column_held",
                "Directions in which a beam or floor holds the top of the column: both, thickness (against moving along side t), width (along side b) or none.",
                kind="choice",
                choices=("both", "thickness", "width", "none"),
                required=False,
                default="both",
                default_reason="a floor of beams and slab on the column",
            ),
            Param(
                "mortar_type",
                "cement: mortar with Portland cement. lime: lime mortar.",
                kind="choice",
                choices=("cement", "lime"),
                required=False,
                default="cement",
                default_reason="cement in the mortar",
            ),
            Param(
                "storeys",
                "Number of storeys. It matters for lime mortar only.",
                kind="choice",
                choices=("up_to_2", "more"),
                required=False,
                default="more",
                default_reason="the stricter limit",
            ),
        ),
        outputs=(
            Output("slenderness", "Slenderness ratio that governs.", "1", "SR"),
            Output("slenderness_limit", "Largest slenderness ratio that the code allows.", "1", "SR_max"),
            Output("utilization", "Ratio of the two. The member is fine up to 1.", "1", "U"),
            Output("effective_height", "Effective height; for a column, in the direction that governs.", "m", "h"),
            Output("effective_length", "Effective length of the wall; 0 if not used.", "m", "l"),
            Output("effective_thickness", "Effective thickness for the height.", "mm", "t_e"),
            Output("stiffening_factor", "Stiffening coefficient of the piers.", "1", "k_n"),
        ),
        formulas=(
            "wall: SR = min(h/t_e, l/t)",
            "h = 0.75·H (full), 0.85·H (one end partial), 1.0·H (partial), 1.5·H (free top)",
            "l = 0.8·L, 0.9·L, 1.0·L, 1.5·L or 2.0·L by Table 5",
            "t_e = k_n·t (piers), 2/3·(t + t_2) (cavity)",
            "column: SR = max(h_t/t, h_b/b) ≤ 12, h = H if held, else 2·H",
        ),
        assumptions=(
            "Cross walls and piers are at least half as thick as the wall and 90 mm, at least H/5 long, and bonded to it.",
            "Piers closer than 6 times their width count like 6; thicker than 3 times the wall like 3.",
            "The effective length goes with the thickness without the piers.",
        ),
        limitations=(
            IS_SCOPE,
            "An opening taller than H/2 makes a free end at the opening. For a continuous end no opening may lie within H/8 of the cross wall.",
            "Pieces of wall between openings have rules of their own in 4.3.3, which are not covered.",
            "For a damp-proof membrane that breaks the bond, take the larger of 0.75·H from the footing and 0.85·H from the membrane.",
            "For a cavity wall with piers in a leaf, multiply that leaf by its own coefficient first.",
        ),
        sources=(
            is1905("4.3 to 4.6, Tables 4 to 7", "Effective dimensions and limits."),
            nbc_masonry("4.3 to 4.6, Tables 4 to 7", "Second print of the same tables."),
            sp20("Example 3", "Worked example of a wall between concrete slabs."),
        ),
        related=(
            "mechanical/J-1108",
            "mechanical/J-2501",
            "mechanical/J-1308",
            "mechanical/J-1401",
        ),
        formula=_formula,
    )
)
