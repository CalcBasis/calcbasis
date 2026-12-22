"""mechanical/M-5302 — coil diameter and length of a torsion spring when it is wound up."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._spring import active, coil, index, wire

CALC_ID = "mechanical/M-5302"

SAME_WIRE = Source(
    title="Same wire on more coils",
    license_status="own_derivation",
    note="The wire length π·D·n does not change. Winding up by the angle φ gives n + φ/360 coils on the diameter "
    "D·n/(n + φ/360), and touching coils need one wire diameter more length for each added coil.",
)


def _formula(v, ctx):
    d, big_d, n = v["wire_diameter"], v["coil_diameter"], v["active_coils"]
    index(CALC_ID, ctx, d, big_d)
    turns = v["angle"] / 360.0
    if v["direction"] == "unwinding":
        turns = -turns
        if n + turns <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: {v['angle']:g} degrees against the winding would open all {n:g} coils.",
                hint="Use more coils or a smaller angle.",
            )
        ctx.warn("against_winding", "The spring is turned against its winding; it opens and may jam in a housing.")
    now = big_d * n / (n + turns)
    gap = v["coil_gap"]
    long_free = (n + 1.0) * d + n * gap
    long_now = (n + 1.0 + turns) * d + n * gap
    result = {
        "loaded_coil_diameter": now,
        "loaded_inner_diameter": now - d,
        "loaded_outer_diameter": now + d,
        "diameter_change": now - big_d,
        "loaded_coils": n + turns,
        "free_body_length": long_free,
        "loaded_body_length": long_now,
    }
    pin = v["mandrel_diameter"]
    if pin is not None:
        play = now - d - pin
        result["mandrel_play"] = play
        if pin >= big_d - d:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a pin of {pin:g} mm does not fit into the spring, which is {big_d - d:g} mm wide inside.",
                hint="Use a thinner pin or a larger coil.",
            )
        if play <= 0.0:
            ctx.warn(
                "grips_mandrel",
                f"The wound-up spring is {now - d:.4g} mm wide inside and grips the pin of {pin:g} mm. Use a thinner pin, "
                "a larger coil or more coils.",
            )
        elif turns > 0.0:
            result["angle_until_grip"] = 360.0 * n * (big_d / (pin + d) - 1.0)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Torsion spring wind-up diameter",
        version="1.0.0",
        summary=(
            "Coil diameter, body length and play on the pin of a torsion spring after it has been wound up or opened by an angle."
        ),
        keywords=(
            "torsion spring mandrel",
            "torsion spring diameter under load",
            "spring wind up",
            "mandrel clearance",
            "扭簧内径",
            "扭簧芯轴",
            "扭簧收缩",
        ),
        inputs=(
            wire(),
            coil("Mean diameter of the coils without load."),
            active("Number of coils without load."),
            positive("angle", "Angle by which the coils are turned.", "deg", "φ"),
            Param(
                "direction",
                "winding: the coils close. unwinding: the coils open.",
                kind="choice",
                choices=("winding", "unwinding"),
                default="winding",
                default_reason="the usual direction",
            ),
            Param(
                "coil_gap",
                "Gap between neighbouring coils without load.",
                unit="mm",
                symbol="a",
                default=0.0,
                default_reason="coils that touch",
                hard_min=0.0,
            ),
            positive("mandrel_diameter", "Diameter of the pin inside the spring.", "mm", "D_d", required=False),
        ),
        outputs=(
            Output("loaded_inner_diameter", "Inner coil diameter after turning.", "mm", "D_iφ"),
            Output("loaded_outer_diameter", "Outer coil diameter after turning.", "mm", "D_eφ"),
            Output("loaded_coil_diameter", "Mean coil diameter after turning.", "mm", "D_φ"),
            Output("diameter_change", "Change of the diameter, negative when it shrinks.", "mm", "ΔD"),
            Output("loaded_coils", "Number of coils after turning.", "1", "n_φ"),
            Output("free_body_length", "Length of the coils without load.", "mm", "L_K0"),
            Output("loaded_body_length", "Length that the coils need after turning.", "mm", "L_K"),
            Output("mandrel_play", "Play between spring and pin, over the diameter.", "mm", "S_d"),
            Output("angle_until_grip", "Angle at which the spring touches the pin all around.", "deg", "φ_d"),
        ),
        formulas=(
            "n_φ = n ± φ/360, D_φ = D·n/n_φ, ΔD = D_φ − D",
            "D_iφ = D_φ − d, D_eφ = D_φ + d",
            "L_K0 = (n + 1)·d + n·a, L_K = (n_φ + 1)·d + n·a",
            "S_d = D_iφ − D_d, φ_d = 360·n·(D/(D_d + d) − 1)",
        ),
        assumptions=("All coils close evenly; φ is the angle of the coils, without the bending of the arms.",),
        limitations=(
            "Arms pull the coils sideways and use up part of the play; leave some room.",
            "Leave room for the longer body too, otherwise the coils rub.",
        ),
        sources=(SAME_WIRE,),
        related=("mechanical/M-5301",),
        formula=_formula,
    )
)
