"""mechanical/Q-3302 — flush flow of a mechanical seal and its orifice."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, ORIFICE, scope_error

CALC_ID = "mechanical/Q-3302"


def _formula(v, ctx):
    heat = v["face_heat"] + v["soak_heat"]
    need = 60000.0 * heat / (v["density"] * v["specific_heat"] * v["temperature_rise"])  # L/min
    flow = need if v["flush_flow"] is None else v["flush_flow"]
    rise = v["temperature_rise"] * need / flow
    if rise > 200.0:
        raise scope_error(CALC_ID, "the flush would warm up by more than 200 K.", "Check the flow and its unit.")
    if flow < need * (1.0 - 1e-9):
        ctx.warn("too_little_flush", "The flush flow is too small for the allowed rise of the temperature.")
    out = {"needed_flow": need, "actual_rise": rise, "outlet_temperature": v["flush_temperature"] + rise}
    if v["pressure_difference"] is not None:
        speed = math.sqrt(2000.0 * v["pressure_difference"] / v["density"])
        out["orifice_diameter"] = 1000.0 * math.sqrt(4.0 * flow / 60000.0 / (math.pi * v["flow_coefficient"] * speed))
        if out["orifice_diameter"] < 3.0:
            ctx.warn("small_orifice", "A bore below about 3 mm clogs easily: use several orifices in series.")
    if (v["chamber_pressure"] is None) != (v["vapour_pressure"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the margin needs chamber_pressure and vapour_pressure.",
            hint="Give both or none.",
        )
    if v["chamber_pressure"] is not None:
        out["boiling_margin"] = v["chamber_pressure"] - v["vapour_pressure"]
        if out["boiling_margin"] <= 0.0:
            ctx.warn("boiling", "The flush boils in the seal chamber and the faces run dry.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flush flow of a mechanical seal and its orifice",
        version="1.0.0",
        summary="Flush flow that carries the heat of the faces and of the hot pump away from a mechanical seal within an allowed rise of the temperature, the margin to boiling in the seal chamber, and the orifice in the flush line.",
        keywords=(
            "seal flush flow",
            "mechanical seal cooling",
            "flush orifice",
            "seal chamber temperature",
            "机械密封冲洗",
            "冲洗流量",
            "冲洗孔板",
            "密封腔温升",
        ),
        inputs=(
            Param(
                "face_heat",
                "Heat of friction at the faces.",
                unit="kW",
                symbol="P_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "soak_heat",
                "Heat that flows in from the hot pump.",
                unit="kW",
                symbol="P_h",
                required=False,
                default=0.0,
                default_reason="pump not hotter than the flush",
                hard_min=0.0,
            ),
            Param(
                "temperature_rise",
                "Allowed rise of the temperature of the flush.",
                unit="K",
                symbol="ΔT",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flush_temperature",
                "Temperature of the flush at the seal chamber inlet.",
                unit="degC",
                symbol="t_f",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "density", "Density of the flush.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "specific_heat",
                "Specific heat of the flush.",
                unit="kJ/(kg*K)",
                symbol="c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flush_flow",
                "Flush flow, when it is given.",
                unit="L/min",
                symbol="q_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pressure_difference",
                "Pressure over the orifice.",
                unit="kPa",
                symbol="Δp",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow_coefficient",
                "Flow coefficient of the orifice.",
                symbol="C_d",
                required=False,
                default=0.61,
                default_reason="sharp-edged orifice",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "chamber_pressure",
                "Absolute pressure in the seal chamber.",
                unit="kPa",
                symbol="p_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "vapour_pressure",
                "Vapour pressure at the outlet temperature of the flush.",
                unit="kPa",
                symbol="p_v",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("needed_flow", "Least flush flow for the allowed rise.", "L/min", "q_n"),
            Output("actual_rise", "Rise of the temperature with the flow used.", "K", "ΔT_a"),
            Output("outlet_temperature", "Temperature of the flush behind the seal.", "degC", "t_o"),
            Output("orifice_diameter", "Bore of the orifice for the flow used.", "mm", "d"),
            Output("boiling_margin", "Pressure in the chamber less the vapour pressure.", "kPa", "Δp_v"),
        ),
        formulas=(
            "q_n = (P_f + P_h)/(ρ·c·ΔT)",
            "ΔT_a = (P_f + P_h)/(ρ·c·q_f), t_o = t_f + ΔT_a",
            "d = √{4·q_f/[π·C_d·√(2·Δp/ρ)]}",
        ),
        assumptions=(
            "All heat goes into the flush; the chamber and the flange give none to the room.",
            "The orifice is small against the pipe.",
        ),
        limitations=(
            "The film between the faces is hotter than the flush; the maker sets the margin to boiling.",
            "Barrier fluid systems with a pumping ring need their own heat balance.",
        ),
        sources=(
            BALANCE,
            ORIFICE,
        ),
        related=(
            "mechanical/M-8208",
            "mechanical/M-8209",
            "mechanical/P-344",
        ),
        formula=_formula,
    )
)
