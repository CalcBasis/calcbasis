"""mechanical/P-416 — sizing a condensate return line that carries flash steam."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p123_steam_properties import P_SAT_MAX, P_SAT_MIN, saturation_state, saturation_temperature

CALC_ID = "mechanical/P-416"

TWO_PHASE = Source(
    title="Flash steam and homogeneous two-phase volume flow in a condensate line",
    license_status="own_derivation",
    note="Saturated condensate let down from p_1 to the line pressure p_2 flashes the fraction "
    "x = (h_f1 − h_f2)/h_fg2 (mechanical/P-415). The mixture then occupies v = x·v_g2 + (1 − x)·v_f2 per "
    "kilogram, nearly all of it steam, and the line is sized so that the velocity of this mixture stays "
    "below a chosen limit. Properties are from IAPWS-IF97 (mechanical/P-123). Sizing condensate lines on "
    "the flash steam velocity is general steam-system practice; the velocity limit is a project choice and "
    "an input here.",
)


def _state(pressure_kpa: float) -> dict:
    p = pressure_kpa / 1000.0
    if p < P_SAT_MIN or p > P_SAT_MAX:
        raise CalcError(
            "out_of_scope",
            "A pressure is outside the saturation range covered (0.6117 kPa to 16.53 MPa absolute).",
            hint="Both pressures are absolute.",
        )
    return saturation_state(saturation_temperature(p), p)


def _formula(v, ctx):
    if v["line_pressure"] > v["upstream_pressure"]:
        raise CalcError(
            "invalid_value",
            "The line pressure is above the upstream pressure.",
            hint="Condensate flashes when it is let down to a lower pressure; both pressures are absolute.",
        )
    diameter, limit = v["inside_diameter"], v["velocity_limit"]
    if diameter is None and limit is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give inside_diameter (to get the velocity), velocity_limit (to get the diameter), or both.",
            hint="With both, the velocity is compared with the limit.",
        )
    up, line = _state(v["upstream_pressure"]), _state(v["line_pressure"])
    x = max(0.0, (up["liquid"]["h"] - line["liquid"]["h"]) / line["h_fg"])
    specific_volume = x * line["vapour"]["v"] + (1.0 - x) * line["liquid"]["v"]
    flow = v["condensate_flow"] / 3600.0
    volume_flow = flow * specific_volume
    out = {
        "flash_fraction": x * 100.0,
        "flash_steam_flow": x * v["condensate_flow"],
        "mixture_density": 1.0 / specific_volume,
        "mixture_volume_flow": volume_flow * 3600.0,
    }
    if limit is not None:
        out["required_diameter"] = math.sqrt(4.0 * volume_flow / (math.pi * limit)) * 1e3
    if diameter is not None:
        velocity = volume_flow / (math.pi / 4.0 * (diameter * 1e-3) ** 2)
        out["mixture_velocity"] = velocity
        if limit is not None and velocity > limit:
            ctx.warn(
                "velocity_above_limit",
                f"The mixture velocity of {velocity:.1f} m/s exceeds the limit of {limit:g} m/s; the line "
                f"needs at least {out['required_diameter']:.0f} mm inside diameter.",
            )
    return out


def _pressure(name: str, description: str, symbol: str) -> Param:
    return Param(name, description, unit="kPa", symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Condensate return line sizing",
        version="1.0.0",
        summary=(
            "Size of a condensate line downstream of steam traps, where part of the condensate flashes: "
            "flash fraction, two-phase mixture density and volume flow, and either the velocity in a given "
            "pipe or the diameter for a velocity limit."
        ),
        keywords=(
            "condensate return line sizing",
            "steam trap discharge line",
            "flash steam velocity",
            "two-phase condensate line",
            "condensate header",
            "凝结水管选径",
            "凝结水回收管",
            "疏水阀后管道",
            "闪蒸汽流速",
        ),
        inputs=(
            Param(
                "condensate_flow",
                "Mass flow of condensate entering the line.",
                unit="kg/h",
                symbol="ṁ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _pressure("upstream_pressure", "Absolute steam pressure upstream of the traps.", "p_1"),
            _pressure("line_pressure", "Absolute pressure in the condensate line.", "p_2"),
            Param(
                "inside_diameter",
                "Inside diameter of the condensate line. Give this to get the velocity.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "velocity_limit",
                "Highest mixture velocity accepted. Give this to get the diameter. A project choice: limits "
                "of roughly 15 to 30 m/s are common for flash steam lines. No default.",
                unit="m/s",
                symbol="v_lim",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=5.0,
                soft_max=40.0,
                range_reason="Lower limits oversize the line; higher ones bring erosion, noise and water "
                "hammer in wet steam.",
            ),
        ),
        outputs=(
            Output("required_diameter", "Inside diameter that just meets the velocity limit.", "mm", "d_req"),
            Output("mixture_velocity", "Velocity of the steam and condensate mixture.", "m/s", "v"),
            Output("flash_fraction", "Mass fraction of the condensate that flashes.", "percent", "x"),
            Output("flash_steam_flow", "Mass flow of flash steam.", "kg/h", "ṁ_s"),
            Output("mixture_density", "Homogeneous density of the two-phase mixture.", "kg/m**3", "ρ_m"),
            Output("mixture_volume_flow", "Volume flow of the mixture at line pressure.", "m**3/h", "Q_m"),
        ),
        formulas=(
            "x = (h_f1 − h_f2)/h_fg2",
            "1/ρ_m = x·v_g2 + (1 − x)·v_f2",
            "Q_m = ṁ/ρ_m",
            "v = 4·Q_m/(π·d²)",
            "d_req = √(4·Q_m/(π·v_lim))",
        ),
        assumptions=(
            "The condensate reaches the traps as saturated liquid at the upstream pressure.",
            "Steam and condensate move at the same velocity (homogeneous flow) at the line pressure.",
            "No live steam passes the traps and no heat is lost from the line.",
        ),
        limitations=(
            "Subcooled condensate flashes less (mechanical/P-415 takes a condensate temperature); pumped "
            "condensate lines carry liquid only and are sized as liquid lines.",
            "The pressure drop, which sets the back pressure on the traps, is a separate calculation "
            "(mechanical/P-423 with the density and flow given here).",
            "Lines taking discharge from traps at several pressures need the flash steam of each summed.",
        ),
        sources=(TWO_PHASE,),
        related=("mechanical/P-415", "mechanical/P-123", "mechanical/P-423", "mechanical/P-414", "mechanical/P-417"),
        formula=_formula,
    )
)
