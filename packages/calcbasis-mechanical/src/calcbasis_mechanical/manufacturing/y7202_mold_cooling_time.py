"""mechanical/Y-7202 — cooling time of an injection moulded part."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import CONDUCTION, MIT_MOLD, need, reject_unused, scope_error

CALC_ID = "mechanical/Y-7202"


ROOT = 2.404825557695773  # first zero of the Bessel function J0
SLOPE = 0.5191474972894669  # J1 at this zero


def _formula(v, ctx):
    melt, wall, eject = v["melt_temperature"], v["mold_temperature"], v["ejection_temperature"]
    if not wall < eject < melt:
        raise scope_error(
            CALC_ID, "the ejection temperature does not lie between mould and melt.", "Check the temperatures."
        )
    data = ("conductivity", "density", "specific_heat")
    if v["diffusivity"] is not None:
        reject_unused(CALC_ID, v, data, "a given diffusivity")
        spread = v["diffusivity"]
    else:
        need(CALC_ID, v, data, "a cooling time without diffusivity")
        spread = 1000.0 * v["conductivity"] / (v["density"] * v["specific_heat"])
    share = (eject - wall) / (melt - wall)
    middle = v["counted_at"] == "middle"
    if v["shape"] == "plate":
        root, first = 0.5 * math.pi, 4.0 / math.pi if middle else 8.0 / math.pi**2
    else:
        root, first = ROOT, 2.0 / (ROOT * SLOPE) if middle else 4.0 / ROOT**2
    fourier = math.log(first / share) / root**2
    if fourier <= 0.0:
        raise scope_error(
            CALC_ID, "the part is ejected almost at melt temperature.", "Use a lower ejection temperature."
        )
    if fourier < 0.2:
        ctx.warn("short_time", "The time is so short that the first term of the series is not exact.")
    return {
        "cooling_time": fourier * (0.5 * v["thickness"]) ** 2 / spread,
        "used_diffusivity": spread,
        "fourier": fourier,
        "temperature_share": share,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cooling time of an injection moulded part",
        version="1.0.0",
        summary="Time until the middle or the mean temperature of a plate or a round bar has fallen to the ejection temperature with a constant mould temperature.",
        keywords=(
            "cooling time",
            "injection moulding",
            "cycle time",
            "ejection temperature",
            "thermal diffusivity",
            "冷却时间",
            "注塑周期",
            "顶出温度",
        ),
        inputs=(
            Param("shape", "Plate cooled on both faces, or round bar.", kind="choice", choices=("plate", "cylinder")),
            Param(
                "thickness",
                "Wall thickness, or diameter of the bar.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "diffusivity",
                "Thermal diffusivity of the plastic; or give the next three values.",
                unit="mm**2/s",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "conductivity",
                "Thermal conductivity.",
                unit="W/(m*K)",
                symbol="λ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density", "Density.", unit="kg/m**3", symbol="ρ", required=False, hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "specific_heat",
                "Specific heat.",
                unit="kJ/(kg*K)",
                symbol="c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "melt_temperature",
                "Temperature of the melt.",
                unit="degC",
                symbol="T_m",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "mold_temperature",
                "Temperature of the mould wall.",
                unit="degC",
                symbol="T_w",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "ejection_temperature",
                "Temperature at which the part can be ejected.",
                unit="degC",
                symbol="T_e",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "counted_at",
                "Where the ejection temperature must be reached.",
                kind="choice",
                choices=("middle", "mean"),
                required=False,
                default="middle",
                default_reason="safe side",
            ),
        ),
        outputs=(
            Output("cooling_time", "Cooling time.", "s", "t"),
            Output("used_diffusivity", "Diffusivity used.", "mm**2/s", "a_u"),
            Output("fourier", "Fourier number with half the thickness.", "1", "Fo"),
            Output("temperature_share", "Ejection less mould temperature over melt less mould temperature.", "1", "Θ"),
        ),
        formulas=(
            "Θ = (T_e − T_w)/(T_m − T_w)",
            "plate: t = s²/(π²·a)·ln(C/Θ), C = 4/π in the middle, 8/π² for the mean",
            "bar: t = s²/(4·2.4048²·a)·ln(C/Θ), C = 1.602 in the middle, 0.6917 for the mean",
        ),
        assumptions=(
            "The surface takes the temperature of the mould at once and keeps it.",
            "The plastic has constant properties; heat of crystallisation is part of the specific heat.",
        ),
        limitations=(
            "A gap that opens when the part shrinks from the wall makes cooling slower.",
            "Ribs and corners cool more slowly than the wall; use the thickest place.",
            "If only one face is cooled, enter twice the thickness.",
        ),
        sources=(
            CONDUCTION,
            MIT_MOLD,
        ),
        related=(
            "mechanical/Y-7207",
            "mechanical/Y-7203",
            "mechanical/H-2004",
        ),
        formula=_formula,
    )
)
