"""mechanical/J-3009 — overturning of a cantilever beam built into a masonry wall (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SCOPE, TIP_LOAD, WALL_WEIGHT, gb50003, gb55007, missing, tipping_distance, wrong

CALC_ID = "mechanical/J-3009"


def _formula(v, ctx):
    length, tail, height = v["projection"], v["embedment"], v["wall_height"]
    edge = tipping_distance(1000.0 * tail, v["beam_depth"], v["support"] == "post") / 1000.0
    spread = min(height, tail)
    if v["wall_beyond"] is not None:
        spread = min(spread, v["wall_beyond"])
    door = v["opening_width"] * v["opening_height"]
    if door > 0.0:
        near = v["opening_distance"]
        if near is None:
            raise missing(CALC_ID, "the door needs opening_distance.", "Give the distance from the outer face.")
        if near + v["opening_width"] > tail * (1.0 + 1e-9) or v["opening_height"] > height:
            raise wrong(
                CALC_ID,
                "the door must lie above the tail of the beam and below the floor.",
                "For a door past the end of the beam set wall_beyond to the masonry before it.",
            )
        if tail - near - v["opening_width"] < 0.37 - 1e-9:
            spread = 0.0
        door_moment = door * (near + v["opening_width"] / 2.0)
    else:
        door_moment = 0.0
    # Masonry above the 45 degree line past the end: height H - s at the distance s from the end.
    beyond = spread * height - spread**2 / 2.0
    beyond_moment = tail * beyond + height * spread**2 / 2.0 - spread**3 / 3.0
    face = tail * height + beyond - door
    face_moment = tail**2 * height / 2.0 + beyond_moment - door_moment
    wall = v["wall_weight"] * face
    resisting = v["wall_weight"] * (face_moment - face * edge) + v["tail_load"] * tail * (tail / 2.0 - edge)
    if v["extra_load"] > 0.0:
        if v["extra_distance"] is None:
            raise missing(CALC_ID, "extra_load needs extra_distance.", "Give its distance from the outer face.")
        resisting += v["extra_load"] * (v["extra_distance"] - edge)
    resisting *= 0.8
    if resisting <= 0.0:
        raise wrong(CALC_ID, "nothing holds the tail of the beam down.", "Give the wall or the floor above it.")
    turning = v["tip_load"] * (length + edge) + v["line_load"] * length * (length / 2.0 + edge)
    least = 1.2 if height > 0.0 else 2.0
    out = {
        "utilization": turning / resisting,
        "overturning_moment": turning,
        "resisting_moment": resisting,
        "tipping_distance": 1000.0 * edge,
        "wall_force": wall,
        "wall_distance": face_moment / face if face > 0.0 else 0.0,
        "spread": spread,
        "length_ratio": tail / length,
        "least_ratio": least,
    }
    if tail / length <= least:
        ctx.warn(
            "short_tail", f"GB 55007 asks for a length inside the wall of more than {least:g} times the projection."
        )
    if out["utilization"] > 1.0:
        ctx.warn("overloaded", "The overturning moment is above the resisting moment: the beam tips.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Overturning of a cantilever beam built into a masonry wall (GB 50003)",
        version="1.0.0",
        summary="Tipping point of a concrete cantilever beam in a masonry wall, the overturning moment, and the resisting moment from the wall and floors above its tail.",
        keywords=(
            "cantilever beam",
            "balcony beam",
            "overturning",
            "tipping",
            "embedded beam",
            "tail length",
            "挑梁",
            "抗倾覆",
            "阳台挑梁",
            "倾覆点",
            "倾覆力矩",
            "抗倾覆荷载",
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
            WALL_WEIGHT,
            Param(
                "wall_height",
                "Height of the masonry on the beam up to the floor above. 0 if no wall stands on the tail.",
                unit="m",
                symbol="H",
                hard_min=0.0,
            ),
            Param(
                "wall_beyond",
                "Length of wall without an opening past the end of the beam. Without it the wall goes on.",
                unit="m",
                symbol="l_w",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "tail_load",
                "Characteristic permanent line load on the length inside the wall: floor and beam.",
                unit="kN/m",
                symbol="g_t",
                required=False,
                default=0.0,
                default_reason="only the wall resists",
                hard_min=0.0,
            ),
            Param(
                "extra_load",
                "Characteristic permanent load of the floors above that also holds the tail down. Only if the storeys above have no cantilever beams.",
                unit="kN",
                symbol="G_e",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "extra_distance",
                "Distance of extra_load from the outer face of the wall.",
                unit="m",
                symbol="l_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opening_width",
                "Width of a door in the wall above the tail.",
                unit="m",
                symbol="b_d",
                required=False,
                default=0.0,
                default_reason="no opening above the tail",
                hard_min=0.0,
            ),
            Param(
                "opening_height",
                "Height of that door.",
                unit="m",
                symbol="h_d",
                required=False,
                default=0.0,
                default_reason="no opening above the tail",
                hard_min=0.0,
            ),
            Param(
                "opening_distance",
                "Distance from the outer face of the wall to the near side of the door.",
                unit="m",
                symbol="d_d",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("utilization", "Overturning moment over the resisting moment.", "1", "u"),
            Output("overturning_moment", "Design moment about the tipping point.", "kN*m", "M_ov"),
            Output("resisting_moment", "Design resisting moment.", "kN*m", "M_r"),
            Output("tipping_distance", "Distance of the tipping point from the outer face.", "mm", "x_0"),
            Output("wall_force", "Characteristic weight of the masonry that counts.", "kN", "G_r"),
            Output("wall_distance", "Distance of this weight from the outer face.", "m", "l_2"),
            Output("spread", "Length of wall past the end of the beam that counts, below 45°.", "m", "l_3"),
            Output("length_ratio", "Length inside the wall over the length outside.", "1", "r_l"),
            Output("least_ratio", "Least ratio in GB 55007.", "1", "r_min"),
        ),
        formulas=(
            "x_0 = min(0.3·h_b, 0.13·l_1) for l_1 ≥ 2.2·h_b, else 0.13·l_1; half of it with a post",
            "M_ov = F·(l + x_0) + q·l·(l/2 + x_0)",
            "M_r = 0.8·Σ G·(l_2 − x_0)",
            "l_3 = min(H, l_1, l_w); masonry of G_r: l_1·H + l_3·H − l_3²/2 − door",
            "M_ov ≤ M_r; l_1/l > 1.2, or > 2 without masonry on the tail",
        ),
        assumptions=(
            "The line load acts on the length outside the wall only.",
            "Less than 370 mm of masonry between a door and the end of the beam gives no spread past the end.",
            "The weights are characteristic permanent loads. The factor 0.8 is already in the resisting moment.",
        ),
        limitations=(
            SCOPE,
            "The local pressure below the beam and its moment are a check of their own (mechanical/J-3010).",
            "For slabs such as canopies along a wall see mechanical/J-3011.",
            "During construction, before the wall stands on the tail, the beam needs props.",
        ),
        sources=(
            gb50003(
                "7.4.1, 7.4.2, 7.4.3", "Tipping point, resisting moment, and Figure 7.4.3 for the masonry that counts."
            ),
            gb55007("4.2.7", "Least length inside the wall."),
        ),
        related=(
            "mechanical/J-3010",
            "mechanical/J-3011",
            "mechanical/J-2101",
        ),
        formula=_formula,
    )
)
