"""mechanical/N-7102 — size of chilled water pipes."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MEASURES_WATER, missing, scope_error
from ._hydronic import FLOW

CALC_ID = "mechanical/N-7102"


def _formula(v, ctx):
    low, high, q = v["low_friction"], v["high_friction"], v["flow"] / 3600.0
    if low >= high:
        raise scope_error(CALC_ID, "the lower friction is not below the upper one.", "Correct the two limits.")
    unit = 105000.0 * (120.0 if v["system"] == "closed" else 100.0) ** -1.85 * q**1.85  # Pa/m for d = 1 m
    out = {
        "largest_diameter": 1000.0 * (unit / low) ** (1 / 4.87),
        "smallest_diameter": 1000.0 * (unit / high) ** (1 / 4.87),
    }
    if v["inner_diameter"] is None:
        if v["length"] is not None or v["velocity_limit"] is not None:
            raise missing(CALC_ID, "the chosen pipe is missing.", "Give inner_diameter.")
        return out
    d = v["inner_diameter"] / 1000.0
    friction, speed = unit * d**-4.87, 4.0 * q / (math.pi * d**2)
    if speed > 10.0:
        raise scope_error(CALC_ID, f"the water would flow at {speed:.0f} m/s.", "Choose a larger pipe.")
    out.update(friction=friction, velocity=speed)
    if v["length"] is not None:
        out["pressure_loss"] = friction * v["length"] / 1000.0
    if friction > 400.0 * (1.0 + 1e-9):
        ctx.warn("high_friction", "Clause 5.8.3 does not allow more than 400 Pa/m.")
    if v["velocity_limit"] is not None and speed > v["velocity_limit"] * (1.0 + 1e-9):
        ctx.warn("too_fast", "The water is faster than the velocity limit.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Chilled water pipe: size by friction per metre and pressure loss",
        version="1.0.0",
        summary=(
            "Inner diameters of a chilled water pipe between the usual limits of friction, and the friction, "
            "velocity and pressure loss of a chosen pipe with the Hazen-Williams equation of the Chinese "
            "technical measures of 2009."
        ),
        keywords=(
            "chilled water pipe size",
            "economic friction",
            "friction per metre",
            "Hazen-Williams",
            "pipe sizing",
            "equivalent length",
            "冷冻水管径",
            "比摩阻",
            "经济比摩阻",
            "空调水管选型",
            "海澄-威廉公式",
        ),
        inputs=(
            FLOW,
            Param(
                "system",
                "Closed circuit or open circuit such as cooling water.",
                kind="choice",
                choices=("closed", "open"),
                default="closed",
                default_reason="usual chilled water circuit",
            ),
            Param(
                "low_friction",
                "Lower limit of the friction per metre.",
                unit="Pa/m",
                symbol="R_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=100.0,
                default_reason="clause 5.8.3",
            ),
            Param(
                "high_friction",
                "Upper limit of the friction per metre.",
                unit="Pa/m",
                symbol="R_2",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=300.0,
                default_reason="clause 5.8.3",
            ),
            Param(
                "inner_diameter",
                "Inner diameter of the chosen pipe.",
                unit="mm",
                symbol="d_j",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "length",
                "Length of the pipe with the equivalent length of its fittings.",
                unit="m",
                symbol="l",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "velocity_limit",
                "Highest velocity allowed, for noise.",
                unit="m/s",
                symbol="v_l",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("largest_diameter", "Inner diameter for the lower friction.", "mm", "d_1"),
            Output("smallest_diameter", "Inner diameter for the higher friction.", "mm", "d_2"),
            Output("friction", "Friction per metre of the chosen pipe.", "Pa/m", "R"),
            Output("velocity", "Water velocity in the chosen pipe.", "m/s", "v"),
            Output("pressure_loss", "Pressure loss over the length.", "kPa", "ΔP"),
        ),
        formulas=(
            "R = 105000·C_h^(−1.85)·d_j^(−4.87)·q^1.85, q = G/3600, d_j in m",
            "C_h = 120 (closed) or 100 (open), steel pipes",
            "d_1 = d at R_1, d_2 = d at R_2",
            "v = 4·q/(π·d_j²)",
            "ΔP = R·l/1000",
        ),
        assumptions=(
            "Water of about 5 to 30 °C in steel pipes.",
            "The coefficients 120 and 100 contain the ageing of the pipe.",
        ),
        limitations=(
            "Clause 5.8.3 advises 100 to 300 Pa/m and not more than 400 Pa/m.",
            "In rooms with people the velocity should stay below about 0.8 m/s for DN 20 and 2.0 m/s for DN 100.",
            "For hot water the friction is lower: use mechanical/P-303 and mechanical/P-304 with its viscosity.",
        ),
        sources=(MEASURES_WATER,),
        related=(
            "mechanical/N-7101",
            "mechanical/N-7106",
            "mechanical/P-307",
        ),
        formula=_formula,
    )
)
