"""mechanical/M-2508 — bending stress of a retaining ring during fitting."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._circlip import BENDING, SHAPE
from ._drive import positive
from ._strength import MODULUS, optional

CALC_ID = "mechanical/M-2508"


def _formula(v, ctx):
    free, pass_over, seat = v["free_diameter"], v["fitting_diameter"], v["groove_diameter"]
    width, thick, modulus = v["ring_width"], v["ring_thickness"], v["elastic_modulus"]
    outside = v["position"] == "shaft"
    if outside and not free <= seat < pass_over:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the diameters do not rise from the free ring over the groove to the shaft.",
            hint="For a shaft: free_diameter ≤ groove_diameter < fitting_diameter.",
        )
    if not outside and not pass_over < seat <= free:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the diameters do not rise from the bore over the groove to the free ring.",
            hint="For a bore: fitting_diameter < groove_diameter ≤ free_diameter.",
        )
    sign = 1.0 if outside else -1.0
    radius = (free + sign * width) / 2.0
    if radius <= width / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the ring is wider than its radius.",
            hint="ring_width is the radial width of the ring.",
        )
    share = 4.0 / 3.0 if v["ring_shape"] == "even" else 1.0
    inertia = thick * width**3 / 12.0

    def stress(size: float) -> float:
        """Change of curvature times half the width times the modulus."""
        change = abs(1.0 / radius - 2.0 / (size + sign * width))
        return share * modulus * change * width / 2.0

    fitting, seated = stress(pass_over), stress(seat)
    moment = fitting * 2.0 * inertia / width
    out = {
        "fitting_stress": fitting,
        "seated_stress": seated,
        "plier_force": moment / (2.0 * radius),
        "gap_change": math.pi * abs(pass_over - free),
        "bending_moment": moment / 1e3,
        "neutral_radius": radius,
    }
    if v["yield_strength"] is not None:
        out["utilization"] = 100.0 * fitting / v["yield_strength"]
        change = v["yield_strength"] / (share * modulus * width / 2.0)
        if outside and change * radius < 1.0:
            out["limit_diameter"] = 2.0 * radius / (1.0 - change * radius) - width
        elif not outside:
            out["limit_diameter"] = 2.0 * radius / (1.0 + change * radius) + width
        if fitting > v["yield_strength"] * (1.0 + 1e-9):
            ctx.warn(
                "stays_deformed",
                "The ring yields while it is fitted and sits looser afterwards. Do not open it further than needed, and do not use it again.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Retaining ring fitting stress",
        version="1.0.0",
        summary="Bending stress of a circlip while it is opened over the shaft or closed into the bore, and in the groove, with the plier force.",
        keywords=(
            "circlip fitting stress",
            "retaining ring opening stress",
            "snap ring assembly stress",
            "circlip plier force",
            "ring expansion stress",
            "挡圈安装应力",
            "挡圈张开应力",
            "卡簧安装",
            "挡圈钳力",
        ),
        inputs=(
            Param(
                "position",
                "shaft: the ring is opened; bore: the ring is closed.",
                kind="choice",
                choices=("shaft", "bore"),
                default="shaft",
                default_reason="ring on a shaft",
            ),
            positive(
                "free_diameter", "Free ring: inside diameter for a shaft, outside diameter for a bore.", "mm", "d_3"
            ),
            positive("fitting_diameter", "Diameter of the shaft or the bore that the ring has to pass.", "mm", "d_1"),
            positive("groove_diameter", "Diameter of the groove.", "mm", "d_2"),
            positive("ring_width", "Radial width of the ring opposite its ends.", "mm", "b"),
            positive("ring_thickness", "Thickness of the ring.", "mm", "s"),
            SHAPE,
            MODULUS,
            optional("yield_strength", "Yield strength of the ring in bending.", "MPa", "R_e"),
        ),
        outputs=(
            Output("fitting_stress", "Largest bending stress during fitting.", "MPa", "σ_1"),
            Output("seated_stress", "Largest bending stress in the groove.", "MPa", "σ_2"),
            Output("utilization", "Fitting stress over yield strength.", "percent", "U"),
            Output("limit_diameter", "Diameter at which the ring begins to yield.", "mm", "d_lim"),
            Output("plier_force", "Force at the ends of the ring.", "N", "F"),
            Output("gap_change", "Change of the gap between the ends.", "mm", "Δ g"),
            Output("bending_moment", "Bending moment opposite the ends.", "N*m", "M"),
            Output("neutral_radius", "Middle radius of the free ring.", "mm", "R"),
        ),
        formulas=(
            "R = (d_3 ± b)/2, R_1 = (d_1 ± b)/2, R_2 = (d_2 ± b)/2",
            "σ_i = c·E·b/2·|1/R − 1/R_i|, i = 1, 2",
            "c = 1 for a tapered ring, 4/3 for even width",
            "M = σ_1·s·b²/6, F = M/(2·R), Δg = π·|d_1 − d_3|",
            "d_lim: σ_1 = R_e",
        ),
        assumptions=(
            "The upper sign is for a ring on a shaft, the lower one for a ring in a bore.",
            "The pliers act at the ends of the ring on its middle line. The ring stays elastic.",
        ),
        limitations=(
            "Holes in the lugs and the real outline of the ring raise the stress near them.",
            "DIN 471 and DIN 472 were not read. Many rings yield a little at the first fitting; this is allowed for by their makers.",
        ),
        sources=(BENDING,),
        related=("mechanical/M-2506", "mechanical/M-2507"),
        formula=_formula,
    )
)
