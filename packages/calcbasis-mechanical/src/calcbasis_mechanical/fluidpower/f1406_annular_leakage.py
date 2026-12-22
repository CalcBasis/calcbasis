"""mechanical/F-1406 — leakage through the annular clearance of a spool or piston, concentric or eccentric."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, Param, register

from ._common import pressure
from ._oil import MATHWORKS_ANNULAR, NASA_PISTON, NPTEL_FILM, VISCOSITY, positive

CALC_ID = "mechanical/F-1406"


def _formula(v, ctx):
    d, c, dp = v["diameter"], v["radial_clearance"], v["pressure_difference"]
    concentric = 6e3 * math.pi * d * c**3 * dp / (12.0 * v["dynamic_viscosity"] * v["length"])
    factor = 1.0 + 1.5 * v["eccentricity_ratio"] ** 2
    leakage = concentric * factor
    return {
        "leakage": leakage,
        "concentric_leakage": concentric,
        "largest_leakage": 2.5 * concentric,
        "eccentricity_factor": factor,
        "power_loss": leakage * dp / 600.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Leakage through the annular clearance of a spool or piston",
        version="1.0.0",
        summary=(
            "Laminar leakage past a spool, plunger or piston in its bore, π·D·c³·Δp/(12·μ·L), multiplied by "
            "1 + 1.5·ε² when it does not sit in the centre. A piston that touches the bore leaks 2.5 times as much "
            "as a centred one."
        ),
        keywords=(
            "leakage",
            "annular clearance",
            "annular gap",
            "spool leakage",
            "piston leakage",
            "eccentric",
            "concentric",
            "clearance seal",
            "环形缝隙",
            "同心环形缝隙",
            "偏心环形缝隙",
            "泄漏量",
            "滑阀泄漏",
            "柱塞间隙",
        ),
        inputs=(
            positive("diameter", "Diameter of the spool or piston.", "mm", "D"),
            positive(
                "radial_clearance",
                "Radial clearance: half the difference between the bore and the spool diameter.",
                "mm",
                "c",
                soft_max=0.5,
                range_reason="clearance fits are hundredths of a millimetre; check the unit",
            ),
            positive("length", "Length of the sealing land in the direction of the flow.", "mm", "L"),
            VISCOSITY,
            pressure("pressure_difference", "Pressure difference along the land.", "Δp"),
            Param(
                "eccentricity_ratio",
                "Offset of the axes over the radial clearance: 0 centred, 1 touching the bore.",
                symbol="ε",
                required=False,
                default=1.0,
                default_reason="a spool that nothing centres can lie against the bore, which gives the largest leakage",
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("leakage", "Leakage at the given eccentricity.", "L/min", "Q"),
            Output("concentric_leakage", "Leakage when centred.", "L/min", "Q_0"),
            Output("largest_leakage", "Leakage when touching the bore.", "L/min", "Q_max"),
            Output("eccentricity_factor", "Factor for the eccentricity.", "1", "k_ε"),
            Output("power_loss", "Hydraulic power lost by the leakage.", "kW", "P_v"),
        ),
        formulas=(
            "Q_0 = π·D·c³·Δp/(12·μ·L)",
            "k_ε = 1 + 1.5·ε²",
            "Q = k_ε·Q_0",
            "Q_max = 2.5·Q_0",
            "P_v = Q·Δp",
        ),
        assumptions=(
            "Laminar flow at a constant viscosity, a clearance small against the diameter, parallel axes, and a "
            "spool at rest.",
        ),
        limitations=("Pressure widens the bore and heat thins the oil in the gap; neither is followed.",),
        checks=(
            Check(
                "clearance_small",
                "hard",
                "The radial clearance must be smaller than a tenth of the diameter.",
                lambda v: v["radial_clearance"] < 0.1 * v["diameter"],
                hint="Check the units; the thin-gap formula does not hold for a wide annulus.",
            ),
        ),
        sources=(NASA_PISTON, MATHWORKS_ANNULAR, NPTEL_FILM),
        related=("mechanical/F-1405", "mechanical/F-1403"),
        formula=_formula,
    )
)
