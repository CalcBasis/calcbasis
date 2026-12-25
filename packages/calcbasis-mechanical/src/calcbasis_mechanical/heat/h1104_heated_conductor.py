"""mechanical/H-1104 — bare or insulated conductor heated by its current."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import FOURIER, coefficient, fraction, own, positive, scope_error, temperature
from ._radiation import emissive_power

CALC_ID = "mechanical/H-1104"


JOULE = own(
    "Balance of Joule heat with convection and radiation",
    "Derived from the balance of energy per length; coefficient, emissivity and properties of the metal are inputs.",
)
HOTTEST = 2000.0


def _missing(text: str) -> CalcError:
    return CalcError("missing_input", f"{CALC_ID}: {text}", hint="See the descriptions of the inputs.")


def _formula(v, ctx):
    covered = v["insulation_thickness"] is not None
    if covered != (v["insulation_conductivity"] is not None):
        raise _missing("insulation needs insulation_thickness and insulation_conductivity.")
    cover = 0.0
    if v["shape"] == "round":
        if v["diameter"] is None:
            raise _missing("a round conductor needs diameter.")
        d = v["diameter"]
        section, outer = math.pi * d**2 / 4.0, d + 2.0 * (v["insulation_thickness"] or 0.0)
        perimeter = math.pi * outer / 1000.0
        if covered:
            cover = math.log(outer / d) / (2.0 * math.pi * v["insulation_conductivity"])
    else:
        if v["width"] is None or v["thickness"] is None:
            raise _missing("a flat bar needs width and thickness.")
        if covered:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: insulation is covered on round conductors only.", hint="Leave it out."
            )
        section = v["width"] * v["thickness"]
        perimeter = 2.0 * (v["width"] + v["thickness"]) / 1000.0
    if v["current"] is None and v["allowed_temperature"] is None:
        raise _missing("give current or allowed_temperature.")
    air = v["ambient_temperature"]

    def radiated(ts):
        return perimeter * v["emissivity"] * (emissive_power(ts) - emissive_power(air))

    def given_off(ts):
        return perimeter * v["coefficient"] * (ts - air) + radiated(ts)

    def surface(t):
        """Outer surface temperature of a conductor at t."""
        low, high = air, t
        for _ in range(100 if cover else 0):
            middle = (low + high) / 2.0
            low, high = (low, middle) if middle + cover * given_off(middle) > t else (middle, high)
        return high

    def resistance(t):
        r = v["resistivity"] * (1.0 + v["temperature_factor"] * (t - 20.0)) / section
        if r <= 0.0:
            raise scope_error(
                CALC_ID, "the straight line of the resistivity falls below zero.", "It does not hold here."
            )
        return r * (1.0 + v["resistance_increase"])

    out = {"section": section}
    if v["allowed_temperature"] is not None:
        if v["allowed_temperature"] <= air:
            raise scope_error(CALC_ID, "the conductor must be warmer than the air.", "Check the temperatures.")
        t = v["allowed_temperature"]
        out["allowed_current"] = math.sqrt(given_off(surface(t)) / resistance(t))
        out["current_density"] = out["allowed_current"] / section
    if v["current"] is not None:
        square = v["current"] ** 2

        def excess(t):
            return square * resistance(t) - given_off(surface(t))

        low, step = air, 0.01
        while excess(low + step) > 0.0:
            low += step
            step = max(step, 0.02 * (low - air))
            if low > HOTTEST:
                raise scope_error(
                    CALC_ID,
                    "the conductor finds no steady temperature below 2000 °C.",
                    "It melts or runs away: lower the current or cool it better.",
                )
        high = low + step
        for _ in range(100):
            middle = (low + high) / 2.0
            low, high = (middle, high) if excess(middle) > 0.0 else (low, middle)
        ts = surface(high)
        out |= {
            "conductor_temperature": high,
            "surface_temperature": ts,
            "heat_per_length": square * resistance(high),
            "resistance_per_length": resistance(high),
            "voltage_drop": v["current"] * resistance(high),
            "current_density": v["current"] / section,
            "radiation_share": radiated(ts) / given_off(ts),
        }
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Temperature of a wire or busbar heated by its current",
        version="1.0.0",
        summary=(
            "Temperature that a round wire or a flat bar reaches with a current, or the current for a "
            "temperature, with resistance that grows with temperature, convection, radiation and, on a wire, a "
            "layer of insulation."
        ),
        keywords=(
            "busbar temperature rise",
            "wire temperature current",
            "Joule heating conductor",
            "current for temperature rise",
            "heating wire temperature",
            "thermal runaway conductor",
            "母排温升",
            "导线温升",
            "载流导体温度",
            "电热丝温度",
            "焦耳热",
            "铜排载流量",
        ),
        inputs=(
            Param(
                "shape",
                "Round wire, or flat bar with both faces and edges free.",
                kind="choice",
                choices=("round", "flat"),
            ),
            positive("diameter", "Diameter of the round conductor.", "mm", "D", required=False),
            positive("width", "Width of the flat bar.", "mm", "b", required=False),
            positive("thickness", "Thickness of the flat bar.", "mm", "a", required=False),
            positive("resistivity", "Resistivity of the metal at 20 °C.", "ohm*mm**2/m", "ρ_20"),
            Param(
                "temperature_factor",
                "Temperature coefficient of the resistivity, referred to 20 °C.",
                unit="1/K",
                symbol="α_20",
                hard_min=0.0,
                hard_max=0.02,
            ),
            positive("current", "Current, effective value; gives the temperature.", "A", "I", required=False),
            temperature(
                "allowed_temperature", "Temperature of the conductor; gives the current.", "t_c", required=False
            ),
            temperature("ambient_temperature", "Temperature of the air and of the surroundings.", "t_a"),
            coefficient("coefficient", "Coefficient of convection on the outer surface.", "h"),
            fraction("emissivity", "Emissivity of the outer surface.", "ε"),
            positive(
                "insulation_thickness", "Thickness of the insulation on a round conductor.", "mm", "s", required=False
            ),
            positive(
                "insulation_conductivity", "Thermal conductivity of the insulation.", "W/(m*K)", "k", required=False
            ),
            fraction(
                "resistance_increase",
                "Share that alternating current adds to the resistance by skin and proximity effect.",
                "y",
                default=0.0,
                default_reason="direct current or thin conductors",
            ),
        ),
        outputs=(
            Output("conductor_temperature", "Temperature that the conductor reaches with the current.", "degC", "t_x"),
            Output("surface_temperature", "Temperature of the outer surface at that current.", "degC", "t_s"),
            Output("heat_per_length", "Heat produced and given off per length.", "W/m", "q_L"),
            Output("resistance_per_length", "Resistance per length at that temperature.", "ohm/m", "R_L"),
            Output("voltage_drop", "Voltage along the conductor per length.", "V/m", "U_L"),
            Output("allowed_current", "Current that brings the conductor to the temperature given.", "A", "I_a"),
            Output("current_density", "Density of the current given, or of the allowed one.", "A/mm**2", "J"),
            Output("radiation_share", "Share of radiation in the heat given off.", "1", "x_r"),
            Output("section", "Cross section of the metal.", "mm**2", "A"),
        ),
        formulas=(
            "A = π·D²/4, P = π·(D + 2·s) (round); A = a·b, P = 2·(a + b) (flat)",
            "R_L = ρ_20·(1 + α_20·(t − 20 °C))·(1 + y)/A",
            "q_L = P·(h·(t_s − t_a) + ε·σ·(T_s⁴ − T_a⁴)), T = t + 273.15 K",
            "t − t_s = q_L·ln((D + 2·s)/D)/(2·π·k)",
            "t = t_x: I²·R_L = q_L (lowest solution); t = t_c: I_a = √(q_L/R_L)",
            "U_L = I·R_L, J = I/A or I_a/A",
        ),
        assumptions=(
            "The conductor is long and has one temperature over its section and its length.",
            "The resistivity grows in a straight line with temperature.",
        ),
        limitations=(
            ("Permitted currents of cables and switchgear follow their own standards; this gives the physics only."),
            ("Close conductors heat each other and shade their radiation: lower the coefficient and the emissivity."),
            "Skin and proximity effect are not worked out; the metal must stay below its softening temperature.",
        ),
        sources=(
            JOULE,
            FOURIER,
        ),
        related=(
            "mechanical/H-1102",
            "mechanical/H-3003",
            "mechanical/H-4008",
            "mechanical/H-1306",
        ),
        formula=_formula,
    )
)
