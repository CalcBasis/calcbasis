"""mechanical/K-4016 — clearance between a load and the boom."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-4016"


def _formula(v, ctx):
    angle = math.radians(v["boom_angle"])
    side = v["load_width"] / 2.0 - v["head_offset"]
    half = v["boom_depth"] / 2.0
    drop = v["hook_drop"] + v["sling_height"]
    room = drop * math.cos(angle) - side * math.sin(angle) - half
    need = max((v["least_clearance"] + half + side * math.sin(angle)) / math.cos(angle), v["sling_height"])
    head = v["foot_height"] + v["boom_length"] * math.sin(angle)
    out = {
        "clearance": room,
        "least_drop": need,
        "head_height": head,
        "bottom_height": head - drop - v["load_height"],
        "highest_bottom": head - need - v["load_height"],
        "widest_load": 2.0
        * (v["head_offset"] + (drop * math.cos(angle) - half - v["least_clearance"]) / math.sin(angle)),
    }
    if room < 0.0:
        ctx.warn("load_hits_boom", "The load touches the boom. Lower it, use a longer boom or a narrower load.")
    elif room < v["least_clearance"] * (1.0 - 1e-9):
        ctx.warn("too_close", "The clearance is smaller than you asked for.")
    if v["obstacle_height"] is not None:
        out["obstacle_room"] = out["highest_bottom"] - v["obstacle_height"]
        if out["obstacle_room"] < 0.0:
            ctx.warn("obstacle_too_high", "The load cannot pass above the obstacle. Use a longer boom.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Clearance between load and boom",
        version="1.0.0",
        summary="Clear distance between a wide load and the underside of a crane boom, how high the load can go before it gets too close, the widest load, and the room above an obstacle.",
        keywords=(
            "load to boom clearance crane",
            "wide load hits boom",
            "maximum lift height with load width boom",
            "臂架 吊物 净距",
            "吊物碰臂 吊装高度",
            "起重臂与构件的距离 校核",
        ),
        inputs=(
            positive("boom_length", "Boom from foot to head.", "m", "L"),
            Param(
                "boom_angle",
                "Angle of the boom above the horizontal.",
                unit="deg",
                symbol="φ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=89.9,
            ),
            positive("boom_depth", "Depth of the boom, with its axis in the middle.", "m", "D"),
            optional_zero("foot_height", "Height of the boom foot above ground.", "m", "h_0", "ground level"),
            optional_zero(
                "head_offset", "Hoist rope in front of the boom axis at the head.", "m", "c", "rope at the boom axis"
            ),
            positive("hook_drop", "Boom head down to the hook.", "m", "h_1"),
            optional_zero("sling_height", "Hook down to the top of the load.", "m", "h_2", "load right below the hook"),
            positive("load_width", "Width of the load in the plane of the boom.", "m", "w"),
            positive("load_height", "Height of the load.", "m", "h_3"),
            optional_zero("least_clearance", "Clearance that you want to keep.", "m", "s_0", "touching"),
            positive(
                "obstacle_height",
                "Height of a building or part that the load must pass.",
                "m",
                "H_o",
                required=False,
            ),
        ),
        outputs=(
            Output("clearance", "Clear distance between the top edge of the load and the boom.", "m", "s"),
            Output("least_drop", "Least distance from boom head to the top of the load.", "m", "d_min"),
            Output("head_height", "Height of the boom head.", "m", "H_h"),
            Output("bottom_height", "Height of the underside of the load now.", "m", "H_u"),
            Output("highest_bottom", "Greatest height of the underside of the load.", "m", "H_max"),
            Output("widest_load", "Widest load at the present hook height.", "m", "w_max"),
            Output("obstacle_room", "Room between load and obstacle at the greatest height.", "m", "ΔH"),
        ),
        formulas=(
            "s = (h_1 + h_2)·cos φ − (w/2 − c)·sin φ − D/2",
            "d_min = max{[s_0 + D/2 + (w/2 − c)·sin φ]/cos φ, h_2}",
            "H_h = h_0 + L·sin φ, H_u = H_h − h_1 − h_2 − h_3",
            "H_max = H_h − d_min − h_3, ΔH = H_max − H_o",
            "w_max = 2·{c + [(h_1 + h_2)·cos φ − D/2 − s_0]/sin φ}",
        ),
        assumptions=(
            "The rope hangs straight down, and the load is centred below the hook and level.",
            "The boom is straight and has the same depth along the part next to the load.",
        ),
        limitations=(
            "The boom bends under load and the head moves forward and down. Keep room for this.",
            "Wind and slewing make the load swing toward the boom.",
            "The hook block must also stay clear of the head. Check the least hook drop in the load chart of the crane.",
            "For a load that can turn, use its largest width.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-4015", "mechanical/K-1204", "mechanical/K-7005"),
        formula=_formula,
    )
)
