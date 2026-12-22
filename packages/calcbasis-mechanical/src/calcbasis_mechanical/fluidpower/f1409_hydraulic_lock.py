"""mechanical/F-1409 — side force on a tapered spool."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import pressure
from ._oil import positive

CALC_ID = "mechanical/F-1409"

TAPERED_GAP = Source(
    title="CalcBasis derivation: side force of the pressure in a tapered gap",
    license_status="own_derivation",
    note="Oil flows along the spool in every strip of the gap. With the gaps a and b at the ends the mean pressure of a strip "
    "is a/(a + b) of the pressure difference; its sideways part is integrated around the spool.",
)


def _formula(v, ctx):
    high, low = v["high_pressure_clearance"], v["low_pressure_clearance"]  # µm
    total, smaller = high + low, min(high, low)
    drop = v["pressure_difference"] / 10.0  # N/mm²
    face = drop * v["spool_diameter"] * v["land_length"]

    def side(shift: float) -> float:
        """Side force over the projected land: positive pushes the spool back to the middle."""
        if shift == 0.0 or high == low:
            return 0.0
        root = math.sqrt(total * total - 4.0 * shift * shift)
        return math.pi * (high - low) / (4.0 * shift) * (total / root - 1.0)

    here, touching = side(v["eccentricity_ratio"] * smaller), side(smaller)
    if high < low:
        ctx.warn(
            "spool_is_pushed_to_the_wall",
            "The gap widens towards the low pressure: the side force grows with the offset and presses the spool to the bore. "
            "Turn the taper round or cut pressure grooves into the land.",
        )
    return {
        "side_force": here * face,
        "side_force_at_wall": touching * face,
        "sticking_force": max(0.0, -touching) * face * v["friction_coefficient"],
        "force_share": touching,
        "taper": high - low,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic lock: side force on a tapered spool or piston",
        version="1.0.0",
        summary=(
            "Side force of the oil pressure on a spool or piston land that is slightly tapered and off centre, "
            "whether it centres the spool or presses it to the bore, and the force then needed to move it."
        ),
        keywords=(
            "hydraulic lock",
            "spool sticking side force",
            "tapered spool land",
            "lateral force on piston",
            "pressure balancing grooves",
            "液压卡紧",
            "滑阀卡紧力",
            "阀芯侧向力",
            "均压槽",
            "锥形间隙",
        ),
        inputs=(
            positive("spool_diameter", "Diameter of the spool or piston.", "mm", "d"),
            positive("land_length", "Length of the land.", "mm", "l"),
            pressure("pressure_difference", "Pressure difference along the land.", "Δp"),
            positive(
                "high_pressure_clearance",
                "Radial clearance at the end with the high pressure, spool in the middle.",
                "um",
                "c_h",
            ),
            positive("low_pressure_clearance", "Radial clearance at the end with the low pressure.", "um", "c_n"),
            Param(
                "eccentricity_ratio",
                "Offset of the spool over the smaller clearance; 1 means it touches the bore.",
                symbol="ε",
                required=False,
                default=0.5,
                default_reason="half way to the bore",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "friction_coefficient",
                "Friction coefficient between spool and bore, for the force to move it.",
                symbol="μ",
                required=False,
                default=0.1,
                default_reason="oiled steel on steel, an assumption",
                hard_min=0.0,
                soft_max=0.3,
                range_reason="oiled metal stays below about 0.3",
            ),
        ),
        outputs=(
            Output(
                "side_force",
                "Side force at the given offset; positive pushes the spool back to the middle.",
                "N",
                "F_r",
            ),
            Output("side_force_at_wall", "Side force when the spool touches the bore.", "N", "F_w"),
            Output("sticking_force", "Axial force to move the spool away from there.", "N", "F_s"),
            Output("force_share", "Side force at the bore over Δp·d·l.", "1", "k_F"),
            Output("taper", "Clearance at the high pressure minus that at the low pressure.", "um", "Δc"),
        ),
        formulas=(
            "Δc = c_h − c_n, S = c_h + c_n, e = ε·min(c_h, c_n)",
            "k(e) = π·Δc/(4·e)·[S/√(S² − 4·e²) − 1]",
            "F_r = k(e)·Δp·d·l",
            "k_F = k(min(c_h, c_n)), F_w = k_F·Δp·d·l",
            "F_s = μ·max(0, −F_w)",
        ),
        assumptions=(
            ("The axis of the spool stays parallel to that of the bore, and the taper is straight."),
            ("Laminar flow along the spool only: the land is short against its circumference."),
        ),
        limitations=(
            ("A tilted spool can stick even without a taper."),
            ("Dirt in the gap often holds a spool more firmly than the pressure does."),
            (
                "Grooves around the land even out the pressure and take away most of this force; they are not "
                "part of the model."
            ),
        ),
        sources=(TAPERED_GAP,),
        related=(
            "mechanical/F-1406",
            "mechanical/F-4303",
            "mechanical/F-4305",
        ),
        formula=_formula,
    )
)
