"""mechanical/Z-6515 — pendulum bucket elevator: flow, swing and chain pull."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SWING_BUCKET, G, scope_error

CALC_ID = "mechanical/Z-6515"


def _formula(v, ctx):
    speed, radius, lift = v["speed"], v["bend_radius"] / 1000.0, v["lift"]
    goods = v["filling"] * v["bucket_volume"] * v["bulk_density"] / v["spacing"]  # L·kg/m³ over mm is kg/m
    turn = speed**2 / (G * radius)
    if turn >= 1.0:
        raise scope_error(CALC_ID, "the buckets would be thrown out of line in the bends.", "Slow the chain down.")
    chain = v["moving_mass"]
    force = G * (goods * lift + v["friction"] * (chain * v["track_length"] + goods * v["level_length"]))
    inert = v["acceleration"] * (chain * (v["track_length"] + 2.0 * lift) + goods * (v["level_length"] + lift))
    out = {
        "mass_flow": 3.6 * goods * speed,
        "buckets_per_minute": 60000.0 * speed / v["spacing"],
        # greatest over the bend of the direction of gravity less the acceleration towards its centre
        "bend_swing": math.degrees(math.asin(turn)),
        "start_swing": 2.0 * math.degrees(math.atan(v["acceleration"] / G)),
        "weight_factor": 1.0 + turn,
        "material_mass": goods,
        "drive_force": force,
        "chain_pull": v["pretension"] + force + inert,
        "motor_power": force * speed / 1000.0 / v["efficiency"],
    }
    if v["bucket_clearance"] is not None and max(out["bend_swing"], out["start_swing"]) > v["bucket_clearance"]:
        ctx.warn("bucket_spills", "The buckets swing farther than allowed: start more softly or run slower.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pendulum bucket elevator: flow, swing and chain pull",
        version="1.0.0",
        summary="Flow of an elevator whose buckets swing on pins between two chains and stay upright on a Z or C shaped way, how far they swing when it starts or goes round a bend, and the chain pull and power.",
        keywords=(
            "pendulum bucket elevator",
            "Z type elevator",
            "swing bucket",
            "gravity bucket",
            "tilt",
            "摆斗提升机",
            "Z型提升机",
            "C型提升机",
            "翻斗提升机",
            "摆角",
        ),
        inputs=(
            Param(
                "bucket_volume", "Volume of one bucket.", unit="L", symbol="V_b", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "filling", "Filling of the buckets.", symbol="φ", hard_min=0.0, hard_min_exclusive=True, hard_max=1.0
            ),
            Param("bulk_density", "Bulk density.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True),
            Param("spacing", "Distance of the buckets.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param("speed", "Speed of the chain.", unit="m/s", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param("lift", "Lift.", unit="m", symbol="H", hard_min=0.0),
            Param("level_length", "Length of the level loaded parts.", unit="m", symbol="L", hard_min=0.0),
            Param(
                "moving_mass",
                "Mass per length of both chains with empty buckets.",
                unit="kg/m",
                symbol="q_K",
                hard_min=0.0,
            ),
            Param(
                "track_length",
                "Length of the whole chain loop, without the upright parts.",
                unit="m",
                symbol="L_t",
                hard_min=0.0,
            ),
            Param(
                "friction", "Friction factor of the chain rollers on the rails.", symbol="μ", hard_min=0.0, hard_max=1.0
            ),
            Param(
                "bend_radius",
                "Radius of the way at the bends.",
                unit="mm",
                symbol="R",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "acceleration",
                "Acceleration at the start.",
                unit="m/s**2",
                symbol="a",
                required=False,
                default=0.0,
                default_reason="soft start",
                hard_min=0.0,
            ),
            Param(
                "bucket_clearance",
                "Swing at which a bucket spills or hits its neighbour.",
                unit="deg",
                symbol="β_zul",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            Param(
                "pretension",
                "Pull of the chains behind the drive.",
                unit="N",
                symbol="T_0",
                required=False,
                default=0.0,
                default_reason="left out",
                hard_min=0.0,
            ),
            Param(
                "efficiency",
                "Efficiency of the drive.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("mass_flow", "Flow.", "t/h", "Q"),
            Output("buckets_per_minute", "Buckets per minute.", "1/min", "n_b"),
            Output("bend_swing", "Swing of a bucket in the middle of a bend if it follows slowly.", "deg", "β_b"),
            Output("start_swing", "Largest swing of a bucket after a sudden start.", "deg", "β_a"),
            Output("weight_factor", "Greatest weight of a bucket in a bend over its weight at rest.", "1", "k_g"),
            Output("material_mass", "Material per length.", "kg/m", "q_M"),
            Output("drive_force", "Force of the drive in steady run.", "N", "F"),
            Output("chain_pull", "Pull of both chains in front of the drive at the start.", "N", "T_max"),
            Output("motor_power", "Motor power in steady run.", "kW", "P_M"),
        ),
        formulas=(
            "Q = 3.6·φ·V_b·ρ·v/t, q_M = Q/(3.6·v)",
            "β_b = arcsin(v²/(g·R)), k_g = 1 + v²/(g·R)",
            "β_a = 2·arctan(a/g)",
            "F = g·[q_M·H + μ·(q_K·L_t + q_M·L)]",
            "T_max = T_0 + F + a·[q_K·(L_t + 2·H) + q_M·(L + H)]",
        ),
        assumptions=(
            "The pins turn freely, and the material does not slosh in the bucket.",
            "At a sudden start a bucket swings to twice the angle at which it would hang in balance.",
        ),
        limitations=(
            "When the time between bends or joints matches the free swing of the buckets, the swing builds up beyond these values.",
            "Damping by stiff pins lowers the swing but tilts the buckets on slopes.",
        ),
        sources=(SWING_BUCKET,),
        related=(
            "mechanical/Z-6501",
            "mechanical/Z-6309",
            "mechanical/Z-6404",
        ),
        formula=_formula,
    )
)
