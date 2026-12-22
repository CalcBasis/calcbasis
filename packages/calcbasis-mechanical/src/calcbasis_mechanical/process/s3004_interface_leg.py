"""mechanical/S-3004 — heavy liquid overflow leg and interface."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DECANTER_LECTURE, MECHANICS, positive

CALC_ID = "mechanical/S-3004"


def _formula(v, ctx):
    ratio = v["light_density"] / v["heavy_density"]
    if ratio >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the light liquid must be lighter than the heavy one. No result is returned.",
            hint="Check whether the two densities were swapped.",
        )
    if (v["interface_height"] is None) == (v["heavy_overflow_height"] is None):
        raise CalcError(
            "missing_input" if v["interface_height"] is None else "invalid_value",
            f"{CALC_ID}: give exactly one of interface_height and heavy_overflow_height.",
            hint="Give the interface to get the overflow height, or the overflow to get the interface.",
        )
    top, loss = v["light_overflow_height"], v["leg_head_loss"]
    if v["interface_height"] is not None:
        interface = v["interface_height"]
        leg = interface + (top - interface) * ratio - loss
    else:
        leg = v["heavy_overflow_height"]
        interface = (leg + loss - top * ratio) / (1.0 - ratio)
    if not 0.0 < interface < top or leg <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: there is no interface between the bottom and the light liquid outlet. No result is returned.",
            hint="The heavy liquid overflow must lie a little below the light liquid overflow.",
        )
    shift = 1.0 / (1.0 - ratio)
    if shift > 20.0:
        ctx.warn("sensitive_interface", f"One millimetre at the overflow moves the interface by {shift:.3g} mm.")
    return {
        "overflow_height": leg,
        "interface_level": interface,
        "light_layer": top - interface,
        "overflow_difference": top - leg,
        "interface_shift": shift,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Interface level and heavy liquid overflow leg of a decanter",
        version="1.0.0",
        summary=(
            "Height of the overflow leg of the heavy liquid that holds the interface of a decanter where you want "
            "it, or the interface that a given leg produces. With how far the interface moves when the leg is "
            "changed."
        ),
        keywords=(
            "interface level decanter",
            "heavy phase leg",
            "overflow leg height",
            "liquid-liquid interface",
            "siphon take-off",
            "weir leg",
            "界面高度",
            "重相溢流管",
            "液封高度",
            "油水界面",
        ),
        inputs=(
            positive("light_density", "Density of the light liquid.", "kg/m**3", "ρ_1"),
            positive("heavy_density", "Density of the heavy liquid.", "kg/m**3", "ρ_2"),
            positive("light_overflow_height", "Height of the light liquid overflow above the bottom.", "mm", "H_1"),
            positive(
                "interface_height",
                "Wanted height of the interface. Give this or heavy_overflow_height.",
                "mm",
                "H_3",
                required=False,
            ),
            positive(
                "heavy_overflow_height",
                "Height of the heavy liquid overflow. Give this or interface_height.",
                "mm",
                "H_2",
                required=False,
            ),
            Param(
                "leg_head_loss",
                "Friction loss in the leg, as head of heavy liquid.",
                unit="mm",
                symbol="h_f",
                required=False,
                default=0.0,
                default_reason="wide leg with little friction",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("overflow_height", "Height of the heavy liquid overflow above the bottom.", "mm", "H_o"),
            Output("interface_level", "Height of the interface above the bottom.", "mm", "H_i"),
            Output("light_layer", "Thickness of the light liquid.", "mm", "h_1"),
            Output("overflow_difference", "How far the heavy overflow lies below the light one.", "mm", "ΔH"),
            Output("interface_shift", "Movement of the interface per unit of movement of the leg.", "1", "k_i"),
        ),
        formulas=(
            "H_o = H_i + (H_1 − H_i)·ρ_1/ρ_2 − h_f, with H_i = H_3",
            "H_i = (H_o + h_f − H_1·ρ_1/ρ_2)/(1 − ρ_1/ρ_2), with H_o = H_2",
            "h_1 = H_1 − H_i, ΔH = H_1 − H_o",
            "k_i = 1/(1 − ρ_1/ρ_2)",
        ),
        assumptions=(
            ("Both overflows are open to the same pressure and the leg is vented, so that it does not siphon."),
            ("The liquids are at rest; the crest over the weirs is part of the heights."),
        ),
        limitations=(
            ("At start-up fill the vessel with heavy liquid first, or the light liquid leaves through the leg."),
            (
                "A small density difference makes the interface very sensitive: make the leg adjustable or "
                "control the level."
            ),
        ),
        sources=(
            DECANTER_LECTURE,
            MECHANICS,
        ),
        related=(
            "mechanical/S-3001",
            "mechanical/S-3002",
        ),
        formula=_formula,
    )
)
