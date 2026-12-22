"""mechanical/M-6108 — pulleys of a variable-speed belt drive."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import GEOMETRY, length, positive, wraps
from ._strength import bisect, optional

CALC_ID = "mechanical/M-6108"
CONES = Source(
    title="Belt between two cone discs",
    license_status="own_derivation",
    note="The belt length and the centre distance stay the same, so each speed ratio has one pair of diameters. When one disc moves by x along the shaft, "
    "the belt climbs by x/(2·tan(φ/2)) and its diameter grows by x/tan(φ/2).",
)


def _pair(belt: float, centre: float, ratio: float) -> tuple[float, float]:
    """Pitch diameters (driver, driven) for ratio = driven/driver."""

    def miss(driver: float) -> float:
        small, large = sorted((driver, driver * ratio))
        return length(small, large, centre) - belt

    low, high = 0.0, 2.0 * centre / (1.0 + ratio)  # pulleys that just touch
    if miss(high) <= 0.0:
        raise CalcError(
            "no_solution",
            f"{CALC_ID}: at a ratio of {ratio:g} the belt is too long for this centre distance.",
            hint="Use a larger centre distance, a shorter belt or a smaller range of ratios.",
        )
    driver = bisect(miss, low, high)
    return driver, driver * ratio


def _formula(v, ctx):
    belt, centre = v["belt_length"], v["centre_distance"]
    if belt <= 2.0 * centre:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the belt does not reach around both shafts.",
            hint=f"belt_length has to be more than twice the centre distance, {2.0 * centre:g} mm.",
        )
    slow, fast = v["largest_ratio"], v["smallest_ratio"]
    if fast >= slow:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the smallest ratio is not below the largest one.",
            hint="Ratios are driver speed over driven speed: largest_ratio gives the slowest output.",
        )
    d_slow, e_slow = _pair(belt, centre, slow)
    d_fast, e_fast = _pair(belt, centre, fast)
    middle = _pair(belt, centre, 1.0)[0]
    tangent = math.tan(math.radians(v["groove_angle"]) / 2.0)
    out = {
        "driver_smallest": d_slow,
        "driver_largest": d_fast,
        "driven_largest": e_slow,
        "driven_smallest": e_fast,
        "equal_diameter": middle,
        "driver_shift": (d_fast - d_slow) * tangent,
        "driven_shift": (e_slow - e_fast) * tangent,
        "speed_range": slow / fast,
        "wrap_slow": math.degrees(wraps(*sorted((d_slow, e_slow)), centre)[0]),
        "wrap_fast": math.degrees(wraps(*sorted((d_fast, e_fast)), centre)[0]),
    }
    out["shift_difference"] = out["driver_shift"] - out["driven_shift"]
    if v["driver_speed"] is not None:
        out["slowest_output"] = v["driver_speed"] / slow
        out["fastest_output"] = v["driver_speed"] / fast
        out["highest_belt_speed"] = math.pi * d_fast * v["driver_speed"] / 6e4
    if v["ratio"] is not None:
        if not fast * (1.0 - 1e-9) <= v["ratio"] <= slow * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: ratio is outside the range of the drive.",
                hint=f"Give a ratio from {fast:g} to {slow:g}.",
            )
        driver, driven = _pair(belt, centre, v["ratio"])
        out["driver_diameter"], out["driven_diameter"] = driver, driven
        out["driver_position"] = (driver - d_slow) * tangent
        out["driven_position"] = (e_slow - driven) * tangent
    if v["belt_width"] is not None:
        # the narrow side of the belt has to stay between the discs
        used = max(out["driver_shift"], out["driven_shift"])
        out["width_reserve"] = v["belt_width"] - used
        if used > v["belt_width"] * (1.0 + 1e-9):
            ctx.warn(
                "belt_too_narrow",
                "The discs would touch before the range is reached. Use a wider belt or a smaller range.",
            )
    least = v["smallest_diameter"]
    if least is not None and min(d_slow, e_fast) < least * (1.0 - 1e-9):
        ctx.warn("bent_too_sharply", "The belt runs on a smaller diameter than it stands.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Variable-speed belt drive: pulley diameters and disc travel",
        version="1.0.0",
        summary="Running diameters of both cone pulleys at the ends of the speed range for a given belt and centre distance, the axial travel of the "
        "discs, the arcs of contact and the speeds.",
        keywords=(
            "variable speed belt",
            "variator",
            "cvt pulley",
            "adjustable speed pulley",
            "cone pulley travel",
            "变速带",
            "无级变速",
            "变速带轮",
            "宽变速带",
            "调速带轮",
            "锥盘轴向位移",
        ),
        inputs=(
            positive("belt_length", "Pitch length of the belt.", "mm", "L_p"),
            positive("centre_distance", "Centre distance.", "mm", "C"),
            positive("largest_ratio", "Largest speed ratio, driver over driven: slowest output.", None, "i_max"),
            positive("smallest_ratio", "Smallest speed ratio, driver over driven: fastest output.", None, "i_min"),
            Param(
                "groove_angle",
                "Full angle between the two discs.",
                unit="deg",
                symbol="φ",
                hard_min=5.0,
                hard_max=90.0,
            ),
            optional("ratio", "Ratio at which the positions are wanted as well.", None, "i"),
            optional("driver_speed", "Speed of the driver.", "rpm", "n_1"),
            optional("belt_width", "Width of the belt at its narrow side.", "mm", "b_u"),
            optional("smallest_diameter", "Smallest diameter that the belt stands, from its maker.", "mm", "D_lim"),
        ),
        outputs=(
            Output("driver_smallest", "Driver diameter at the slowest output.", "mm", "D_1a"),
            Output("driven_largest", "Driven diameter at the slowest output.", "mm", "D_2a"),
            Output("driver_largest", "Driver diameter at the fastest output.", "mm", "D_1b"),
            Output("driven_smallest", "Driven diameter at the fastest output.", "mm", "D_2b"),
            Output("driver_shift", "Travel of the driver disc over the whole range.", "mm", "x_1"),
            Output("driven_shift", "Travel of the driven disc over the whole range.", "mm", "x_2"),
            Output("shift_difference", "Difference of the two travels.", "mm", "Δ x"),
            Output("equal_diameter", "Diameter of both pulleys at equal speeds.", "mm", "D_0"),
            Output("speed_range", "Fastest over slowest output.", "1", "R"),
            Output("wrap_slow", "Smaller arc of contact at the slowest output.", "deg", "β_a"),
            Output("wrap_fast", "Smaller arc of contact at the fastest output.", "deg", "β_b"),
            Output("driver_diameter", "Driver diameter at the wanted ratio.", "mm", "D_1"),
            Output("driven_diameter", "Driven diameter at the wanted ratio.", "mm", "D_2"),
            Output("driver_position", "Travel of the driver disc from the slowest output.", "mm", "y_1"),
            Output("driven_position", "Travel of the driven disc from the slowest output.", "mm", "y_2"),
            Output("slowest_output", "Slowest output speed.", "rpm", "n_a"),
            Output("fastest_output", "Fastest output speed.", "rpm", "n_b"),
            Output("highest_belt_speed", "Belt speed at the fastest output.", "m/s", "v"),
            Output("width_reserve", "Belt width at the narrow side less the longest travel.", "mm", "b_r"),
        ),
        formulas=(
            "L_p = 2·C·cos γ + π·(D_1 + D_2)/2 + γ·|D_2 − D_1|, sin γ = |D_2 − D_1|/(2·C)",
            "i = D_2/D_1; solved for i_max, i_min and i",
            "x_1 = (D_1b − D_1a)·tan(φ/2), x_2 = (D_2a − D_2b)·tan(φ/2)",
            "Δx = x_1 − x_2, R = i_max/i_min, β = 180° − 2·γ",
            "n_a = n_1/i_max, n_b = n_1/i_min, v = π·D_1b·n_1, b_r = b_u − max(x_1, x_2)",
        ),
        assumptions=(
            "The belt does not slip or stretch and both pulleys have one moving disc.",
            "The belt line stays at the pitch line of the belt.",
        ),
        limitations=(
            "With one moving disc per pulley the belt runs a little askew; fixed discs belong on opposite sides.",
            "Power rating and clamping forces come from the maker of the belt.",
        ),
        sources=(GEOMETRY, CONES),
        related=("mechanical/M-6001", "mechanical/M-6004", "mechanical/M-6103"),
        formula=_formula,
    )
)
