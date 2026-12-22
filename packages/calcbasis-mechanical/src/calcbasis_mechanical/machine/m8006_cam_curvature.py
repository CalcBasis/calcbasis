"""mechanical/M-8006 — curvature of a disc cam and undercutting."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._cam import ANGLE, CONTACT, DIRECTION, LAW, LIFT, MOTION, OFFSET, path_radius, stroke_of, translating
from ._drive import positive

CALC_ID = "mechanical/M-8006"


def _formula(v, ctx):
    stroke, need = stroke_of(v), v["needed_curvature"]
    result = {}
    if v["follower"] == "flat":
        if v["roller_diameter"] is not None or v["offset"]:
            raise CalcError(
                "conflicting_inputs",
                f"{CALC_ID}: a flat follower has no roller, and its offset does not change the cam.",
                hint="Leave out roller_diameter and offset, or choose follower = roller.",
            )
        low, at = stroke.highest(lambda state, _: -(state[0] + state[2]))
        result["needed_base_diameter"] = 2.0 * max(need + low, 0.0)
        result["sharpest_position"] = at * v["cam_angle"]
        if v["base_diameter"] is not None:
            result["smallest_curvature"] = v["base_diameter"] / 2.0 - low
    else:
        if v["roller_diameter"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the diameter of the roller is missing.",
                hint="Give roller_diameter, or choose follower = flat.",
            )
        roller, e = v["roller_diameter"] / 2.0, v["offset"]

        def sharpest(prime: float) -> tuple[float, float]:
            y0 = math.sqrt(prime**2 - e**2)
            return stroke.highest(
                lambda state, _: 1.0 / path_radius(*translating(e, y0 + state[0], state[1], state[2]), 1.0)
            )

        def fits(prime: float) -> bool:
            return sharpest(prime)[0] * (roller + need) <= 1.0

        least = max(roller, abs(e)) * (1.0 + 1e-9)
        high = least + v["lift"]
        while not fits(high):
            high *= 2.0
        low = high
        while low > least and fits(low):
            high, low = low, max(low / 1.1, least)
        if fits(low):
            high = low
        else:
            for _ in range(60):
                middle = (low + high) / 2.0
                low, high = (low, middle) if fits(middle) else (middle, high)
        result["needed_base_diameter"] = 2.0 * (high - roller)
        if v["base_diameter"] is not None:
            prime = v["base_diameter"] / 2.0 + roller
            if prime <= abs(e):
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: the follower passes beside the base circle.",
                    hint="Use a larger base_diameter or a smaller offset.",
                )
            sharp, at = sharpest(prime)
            result["sharpest_position"] = at * v["cam_angle"]
            result["smallest_curvature"] = 1.0 / sharp - roller
            result["pitch_curvature"] = 1.0 / sharp
            result["largest_roller_diameter"] = 2.0 * max(1.0 / sharp - need, 0.0)
    smallest = result.get("smallest_curvature")
    if smallest is not None:
        if smallest <= 0.0:
            ctx.warn("undercut", "The cam is undercut and cannot give this motion. Use a larger base circle.")
        elif smallest < need * (1.0 - 1e-9):
            ctx.warn("too_sharp", f"The smallest radius of {smallest:.4g} mm is below {need:g} mm.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Cam curvature and undercutting",
        version="1.0.0",
        summary=(
            "Smallest radius of curvature of a disc cam with roller or flat follower, the base circle that avoids undercutting and "
            "the largest roller."
        ),
        keywords=(
            "cam undercutting",
            "radius of curvature of a cam",
            "largest roller",
            "cusp",
            "凸轮曲率半径",
            "凸轮根切",
            "运动失真",
            "滚子半径",
        ),
        inputs=(
            Param(
                "follower",
                "roller: follower with a roller. flat: flat face square to the motion.",
                kind="choice",
                choices=("roller", "flat"),
                default="roller",
                default_reason="most common",
            ),
            LAW,
            LIFT,
            ANGLE,
            DIRECTION,
            Param(
                "needed_curvature",
                "Smallest radius that the cam may have. Zero is the limit of undercutting.",
                unit="mm",
                symbol="ρ_zul",
                default=0.0,
                default_reason="only undercutting is avoided",
                hard_min=0.0,
            ),
            positive("roller_diameter", "Diameter of the roller.", "mm", "D_r", required=False),
            OFFSET,
            positive("base_diameter", "Diameter of a chosen base circle, to check it.", "mm", "D_b", required=False),
        ),
        outputs=(
            Output("needed_base_diameter", "Smallest diameter of the base circle for this radius.", "mm", "D_bmin"),
            Output("smallest_curvature", "Smallest convex radius with the chosen base circle.", "mm", "ρ_min"),
            Output("sharpest_position", "Cam angle at which it occurs.", "deg", "φ_ρ"),
            Output("pitch_curvature", "Smallest radius of the path of the roller centre.", "mm", "ρ_p"),
            Output("largest_roller_diameter", "Largest roller for the same path of its centre.", "mm", "D_rmax"),
        ),
        formulas=(
            "roller: y = √((D_b + D_r)²/4 − e²) + s, s' = ds/dφ, s'' = d²s/dφ²",
            "ρ = (y² + (s' − e)²)^(3/2)/(y·(y − s'') + (s' − e)·(2·s' − e))",
            "ρ_p = min ρ where the path is convex, ρ_min = ρ_p − D_r/2 ≥ ρ_zul",
            "roller: D_rmax = 2·(ρ_p − ρ_zul)",
            "flat face: ρ_min = D_b/2 + min(s + s''), D_bmin = 2·(ρ_zul − min(s + s'')) ≥ 0",
        ),
        assumptions=("The follower moves in a straight line.",),
        limitations=(
            "Look at the other stroke and at the pressure angle (mechanical/M-8005) too; the largest base circle counts.",
            "The contact stress usually asks for a radius well above zero; see mechanical/M-8007.",
        ),
        sources=(CONTACT, MOTION),
        related=("mechanical/M-8003", "mechanical/M-8005", "mechanical/M-8007"),
        formula=_formula,
    )
)
