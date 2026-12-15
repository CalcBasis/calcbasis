"""mechanical/W-20 — plug and slot welds: effective area and shear strength (AISC 360)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from .w11_aisc_fillet_strength import AISC_360

_PHI, _OMEGA = 0.75, 2.00


def _formula(v, ctx):
    shape = v["shape"]
    needed = ("diameter",) if shape == "plug" else ("slot_width", "slot_length")
    missing = [name for name in needed if v[name] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"mechanical/W-20 needs {' and '.join(missing)} for a {shape} weld.",
            hint="A plug weld needs diameter; a slot weld needs slot_width and slot_length.",
            details={"missing": missing},
        )
    if shape == "plug":
        area = math.pi * v["diameter"] ** 2 / 4.0
    else:
        width, length = v["slot_width"], v["slot_length"]
        if length < width:
            raise CalcError(
                "out_of_scope",
                "mechanical/W-20 does not apply to these inputs: slot_length is smaller than slot_width. "
                "No result is returned.",
                hint="slot_length is the overall length of the slot including its rounded ends.",
            )
        area = width * (length - width) + math.pi * width * width / 4.0
    nominal = 0.60 * v["electrode_strength"] * area * v["count"]
    available = _PHI * nominal if v["design_basis"] == "LRFD" else nominal / _OMEGA
    out = {
        "area_per_weld": area,
        "nominal_strength": nominal,
        "available_strength": available,
    }
    if v["shear_force"] is not None:
        out["utilization"] = v["shear_force"] / available
        if out["utilization"] > 1.0:
            ctx.warn("strength_exceeded", f"The welds are overloaded: utilization {out['utilization']:.2f}.")
    return out


register(
    Calculation(
        id="mechanical/W-20",
        name="Plug and slot welds: shear strength (AISC 360)",
        version="1.0.0",
        summary=(
            "Shear strength of plug welds (round holes filled with weld metal) or slot welds in a lap joint to "
            "AISC 360, in LRFD or ASD. The effective area is the area of the hole or slot in the plane of the "
            "contact surface, and the nominal stress is 0.60 times the filler metal strength. Plug and slot welds "
            "carry shear only; they also hold lapped plates together against buckling."
        ),
        keywords=(
            "plug weld",
            "slot weld",
            "lap joint",
            "AISC 360",
            "J2.3",
            "shear strength",
            "LRFD",
            "ASD",
            "塞焊",
            "槽焊",
            "搭接接头",
        ),  # fmt: skip
        inputs=(
            Param(
                "shape",
                "plug: round hole. slot: elongated hole with semicircular ends. No default.",
                kind="choice",
                choices=("plug", "slot"),
            ),
            Param(
                "diameter",
                "Hole diameter of a plug weld at the contact surface.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "slot_width",
                "Width of a slot weld.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "slot_length",
                "Overall length of a slot weld, including the rounded ends.",
                unit="mm",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "count",
                "Number of equal welds that share the shear force.",
                unit="1",
                symbol="n",
                default=1.0,
                default_reason="A single weld.",
                hard_min=1.0,
            ),
            Param(
                "electrode_strength",
                "Filler metal classification strength F_EXX (for example 490 MPa for E70).",
                unit="MPa",
                symbol="F_EXX",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "design_basis",
                "LRFD: available strength φ · R_n, to compare with factored loads. ASD: R_n / Ω, to compare with "
                "service loads. No default: it must match the loads.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            Param(
                "shear_force",
                "Shear force on the welds in the plane of the contact surface, on the same basis as design_basis.",
                unit="N",
                symbol="V",
                required=False,
                hard_min=0.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("available_strength", "φ · R_n or R_n / Ω of all welds together.", "N"),
            Output("utilization", "shear_force / available_strength.", "1"),
            Output("area_per_weld", "Area of one hole or slot at the contact surface.", "mm**2", "A"),
            Output("nominal_strength", "R_n = 0.60 · F_EXX · A · n.", "N", "R_n", intermediate=True),
        ),
        formulas=(
            "plug: A = π · d² / 4;   slot: A = b · (L − b) + π · b² / 4",
            "R_n = 0.60 · F_EXX · A · n",
            "φ = 0.75 (LRFD),   Ω = 2.00 (ASD)",
        ),
        assumptions=(
            "The hole or slot is filled to the depth the specification requires, so the whole area is fused "
            "to the lower plate.",
            "All welds share the shear force equally.",
        ),
        limitations=(
            "The dimensional rules of the specification (hole diameter and slot size against plate thickness, "
            "spacing, depth of filling) are not checked here.",
            "Weld metal only: the base metal around the welds is not checked.",
            "Shear in the contact plane only; plug and slot welds must not be counted on for tension.",
            "A fillet weld run around the inside of a hole is not a plug weld: use mechanical/W-11 for it.",
        ),
        sources=(AISC_360,),
        related=("mechanical/W-11", "mechanical/W-13", "mechanical/B-12"),
        formula=_formula,
    )
)
