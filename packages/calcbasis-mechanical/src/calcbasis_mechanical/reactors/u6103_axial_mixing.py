"""mechanical/U-6103 — bed length for which axial mixing does not matter."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MODELS_CHAPTER, own, positive, scope_error
from ._particles import DIFFUSION_CHAPTER, order
from ._trickle import PARTICLE

CALC_ID = "mechanical/U-6103"


def _formula(v, ctx):
    effort = v["order"] * -math.log1p(-v["conversion"])
    ratio = effort / (v["allowed_excess"] * v["particle_peclet"])
    d = v["particle_diameter"] / 1000.0
    out = {"shortest_length": ratio * d, "length_ratio": ratio, "peclet_needed": effort / v["allowed_excess"]}
    if v["length"] is not None:
        whole = v["particle_peclet"] * v["length"] / d
        out |= {"bed_peclet": whole, "excess": effort / whole}
        if effort / whole > 0.2:
            raise scope_error(
                CALC_ID,
                "the mixing is too strong for this relation.",
                "Use the reactor with axial dispersion (U-4103) or a longer bed.",
            )
        if effort / whole > v["allowed_excess"] * (1.0 + 1e-12):
            ctx.warn("too_short", "The bed is shorter than the limit allows.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bed length above which axial mixing does not matter",
        version="1.0.0",
        summary=(
            "Shortest length of a packed or trickle bed for which mixing along the flow costs no more than a few "
            "percent of catalyst, from the conversion, the order and the Péclet number of the particle."
        ),
        keywords=(
            "axial dispersion criterion",
            "plug flow criterion",
            "Mears criterion",
            "minimum bed length",
            "Bodenstein number",
            "laboratory reactor criteria",
            "trickle bed plug flow",
            "轴向返混判据",
            "活塞流判据",
            "最小床长",
            "佩克莱数",
            "实验反应器",
            "滴流床活塞流",
        ),
        inputs=(
            PARTICLE,
            positive(
                "particle_peclet",
                "Péclet number of the particle: velocity times particle diameter over axial dispersion coefficient, all for the same cross-section.",
                "1",
                "Pe_p",
            ),
            order(4.0),
            Param(
                "conversion",
                "Conversion at the outlet.",
                unit="1",
                symbol="X",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.9999999,
            ),
            Param(
                "allowed_excess",
                "Allowed extra length over that of a reactor without axial mixing.",
                unit="1",
                symbol="f_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.2,
                required=False,
                default=0.05,
                default_reason="usual limit in laboratory work",
            ),
            positive("length", "Length of the bed.", "m", "H", required=False),
        ),
        outputs=(
            Output("shortest_length", "Shortest bed that keeps the limit.", "m", "H_m"),
            Output("length_ratio", "The same over the particle diameter.", "1", "n_H"),
            Output("excess", "Extra length that the mixing costs in the given bed.", "1", "f_x"),
            Output("bed_peclet", "Péclet number of the given bed.", "1", "Pe_H"),
            Output("peclet_needed", "Péclet number of the bed that keeps the limit.", "1", "Pe_m"),
        ),
        formulas=(
            "H_m/d_p = n·ln[1/(1 − X)]/(f_a·Pe_p)",
            "f_x = n·ln[1/(1 − X)]/Pe_H, Pe_H = Pe_p·H/d_p, Pe_m = n·ln[1/(1 − X)]/f_a",
        ),
        assumptions=(
            (
                "Constant temperature and density, power law rate, small axial mixing: the first term of a series is "
                "used, which is good to about a tenth of the excess at 10 %."
            ),
            "With 5 % the relation is the well-known one with the factor 20.",
        ),
        limitations=(
            (
                "The Péclet number must be known: for liquids in trickle beds and for small Reynolds numbers it is "
                "far below that of a gas at high flow, so such beds must be much longer."
            ),
            "Not for reactions that heat the bed: there the mixing of the heat matters too.",
            "Flow along the wall is another error: keep at least ten particles over the diameter of the tube.",
        ),
        sources=(
            own(
                "Extra length by axial mixing",
                "The mole balance with dispersion was solved for small dispersion, with the profile without dispersion in the small term.",
            ),
            DIFFUSION_CHAPTER,
            MODELS_CHAPTER,
        ),
        related=(
            "mechanical/U-4103",
            "mechanical/U-4104",
            "mechanical/U-6101",
            "mechanical/U-7103",
        ),
        formula=_formula,
    )
)
