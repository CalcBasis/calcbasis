"""mechanical/Y-5110 — v die opening, inside radius and shortest flange."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import FAB_DIE, FAB_FLANGE, FAB_FORCE, one_of

CALC_ID = "mechanical/Y-5110"


def _formula(v, ctx):
    if v["die_opening"] is not None and v["wanted_radius"] is not None:
        one_of(CALC_ID, v, ("die_opening", "wanted_radius"))
    opening, share = v["die_opening"], v["radius_share"]
    if opening is None:
        opening = v["wanted_radius"] / share if v["wanted_radius"] is not None else 8.0 * v["thickness"]
    flange = (0.7 if v["die_type"] == "standard" else 1.1) * opening
    out = {
        "opening": opening,
        "inside_radius": share * opening,
        "shortest_flange": flange,
        "opening_ratio": opening / v["thickness"],
        "radius_ratio": share * opening / v["thickness"],
    }
    if not 5.99 <= out["opening_ratio"] <= 12.01:
        ctx.warn("unusual_opening", "The opening is outside 6 to 12 times the thickness, the usual range.")
    if v["flange"] is not None and v["flange"] < flange:
        ctx.warn("flange_too_short", "The flange would slip into the die: take a narrower die or trim after bending.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="V die opening, inside radius and shortest flange",
        version="1.0.0",
        summary="Inside radius that an air bend takes in a given V die, the opening for a wanted radius, and the shortest flange that the die still holds.",
        keywords=(
            "V die opening",
            "inside radius",
            "minimum flange",
            "air forming",
            "下模开口",
            "V口",
            "内半径",
            "最小翻边",
        ),
        inputs=(
            Param("thickness", "Thickness of the sheet.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "die_opening",
                "Opening of the V die.",
                unit="mm",
                symbol="V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_radius",
                "Inside radius wanted, to find the opening.",
                unit="mm",
                symbol="R_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "radius_share",
                "Inside radius over die opening: about 0.16 for mild steel, 0.20 to 0.22 for stainless steel.",
                symbol="s",
                required=False,
                default=0.16,
                default_reason="cold-rolled steel of 60 ksi (414 MPa)",
                hard_max=0.5,
                hard_min=0.05,
            ),
            Param(
                "die_type",
                "Kind of V die.",
                kind="choice",
                choices=("standard", "acute"),
                required=False,
                default="standard",
                default_reason="common die for bends up to 90°",
            ),
            Param(
                "flange",
                "Flange planned, measured to the outer corner.",
                unit="mm",
                symbol="A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("opening", "Opening of the V die.", "mm", "V"),
            Output("inside_radius", "Inside radius of the bend.", "mm", "R"),
            Output("shortest_flange", "Shortest flange.", "mm", "A_min"),
            Output("opening_ratio", "Opening over thickness.", "1", "r_V"),
            Output("radius_ratio", "Inside radius over thickness.", "1", "r_R"),
        ),
        formulas=(
            "V = 8·t (nothing given), V = R_w/s",
            "R = s·V",
            "A_min = 0.7·V (standard), A_min = 1.1·V (acute)",
        ),
        assumptions=(
            "The punch radius is smaller than the radius that the sheet takes by itself.",
            "The opening of 8 times the thickness is the basis on which press brakes are rated.",
        ),
        limitations=(
            "These are rules of thumb of a trade journal; the share changes with material, coil and rolling direction.",
            "A punch with a larger radius sets the inside radius itself.",
        ),
        sources=(
            FAB_DIE,
            FAB_FLANGE,
            FAB_FORCE,
        ),
        related=(
            "mechanical/Y-5101",
            "mechanical/Y-5104",
            "mechanical/Y-5105",
            "mechanical/Y-5107",
        ),
        formula=_formula,
    )
)
