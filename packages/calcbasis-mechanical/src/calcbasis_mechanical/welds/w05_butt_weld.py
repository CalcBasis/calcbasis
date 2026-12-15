"""mechanical/W-05 — butt weld stress under normal force, shear and in-plane bending."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._group import EN_1993_1_8, OWN_GEOMETRY

MECHANICS_OF_MATERIALS = Source(
    title="Elementary mechanics of materials applied to a butt weld (for example Shigley's Mechanical Engineering "
    "Design, chapter on welded joints: stress in butt welds)",
    license_status="method_cited",
    note="Textbook method, restated in our own words.",
)


def _formula(v, ctx):
    t, length = v["throat_thickness"], v["weld_length"]
    normal = v["normal_force"] or 0.0
    shear = v["shear_force"] or 0.0
    moment = (v["bending_moment"] or 0.0) * 1000.0  # N·mm
    if not (normal or shear or moment):
        raise CalcError(
            "out_of_scope",
            "mechanical/W-05 does not apply to these inputs: normal_force, shear_force and bending_moment are all "
            "zero or missing. No result is returned.",
            hint="Give at least one of normal_force, shear_force, bending_moment.",
            details={"violations": ["no load given"]},
        )
    area = t * length
    membrane = normal / area
    bending = 6.0 * abs(moment) / (t * length**2)
    sigma_max, sigma_min = membrane + bending, membrane - bending
    governing = sigma_max if abs(sigma_max) >= abs(sigma_min) else sigma_min
    tau = abs(shear) / area
    equivalent = math.sqrt(governing**2 + 3.0 * tau**2)
    if v["penetration"] == "partial":
        ctx.warn(
            "partial_penetration",
            "Partial-penetration butt weld: the unwelded root acts as a notch and the throat is eccentric to the "
            "plate. Design codes treat such welds like fillet welds and restrict them under tension normal to the "
            "weld and under fatigue. The stresses here are nominal values on the stated throat only.",
        )
    out = {
        "equivalent_stress": equivalent,
        "normal_stress": governing,
        "normal_stress_max": sigma_max,
        "normal_stress_min": sigma_min,
        "shear_stress": tau,
        "weld_area": area,
        "membrane_stress": membrane,
        "bending_stress": bending,
    }
    if v["allowable_stress"] is not None:
        out["utilization"] = equivalent / v["allowable_stress"]
        if out["utilization"] > 1.0:
            ctx.warn(
                "allowable_exceeded",
                f"The equivalent stress is {out['utilization']:.2f} times the allowable stress given.",
            )
    return out


def _load(name: str, description: str, unit: str, symbol: str) -> Param:
    return Param(
        name, description + " Optional: omit if zero.", unit=unit, symbol=symbol, required=False,
        hard_min=-1.0e9, hard_max=1.0e9,
    )  # fmt: skip


register(
    Calculation(
        id="mechanical/W-05",
        name="Butt weld stress",
        version="1.0.0",
        summary=(
            "Nominal stresses in a butt (groove) weld between plates in one plane: normal stress from a force "
            "across the weld and from in-plane bending, shear stress from a force along the weld, and the "
            "von Mises equivalent stress, with the utilization against an allowable stress if one is given. "
            "For full-penetration welds the throat is the thickness of the thinner plate; for partial-penetration "
            "welds it is the penetration depth."
        ),
        keywords=(
            "butt weld",
            "groove weld",
            "full penetration",
            "partial penetration",
            "weld stress",
            "von Mises",
            "对接焊缝",
            "坡口焊",
            "全熔透",
            "焊缝强度",
        ),
        inputs=(
            Param(
                "throat_thickness",
                "Effective throat t. Full penetration: thickness of the thinner plate (reinforcement is not "
                "counted). Partial penetration: the effective penetration depth.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=150.0,
                range_reason="Throats above about 150 mm are unusual; check the unit.",
            ),
            Param(
                "weld_length",
                "Effective length of the weld L (full-size weld only; exclude start and stop craters unless "
                "run-on and run-off tabs are used).",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "penetration",
                "full: complete joint penetration. partial: the weld does not go through the full thickness. "
                "No default: it changes how the result may be used.",
                kind="choice",
                choices=("full", "partial"),
            ),
            _load("normal_force", "Force across the weld, perpendicular to its length; tension positive.", "N", "N"),
            _load("shear_force", "Force along the weld length, in the plane of the plates.", "N", "V"),
            _load(
                "bending_moment",
                "In-plane bending moment (about the axis normal to the plates), which puts one end of the weld in "
                "tension and the other in compression.",
                "N*m",
                "M",
            ),
            Param(
                "allowable_stress",
                "Allowable equivalent stress for the weld. Optional and without default: it depends on the design "
                "code, the materials, the weld quality level and the load type.",
                unit="MPa",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("equivalent_stress", "Von Mises equivalent stress at the most stressed end.", "MPa", "σ_eq"),
            Output("normal_stress", "Normal stress of largest magnitude (tension +).", "MPa", "σ"),
            Output("shear_stress", "Average shear stress along the weld.", "MPa", "τ"),
            Output("utilization", "equivalent_stress / allowable_stress (only when allowable_stress is given).", "1"),
            Output("normal_stress_max", "Normal stress at the end where bending adds tension.", "MPa"),
            Output("normal_stress_min", "Normal stress at the opposite end.", "MPa"),
            Output("weld_area", "Throat area t · L.", "mm**2", "A"),
            Output("membrane_stress", "N / A.", "MPa", intermediate=True),
            Output("bending_stress", "6 · |M| / (t · L²).", "MPa", intermediate=True),
        ),
        formulas=(
            "A = t · L",
            "σ = N / A ± 6 · |M| / (t · L²)",
            "τ = |V| / A",
            "σ_eq = √(σ² + 3 · τ²), with the σ of largest magnitude",
        ),
        assumptions=(
            "The plates lie in one plane and the weld is straight; stress is uniform through the throat.",
            "The bending stress is linear along the weld length (rectangular throat section t × L).",
            "The shear stress is taken as uniform along the weld.",
            "A sound full-penetration weld made with matching filler metal is at least as strong as the weaker "
            "plate, so for such welds this is in effect a check of the plate section at the joint.",
        ),
        limitations=(
            "Nominal stresses only: no stress concentration at the weld toe or root, no fatigue assessment.",
            "No out-of-plane bending, no misalignment or angular distortion effects.",
            "Not a code check; weld quality level, inspection class and joint efficiency factors are not applied.",
        ),
        sources=(MECHANICS_OF_MATERIALS, OWN_GEOMETRY, EN_1993_1_8),
        related=("mechanical/W-01", "mechanical/W-03", "mechanical/W-13", "mechanical/W-24"),
        formula=_formula,
    )
)
