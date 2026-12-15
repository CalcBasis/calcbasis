"""mechanical/W-11 — fillet weld strength per unit length, AISC 360 / AWS D1.1."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

AISC_360 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter J (welds), "
    "and AWS D1.1 Structural Welding Code — Steel",
    publisher="AISC / AWS",
    license_status="method_cited",
    note="Nominal weld metal strength, directional strength increase and resistance and safety factors. "
    "Method cited; text and tables not reproduced.",
)


def _formula(v, ctx):
    throat = v["leg_size"] / math.sqrt(2.0)
    angle = v["load_angle"]
    increase = 1.0 + 0.50 * math.sin(math.radians(angle)) ** 1.5
    nominal = 0.60 * v["electrode_strength"] * increase * throat
    available = 0.75 * nominal if v["design_basis"] == "LRFD" else nominal / 2.00
    out = {
        "throat_thickness": throat,
        "directional_increase": increase,
        "nominal_strength_per_length": nominal,
        "available_strength_per_length": available,
    }
    if v["force_per_length"] is not None:
        out["utilization"] = v["force_per_length"] / available
        if out["utilization"] > 1.0:
            ctx.warn(
                "strength_exceeded",
                f"The force per unit length is {out['utilization']:.2f} times the available weld strength.",
            )
    if angle > 0.0:
        ctx.warn(
            "directional_increase_used",
            "The strength increase for load direction applies to a single line weld, or a group of welds that "
            "are all loaded at the same angle. For a group with welds at different angles the code has other "
            "rules; use load_angle 0 to stay on the safe side.",
        )
    return out


register(
    Calculation(
        id="mechanical/W-11",
        name="Fillet weld strength per unit length (AISC 360 / AWS D1.1)",
        version="1.0.0",
        summary=(
            "Strength of an equal-leg fillet weld per unit length by AISC 360: nominal weld metal stress "
            "0.60 · F_EXX on the effective throat 0.707 · w, with the optional increase for load direction, and "
            "the available strength for LRFD (φ = 0.75) or ASD (Ω = 2.00). For E70 electrodes this is the "
            "familiar 1.392 kip/in (LRFD) or 0.928 kip/in (ASD) per sixteenth of an inch of leg. Weld metal "
            "only; the base metal must be checked separately."
        ),
        keywords=(
            "AISC",
            "AWS D1.1",
            "fillet weld strength",
            "E70",
            "FEXX",
            "LRFD",
            "ASD",
            "kip per inch",
            "directional strength",
            "美标",
            "角焊缝强度",
            "焊条强度",
        ),  # fmt: skip
        inputs=(
            Param(
                "leg_size",
                "Leg size w of the equal-leg fillet weld.",
                unit="mm",
                symbol="w",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "electrode_strength",
                "Classification strength of the filler metal F_EXX, for example 70 ksi (483 MPa) for E70 "
                "electrodes. No default: it depends on the electrode.",
                unit="MPa",
                symbol="F_EXX",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=400.0,
                soft_max=850.0,
                range_reason="Common filler metals are between 60 ksi and 120 ksi.",
            ),
            Param(
                "load_angle",
                "Angle between the force and the weld axis: 0° for a longitudinal weld, 90° for a transverse weld.",
                unit="deg",
                symbol="θ",
                default=0.0,
                default_reason="No increase for load direction, which is the safe choice and the rule for "
                "groups whose welds are loaded at different angles.",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "design_basis",
                "LRFD: available strength φ · R_n with φ = 0.75, to compare with factored loads. ASD: R_n / Ω with "
                "Ω = 2.00, to compare with service loads. No default: it must match the loads.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            Param(
                "force_per_length",
                "Force per unit length of weld on the same basis (factored for LRFD, service for ASD). Optional.",
                unit="N/mm",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),  # fmt: skip
        outputs=(
            Output("available_strength_per_length", "φ · R_n (LRFD) or R_n / Ω (ASD) per unit length.", "N/mm"),
            Output("nominal_strength_per_length", "R_n per unit length.", "N/mm", "R_n"),
            Output("throat_thickness", "Effective throat w / √2.", "mm"),
            Output("directional_increase", "1 + 0.50 · sin^1.5 θ.", "1"),
            Output("utilization", "force_per_length / available strength (when the force is given).", "1"),
        ),
        formulas=(
            "R_n = 0.60 · F_EXX · (1 + 0.50 · sin^1.5 θ) · (w / √2)   per unit length",
            "LRFD: φ · R_n with φ = 0.75;   ASD: R_n / Ω with Ω = 2.00",
        ),
        assumptions=(
            "Equal-leg fillet between faces at 90°, made by a process for which the throat is w / √2.",
            "The filler metal matches the base metal as the code requires.",
        ),
        limitations=(
            "Weld metal only: shear and tension rupture of the base metal are not checked.",
            "Minimum and maximum weld sizes, length limits and end returns are not checked.",
            "Not for fatigue.",
        ),
        sources=(AISC_360,),
        related=(
            "mechanical/W-01",
            "mechanical/W-03",
            "mechanical/W-06",
            "mechanical/W-13",
            "mechanical/W-20",
            "mechanical/W-21",
        ),
        formula=_formula,
    )
)
