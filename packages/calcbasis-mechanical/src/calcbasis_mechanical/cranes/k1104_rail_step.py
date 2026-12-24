"""mechanical/K-1104 — dynamic factor from a wheel that runs over a rail step or gap."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import DYNAMICS, GRAVITY, OLD_ISO, positive

CALC_ID = "mechanical/K-1104"


def _formula(v, ctx):
    radius, size = v["wheel_radius"], v["size"]
    limit = radius if v["fault"] == "step" else 2.0 * radius
    if size >= limit:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wheel cannot pass this step or gap.",
            hint="A step must be lower than the wheel radius, and a gap smaller than the wheel diameter.",
        )
    if v["fault"] == "step":
        path, move, turns = math.sqrt(2.0 * radius * size - size**2), size, 1.0
    else:
        path, move, turns = size, radius - math.sqrt(radius**2 - size**2 / 4.0), 2.0
    time = path / 1000.0 / v["speed"]
    natural = 2.0 * math.pi * v["frequency"]
    drive = turns * math.pi / time
    if abs(drive / natural - 1.0) < 1e-5:
        drive = natural * (1.0 + 1e-5)
    scale = move / 2000.0 * natural**2 * drive**2 / (natural**2 - drive**2)

    def pull(t):
        return abs(scale * (math.cos(drive * t) - math.cos(natural * t)))

    steps = min(200 + int(40.0 * natural * time), 20000)
    best = max(range(steps + 1), key=lambda k: pull(time * k / steps))
    low, high = time * max(best - 1, 0) / steps, time * min(best + 1, steps) / steps
    for _ in range(80):
        first, second = low + (high - low) / 3.0, high - (high - low) / 3.0
        if pull(first) < pull(second):
            low = first
        else:
            high = second
    during = max(pull(low), pull(time * best / steps))
    sign = 1.0 if v["fault"] == "step" else -1.0
    after = abs(scale) * math.sqrt(max(2.0 + 2.0 * sign * math.cos(natural * time), 0.0))
    peak = max(during, after)
    out = {
        "path": path,
        "movement": move,
        "time": time * 1000.0,
        "time_ratio": v["frequency"] * time,
        "acceleration_during": during,
        "acceleration_after": after,
        "travel_factor": 1.0 + peak / GRAVITY,
        "least_factor": 1.0 - peak / GRAVITY,
    }
    if v["wheel_load"] is not None:
        out["largest_wheel_load"] = v["wheel_load"] * out["travel_factor"]
    if out["least_factor"] < 0.0:
        ctx.warn("wheel_jumps", "The wheel can lift off the rail. Lower the speed or grind the joint.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Crane wheel over a rail step or gap",
        version="1.0.0",
        summary="Dynamic factor for a crane or trolley that runs over a step or a gap in the rail, from the wheel radius, the travel speed and the natural frequency, with the model of ISO 8686-1:1989 annex D.",
        keywords=(
            "crane travelling over rail joint dynamic factor",
            "phi4 ISO 8686-1 step gap",
            "rail step crane wheel impact",
            "运行冲击系数 φ4",
            "轨道接头 高低差 间隙 冲击",
            "起重机 过轨缝 动载",
        ),
        inputs=(
            Param(
                "fault",
                "step: one rail end is higher. gap: space between two rail ends.",
                kind="choice",
                choices=("step", "gap"),
                symbol="fault",
            ),
            positive("size", "Height of the step or width of the gap.", "mm", "h_s"),
            positive("wheel_radius", "Radius of the wheel.", "mm", "r"),
            positive("speed", "Travel speed.", "m/s", "v", hard_max=20.0),
            positive("frequency", "Lowest natural frequency of the crane up and down.", "Hz", "f", hard_max=1000.0),
            positive("wheel_load", "Wheel load at rest.", "kN", "P", required=False),
        ),
        outputs=(
            Output("travel_factor", "Dynamic factor.", "1", "φ_4"),
            Output("least_factor", "Smallest factor at the rebound.", "1", "φ_4min"),
            Output("largest_wheel_load", "Wheel load with the factor.", "kN", "P_max"),
            Output("path", "Travel while the wheel moves up or dips.", "mm", "e"),
            Output("movement", "How far the wheel centre rises or dips.", "mm", "h"),
            Output("time", "Time for it.", "ms", "t_0"),
            Output("time_ratio", "This time over the period of the vibration.", "1", "α"),
            Output("acceleration_during", "Largest acceleration of the crane while the wheel passes.", "m/s**2", "a_1"),
            Output("acceleration_after", "Largest acceleration after the wheel has passed.", "m/s**2", "a_2"),
        ),
        formulas=(
            "step: e = √(2·r·h_s − h_s²), h = h_s, Ω = π/t_0; gap: e = h_s, h = r − √(r² − h_s²/4), Ω = 2·π/t_0",
            "t_0 = e/v, ω = 2·π·f, α = f·t_0",
            "a_0 = (h/2)·ω²·Ω²/|ω² − Ω²|",
            "a_1 = max|a_0·(cos Ω·t − cos ω·t)| for 0 ≤ t ≤ t_0",
            "a_2 = a_0·√(2 + 2·cos ω·t_0) (step), a_2 = a_0·√(2 − 2·cos ω·t_0) (gap)",
            "φ_4 = 1 + max(a_1, a_2)/g, φ_4min = 1 − max(a_1, a_2)/g, P_max = φ_4·P",
        ),
        assumptions=(
            "The crane acts as one mass on a spring, and the wheel centre moves along a cosine curve.",
            "All wheels that carry this mass meet the fault at the same time.",
            "Damping is left out, and the wheel stays on the rail.",
        ),
        limitations=(
            OLD_ISO,
            "The printed formulas of annex D could not be read clearly. They were worked out again from its model.",
            "One wheel of four on a joint moves the crane much less. The page is then on the safe side.",
            "The local blow between wheel and rail is higher and shorter. It matters for the rail, not for the crane.",
        ),
        sources=(
            Source(
                title="ISO 8686-1:1989, Cranes: Design principles for loads and load combinations, Part 1: General",
                publisher="International Organization for Standardization",
                license_status="method_cited",
                year=1989,
                section="clause 6.1.3.2 and annex D",
                url="https://archive.org/details/gov.in.is.iso.8686.1.1989",
                note="Model with one mass, and the shape of a step and a gap. Read as machine text in the identical Indian Standard.",
            ),
            DYNAMICS,
        ),
        related=("mechanical/K-1102", "mechanical/K-2505", "mechanical/K-3305", "mechanical/K-1504"),
        formula=_formula,
    )
)
