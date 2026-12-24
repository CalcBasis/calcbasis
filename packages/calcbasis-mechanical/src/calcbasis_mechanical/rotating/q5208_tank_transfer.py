"""mechanical/Q-5208 — time and energy to pump from tank to tank."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CURVE, G, scope_error

CALC_ID = "mechanical/Q-5208"


def _formula(v, ctx):
    top, q1 = v["shutoff_head"], v["curve_flow"]
    if v["curve_head"] >= top:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the head at the curve point must be below the head at zero flow.",
            hint="The curve must fall with the flow.",
        )
    a = (top - v["curve_head"]) / q1**2
    both = a + v["friction_head"] / q1**2
    rise = sum(1.0 / v[name] for name in ("source_area", "target_area") if v[name] is not None)
    start = v["start_static_head"]
    end = start + v["volume"] * rise
    if end >= top:
        raise scope_error(
            CALC_ID,
            f"the levels end {end:.4g} m apart, which the pump cannot reach, so the flow stops before the volume is moved.",
            "Move less, or use a pump with more head.",
        )
    first, last = math.sqrt((top - start) / both), math.sqrt((top - end) / both)
    hours = 2.0 * v["volume"] / (first + last)
    head = top - a * 0.5 * (first**2 + last**2)
    out = {
        "time": 60.0 * hours,
        "first_flow": first,
        "last_flow": last,
        "mean_flow": v["volume"] / hours,
        "end_static_head": end,
        "mean_head": head,
    }
    if first > 1.3 * q1:
        ctx.warn(
            "far_out_on_curve",
            f"The flow starts at {first / q1:.3g} times that of the curve point. Check NPSH and motor there.",
        )
    if (v["density"] is None) != (v["overall_efficiency"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: the energy needs density and overall_efficiency.", hint="Give both or none."
        )
    if v["density"] is not None:
        out["energy"] = v["density"] * G * v["volume"] * max(head, 0.0) / v["overall_efficiency"] / 3.6e6
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Time and energy to pump from tank to tank",
        version="1.0.0",
        summary="Time and energy that a centrifugal pump needs to move a volume from one tank to another while the levels change, with the flow at the start and at the end.",
        keywords=(
            "tank transfer time",
            "pump emptying time",
            "changing level",
            "filling time with pump",
            "tank unloading",
            "倒罐时间",
            "罐到罐",
            "液位变化",
            "输送时间",
            "卸料时间",
        ),
        inputs=(
            Param("volume", "Volume to move.", unit="m**3", symbol="V", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "start_static_head",
                "Level in the target less level in the source at the start; negative when the source is higher.",
                unit="m",
                symbol="H_s0",
            ),
            Param(
                "source_area",
                "Area of the source tank. Leave it out for a level that stays.",
                unit="m**2",
                symbol="A_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "target_area",
                "Area of the target tank. Leave it out for a level that stays, such as a pipe that ends above the liquid.",
                unit="m**2",
                symbol="A_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shutoff_head",
                "Head of the pump at zero flow.",
                unit="m",
                symbol="H_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "curve_flow",
                "Flow of a point on the pump curve.",
                unit="m**3/h",
                symbol="Q_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("curve_head", "Head of that point.", unit="m", symbol="H_1", hard_min=0.0, hard_min_exclusive=True),
            Param("friction_head", "Friction loss of the line at that flow.", unit="m", symbol="h_f", hard_min=0.0),
            Param(
                "density",
                "Density of the liquid, for the energy.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "overall_efficiency",
                "Mean efficiency of pump and motor together, for the energy.",
                symbol="η",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("time", "Time for the volume.", "min", "t"),
            Output("first_flow", "Flow at the start.", "m**3/h", "Q_a"),
            Output("last_flow", "Flow at the end.", "m**3/h", "Q_e"),
            Output("mean_flow", "Volume over time.", "m**3/h", "Q_m"),
            Output("end_static_head", "Difference of the levels at the end.", "m", "H_se"),
            Output("mean_head", "Head of the pump, mean over the volume.", "m", "H_m"),
            Output("energy", "Electricity for the transfer.", "kW*hour", "E"),
        ),
        formulas=(
            "Q = √[(H_0 − H_s)/(a + b)], a = (H_0 − H_1)/Q_1², b = h_f/Q_1²",
            "H_s = H_s0 + V'·(1/A_1 + 1/A_2)",
            "t = ∫dV'/Q = 2·V/(Q_a + Q_e)",
            "H_m = H_0 − a·(Q_a² + Q_e²)/2, E = ρ·g·V·H_m/η",
        ),
        assumptions=(
            "The levels change so slowly that pump and line are in balance at each moment.",
            "The head of the pump falls and the friction rises with the square of the flow.",
            "Both tanks are open or at equal pressure, with the same area over the height.",
        ),
        limitations=(
            "In a closed target tank the pressure of the gas rises and slows the flow further.",
            "The end of the source tank may fall below the NPSH or the submergence that the pump needs.",
        ),
        sources=(CURVE,),
        related=(
            "mechanical/P-331",
            "mechanical/P-341",
            "mechanical/Q-2003",
        ),
        formula=_formula,
    )
)
