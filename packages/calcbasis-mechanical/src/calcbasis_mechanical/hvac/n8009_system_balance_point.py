"""mechanical/N-8009 — balance point of compressor, condenser and evaporator."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_BALANCE, bisect, scope_error

CALC_ID = "mechanical/N-8009"


def _nine(c: list[float], te: float, tc: float) -> float:
    return (
        c[0]
        + c[1] * te
        + c[2] * te**2
        + c[3] * tc
        + c[4] * tc**2
        + c[5] * te * tc
        + c[6] * te**2 * tc
        + c[7] * te * tc**2
        + c[8] * te**2 * tc**2
    )


def _formula(v, ctx):
    rows = v["compressor_coefficients"]
    if len(rows) != 9:
        raise scope_error(CALC_ID, f"compressor_coefficients has {len(rows)} rows.", "Give exactly nine, a1 to a9.")
    comp = [r["coefficient"] for r in rows]
    slope, curve, fluid = v["evaporator_slope"], v["evaporator_curvature"], v["fluid_temperature"]
    conductance, coolant = v["condenser_slope"], v["coolant_temperature"]

    def evaporator(te: float) -> float:
        gap = fluid - te
        return slope * gap + curve * gap**2

    def inner(tc: float) -> float:
        """Evaporating temperature at which compressor and evaporator carry the same heat."""
        return bisect(lambda te: _nine(comp, te, tc) - evaporator(te), fluid - 60.0, fluid - 1e-6)

    def outer(tc: float) -> float:
        """Rises with the condensing temperature: the condenser carries more, the compressor less."""
        return conductance * (tc - coolant) - _nine(comp, inner(tc), tc)

    low, high = coolant + 1e-6, coolant + 60.0
    if outer(low) * outer(high) > 0.0:
        raise scope_error(
            CALC_ID,
            "the three characteristics do not meet between the coolant temperature and 60 K above it.",
            "Check the coefficients and their units; the capacities must be in kW and the temperatures in °C.",
        )
    condensing = bisect(outer, low, high)
    evaporating = inner(condensing)
    capacity = evaporator(evaporating)
    if capacity <= 0.0:
        raise scope_error(CALC_ID, "the capacity at the balance point is not above zero.", "Check the coefficients.")
    out = {
        "evaporating_temperature": evaporating,
        "condensing_temperature": condensing,
        "capacity": capacity,
        "evaporator_difference": fluid - evaporating,
        "condenser_difference": condensing - coolant,
        "lift": condensing - evaporating,
    }
    if v["power_coefficients"] is not None:
        if len(v["power_coefficients"]) != 9:
            raise scope_error(CALC_ID, "power_coefficients has not nine rows.", "Give exactly nine, b1 to b9.")
        power = _nine([r["coefficient"] for r in v["power_coefficients"]], evaporating, condensing)
        if power <= 0.0:
            raise scope_error(CALC_ID, "the power at the balance point is not above zero.", "Check b1 to b9.")
        out["power"] = power
        out["cop"] = capacity / power
        out["heat_rejected"] = capacity + power
    if evaporating <= fluid - 55.0 or condensing >= coolant + 55.0:
        ctx.warn("edge_of_range", "The balance point sits at the edge of the searched range. Check the result.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Balance point of a refrigeration system: compressor, condenser and evaporator together",
        version="1.0.1",
        summary=(
            "Evaporating and condensing temperature at which the capacity of the compressor, of the condenser and "
            "of the evaporator are the same, from the characteristic of each of the three, with the capacity of "
            "the system at that point."
        ),
        keywords=(
            "system balance point",
            "compressor condenser evaporator matching",
            "equilibrium evaporator temperature",
            "refrigeration system simulation",
            "capacity matching",
            "off design refrigeration",
            "整机平衡点",
            "压缩机冷凝器蒸发器匹配",
            "平衡蒸发温度",
            "机组性能匹配",
            "变工况制冷量",
        ),
        inputs=(
            Param(
                "compressor_coefficients",
                "The nine coefficients a1 to a9 of the compressor, in this order. They give the capacity in kW with both temperatures in °C.",
                kind="table",
                min_rows=9,
                max_rows=9,
                fields=(Param("coefficient", "Value of the coefficient.", symbol="a_i"),),
            ),
            Param(
                "condenser_slope",
                "Refrigerating capacity that the condenser allows per kelvin between the condensing temperature and the water or air that cools it. It is not the heat that the condenser rejects, which is larger by the work of the compressor.",
                unit="kW/K",
                symbol="G",
                hard_min=0.001,
                hard_max=1000.0,
            ),
            Param(
                "coolant_temperature",
                "Temperature of the water or air that enters the condenser.",
                unit="degC",
                symbol="t_wi",
                hard_min=-30.0,
                hard_max=60.0,
            ),
            Param(
                "evaporator_slope",
                "First coefficient of the evaporator: capacity per kelvin between the fluid that is cooled and the evaporating temperature.",
                unit="kW/K",
                symbol="c_0",
                hard_min=0.001,
                hard_max=1000.0,
            ),
            Param(
                "evaporator_curvature",
                "Second coefficient of the evaporator, on the square of that difference.",
                unit="kW/K**2",
                symbol="c_1",
                hard_min=-10.0,
                hard_max=10.0,
                default=0.0,
                default_reason="a straight characteristic",
            ),
            Param(
                "fluid_temperature",
                "Temperature of the brine, water or air that enters the evaporator.",
                unit="degC",
                symbol="t_bi",
                hard_min=-50.0,
                hard_max=40.0,
            ),
            Param(
                "power_coefficients",
                "The nine coefficients of the power of the compressor, in the same order and in kW, if the coefficient of performance is wanted.",
                kind="table",
                min_rows=9,
                max_rows=9,
                fields=(Param("coefficient", "Value of the coefficient.", symbol="b_i"),),
                required=False,
            ),
        ),
        outputs=(
            Output("evaporating_temperature", "Evaporating temperature at the balance point.", "degC", "t_e"),
            Output("condensing_temperature", "Condensing temperature at the balance point.", "degC", "t_c"),
            Output("capacity", "Capacity of the system at the balance point.", "kW", "Q_e"),
            Output("power", "Power of the compressor there.", "kW", "W"),
            Output("cop", "Coefficient of performance there.", "1", "COP"),
            Output("heat_rejected", "Heat that the condenser gives off.", "kW", "Q_c"),
            Output(
                "evaporator_difference",
                "Difference between the fluid that is cooled and the evaporating temperature.",
                "delta_degC",
                "Δt_e",
            ),
            Output(
                "condenser_difference",
                "Difference between the condensing temperature and the coolant.",
                "delta_degC",
                "Δt_c",
            ),
            Output("lift", "Difference of the two saturation temperatures.", "delta_degC", "Δt"),
        ),
        formulas=(
            "Q_cp = a1 + a2·t_e + a3·t_e² + a4·t_c + a5·t_c²",
            "+ a6·t_e·t_c + a7·t_e²·t_c + a8·t_e·t_c² + a9·t_e²·t_c²",
            "Q_cd = G·(t_c − t_wi)",
            "Q_ev = c_0·(t_bi − t_e) + c_1·(t_bi − t_e)²",
            "The balance point is where Q_cp = Q_cd = Q_ev",
            "W from the same polynomial with b1 to b9, COP = Q_e/W",
            "Q_c = Q_e + W",
        ),
        assumptions=(
            "The three characteristics hold at the balance point and the system is steady.",
            (
                "The condenser characteristic is a straight line through the coolant temperature, which holds at a "
                "fixed flow and inlet temperature."
            ),
            "The evaporating and the condensing temperature are the same everywhere in each heat exchanger.",
        ),
        limitations=(
            ("The polynomials are fits. Outside the range over which they were made the balance point is meaningless."),
            (
                "The condenser characteristic is drawn for one flow and one inlet temperature of the coolant. Another "
                "flow needs another G."
            ),
            "Pressure losses in the lines, the expansion device and the oil are not in the balance.",
            (
                "If the three curves do not cross in the searched range the calculation is refused. Widen the "
                "characteristics or check their units."
            ),
            "For one working point of the compressor alone use mechanical/N-8008.",
        ),
        sources=(NPTEL_BALANCE,),
        related=(
            "mechanical/N-8008",
            "mechanical/N-8102",
            "mechanical/N-8105",
        ),
        formula=_formula,
    )
)
