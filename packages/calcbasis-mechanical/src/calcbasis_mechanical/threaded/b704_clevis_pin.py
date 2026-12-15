"""mechanical/B-704 — clevis pin in double shear: shear, bending and bearing."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._bolt_group import OWN_STATICS
from ._common import MACHINE_DESIGN_TEXTS

CALC_ID = "mechanical/B-704"


def _formula(v, ctx):
    force, d = v["force"], v["pin_diameter"]
    a, b = v["clevis_plate_thickness"], v["lug_thickness"]
    gap = v["gap"]
    if v["load_model"] == "distributed":
        arm = a / 2.0 + gap + b / 4.0
    else:
        arm = a / 2.0 + gap + b / 2.0
    moment = force / 2.0 * arm  # N·mm
    area = math.pi * d**2 / 4.0
    out = {
        "shear_stress": force / (2.0 * area),
        "max_shear_stress_solid": 4.0 / 3.0 * force / (2.0 * area),
        "bending_moment": moment / 1000.0,
        "bending_stress": 32.0 * moment / (math.pi * d**3),
        "lug_bearing_stress": force / (d * b),
        "clevis_bearing_stress": force / (2.0 * d * a),
        "moment_arm": arm,
    }
    pairs = (
        ("shear", out["shear_stress"]),
        ("bending", out["bending_stress"]),
        ("bearing", max(out["lug_bearing_stress"], out["clevis_bearing_stress"])),
    )
    for name, stress in pairs:
        allowable = v[f"allowable_{name}_stress"]
        if allowable is not None:
            out[f"{name}_utilization"] = stress / allowable
            if out[f"{name}_utilization"] > 1.0:
                ctx.warn(
                    f"allowable_{name}_exceeded",
                    f"The {name} stress is {out[f'{name}_utilization']:.2f} times the allowable {name} stress given.",
                )
    if arm > d:
        ctx.warn(
            "bending_governs",
            "The moment arm exceeds the pin diameter, so bending usually governs over shear. Reduce the gap or "
            "the plate thicknesses, or use a larger pin.",
        )
    return out


def _thickness(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, hard_min=0.0, hard_min_exclusive=True, hard_max=1000.0)


def _allowable(name: str, text: str) -> Param:
    return Param(
        name,
        f"{text} Optional and without default: it depends on the material and the design code.",
        unit="MPa",
        required=False,
        hard_min=0.0,
        hard_min_exclusive=True,
    )


register(
    Calculation(
        id=CALC_ID,
        name="Clevis pin: shear, bending and bearing",
        version="1.0.0",
        summary=(
            "Nominal stresses in a pin that joins a lug (eye) to a fork (clevis) with two plates: average shear "
            "stress in double shear, bending stress from the moment at mid-span, and bearing stress on the lug "
            "and on the clevis plates, with utilizations if allowable stresses are given. The bending moment "
            "uses either uniformly distributed bearing pressure or point loads at the plate mid-thicknesses."
        ),
        keywords=(
            "clevis pin",
            "pin joint",
            "pin bending",
            "double shear pin",
            "fork and eye",
            "hinge pin",
            "销轴",
            "销钉",
            "销轴弯曲",
            "双剪",
            "孔壁承压",
            "铰接",
        ),
        inputs=(
            Param(
                "force",
                "Force carried by the pin, perpendicular to its axis.",
                unit="N",
                symbol="F",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0e9,
            ),
            Param(
                "pin_diameter",
                "Pin diameter d.",
                unit="mm",
                symbol="d",
                hard_min=0.5,
                hard_max=1000.0,
            ),
            _thickness("lug_thickness", "Thickness b of the lug (the middle plate, the eye).", "b"),
            _thickness("clevis_plate_thickness", "Thickness a of each of the two clevis plates.", "a"),
            Param(
                "gap",
                "Clearance g between the lug and each clevis plate.",
                unit="mm",
                symbol="g",
                required=False,
                default=0.0,
                default_reason="The lug is taken to sit tight between the clevis plates.",
                hard_min=0.0,
                hard_max=1000.0,
            ),
            Param(
                "load_model",
                "distributed: bearing pressure uniform over each plate thickness (usual for close-fitting pins). "
                "concentrated: point loads at the mid-thickness of each plate, which gives a larger moment and "
                "suits loose fits or flexible plates. No default: it changes the moment.",
                kind="choice",
                choices=("distributed", "concentrated"),
            ),
            _allowable("allowable_shear_stress", "Allowable shear stress of the pin."),
            _allowable("allowable_bending_stress", "Allowable bending stress of the pin."),
            _allowable("allowable_bearing_stress", "Allowable bearing stress of the weaker of pin and plates."),
        ),
        outputs=(
            Output("shear_stress", "Average shear stress in the pin, F / (2 · π d² / 4).", "MPa", "τ"),
            Output(
                "max_shear_stress_solid",
                "Peak shear stress at the neutral axis of a solid round section, 4/3 of the average.",
                "MPa",
                "τ_max",
            ),
            Output("bending_moment", "Largest bending moment in the pin, at mid-span.", "N*m", "M"),
            Output("bending_stress", "Bending stress 32 · M / (π · d³).", "MPa", "σ_b"),
            Output("lug_bearing_stress", "Bearing stress on the lug, F / (d · b).", "MPa", "p_lug"),
            Output("clevis_bearing_stress", "Bearing stress on each clevis plate, F / (2 · d · a).", "MPa", "p_clevis"),
            Output("moment_arm", "Arm of the half load F/2 in the moment, M = F/2 · arm.", "mm", intermediate=True),
            Output("shear_utilization", "shear_stress / allowable_shear_stress (only when it is given).", "1"),
            Output("bending_utilization", "bending_stress / allowable_bending_stress (only when it is given).", "1"),
            Output(
                "bearing_utilization",
                "The larger bearing stress / allowable_bearing_stress (only when it is given).",
                "1",
            ),
        ),
        formulas=(
            "τ = F / (2 · π · d² / 4)",
            "M = F/2 · (a/2 + g + b/4) (distributed)  or  M = F/2 · (a/2 + g + b/2) (concentrated)",
            "σ_b = 32 · M / (π · d³)",
            "p_lug = F / (d · b) ;  p_clevis = F / (2 · d · a)",
        ),
        assumptions=(
            "The pin is a simply supported beam: the clevis plates each carry F/2 and the lug loads the middle.",
            "The lug sits centred between the two clevis plates, which have the same thickness.",
            "Shear and bending are checked separately at their own critical sections, as is usual for pins.",
        ),
        limitations=(
            "Double shear (fork and eye) only; a pin in single shear or cantilevered from one plate is not covered.",
            "Strength of the lug plate itself (net section, tear-out) is a separate check: mechanical/B-705.",
            "Static nominal stresses only: no wear, fretting or fatigue, and no design-code factors.",
        ),
        sources=(MACHINE_DESIGN_TEXTS, OWN_STATICS),
        related=("mechanical/B-705", "mechanical/B-12"),
        formula=_formula,
    )
)
