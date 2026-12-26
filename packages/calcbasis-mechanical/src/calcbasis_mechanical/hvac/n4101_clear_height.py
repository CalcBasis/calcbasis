"""mechanical/N-4101 — clear height below the smoke."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_51251, missing, scope_error

CALC_ID = "mechanical/N-4101"


def _formula(v, ctx):
    room, storey, base = v["room_height"], v["storey_height"], v["storey_floor"]
    if storey is None and base > 0.0:
        raise missing(CALC_ID, "the height of the highest storey is missing.", "Give storey_height with storey_floor.")
    high = room if storey is None else storey
    clear = 0.5 * high if high <= 3.0 else 1.6 + 0.1 * high
    bottom = base + clear
    least = max(0.5, room * (0.2 if v["exhaust"] == "natural" else 0.1))
    most = room - bottom
    if most < least:
        raise scope_error(
            CALC_ID,
            f"only {max(most, 0.0):.2f} m are left for smoke, but the layer needs {least:.2f} m.",
            "Raise the ceiling, use fans instead of vents or close off the highest storey.",
        )
    depth = v["layer_depth"]
    if depth is None:
        depth = most
    elif depth < least:
        ctx.warn("layer_too_thin", f"The smoke layer has to be at least {least:.2f} m deep.")
    elif depth > most:
        ctx.warn("clear_height_missed", f"The smoke layer may be at most {most:.2f} m deep to keep the clear height.")
    plume = room - depth - v["fuel_height"]
    if plume <= 0.0:
        raise scope_error(CALC_ID, "the smoke layer reaches down to the fire.", "Check the depth and the fuel height.")
    return {
        "clear_height": clear,
        "layer_bottom": bottom,
        "minimum_depth": least,
        "maximum_depth": most,
        "plume_height": plume,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Clear height below the smoke and depth of the smoke layer (GB 51251)",
        version="1.0.0",
        summary=(
            "Least height that must stay free of smoke for people to escape, least depth of the smoke reservoir "
            "for vents or fans, and the range in which the bottom of the smoke layer can lie, after clauses 4.6.2 "
            "and 4.6.9 of GB 51251."
        ),
        keywords=(
            "minimum clear height",
            "smoke layer depth",
            "smoke reservoir",
            "smoke curtain depth",
            "最小清晰高度",
            "储烟仓厚度",
            "挡烟垂壁高度",
            "烟层底部高度",
        ),
        inputs=(
            Param(
                "room_height",
                "Clear height of the space from the floor to the ceiling where the smoke gathers.",
                unit="m",
                symbol="H_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "storey_height",
                "Height of the highest storey used for escape, for a space over several storeys.",
                unit="m",
                symbol="H_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "storey_floor",
                "Height of the floor of that storey above the floor of the space.",
                unit="m",
                symbol="h_s",
                hard_min=0.0,
                default=0.0,
                default_reason="space of one storey",
            ),
            Param(
                "exhaust",
                "How the smoke leaves: by fans or by vents.",
                kind="choice",
                choices=("mechanical", "natural"),
                default="mechanical",
                default_reason="exhaust with fans",
            ),
            Param(
                "fuel_height",
                "Height of the burning surface above the floor of the space.",
                unit="m",
                symbol="h_f",
                hard_min=0.0,
                default=0.0,
                default_reason="fire on the floor",
            ),
            Param(
                "layer_depth",
                "Planned depth of the smoke layer, to be checked.",
                unit="m",
                symbol="d_p",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("clear_height", "Least height free of smoke above the floor of the storey.", "m", "H_q"),
            Output(
                "layer_bottom", "Lowest allowed bottom of the smoke layer above the floor of the space.", "m", "z_b"
            ),
            Output("minimum_depth", "Least depth of the smoke layer.", "m", "d_1"),
            Output("maximum_depth", "Greatest depth that leaves the clear height.", "m", "d_2"),
            Output(
                "plume_height",
                (
                    "Height of the plume from the fire to the bottom of the layer, for the planned depth or else the "
                    "greatest."
                ),
                "m",
                "Z",
            ),
        ),
        formulas=(
            "H_q = 1.6 + 0.1·H′, or 0.5·H′ for a height H′ up to 3 m; H′ = H_n for one storey, H_s for several",
            "z_b = h_s + H_q",
            "d_1 = max(x·H_n, 0.5 m), x = 0.1 (fans) or 0.2 (vents)",
            "d_2 = H_n − z_b",
            "Z = H_n − d − h_f, d = d_p or else d_2",
        ),
        assumptions=(
            (
                "For a sloped roof the clear height reaches to the middle of the exhaust opening, for an open ceiling "
                "to the slab above."
            ),
        ),
        limitations=(
            "The clear height is a least value: a higher smoke layer gives more smoke that is cooler.",
            "The smoke curtains must reach at least to the bottom of the layer.",
        ),
        sources=(GB_51251,),
        related=(
            "mechanical/N-4002",
            "mechanical/N-4102",
            "mechanical/N-4105",
        ),
        formula=_formula,
    )
)
