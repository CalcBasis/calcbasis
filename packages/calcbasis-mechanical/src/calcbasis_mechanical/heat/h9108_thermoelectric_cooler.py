"""mechanical/H-9108 — thermoelectric (Peltier) cooler."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import own, positive, scope_error, temperature

CALC_ID = "mechanical/H-9108"


THERMOELECTRIC = Source(
    title="Thermoelectric thin film thermal coating systems, third quarterly report (NASA CR-124256)",
    publisher="Ohio Semitronics for NASA",
    year=1973,
    license_status="public_domain",
    section="Analysis of thermoelectric devices",
    url="https://ntrs.nasa.gov/citations/19730016208",
    note="Read for the balance at the cold junction: Peltier heat less half of the Joule heat and the "
    "conduction. It states that mean constants keep the pumped heat within 15 %.",
)
MODULE = own(
    "Constants of a module from its data sheet",
    "Derived from the balance at the cold junction: at the largest difference the module takes up no heat and the "
    "current is the one that takes up most.",
)
SHEET, DIRECT = ("max_difference", "max_current", "max_voltage"), ("seebeck", "resistance", "conductance")


def _constants(v) -> tuple[float, float, float]:
    sheet, direct = [v[name] for name in SHEET], [v[name] for name in DIRECT]
    if all(x is not None for x in direct) and not any(x is not None for x in sheet):
        return tuple(direct)
    if any(x is not None for x in direct) or any(x is None for x in sheet):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give {', '.join(SHEET)}, or {', '.join(DIRECT)}.",
            hint="Give one complete set.",
        )
    gap, current, voltage = sheet
    hot = v["sheet_hot_side"] + 273.15
    if gap >= hot:
        raise scope_error(CALC_ID, "the largest difference reaches absolute zero.", "Check max_difference.")
    rest = voltage * (hot - gap) / hot
    return voltage / hot, rest / current, rest * current / (2.0 * gap)


def _formula(v, ctx):
    alpha, ohm, leak = _constants(v)
    cold, hot, count = v["cold_side"] + 273.15, v["hot_side"] + 273.15, v["count"]
    gap, merit = hot - cold, alpha**2 / (ohm * leak)
    if gap < 0.0:
        raise scope_error(CALC_ID, "the hot side is colder than the cold side.", "Heat flows by itself; check them.")

    def taken(i):
        return alpha * i * cold - i * i * ohm / 2.0 - leak * gap

    most = alpha * cold / ohm
    out = {"max_heat": count * taken(most), "max_heat_current": most, "figure_of_merit": merit}
    if out["max_heat"] <= 0.0:
        raise scope_error(CALC_ID, "the modules cannot reach this temperature difference.", "Use stages in series.")
    if gap > 0.0:
        root = math.sqrt(1.0 + merit * (hot + cold) / 2.0)
        best = alpha * gap / (ohm * (root - 1.0))
        out |= {"best_current": best, "best_heat": count * taken(best)}
        out["best_cop"] = taken(best) / (alpha * best * gap + best**2 * ohm)
    need = v["heat"] / count
    if need > taken(most):
        ctx.warn("too_little", "The modules cannot take up this heat: use more or larger ones.")
        return out
    current = most - math.sqrt(2.0 / ohm * (taken(most) - need))
    voltage = alpha * gap + current * ohm
    power = count * current * voltage
    out |= {"current": current, "voltage": voltage, "power": power, "hot_heat": v["heat"] + power}
    if power > 0.0:
        out["cop"] = v["heat"] / power
    if v["ambient_temperature"] is not None and out["hot_heat"] > 0.0:
        room = v["hot_side"] - v["ambient_temperature"]
        if room <= 0.0:
            raise scope_error(CALC_ID, "the hot side is not above the air.", "Raise the hot side temperature.")
        out["sink_needed"] = room / out["hot_heat"]
    if current > 0.7 * most:
        ctx.warn("near_maximum", "Above 70 % of the current for most heat: little reserve and a poor efficiency.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thermoelectric (Peltier) cooler: current, power and COP",
        version="1.0.0",
        summary=(
            "Current, voltage, electric power and coefficient of performance at which Peltier modules pump a "
            "given heat from the cold to the hot side, the most they can pump, and the heat sink the hot side "
            "needs, from the four values of the data sheet or from the module constants."
        ),
        keywords=(
            "Peltier cooler calculation",
            "thermoelectric cooler sizing",
            "TEC module selection",
            "Peltier COP",
            "thermoelectric cooler current",
            "Seebeck coefficient module",
            "半导体制冷片计算",
            "热电制冷计算",
            "帕尔贴制冷片选型",
            "TEC 选型",
            "制冷片制冷量",
            "半导体制冷 COP",
        ),
        inputs=(
            Param(
                "count",
                "Number of equal modules side by side.",
                unit="1",
                symbol="n",
                hard_min=1,
                whole=True,
                default=1,
                default_reason="one module",
            ),
            temperature("cold_side", "Temperature of the cold face of the modules.", "t_c"),
            temperature("hot_side", "Temperature of the hot face of the modules.", "t_h"),
            Param("heat", "Heat to be taken up at the cold side by all modules.", unit="W", symbol="Q", hard_min=0.0),
            positive(
                "max_difference",
                "Data sheet: largest temperature difference, without heat.",
                "delta_degC",
                "ΔT_m",
                required=False,
            ),
            positive("max_current", "Data sheet: current at the largest difference.", "A", "I_m", required=False),
            positive("max_voltage", "Data sheet: voltage at the largest difference.", "V", "U_m", required=False),
            temperature(
                "sheet_hot_side",
                "Hot side temperature of these data.",
                "t_m",
                default=27.0,
                default_reason="many data sheets, 300 K",
            ),
            positive(
                "seebeck",
                "Seebeck coefficient of a module, in place of the data sheet values.",
                "V/K",
                "α",
                required=False,
            ),
            positive("resistance", "Electric resistance of a module.", "ohm", "R", required=False),
            positive("conductance", "Thermal conductance of a module.", "W/K", "K", required=False),
            temperature(
                "ambient_temperature", "Temperature of the air or coolant at the hot side.", "t_a", required=False
            ),
        ),
        outputs=(
            Output("current", "Current of a module for the given heat.", "A", "I"),
            Output("voltage", "Voltage of a module.", "V", "U"),
            Output("power", "Electric power of all modules.", "W", "P"),
            Output("cop", "Heat taken up over electric power.", "1", "ε"),
            Output("hot_heat", "Heat given off at the hot side.", "W", "Q_h"),
            Output("sink_needed", "Largest resistance of the heat sink at the hot side.", "K/W", "R_n"),
            Output("max_heat", "Most heat that the modules can take up at these temperatures.", "W", "Q_m"),
            Output("max_heat_current", "Current of a module for that.", "A", "I_x"),
            Output("best_current", "Current with the best coefficient of performance.", "A", "I_b"),
            Output("best_heat", "Heat the modules take up then.", "W", "Q_b"),
            Output("best_cop", "Best coefficient of performance at these temperatures.", "1", "ε_b"),
            Output("figure_of_merit", "Figure of merit of the module.", "1/K", "Z"),
        ),
        formulas=(
            "Q/n = α·I·T_c − I²·R/2 − K·(T_h − T_c)",
            "P/n = α·I·(T_h − T_c) + I²·R, U = α·(T_h − T_c) + I·R",
            "α = U_m/T_m, R = U_m·(T_m − ΔT_m)/(T_m·I_m), K = U_m·I_m·(T_m − ΔT_m)/(2·T_m·ΔT_m)",
            "I_x = α·T_c/R, I_b = α·(T_h − T_c)/[R·((1 + Z·T_mean)^0.5 − 1)], Z = α²/(R·K)",
            "Q_h = Q + P, R_n = (t_h − t_a)/Q_h",
        ),
        assumptions=(
            "Constants of the module do not change with temperature. All modules carry the same current.",
            ("The temperatures are those of the faces of the module: add the drop over paste, plates and heat sinks."),
        ),
        limitations=(
            (
                "The data sheet values are at one hot side temperature: at others the module constants shift. Mean "
                "constants keep the heat within about 15 %."
            ),
            "Pulsed control wastes power: smooth direct current is assumed.",
            "Below the dew point the cold side collects water: seal it.",
            "Edge leaks and leads are not included: add them to the heat.",
        ),
        sources=(
            MODULE,
            THERMOELECTRIC,
        ),
        related=(
            "mechanical/H-9104",
            "mechanical/H-9101",
            "mechanical/H-9102",
            "mechanical/H-7101",
        ),
        formula=_formula,
    )
)
