"""mechanical/D-4302 — time and length of a tunnel dryer."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    ASHRAE,
    IF97,
    PRESSURE,
    PSYCHROLIB,
    TRUCKS,
    air_inputs,
    air_pressure,
    humidity_from,
    latent_heat,
    positive,
    relative_humidity,
    scope_error,
    wet_bulb,
)

CALC_ID = "mechanical/D-4302"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    t1, w1 = humidity_from(CALC_ID, v, "air_", pressure)
    tw = wet_bulb(t1, w1, pressure)
    if t1 - tw < 1e-6 or tw < 0.01:
        raise scope_error(CALC_ID, "this air takes up no water, or it would freeze.", "Use warmer or drier air.")
    x1, xc, x2 = v["initial_moisture"], v["critical_moisture"], v["final_moisture"]
    if not 0.0 < x2 < x1 or xc <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the final moisture must lie between zero and the initial one.",
            hint="All of them are kg of water per kg of dry solid.",
        )
    solid, air = v["dry_solid_flow"], v["dry_air_flow"]
    r, heat = latent_heat(tw), 1.006 + 1.86 * w1
    cooling = solid / air * r / heat  # °C per kg/kg of moisture that the solid loses
    end = t1 - cooling * (x1 - x2)
    if end - tw < 1e-3 * (t1 - tw):
        raise scope_error(
            CALC_ID,
            "the air would be saturated before the end of the tunnel.",
            "Use more or hotter air, or less product.",
        )
    counter = v["arrangement"] == "counterflow"

    def slowness(x: float) -> float:
        """Hours per unit of moisture, for one kg of dry solid per m²."""
        t = t1 - cooling * ((x - x2) if counter else (x1 - x))
        flux = 3.6 * v["coefficient"] * (t - tw) / r  # kg/(m²·h)
        return 1.0 / (flux * min(1.0, x / xc))

    def simpson(a: float, b: float, n: int = 400) -> float:
        """Over ln x, which suits the falling rate."""
        la, lb = math.log(a), math.log(b)
        h = (lb - la) / n
        total = 0.0
        for i in range(n + 1):
            x = math.exp(la + i * h)
            total += (1 if i in (0, n) else 4 if i % 2 else 2) * slowness(x) * x
        return total * h / 3.0

    load = v["solid_per_area"]
    kink = min(max(xc, x2), x1)
    constant = load * simpson(kink, x1) if x1 > kink else 0.0
    falling = load * simpson(x2, kink) if kink > x2 else 0.0
    time = constant + falling
    w2 = w1 + solid / air * (x1 - x2)
    held = solid * time
    return {
        "drying_time": time,
        "constant_time": constant,
        "falling_time": falling,
        "tunnel_length": held / v["solid_per_length"],
        "solid_held": held,
        "conveying_speed": solid / v["solid_per_length"],
        "evaporation": solid * (x1 - x2),
        "air_outlet_temperature": end,
        "air_outlet_humidity": w2,
        "outlet_relative_humidity": relative_humidity(end, w2, pressure),
        "wet_bulb_result": tw,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Tunnel dryer: drying time and length",
        version="1.0.0",
        summary=(
            "Time and tunnel length to dry goods on trucks or a conveyor with air along the tunnel, in "
            "counterflow or parallel flow, while the air cools down and takes up the water."
        ),
        keywords=(
            "tunnel dryer",
            "truck dryer",
            "counterflow drying",
            "parallel flow drying",
            "continuous dryer length",
            "隧道干燥器",
            "洞道式干燥",
            "隧道窑干燥",
            "逆流干燥",
            "并流干燥",
            "干燥器长度",
        ),
        inputs=(
            *air_inputs("air_", "hot air at its inlet", "_1"),
            PRESSURE,
            ALTITUDE,
            Param(
                "arrangement",
                "Air against the product or with it.",
                kind="choice",
                choices=("counterflow", "parallel"),
                required=False,
                default="counterflow",
                default_reason="best use of the air",
            ),
            positive("dry_air_flow", "Dry air through the tunnel.", "kg/h", "G"),
            positive("dry_solid_flow", "Dry solid through the tunnel.", "kg/h", "G_s"),
            Param(
                "initial_moisture",
                "Moisture at the start, kg of water per kg of dry solid.",
                unit="1",
                symbol="X_1",
                hard_min=0.0,
            ),
            Param(
                "critical_moisture",
                "Moisture at which the rate begins to fall, per kg of dry solid.",
                unit="1",
                symbol="X_c",
                hard_min=0.0,
            ),
            Param("final_moisture", "Moisture wanted, per kg of dry solid.", unit="1", symbol="X_2", hard_min=0.0),
            positive("solid_per_area", "Dry solid per surface that dries.", "kg/m**2", "m_A"),
            positive("coefficient", "Heat transfer coefficient from the air to the goods.", "W/(m**2*K)", "α"),
            positive("solid_per_length", "Dry solid per metre of the tunnel.", "kg/m", "m_L"),
        ),
        outputs=(
            Output("drying_time", "Time in the tunnel.", "hour", "t_d"),
            Output("constant_time", "Time above the critical moisture.", "hour", "t_c"),
            Output("falling_time", "Time below the critical moisture.", "hour", "t_f"),
            Output("tunnel_length", "Length of the tunnel.", "m", "L"),
            Output("solid_held", "Dry solid in the tunnel.", "kg", "M"),
            Output("conveying_speed", "Speed of the goods.", "m/h", "u_s"),
            Output("evaporation", "Water evaporated.", "kg/h", "m_v"),
            Output("air_outlet_temperature", "Temperature of the air at its outlet.", "degC", "t_2"),
            Output("air_outlet_humidity", "Water in the air at its outlet, per kg of dry air.", "1", "W_2"),
            Output("outlet_relative_humidity", "Relative humidity of the air at its outlet.", "1", "φ_2"),
            Output("wet_bulb_result", "Wet bulb temperature, at which the wet goods stay.", "degC", "t_w"),
        ),
        formulas=(
            "R(X) = 3.6·α·[t(X) − t_w]/r(t_w)·min(1, X/X_c)",
            "t(X) = t_1 − G_s·r(t_w)/[G·(1.006 + 1.86·W_1)]·ΔX, ΔX = X − X_2 (counterflow), ΔX = X_1 − X (parallel)",
            "t_d = m_A·∫ dX/R(X) from X_2 to X_1",
            "W_2 = W_1 + G_s/G·(X_1 − X_2), t_2 = t at the air outlet",
            "M = G_s·t_d, L = M/m_L, u_s = G_s/m_L, m_v = G_s·(X_1 − X_2)",
        ),
        assumptions=(
            (
                "The air cools along the line of constant wet bulb temperature: no heat is lost and none is added "
                "in the tunnel."
            ),
            (
                "Below the critical moisture the rate falls in proportion to the moisture, and bound water is not "
                "counted."
            ),
        ),
        limitations=(
            (
                "In parallel flow the hot air meets the wet goods, which dries fast at first and protects the dry "
                "goods from heat; counterflow gives drier goods."
            ),
            (
                "Short circuits of air above and beside the trucks lengthen the time; use a coefficient from a "
                "test in the tunnel."
            ),
        ),
        sources=(
            TRUCKS,
            IF97,
            ASHRAE,
            PSYCHROLIB,
        ),
        related=(
            "mechanical/D-4004",
            "mechanical/D-4301",
            "mechanical/D-4303",
            "mechanical/D-4104",
        ),
        formula=_formula,
    )
)
