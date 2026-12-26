"""mechanical/J-3010 — masonry below a cantilever beam, with its moment and shear force (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SCOPE, STRENGTH, TIP_LOAD, gb50003, tipping_distance

CALC_ID = "mechanical/J-3010"


def _formula(v, ctx):
    length, width, depth = v["projection"], v["beam_width"], v["beam_depth"]
    edge = tipping_distance(1000.0 * v["embedment"], depth, v["support"] == "post")
    load = v["tip_load"] + v["line_load"] * length
    area = 1.2 * width * depth
    factor = 1.5 if v["wall_shape"] == "tee" else 1.25
    capacity = 0.7 * factor * v["strength"] * area / 1000.0
    out = {
        "utilization": 2.0 * load / capacity,
        "bearing_force": 2.0 * load,
        "capacity": capacity,
        "maximum_moment": v["tip_load"] * (length + edge / 1000.0)
        + v["line_load"] * length * (length / 2.0 + edge / 1000.0),
        "maximum_shear": load,
        "tipping_distance": edge,
        "loaded_area": area,
        "strength_factor": factor,
    }
    if out["utilization"] > 1.0:
        ctx.warn("overloaded", "The force below the beam is above what the masonry carries.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Masonry below a cantilever beam, with its moment and shear force (GB 50003)",
        version="1.0.0",
        summary="Local pressure on the masonry below a cantilever beam at the face of the wall, and the largest moment and shear force for the design of the beam.",
        keywords=(
            "cantilever beam",
            "local compression",
            "balcony beam",
            "bearing",
            "maximum moment",
            "挑梁",
            "局部受压",
            "最大弯矩",
            "剪力",
            "阳台",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "projection",
                "Length that stands out from the wall.",
                unit="m",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "embedment",
                "Length of the beam inside the wall.",
                unit="m",
                symbol="l_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "beam_depth",
                "Depth of the beam at the wall.",
                unit="mm",
                symbol="h_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "line_load",
                "Design line load on the length that stands out, with the weight of the beam.",
                unit="kN/m",
                symbol="q",
                hard_min=0.0,
            ),
            TIP_LOAD,
            Param(
                "support",
                "wall: the beam lies on masonry. post: a concrete tie column or a bearing beam lies below it at the outer face.",
                kind="choice",
                choices=("wall", "post"),
                required=False,
                default="wall",
                default_reason="the tipping point lies deeper in the wall",
            ),
            Param("beam_width", "Width of the beam.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            STRENGTH,
            Param(
                "wall_shape",
                "straight: the beam lies in a wall that ends at the face. tee: a wall crosses it at the face.",
                kind="choice",
                choices=("straight", "tee"),
            ),
        ),
        outputs=(
            Output("utilization", "Pressure force over the capacity.", "1", "u"),
            Output("bearing_force", "Force on the masonry below the beam.", "kN", "N_l"),
            Output("capacity", "Force that the masonry carries.", "kN", "N_u"),
            Output("maximum_moment", "Largest design moment of the beam.", "kN*m", "M_max"),
            Output("maximum_shear", "Largest design shear force of the beam.", "kN", "V_max"),
            Output("tipping_distance", "Distance of the tipping point from the outer face.", "mm", "x_0"),
            Output("loaded_area", "Loaded area below the beam.", "mm**2", "A_l"),
            Output("strength_factor", "Factor for the masonry around the loaded area.", "1", "γ"),
        ),
        formulas=(
            "N_l = 2·R ≤ N_u = η·γ·f·A_l, η = 0.7",
            "R = F + q·l",
            "A_l = 1.2·b·h_b; γ = 1.25 straight wall, 1.5 tee",
            "M_max = F·(l + x_0) + q·l·(l/2 + x_0), V_max = F + q·l",
            "x_0 = min(0.3·h_b, 0.13·l_1) for l_1 ≥ 2.2·h_b, else 0.13·l_1; half of it with a post",
        ),
        assumptions=(
            "The force on the masonry is twice the load outside the wall, since the tail is held down.",
            "The strength contains its adjustment factors.",
        ),
        limitations=(
            SCOPE,
            "With a concrete post below the beam the masonry check does not hold; the post carries the force.",
            "The bars of the beam are not designed here. At least half of them have to run to the end of the tail.",
        ),
        sources=(gb50003("7.4.2, 7.4.4, 7.4.5", "Eq. 7.4.4 and 7.4.5-1, 7.4.5-2, and Figure 7.4.4."),),
        related=(
            "mechanical/J-3009",
            "mechanical/J-2101",
            "mechanical/J-1001",
        ),
        formula=_formula,
    )
)
