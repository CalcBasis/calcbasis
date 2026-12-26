"""mechanical/Z-6509 — throw of the material from the buckets and place of the discharge chute."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import THROW_OFF, G, scope_error

CALC_ID = "mechanical/Z-6509"


def _formula(v, ctx):
    near, far = v["inner_radius"] / 1000.0, v["outer_radius"] / 1000.0
    if near >= far:
        raise CalcError("invalid_value", f"{CALC_ID}: the inner radius is not below the outer one.", hint="Check both.")
    omega, angle, depth = v["speed"] * math.pi / 30.0, math.radians(v["release_angle"]), v["lip_depth"] / 1000.0

    def throw(radius):
        fall, across = omega * radius * math.sin(angle), omega * radius * math.cos(angle)
        height = radius * math.cos(angle) + depth
        if height < 0.0:
            raise scope_error(CALC_ID, "the lip lies above the point of release.", "Check lip_depth and release_angle.")
        # positive root of g·t²/2 + fall·t - height = 0, without loss of digits
        root = math.sqrt(fall**2 + 2.0 * G * height)
        time = 2.0 * height / (fall + root) if fall + root > 0.0 else 0.0
        return radius * math.sin(angle) + across * time, time, math.hypot(across, root)

    inner, _, _ = throw(near)
    outer, time, speed = throw(far)
    ratio = omega**2 * near / G
    out = {
        "inner_reach": 1000.0 * inner,
        "outer_reach": 1000.0 * outer,
        "bucket_margin": 1000.0 * (inner - far),
        "impact_speed": speed,
        "fall_time": time,
        "force_ratio": ratio,
        "free_angle": math.degrees(math.acos(min(1.0, ratio))),
    }
    if out["free_angle"] > v["release_angle"] + 1e-9:
        ctx.warn("not_free_yet", "At this angle the inner material still rests on the bucket: it leaves later.")
    if inner < far:
        ctx.warn("hits_buckets", "The inner material falls onto the buckets that go down.")
    if v["lip_distance"] is not None:
        out["lip_margin"] = 1000.0 * inner - v["lip_distance"]
        if out["lip_margin"] < 0.0:
            ctx.warn("back_legging", "Part of the material misses the chute and falls back into the elevator.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Throw of the material from the buckets and place of the discharge chute",
        version="1.0.0",
        summary="Path of the inner and outer edge of the material that leaves the buckets at the head of an elevator, where it crosses the level of the chute lip, and whether it clears the lip and the falling buckets.",
        keywords=(
            "bucket elevator discharge",
            "trajectory",
            "throat",
            "discharge chute",
            "head section",
            "斗式提升机",
            "抛料轨迹",
            "卸料口",
            "机头罩",
            "回料",
        ),
        inputs=(
            Param(
                "inner_radius",
                "Radius of the inner edge of the material in the bucket, from the head shaft.",
                unit="mm",
                symbol="r_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outer_radius",
                "Radius of the outer edge of the bucket.",
                unit="mm",
                symbol="r_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed of the head shaft.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "release_angle",
                "Angle past the top at which the material leaves the bucket.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_max=120.0,
            ),
            Param(
                "lip_depth", "Depth of the chute lip below the head shaft; negative above it.", unit="mm", symbol="H"
            ),
            Param(
                "lip_distance",
                "Horizontal distance of the lip from the head shaft.",
                unit="mm",
                symbol="X_L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "inner_reach",
                "Distance from the shaft at which the inner edge crosses the level of the lip.",
                "mm",
                "X_1",
            ),
            Output("outer_reach", "The same for the outer edge.", "mm", "X_2"),
            Output("lip_margin", "Inner reach less distance of the lip.", "mm", "m_L"),
            Output("bucket_margin", "Inner reach less the outer radius of the falling buckets.", "mm", "m_B"),
            Output("impact_speed", "Speed of the outer edge at this level.", "m/s", "v_2"),
            Output("fall_time", "Time of the outer edge until then.", "s", "t_2"),
            Output(
                "free_angle",
                "Angle past the top from which the inner edge is no longer held by the bucket floor.",
                "deg",
                "θ_f",
            ),
            Output("force_ratio", "Centrifugal force over weight at the inner edge.", "1", "r_c"),
        ),
        formulas=(
            "x = r·sin θ + ω·r·cos θ·t, −H = r·cos θ − ω·r·sin θ·t − g·t²/2",
            "r_c = ω²·r_1/g, cos θ_f = min(1, r_c)",
        ),
        assumptions=(
            "Each grain leaves with the speed of the bucket at its radius and flies without air drag.",
            "The whole filling leaves at one angle. In reality it leaves over a range of angles: try the first and the last one.",
        ),
        limitations=(
            "Sticky material leaves late or not at all.",
            "Buckets of continuous elevators pour over the back of the next bucket, which guides the material. This throw does not describe them.",
        ),
        sources=(THROW_OFF,),
        related=(
            "mechanical/Z-6507",
            "mechanical/Z-6501",
            "mechanical/Z-4401",
        ),
        formula=_formula,
    )
)
