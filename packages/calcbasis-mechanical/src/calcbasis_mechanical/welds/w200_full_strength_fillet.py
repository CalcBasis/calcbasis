"""mechanical/W-200 — double fillet weld of a T-joint as strong as the attached plate."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._group import OWN_GEOMETRY

CALC_ID = "mechanical/W-200"

MATCHING = Source(
    title="Full-strength fillet welds (welds designed to develop the strength of the connected plate), as treated "
    "in O. W. Blodgett, Design of Welded Structures, and machine-design texts on welded joints",
    license_status="method_cited",
    note="Equilibrium of a plate strip and its two welds, restated in our own words.",
)


def _formula(v, ctx):
    t = v["plate_thickness"]
    sigma_p, tau_w = v["plate_allowable_stress"], v["weld_allowable_stress"]
    throat = t * sigma_p / (2.0 * tau_w)
    leg = throat * math.sqrt(2.0)
    out = {
        "required_throat": throat,
        "required_leg": leg,
        "leg_to_thickness_ratio": leg / t,
        "plate_capacity_per_length": sigma_p * t,
    }
    actual = v["leg_size"]
    if actual is not None:
        weld_capacity = 2.0 * actual / math.sqrt(2.0) * tau_w
        out["weld_capacity_per_length"] = weld_capacity
        out["strength_ratio"] = weld_capacity / (sigma_p * t)
        if out["strength_ratio"] < 1.0:
            ctx.warn(
                "weld_weaker_than_plate",
                f"The welds develop only {out['strength_ratio']:.2f} of the plate strength; the joint fails in "
                "the welds first.",
            )
    if leg > t * (1.0 + 1.0e-9):
        ctx.warn(
            "consider_groove_weld",
            "The fillet legs needed exceed the plate thickness. A full- or partial-penetration groove weld "
            "(with fillets) is usually cheaper than fillets this large.",
        )
    return out


def _stress(name: str, text: str) -> Param:
    return Param(name, text, unit="MPa", hard_min=0.0, hard_min_exclusive=True, hard_max=5000.0)


register(
    Calculation(
        id=CALC_ID,
        name="Full-strength double fillet weld of a T-joint",
        version="1.0.0",
        summary=(
            "Fillet weld size at which two equal fillet welds, one on each side of a plate welded square to "
            "another, carry as much as the plate itself when the plate is pulled along its plane (away from "
            "the base). Equates the plate force per unit length, σ_p · t, with the two throats at the weld "
            "allowable stress, 2 · a · τ_w. Also gives the strength ratio for a chosen leg size."
        ),
        keywords=(
            "full strength fillet weld",
            "T-joint fillet size",
            "double fillet weld",
            "weld equal strength",
            "matching weld size",
            "等强焊缝",
            "T 形接头",
            "双面角焊缝",
            "焊脚尺寸",
        ),
        inputs=(
            Param(
                "plate_thickness",
                "Thickness t of the plate that is welded on (the stem of the T).",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=500.0,
            ),
            _stress(
                "plate_allowable_stress",
                "Allowable (or design) tensile stress of the plate σ_p. No default: it depends on the material "
                "and code.",
            ),
            _stress(
                "weld_allowable_stress",
                "Allowable (or design) stress on the fillet weld throat τ_w, on the same basis as the plate "
                "stress. No default.",
            ),
            Param(
                "leg_size",
                "Chosen leg size of each fillet, to get the strength ratio. Optional.",
                unit="mm",
                symbol="z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=500.0,
            ),
        ),
        outputs=(
            Output("required_throat", "Throat of each fillet for equal strength.", "mm", "a_req"),
            Output("required_leg", "Equal leg of each fillet for equal strength, a · √2.", "mm", "z_req"),
            Output("leg_to_thickness_ratio", "z_req / t.", "1"),
            Output("plate_capacity_per_length", "σ_p · t.", "N/mm", intermediate=True),
            Output("weld_capacity_per_length", "2 · (z / √2) · τ_w for the chosen leg.", "N/mm"),
            Output("strength_ratio", "Weld capacity / plate capacity for the chosen leg.", "1"),
        ),
        formulas=(
            "a_req = σ_p · t / (2 · τ_w)",
            "z_req = √2 · a_req",
            "q_w = 2 · (z / √2) · τ_w ;  ratio = q_w / (σ_p · t)",
        ),
        assumptions=(
            "Two equal-leg fillets at 90°, one on each side, over the full length of the plate.",
            "The plate is loaded in tension along its own plane; the weld throat stress is taken as the force "
            "divided by the throat area, whatever its direction, as most machine-design allowable stress rules do.",
            "No penetration beyond the root is counted.",
        ),
        limitations=(
            "Codes that allow a higher strength for transversely loaded fillets (AISC 360, EN 1993-1-8 directional "
            "method) give smaller required welds; use mechanical/W-04, W-10 or W-11 for those checks.",
            "Bending of the plate about the weld line, and the base plate's own through-thickness strength "
            "(lamellar tearing), are not checked.",
        ),
        sources=(MATCHING, OWN_GEOMETRY),
        related=("mechanical/W-01", "mechanical/W-05", "mechanical/W-06", "mechanical/W-11"),
        formula=_formula,
    )
)
