"""mechanical/W-13 — partial-joint-penetration groove weld: effective throat and strength (AISC 360)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from .w11_aisc_fillet_strength import AISC_360

# Load on the weld -> (φ, Ω) for the weld metal, nominal stress 0.60 · F_EXX in both cases.
_FACTORS = {"shear": (0.75, 2.00), "tension": (0.80, 1.88)}


def _formula(v, ctx):
    depth, deduction = v["groove_depth"], v["throat_deduction"]
    throat = depth - deduction
    if throat <= 0.0:
        raise CalcError(
            "out_of_scope",
            "mechanical/W-13 does not apply to these inputs: throat_deduction is not smaller than groove_depth, "
            "so there is no effective throat. No result is returned.",
            hint="The deduction is 0 or about 3 mm (1/8 in); check both values and their units.",
        )
    phi, omega = _FACTORS[v["load"]]
    nominal = 0.60 * v["electrode_strength"] * throat
    available = phi * nominal if v["design_basis"] == "LRFD" else nominal / omega
    out = {
        "effective_throat": throat,
        "nominal_strength_per_length": nominal,
        "available_strength_per_length": available,
    }
    if v["plate_thickness"] is not None:
        if throat >= v["plate_thickness"]:
            raise CalcError(
                "out_of_scope",
                "mechanical/W-13 does not apply to these inputs: the effective throat is not smaller than the "
                "plate thickness, so this is a complete-joint-penetration weld. No result is returned.",
                hint="A complete-penetration groove weld is as strong as the base metal; use mechanical/W-05.",
            )
        out["penetration_ratio"] = throat / v["plate_thickness"]
    if v["force_per_length"] is not None:
        out["utilization"] = v["force_per_length"] / available
        if out["utilization"] > 1.0:
            ctx.warn("strength_exceeded", f"The weld metal is overloaded: utilization {out['utilization']:.2f}.")
    return out


register(
    Calculation(
        id="mechanical/W-13",
        name="Partial-penetration groove weld: effective throat and strength (AISC 360)",
        version="1.0.0",
        summary=(
            "Effective throat and weld metal strength per unit length of a partial-joint-penetration groove "
            "weld to AISC 360, in LRFD or ASD, for shear or for tension across the weld axis. The effective "
            "throat is the groove depth, less a deduction of about 3 mm (1/8 in) for 45° bevel grooves welded "
            "with some processes and positions; the deduction is an input. The base metal next to the weld "
            "must be checked separately."
        ),
        keywords=(
            "partial joint penetration",
            "PJP",
            "groove weld",
            "effective throat",
            "AISC 360",
            "J2.1",
            "LRFD",
            "ASD",
            "部分熔透",
            "坡口焊缝",
            "有效焊喉",
        ),  # fmt: skip
        inputs=(
            Param(
                "groove_depth",
                "Depth of the groove preparation S, on the weld symbol.",
                unit="mm",
                symbol="S",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=150.0,
            ),
            Param(
                "electrode_strength",
                "Filler metal classification strength F_EXX (for example 490 MPa for E70).",
                unit="MPa",
                symbol="F_EXX",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=400.0,
                soft_max=830.0,
                range_reason="Structural filler metals lie between E60 and E120.",
            ),
            Param(
                "load",
                "shear: force along the weld axis or shear on the throat. tension: tension across the weld axis. "
                "No default.",
                kind="choice",
                choices=("shear", "tension"),
            ),
            Param(
                "design_basis",
                "LRFD: available strength φ · R_n, to compare with factored loads. ASD: R_n / Ω, to compare with "
                "service loads. No default: it must match the loads.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            Param(
                "throat_deduction",
                "Amount by which the effective throat is less than the groove depth: 0 for "
                "J and U grooves and 60° bevel or V grooves; 3 mm (1/8 in) for 45° bevel grooves with the "
                "processes and positions for which AISC 360 requires it. No default.",
                unit="mm",
                hard_min=0.0,
                hard_max=6.0,
            ),
            Param(
                "plate_thickness",
                "Thickness of the thinner part joined. Optional: used to report how much of "
                "the thickness is welded and to reject a full-penetration case.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "force_per_length",
                "Force per unit length of weld on the same basis as design_basis.",
                unit="N/mm",
                required=False,
                hard_min=0.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("available_strength_per_length", "φ · R_n or R_n / Ω of the weld metal.", "N/mm"),
            Output("utilization", "force_per_length / available_strength_per_length.", "1"),
            Output("effective_throat", "E = S − deduction.", "mm", "E"),
            Output("nominal_strength_per_length", "R_n = 0.60 · F_EXX · E.", "N/mm", "R_n", intermediate=True),
            Output("penetration_ratio", "effective_throat / plate_thickness.", "1"),
        ),
        formulas=(
            "E = S − deduction",
            "R_n = 0.60 · F_EXX · E",
            "shear: φ = 0.75, Ω = 2.00;   tension across the weld axis: φ = 0.80, Ω = 1.88",
        ),
        assumptions=("The weld is made to a qualified procedure, so the groove depth is fully fused.",),
        limitations=(
            "Weld metal only: the base metal at the weld (tensile rupture or shear) is not checked.",
            "Compression, flare groove welds and the minimum throat by plate thickness are not covered.",
            "Tension or compression parallel to the weld axis needs no weld check.",
            "Not for fatigue; a partial-penetration weld has a low fatigue class at the root.",
        ),
        sources=(AISC_360,),
        related=("mechanical/W-05", "mechanical/W-11", "mechanical/W-01", "mechanical/W-25"),
        formula=_formula,
    )
)
