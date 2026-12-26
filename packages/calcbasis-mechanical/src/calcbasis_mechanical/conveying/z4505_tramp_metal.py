"""mechanical/Z-4505 — distance from a tramp metal detector to the magnet, gate or stop point."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import DETECTOR

CALC_ID = "mechanical/Z-4505"


def _formula(v, ctx):
    speed, error = v["speed"], v["position_error"]
    waiting = v["detector_delay"] + v["switch_delay"]
    stopping = v["action"] == "stop_belt"
    way = speed * (waiting + (0.5 if stopping else 1.0) * v["action_time"])
    out = {"least_distance": way + error}
    if stopping:
        out["stop_position"] = way
    else:
        out["open_time"] = 2.0 * error / speed
        if v["mass_flow"] is not None:
            # while the gate opens and closes, half of the flow is lost on average
            out["reject_mass"] = v["mass_flow"] / 3.6 * (out["open_time"] + v["action_time"])
            if v["rejects"] is not None:
                out["daily_loss"] = out["reject_mass"] * v["rejects"] / 1000.0
    if v["distance"] is not None:
        if stopping:
            enough = v["distance"] >= (way + error) * (1.0 - 1e-9)
        else:
            out["arrival_time"] = v["distance"] / speed
            out["time_margin"] = (v["distance"] - error) / speed - waiting - v["action_time"]
            enough = out["time_margin"] >= -1e-9
        if not enough:
            ctx.warn("too_close", "The object passes before the belt stands or the gate is open.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Distance from a tramp metal detector to the magnet, gate or stop point",
        version="1.0.0",
        summary="Least distance between a detector and the place where the belt must stand still or a gate must open, from belt speed, delays and stopping time, with the material lost at each reject.",
        keywords=(
            "tramp metal",
            "metal detector",
            "diverter gate",
            "reject",
            "belt stopping distance",
            "magnet",
            "金属探测器",
            "除铁器",
            "异物剔除",
            "停带距离",
            "翻板",
        ),
        inputs=(
            Param(
                "action",
                "What the detector does: stop the belt, or open a gate and close it again.",
                kind="choice",
                choices=("stop_belt", "open_gate"),
            ),
            Param("speed", "Belt speed.", unit="m/s", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param("detector_delay", "Time until the detector gives its signal.", unit="s", symbol="t_1", hard_min=0.0),
            Param(
                "switch_delay",
                "Time until the brake grips or the gate starts to move.",
                unit="s",
                symbol="t_2",
                hard_min=0.0,
            ),
            Param(
                "action_time",
                "Time until the belt stands still, or until the gate is open.",
                unit="s",
                symbol="t_3",
                hard_min=0.0,
            ),
            Param(
                "distance",
                "Distance that is there.",
                unit="m",
                symbol="L_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "position_error",
                "Uncertainty of the position of the object, from slip, size and detector.",
                unit="m",
                symbol="e",
                required=False,
                default=0.0,
                default_reason="no margin",
                hard_min=0.0,
            ),
            Param(
                "mass_flow",
                "Flow of material.",
                unit="t/h",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("rejects", "Rejects per day.", symbol="n_d", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("least_distance", "Least distance from the detector.", "m", "L_min"),
            Output("arrival_time", "Time until the object arrives.", "s", "t_a"),
            Output("time_margin", "Time left between the action and the arrival.", "s", "t_r"),
            Output("stop_position", "Place of the object behind the detector when the belt stands.", "m", "x_s"),
            Output("open_time", "Time the gate must stay fully open for this error of position.", "s", "t_o"),
            Output("reject_mass", "Material lost at one reject.", "kg", "m_1"),
            Output("daily_loss", "Material lost per day.", "t", "m_d"),
        ),
        formulas=(
            "L_min = v·(t_1 + t_2 + t_3/2) + e to stop",
            "L_min = v·(t_1 + t_2 + t_3) + e for a gate",
            "t_o = 2·e/v, m_1 = Q·(t_o + t_3)/3.6",
        ),
        assumptions=(
            "The belt slows down evenly, and the object lies still on it.",
            "The gate closes as fast as it opens.",
        ),
        limitations=(
            "A loaded belt that coasts without a brake stops at a place that changes with its load: use the longest stopping time.",
            "The material in free fall at the head pulley takes extra time that is not included.",
        ),
        sources=(DETECTOR,),
        related=(
            "mechanical/Z-3104",
            "mechanical/Z-3106",
            "mechanical/Z-9201",
            "mechanical/Z-1101",
        ),
        formula=_formula,
    )
)
