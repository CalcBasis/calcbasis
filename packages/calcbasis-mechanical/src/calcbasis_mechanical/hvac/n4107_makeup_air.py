"""mechanical/N-4107 — make-up air for smoke exhaust."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_51251, GB_55036

CALC_ID = "mechanical/N-4107"


LIMITS = {"fan": 10.0, "fan_crowded": 5.0, "natural": 3.0}  # m/s, clause 4.5.6


def _formula(v, ctx):
    limit, flow = LIMITS[v["supply"]], v["share"] * v["exhaust_flow"]
    if v["share"] < 0.5:
        ctx.warn("too_little_air", "The make-up air has to be at least half of the exhaust flow (clause 4.5.2).")
    out = {"makeup_flow": flow, "speed_limit": limit, "minimum_area": flow / 3600.0 / limit}
    if v["opening_area"] is not None:
        out["speed"] = flow / 3600.0 / v["opening_area"]
        if out["speed"] > limit * (1.0 + 1e-9):
            ctx.warn("too_fast", f"The air is faster than {limit:.0f} m/s: enlarge the openings.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Make-up air for smoke exhaust: flow, opening and speed (GB 51251)",
        version="1.0.0",
        summary=(
            "Least flow of outdoor air that has to replace the smoke, the area of its openings for the allowed "
            "speed, and the speed in given openings, after clause 4.5 of GB 51251 and GB 55036."
        ),
        keywords=(
            "make-up air",
            "replacement air smoke exhaust",
            "smoke exhaust air inlet",
            "补风量",
            "排烟补风",
            "补风口风速",
            "补风口面积",
            "补风系统",
        ),
        inputs=(
            Param(
                "exhaust_flow",
                "Smoke drawn off from the zone or by the system.",
                unit="m**3/h",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "supply",
                "How the air enters: by a fan, by a fan in a crowded place, or through openings by itself.",
                kind="choice",
                choices=("fan", "fan_crowded", "natural"),
                default="natural",
                default_reason="doors and windows",
            ),
            Param(
                "share",
                "Make-up air over exhaust flow.",
                symbol="x_m",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
                soft_max=1.0,
                range_reason="more air than smoke puts the fire zone under pressure",
                default=0.5,
                default_reason="least value of the standard",
            ),
            Param(
                "opening_area",
                "Free area of the openings, to be checked.",
                unit="m**2",
                symbol="A_o",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("makeup_flow", "Make-up air.", "m**3/h", "V_b"),
            Output("speed_limit", "Largest speed in the openings.", "m/s", "v_m"),
            Output("minimum_area", "Least free area of the openings.", "m**2", "A_m"),
            Output("speed", "Speed in the given openings.", "m/s", "v_o"),
        ),
        formulas=(
            "V_b = x_m·V",
            "v_m = 10 m/s with a fan, 5 m/s in crowded places, 3 m/s through openings by itself",
            "A_m = V_b/(3600·v_m)",
            "v_o = V_b/(3600·A_o)",
        ),
        assumptions=("The air comes straight from outdoors.",),
        limitations=(
            "Corridors above ground and rooms of less than 500 m² above ground need no make-up air.",
            "Fire doors and fire windows must not serve as openings.",
            ("In the same smoke zone the openings lie below the smoke layer and at least 5 m from the smoke inlets."),
        ),
        sources=(
            GB_51251,
            GB_55036,
        ),
        related=(
            "mechanical/N-4102",
            "mechanical/N-4105",
            "mechanical/N-4108",
        ),
        formula=_formula,
    )
)
