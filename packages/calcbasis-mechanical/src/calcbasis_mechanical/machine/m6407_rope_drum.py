"""mechanical/M-6407 — rope drum: rope capacity, torque and wall stress."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._rope import ROPE_DIAMETER
from ._strength import optional

CALC_ID = "mechanical/M-6407"
WINDING = Source(
    title="Rope layers on a drum and hoop pressure from the rope",
    license_status="own_derivation",
    note="Each turn is a circle at the middle of the rope. The next layer lies higher by one rope diameter if the ropes lie on top "
    "of each other, or by √3/2 of it if they lie in the gaps. The wall under one layer is a ring of the width of one pitch that "
    "is pressed together by the rope force on both sides.",
)
RISE = {"stacked": 1.0, "nested": math.sqrt(3.0) / 2.0}


def _formula(v, ctx):
    d, drum = v["rope_diameter"], v["drum_diameter"]
    pitch = d if v["pitch"] is None else v["pitch"]
    if pitch < d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the pitch is smaller than the rope diameter.",
            hint="Leave pitch out for a smooth drum with the turns side by side.",
        )
    layers = whole(CALC_ID, v["layers"], "the number of layers", 1)
    dead = v["dead_turns"]
    turns = math.floor(v["drum_length"] / pitch + 1e-9)
    if turns <= dead:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: only {turns} turns fit beside each other, not more than the dead turns.",
            hint="Make the drum longer or give fewer dead turns.",
        )
    rise = d * RISE[v["winding"]]
    circles = [drum + d + 2.0 * k * rise for k in range(layers)]
    held = [math.pi * c * turns / 1e3 for c in circles]
    held[0] -= math.pi * circles[0] * dead / 1e3
    top = circles[-1]
    force = v["rope_pull"]
    out = {
        "usable_length": sum(held),
        "dead_length": math.pi * circles[0] * dead / 1e3,
        "turns_per_layer": float(turns),
        "first_layer_diameter": circles[0],
        "top_layer_diameter": top,
        "outside_diameter": top + d,
        "torque_first_layer": force * circles[0] / 2.0,
        "torque_top_layer": force * top / 2.0,
        "diameter_ratio": circles[0] / d,
    }
    if v["rope_length"] is not None:
        rest, turn_sum = v["rope_length"], 0.0
        for circle, room in zip(circles, held, strict=True):
            used = min(rest, room)
            turn_sum += used * 1e3 / (math.pi * circle)
            rest -= used
        out["working_turns"] = turn_sum
        out["length_reserve"] = out["usable_length"] - v["rope_length"]
        if out["length_reserve"] < -1e-9:
            ctx.warn("drum_too_small", "The rope does not fit on the drum with this number of layers.")
    if v["rope_speed"] is not None:
        out["speed_first_layer"] = v["rope_speed"] * 1e3 / (math.pi * circles[0])
        out["speed_top_layer"] = v["rope_speed"] * 1e3 / (math.pi * top)
    if v["wall_thickness"] is not None:
        if 2.0 * v["wall_thickness"] >= drum:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the wall is thicker than the radius of the drum.",
                hint="wall_thickness is measured at the bottom of the grooves.",
            )
        out["wall_stress"] = 1e3 * force / (v["wall_thickness"] * pitch)
        if layers > 1:
            ctx.warn(
                "more_layers",
                "The wall stress is that of one layer. Further layers press harder on the wall; the crane standards give factors.",
            )
        if v["allowable_stress"] is not None:
            out["required_wall"] = 1e3 * force / (v["allowable_stress"] * pitch)
            if out["wall_stress"] > v["allowable_stress"] * (1.0 + 1e-9):
                ctx.warn("wall_too_thin", "The wall stress is above the allowable value.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rope drum: capacity, torque and wall stress",
        version="1.0.0",
        summary="Length of rope that a drum holds in one or more layers, torque and speed for the first and the last layer, and the "
        "stress in the drum wall under one layer.",
        keywords=(
            "rope drum capacity",
            "winch drum",
            "drum rope length",
            "drum wall thickness",
            "rope layers",
            "hoist drum",
            "卷筒容绳量",
            "卷筒壁厚",
            "多层缠绕",
            "卷扬机卷筒",
        ),
        inputs=(
            ROPE_DIAMETER,
            positive("drum_diameter", "Diameter of the drum under the rope (bottom of the grooves).", "mm", "D"),
            positive("drum_length", "Length of the drum for the rope, for one rope end.", "mm", "l"),
            optional("pitch", "Distance from turn to turn. Left out: rope diameter.", "mm", "p"),
            Param(
                "layers",
                "Number of layers.",
                symbol="m",
                default=1.0,
                default_reason="one layer",
                hard_min=1.0,
                hard_max=20.0,
            ),
            Param(
                "winding",
                "stacked: a layer lies on top of the turns below. nested: it lies in the gaps.",
                kind="choice",
                choices=("stacked", "nested"),
                default="nested",
                default_reason="the usual case; it gives the lower capacity",
            ),
            Param(
                "dead_turns",
                "Turns that always stay on the drum to relieve the rope clamp.",
                symbol="z_0",
                default=0.0,
                default_reason="not counted; crane rules ask for two or more",
                hard_min=0.0,
            ),
            positive("rope_pull", "Rope force.", "kN", "S"),
            optional("rope_length", "Rope length to be wound up.", "m", "L"),
            optional("rope_speed", "Rope speed.", "m/min", "v"),
            optional("wall_thickness", "Thickness of the drum wall under the rope.", "mm", "t"),
            optional("allowable_stress", "Allowable compressive stress of the wall.", "MPa", "σ_zul"),
        ),
        outputs=(
            Output("usable_length", "Rope length on the full drum without the dead turns.", "m", "L_max"),
            Output("length_reserve", "Usable length less rope length.", "m", "L_r"),
            Output("working_turns", "Turns of the drum for the rope length.", "1", "z_L"),
            Output("turns_per_layer", "Turns beside each other.", "1", "z"),
            Output("dead_length", "Rope length in the dead turns.", "m", "L_0"),
            Output("first_layer_diameter", "Diameter to the middle of the rope, first layer.", "mm", "D_1"),
            Output("top_layer_diameter", "Diameter to the middle of the rope, last layer.", "mm", "D_m"),
            Output("outside_diameter", "Diameter over the last layer.", "mm", "D_a"),
            Output("diameter_ratio", "First layer diameter over rope diameter.", "1", "h"),
            Output("torque_first_layer", "Torque from the rope in the first layer.", "N*m", "T_1"),
            Output("torque_top_layer", "Torque from the rope in the last layer.", "N*m", "T_m"),
            Output("speed_first_layer", "Drum speed in the first layer.", "rpm", "n_1"),
            Output("speed_top_layer", "Drum speed in the last layer.", "rpm", "n_m"),
            Output("wall_stress", "Compressive hoop stress in the wall under one layer.", "MPa", "σ_t"),
            Output("required_wall", "Wall thickness for the allowable stress.", "mm", "t_req"),
        ),
        formulas=(
            "z = floor(l/p)",
            "D_k = D + d + 2·(k − 1)·e, stacked e = d, nested e = √3/2·d",
            "L_max = π·z·Σ D_k − π·z_0·D_1, k = 1 … m",
            "T_1 = S·D_1/2, T_m = S·D_m/2, D_a = D_m + d, h = D_1/d",
            "n_1 = v/(π·D_1), n_m = v/(π·D_m)",
            "σ_t = S/(t·p), t_req = S/(σ_zul·p)",
        ),
        assumptions=(
            "Every layer is full and has the same number of turns.",
            "The slope of the rope is ignored; it adds less than 0.1 % for common drums.",
        ),
        limitations=(
            "Bending and torsion of the drum body and the bending of the wall at the edge of the winding are not included.",
            "Real winding on a smooth drum is looser; keep a reserve.",
            "The flanges have to stand above the last layer; the height is set by the crane standard.",
        ),
        sources=(WINDING,),
        related=("mechanical/M-6403", "mechanical/M-6404", "mechanical/M-7307"),
        formula=_formula,
    )
)
