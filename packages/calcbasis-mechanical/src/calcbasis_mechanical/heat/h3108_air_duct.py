"""mechanical/H-3108 — air in a duct with or without insulation."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import coefficient, positive, scope_error, temperature
from ._convection import AHTT_DUCT, AHTT_TURBULENT, US_ATMOSPHERE, air, gnielinski, need_range, smooth_friction

CALC_ID = "mechanical/H-3108"


def _formula(v, ctx):
    a, start, outer = v["width"] / 1000.0, v["inlet_temperature"], v["outer_temperature"]
    round_ = v["shape"] == "round"
    if not round_ and v["height"] is None:
        raise CalcError("missing_input", f"{CALC_ID}: a rectangular duct needs height.", hint="Give both sides.")
    need_range(CALC_ID, "the inlet temperature in °C", start, -100.0, 150.0)
    b = a if round_ else v["height"] / 1000.0
    section = math.pi * a**2 / 4.0 if round_ else a * b
    around = math.pi * a if round_ else 2.0 * (a + b)
    dh = 4.0 * section / around
    gas = air(start + 273.15, 101325.0)
    flow = v["volume_flow"] / 3600.0
    speed, stream = flow / section, gas["density"] * flow * gas["specific_heat"]
    inner = v["inner_coefficient"]
    if inner is None:
        re = speed * dh / gas["kinematic"]
        need_range(CALC_ID, "the Reynolds number", re, 4000.0, 5e6)
        inner = gnielinski(re, gas["prandtl"], smooth_friction(re)) * gas["conductivity"] / dh
    k, h_o = v["insulation_conductivity"], v["outer_coefficient"]
    if k is None and (v["insulation_thickness"] > 0.0 or v["allowed_change"] is not None):
        raise CalcError("missing_input", f"{CALC_ID}: the insulation needs insulation_conductivity.", hint="Give it.")

    def resistances(s):
        """Of one metre of duct: all, and the outer surface alone."""
        layer = 0.0
        if s > 0.0:
            layer = math.log1p(2.0 * s / a) / (2.0 * math.pi * k) if round_ else s / (k * (around + 4.0 * s))
        outside = 1.0 / (h_o * (around + (2.0 * math.pi if round_ else 8.0) * s))
        return 1.0 / (inner * around) + layer + outside, outside

    def change(s):
        return (outer - start) * -math.expm1(-v["length"] / (resistances(s)[0] * stream))

    total, outside = resistances(v["insulation_thickness"] / 1000.0)
    rise = change(v["insulation_thickness"] / 1000.0)
    surface = outer + (start - outer) * outside / total
    out = {
        "air_velocity": speed,
        "inside_coefficient": inner,
        "transmittance": 1.0 / (total * around),
        "outlet_temperature": start + rise,
        "temperature_change": rise,
        "heat_gain": stream * rise,
        "surface_temperature": surface,
    }
    limit = v["allowed_change"]
    if limit is not None:
        if abs(change(0.0)) <= limit:
            out["needed_insulation"] = 0.0
        else:
            low, high = 0.0, 1.0
            if abs(change(high)) > limit:
                raise scope_error(
                    CALC_ID,
                    "even 1 m of insulation does not keep the change within the limit.",
                    "Allow a larger change or raise the flow.",
                )
            for _ in range(60):
                middle = (low + high) / 2.0
                low, high = (middle, high) if abs(change(middle)) > limit else (low, middle)
            out["needed_insulation"] = high * 1000.0
    if v["dew_point"] is not None:
        out["above_dew_point"] = surface - v["dew_point"]
        if surface <= v["dew_point"]:
            ctx.warn("condensation", "The outer surface is at or below the dew point: water will condense on it.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Air duct: temperature change along the run, heat gain and insulation",
        version="1.0.0",
        summary=(
            "Temperature change and heat gain or loss of air in a rectangular or round duct with or without "
            "insulation, the surface temperature against condensation, and the insulation that keeps the change "
            "within a limit."
        ),
        keywords=(
            "duct heat gain",
            "supply air temperature rise",
            "ductwork insulation thickness",
            "warm air duct heat loss",
            "duct surface condensation",
            "风管温升",
            "风管保温厚度",
            "送风管冷量损失",
            "风道温降",
            "风管结露",
        ),
        inputs=(
            Param("shape", "Rectangular or round duct.", kind="choice", choices=("rectangle", "round")),
            positive("width", "Inner width, or inside diameter of a round duct.", "mm", "a"),
            positive("height", "Inner height of a rectangular duct.", "mm", "b", required=False),
            positive("length", "Length of the run.", "m", "L"),
            positive("volume_flow", "Volume flow of the air.", "m**3/h", "q_V"),
            temperature("inlet_temperature", "Temperature of the air at the inlet.", "t_1"),
            temperature("outer_temperature", "Temperature around the duct.", "t_o"),
            coefficient(
                "inner_coefficient",
                "Coefficient inside; from the flow for a smooth duct when left out.",
                "h_i",
                required=False,
            ),
            coefficient("outer_coefficient", "Coefficient outside, with radiation.", "h_o"),
            Param(
                "insulation_thickness",
                "Thickness of the insulation.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                default=0.0,
                default_reason="bare duct",
            ),
            positive(
                "insulation_conductivity", "Thermal conductivity of the insulation.", "W/(m*K)", "k_s", required=False
            ),
            positive(
                "allowed_change",
                "Greatest change of the air temperature allowed, for the insulation it needs.",
                "delta_degC",
                "Δt_d",
                required=False,
            ),
            temperature(
                "dew_point", "Dew point of the air around the duct, for a check of condensation.", "t_p", required=False
            ),
        ),
        outputs=(
            Output("air_velocity", "Velocity of the air.", "m/s", "v"),
            Output("inside_coefficient", "Coefficient inside.", "W/(m**2*K)", "h_1"),
            Output("transmittance", "Overall coefficient, per inner surface.", "W/(m**2*K)", "U"),
            Output("outlet_temperature", "Temperature of the air at the outlet.", "degC", "t_2"),
            Output("temperature_change", "Change of the air temperature.", "delta_degC", "Δt"),
            Output("heat_gain", "Heat taken up by the air; negative when it is lost.", "W", "Q"),
            Output(
                "surface_temperature",
                "Temperature of the outer surface at the inlet, where it differs most from the surroundings.",
                "degC",
                "t_s",
            ),
            Output("above_dew_point", "Outer surface above the dew point.", "delta_degC", "Δt_p"),
            Output("needed_insulation", "Insulation for the allowed change; 0 when a bare duct will do.", "mm", "s_n"),
        ),
        formulas=(
            "v = q_V/A, A = a·b, P = 2·(a + b), D_h = 2·a·b/(a + b) (rectangle); π·a²/4, π·a, a (round)",
            (
                "h_1 = h_i, or Nu·k/D_h with f = [1.82·log10 Re − 1.64]^(−2), Nu = (f/8)·(Re − 1000)·Pr/[1 + "
                "12.7·√(f/8)·(Pr^(2/3) − 1)]"
            ),
            "rectangle: R_s = s/(k_s·(P + 4·s)), P_o = P + 8·s",
            "round: R_s = ln(1 + 2·s/a)/(2·π·k_s), P_o = π·(a + 2·s)",
            "R = 1/(h_1·P) + R_s + 1/(h_o·P_o), U = 1/(R·P)",
            "t_2 = t_o + (t_1 − t_o)·exp(−L/(R·ρ·q_V·c)), Δt = t_2 − t_1, Q = ρ·q_V·c·Δt",
            "t_s = t_o + (t_1 − t_o)/(R·h_o·P_o), Δt_p = t_s − t_p",
            "s_n: thickness at which |Δt| = Δt_d",
        ),
        assumptions=(
            "Dry air at 101 325 Pa with the properties at the inlet; the sheet metal has no resistance.",
            "The insulation of a rectangular duct counts with its mean perimeter.",
        ),
        limitations=(
            "Leaks, fan heat, flanges and hangers are not included.",
            "Solar radiation on the outside is not included.",
            "Between 100 °C and higher temperatures the specific heat of air grows by more than 1 %.",
        ),
        sources=(
            AHTT_DUCT,
            AHTT_TURBULENT,
            US_ATMOSPHERE,
        ),
        related=(
            "mechanical/H-3107",
            "mechanical/H-4008",
            "mechanical/H-3402",
            "mechanical/P-808",
        ),
        formula=_formula,
    )
)
