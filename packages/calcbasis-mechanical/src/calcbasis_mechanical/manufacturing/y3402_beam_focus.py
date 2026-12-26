"""mechanical/Y-3402 — spot size and power density of a laser or electron beam."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GAUSSIAN, need, reject_unused

CALC_ID = "mechanical/Y-3402"


def _formula(v, ctx):
    lens = ("focal_length", "beam_diameter")
    if v["focus_diameter"] is None:
        need(CALC_ID, v, ("wavelength", *lens), "the focus of a lens")
        waist = 4.0 * v["beam_quality"] * v["wavelength"] / 1000.0 * v["focal_length"] / (math.pi * v["beam_diameter"])
        if v["beam_diameter"] > v["focal_length"]:
            ctx.warn("steep_beam", "The beam is wider than the focal length: the paraxial formula is no longer good.")
    else:
        reject_unused(CALC_ID, v, lens, "a focus of known diameter")
        waist = v["focus_diameter"]
    out = {"waist_diameter": waist}
    spot = waist
    if v["wavelength"] is not None:
        out["rayleigh_length"] = math.pi * waist**2 / (4.0 * v["beam_quality"] * v["wavelength"] / 1000.0)
        spot = waist * math.hypot(1.0, v["defocus"] / out["rayleigh_length"])
    elif v["defocus"] > 0.0:
        need(CALC_ID, v, ("wavelength",), "a surface out of focus")
    out["spot_diameter"] = spot
    out["mean_density"] = 4.0 * v["power"] / (math.pi * spot**2)
    out["peak_density"] = 2.0 * out["mean_density"]
    if v["travel_speed"] is not None:
        out["line_energy"] = v["power"] / v["travel_speed"]
        out["dwell_time"] = 1000.0 * spot / v["travel_speed"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Spot size and power density of a laser or electron beam",
        version="1.0.0",
        summary="Diameter of the focus, depth of focus, power density and energy per length of a focused beam, also away from the focus.",
        keywords=(
            "laser spot size",
            "power density",
            "beam quality",
            "depth of focus",
            "Rayleigh length",
            "electron beam",
            "激光光斑",
            "功率密度",
            "焦深",
            "光束质量",
            "电子束",
        ),
        inputs=(
            Param(
                "power", "Power of the beam at the work.", unit="W", symbol="P", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "wavelength",
                "Wavelength of the laser.",
                unit="um",
                symbol="λ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "beam_quality",
                "Beam quality M².",
                symbol="M²",
                required=False,
                default=1.0,
                default_reason="ideal Gaussian beam",
                hard_min=1.0,
            ),
            Param(
                "focal_length",
                "Focal length of the lens.",
                unit="mm",
                symbol="f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "beam_diameter",
                "Diameter of the beam at the lens (1/e²).",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "focus_diameter",
                "Diameter of the focus if it is known, for example of an electron beam.",
                unit="mm",
                symbol="d_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "defocus",
                "Distance between focus and surface.",
                unit="mm",
                symbol="z",
                required=False,
                default=0.0,
                default_reason="focus on the surface",
                hard_min=0.0,
            ),
            Param(
                "travel_speed",
                "Speed of the beam over the work.",
                unit="mm/s",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("waist_diameter", "Diameter of the focus.", "mm", "d_f"),
            Output("rayleigh_length", "Distance at which the area of the beam has doubled.", "mm", "z_R"),
            Output("spot_diameter", "Diameter of the beam on the surface.", "mm", "d"),
            Output("mean_density", "Power over the area of the spot.", "W/mm**2", "I"),
            Output("peak_density", "Power density on the axis of a Gaussian beam.", "W/mm**2", "I_0"),
            Output("line_energy", "Energy per length of the path.", "J/mm", "E_l"),
            Output("dwell_time", "Time in which the spot passes a point.", "ms", "t"),
        ),
        formulas=(
            "d_f = 4·M²·λ·f/(π·D)",
            "z_R = π·d_f²/(4·M²·λ)",
            "d = d_f·√(1 + (z/z_R)²)",
            "I = 4·P/(π·d²), I_0 = 2·I",
            "E_l = P/v, t = d/v",
        ),
        assumptions=(
            "The beam has the profile of a Gaussian beam widened by M², and the lens has no errors.",
            "The work takes the beam at a right angle.",
        ),
        limitations=(
            "Reflection and plasma above the work are not in here: use the power that arrives.",
            "Fibre lasers with a flat profile have a lower peak than given here.",
        ),
        sources=(GAUSSIAN,),
        related=(
            "mechanical/Y-3401",
            "mechanical/Y-3403",
            "mechanical/Y-8106",
        ),
        formula=_formula,
    )
)
