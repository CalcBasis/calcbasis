"""mechanical/J-3011 — overturning of a canopy held by a masonry wall (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SCOPE, TIP_LOAD, WALL_WEIGHT, gb50003, tipping_distance, wrong

CALC_ID = "mechanical/J-3011"


def _formula(v, ctx):
    length, height, beam = v["projection"], v["wall_height"], v["beam_length"]
    if beam <= v["clear_span"]:
        raise wrong(CALC_ID, "the beam must be longer than the door is wide.", "Give the full length of the beam.")
    edge = tipping_distance(v["wall_thickness"], v["beam_depth"], False) / 1000.0
    spread = min(v["clear_span"] / 2.0, height)
    area = beam * height + 2.0 * spread * (height - spread / 2.0) - v["opening_area"]
    if area <= 0.0:
        raise wrong(CALC_ID, "the windows are larger than the wall that counts.", "Check opening_area.")
    weight = v["wall_weight"] * area + v["floor_load"]
    resisting = 0.8 * weight * (v["wall_thickness"] / 2000.0 - edge)
    turning = v["area_load"] * v["canopy_width"] * length * (length / 2.0 + edge) + v["tip_load"] * (length + edge)
    out = {
        "utilization": turning / resisting,
        "overturning_moment": turning,
        "resisting_moment": resisting,
        "tipping_distance": 1000.0 * edge,
        "resisting_force": weight,
        "wall_area": area,
        "spread": spread,
    }
    if out["utilization"] > 1.0:
        ctx.warn("overloaded", "The overturning moment is above the resisting moment: the canopy tips.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Overturning of a canopy held by a masonry wall (GB 50003)",
        version="1.0.0",
        summary="Overturning of a canopy slab whose beam lies in a masonry wall above a door, held down by the masonry above that spreads at 45°.",
        keywords=(
            "canopy",
            "door canopy",
            "overturning",
            "cantilever slab",
            "porch",
            "雨篷",
            "雨篷梁",
            "抗倾覆",
            "雨棚",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "projection",
                "Length of the canopy from the face of the wall.",
                unit="m",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "canopy_width",
                "Width of the canopy along the wall.",
                unit="m",
                symbol="B",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "area_load", "Design load on the canopy with its own weight.", unit="kN/m**2", symbol="p", hard_min=0.0
            ),
            TIP_LOAD,
            Param(
                "wall_thickness",
                "Thickness of the wall, which is the length of the beam inside it.",
                unit="mm",
                symbol="l_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "beam_depth",
                "Depth of the canopy beam.",
                unit="mm",
                symbol="h_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "clear_span", "Clear width of the door.", unit="m", symbol="l_n", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "beam_length",
                "Length of the canopy beam along the wall.",
                unit="m",
                symbol="L_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_height",
                "Height of the masonry above the beam that counts.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            WALL_WEIGHT,
            Param(
                "opening_area",
                "Area of the windows in the masonry that counts.",
                unit="m**2",
                symbol="A_o",
                required=False,
                default=0.0,
                default_reason="no windows above the canopy",
                hard_min=0.0,
            ),
            Param(
                "floor_load",
                "Characteristic permanent load of floors on that part of the wall.",
                unit="kN",
                symbol="G_f",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("utilization", "Overturning moment over the resisting moment.", "1", "u"),
            Output("overturning_moment", "Design moment about the tipping point.", "kN*m", "M_ov"),
            Output("resisting_moment", "Design resisting moment.", "kN*m", "M_r"),
            Output("tipping_distance", "Distance of the tipping point from the outer face.", "mm", "x_0"),
            Output("resisting_force", "Characteristic weight that holds the canopy.", "kN", "G_r"),
            Output("wall_area", "Area of the masonry that counts.", "m**2", "A_w"),
            Output("spread", "Spread of the masonry on each side of the beam.", "m", "l_3"),
        ),
        formulas=(
            "x_0 = min(0.3·h_b, 0.13·l_1) for l_1 ≥ 2.2·h_b, else 0.13·l_1",
            "M_ov = p·B·l·(l/2 + x_0) + F·(l + x_0)",
            "M_r = 0.8·G_r·(l_1/2 − x_0) ≥ M_ov",
            "A_w = L_b·H + 2·l_3·(H − l_3/2) − A_o, l_3 = min(l_n/2, H), G_r = g_w·A_w + G_f",
        ),
        assumptions=(
            "The weights act in the middle of the wall.",
            "The wall is long enough on both sides of the door for the spread.",
            "The own weight of the canopy beam is left out, on the safe side.",
        ),
        limitations=(
            SCOPE,
            "The beam also carries torsion and the wall above it. Neither is checked here.",
            "Loads of workers and snow on the canopy are part of the design load that you give.",
        ),
        sources=(
            gb50003(
                "7.4.2, 7.4.3, 7.4.7", "Tipping point, resisting moment, and Figure 7.4.7 for the masonry that counts."
            ),
        ),
        related=(
            "mechanical/J-3009",
            "mechanical/J-3001",
            "mechanical/J-3010",
        ),
        formula=_formula,
    )
)
