"""mechanical/Z-7012 — conveying speed uphill in a vibrating spiral elevator or sloping trough."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import POINT_MASS, SPIRAL_TRACK, G, scope_error

CALC_ID = "mechanical/Z-7012"


STEPS = 720
CYCLE = 2.0 * math.pi


def _root(f, low, high):
    """Zero of f between low and high, where f changes its sign."""
    rising = f(high) > 0.0
    for _ in range(60):
        half = (low + high) / 2.0
        if (f(half) > 0.0) == rising:
            high = half
        else:
            low = half
    return (low + high) / 2.0


def _landing(throw, start):
    """End of a flight that begins at start, with all angles in radians."""

    def gap(x):
        turn = x - start
        return math.sin(start) - math.sin(x) + math.cos(start) * turn - turn**2 / (2.0 * throw)

    x = start
    while True:
        x += CYCLE / STEPS
        if gap(x) < 0.0:
            return _root(gap, x - CYCLE / STEPS, x)
        if x - start > CYCLE:
            return None


def _travel(throw, slope, tilt, rub):
    """Mean speed and share of flight of a point on the track, over its greatest speed along itself."""
    rise = math.tan(slope)
    lean = math.tan(tilt)
    leave = math.asin(1.0 / throw) if throw > 1.0 else None

    def push(side, x):  # acceleration while sliding; side is +1 if the material is ahead of the track
        return lean * (-(side * rub + rise) / throw + side * rub * math.sin(x))

    def speed_after(side, from_x, first, x):
        turn = x - from_x
        return first + lean * (-(side * rub + rise) / throw * turn - side * rub * (math.cos(x) - math.cos(from_x)))

    def way(side, from_x, first, x):
        turn = x - from_x
        drift = lean * (-(side * rub + rise) / throw * turn**2 / 2.0)
        return first * turn + drift - side * lean * rub * (math.sin(x) - math.sin(from_x) - math.cos(from_x) * turn)

    def side_of(x):  # 0 if friction can hold the material on the track at x
        if -math.sin(x) > push(-1.0, x):
            return -1.0
        return 1.0 if -math.sin(x) < push(1.0, x) else 0.0

    x, speed, trips = 0.0, 1.0, []
    side, total, flown = 0.0, 0.0, 0.0
    mark = (0.0, 0.0, speed)
    for turn in range(1, 200):
        end = turn * CYCLE
        while x < end - 1e-12:
            stop = end
            if leave is not None:
                off = leave + CYCLE * math.floor((x - leave) / CYCLE + 1.0 + 1e-12)
                if math.sin(x) >= 1.0 / throw * (1.0 - 1e-12) and math.cos(x) > 0.0 or math.sin(x) > 1.0 / throw:
                    # the track falls away: free flight up to the next contact
                    land = _landing(throw, x)
                    if land is None:
                        return None
                    time = land - x
                    total += speed * time - lean * rise / throw * time**2 / 2.0
                    speed -= lean * rise / throw * time
                    blow = rub * lean * (math.cos(land) - math.cos(x) + time / throw)
                    ahead = speed - math.cos(land)
                    speed -= math.copysign(min(abs(ahead), blow), ahead)
                    left = speed - math.cos(land)
                    side = 0.0 if abs(left) < 1e-12 else math.copysign(1.0, left)
                    flown += time
                    x = land
                    continue
                stop = min(stop, off)
            nxt = min(stop, x + CYCLE / STEPS)
            if side == 0.0:
                side = side_of(x + 1e-9)
                if side == 0.0:
                    if side_of(nxt) != 0.0:
                        low, high = x, nxt
                        for _ in range(50):
                            half = (low + high) / 2.0
                            low, high = (low, half) if side_of(half) != 0.0 else (half, high)
                        nxt = high
                        side = side_of(nxt)
                    total += math.sin(nxt) - math.sin(x)
                    speed = math.cos(nxt)
                    x = nxt
                    continue
            new = speed_after(side, x, speed, nxt)
            if side * (new - math.cos(nxt)) < 0.0 and nxt - x > 1e-9:
                # the track catches up inside this step
                low, high = x + (nxt - x) * 1e-6, nxt
                if side * (speed_after(side, x, speed, low) - math.cos(low)) > 0.0:
                    nxt = _root(lambda y, s=side, b=x, f=speed: speed_after(s, b, f, y) - math.cos(y), low, high)
                total += way(side, x, speed, nxt)
                speed, x, side = math.cos(nxt), nxt, 0.0
                continue
            total += way(side, x, speed, nxt)
            speed, x = new, nxt
        trips.append((total - mark[0], flown - mark[1]))
        settled = abs(speed - mark[2]) < 1e-10 and len(trips) > 2 and abs(trips[-1][0] - trips[-2][0]) < 1e-9
        mark = (total, flown, speed)
        if settled:
            break
    else:
        trips = trips[-100:]  # no steady rhythm: mean of many cycles
        return sum(t[0] for t in trips) / len(trips) / CYCLE, sum(t[1] for t in trips) / len(trips) / CYCLE
    return trips[-1][0] / CYCLE, trips[-1][1] / CYCLE


def _formula(v, ctx):
    if v["slope"] is not None:
        if v["rise_per_turn"] is not None:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: slope and rise_per_turn are both given.", hint="Give one of them."
            )
        slope = math.radians(v["slope"])
    else:
        if v["rise_per_turn"] is None or v["radius"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: the slope is missing.", hint="Give slope, or rise_per_turn and radius."
            )
        slope = math.atan(v["rise_per_turn"] / (2.0 * math.pi * v["radius"]))
    if slope > math.radians(30.0):
        raise scope_error(CALC_ID, "the track is steeper than 30 degrees.", "Lower the rise per turn.")
    if math.tan(abs(slope)) >= v["friction"] * (1.0 - 1e-9):
        raise scope_error(
            CALC_ID, "the slope is steeper than the friction angle, so the material runs down ever faster.", "Lower it."
        )
    tilt, omega = math.radians(v["vibration_angle"]), v["speed"] * math.pi / 30.0
    shake = v["amplitude"] / 1000.0 * omega**2 / G
    throw = shake * math.sin(tilt) / math.cos(slope)
    if throw > 3.29:
        raise scope_error(CALC_ID, "the material would fly longer than one cycle.", "Lower amplitude or speed.")
    if throw < 0.01:
        raise scope_error(CALC_ID, "the track hardly vibrates.", "Check amplitude and speed.")
    found = _travel(throw, slope, tilt, v["friction"])
    if found is None:
        raise scope_error(CALC_ID, "the material would fly longer than one cycle.", "Lower amplitude or speed.")
    ratio, flight = found
    if abs(ratio) < 1e-9:
        ratio = 0.0  # the material rests on the track
    mean = ratio * v["amplitude"] / 1000.0 * omega * math.cos(tilt)
    out = {
        "conveying_speed": mean,
        "speed_ratio": ratio,
        "track_slope": math.degrees(slope),
        "throw_number": throw,
        "machine_number": shake,
        "flight_share": flight,
        "lift_speed": 1000.0 * mean * math.sin(slope),
    }
    if mean <= 0.0:
        ctx.warn("no_climb", "The material stays or slides back at these settings.")
    else:
        if v["lift"] is not None and slope > 0.0:
            out["lift_time"] = v["lift"] / (mean * math.sin(slope))
        if v["layer_section"] is not None and v["bulk_density"] is not None:
            out["mass_flow"] = 3.6 * v["bulk_density"] * v["layer_section"] / 1e4 * mean
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Conveying speed uphill in a vibrating spiral elevator or sloping trough",
        version="1.0.0",
        summary="Mean speed of material on a vibrating track that climbs, from its rest, slide and flight phases, with the slope of a spiral track, the throw number, the time for the lift and the flow.",
        keywords=(
            "vibrating spiral elevator",
            "spiral conveyor",
            "inclined vibratory conveyor",
            "bowl feeder",
            "uphill",
            "conveying speed",
            "螺旋振动提升机",
            "垂直振动提升机",
            "振动盘",
            "倾斜振动槽",
            "上坡输送",
            "输送速度",
        ),
        inputs=(
            Param(
                "slope",
                "Slope of the track. Give this, or the rise per turn and the radius.",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=-30.0,
                hard_max=30.0,
            ),
            Param(
                "rise_per_turn",
                "Rise of a spiral track per turn.",
                unit="mm",
                symbol="s_T",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "radius",
                "Radius of the material on a spiral track.",
                unit="mm",
                symbol="R",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "amplitude",
                "Amplitude of the track along the line of vibration.",
                unit="mm",
                symbol="r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "vibration_angle",
                "Angle between the line of vibration and the track.",
                unit="deg",
                symbol="β",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=85.0,
            ),
            Param("speed", "Vibrations per minute.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "friction",
                "Friction factor between material and track.",
                symbol="μ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "lift", "Height to climb.", unit="m", symbol="H", required=False, hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "layer_section",
                "Section of the layer on the track.",
                unit="cm**2",
                symbol="A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bulk_density",
                "Bulk density.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "conveying_speed", "Mean speed along the track, negative if the material slides back.", "m/s", "v_m"
            ),
            Output("speed_ratio", "Mean speed over the greatest speed of the track along itself.", "1", "η_v"),
            Output("track_slope", "Slope of the track.", "deg", "α_T"),
            Output("throw_number", "Greatest acceleration square to the track over that of gravity.", "1", "Γ"),
            Output("machine_number", "Greatest acceleration over that of gravity.", "1", "K"),
            Output("flight_share", "Share of the time in flight.", "1", "k_F"),
            Output("lift_speed", "Speed of climbing.", "mm/s", "v_H"),
            Output("lift_time", "Time for the climb.", "s", "t_H"),
            Output("mass_flow", "Flow.", "t/h", "Q"),
        ),
        formulas=(
            "Γ = r·ω²·sin β/(g·cos α), K = r·ω²/g",
            "slide: dV/dτ = tan β·[−(±μ + tan α)/Γ ± μ·sin τ]",
            "flight from sin δ = 1/Γ to sin δ − sin ε + cos δ·(ε − δ) − sin δ·(ε − δ)²/2 = 0",
            "landing: |ΔV| ≤ μ·tan β·[cos ε − cos δ + (ε − δ)/Γ]",
            "v_m = r·ω·cos β·(mean of V over one cycle), tan α = s_T/(2·π·R)",
        ),
        assumptions=(
            "The layer moves like one point without rebound, and the track vibrates as a sine.",
            "On a spiral the vibration runs along the tangent, and the outer rim does not hold the material back.",
        ),
        limitations=(
            "Tests in the paper agreed well while the material slides, but were clearly off for strong throws and deep layers.",
            "Friction at rest and in motion is taken as equal. Air held in fine powders slows them further.",
        ),
        sources=(
            POINT_MASS,
            SPIRAL_TRACK,
        ),
        related=(
            "mechanical/Z-7001",
            "mechanical/Z-7002",
            "mechanical/Z-7005",
            "mechanical/Z-7007",
        ),
        formula=_formula,
    )
)
