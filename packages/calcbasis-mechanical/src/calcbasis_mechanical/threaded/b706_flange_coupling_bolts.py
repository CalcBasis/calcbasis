"""mechanical/B-706 — bolts of a rigid flange coupling: torque by friction or by bolt shear."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._bolt_group import OWN_STATICS, reject
from ._common import MACHINE_DESIGN_TEXTS

CALC_ID = "mechanical/B-706"


def _formula(v, ctx):
    torque = v["torque"] * 1000.0  # N·mm
    n = v["bolt_count"]
    if n != round(n):
        raise reject(CALC_ID, "bolt_count is not a whole number", "Give the number of bolts on the bolt circle.")
    radius = v["bolt_circle_diameter"] / 2.0
    force = torque / (n * radius)
    out = {"tangential_force_per_bolt": force}

    mu = v["friction_coefficient"]
    surfaces = v["friction_interfaces"]
    if surfaces != round(surfaces):
        raise reject(CALC_ID, "friction_interfaces is not a whole number", "Give 1 for a plain flange coupling.")
    if mu is not None:
        out["clamp_force_to_slip"] = force / (mu * surfaces)
        if v["clamp_force_per_bolt"] is not None:
            capacity = mu * surfaces * v["clamp_force_per_bolt"] * n * radius / 1000.0
            out["friction_torque_capacity"] = capacity
            out["slip_safety_factor"] = capacity / v["torque"]
            if out["slip_safety_factor"] < 1.0:
                ctx.warn(
                    "coupling_slips",
                    "The friction torque is smaller than the torque: the coupling slips and the bolts go into "
                    "shear and bearing.",
                )
    elif v["clamp_force_per_bolt"] is not None:
        ctx.warn(
            "friction_coefficient_missing",
            "clamp_force_per_bolt was given without friction_coefficient, so the friction capacity is not computed.",
        )

    d = v["bolt_shank_diameter"]
    if d is not None and n >= 2 and d >= 2.0 * radius * math.sin(math.pi / n):
        raise reject(
            CALC_ID,
            "the bolts overlap: bolt_shank_diameter is not smaller than the distance between neighbouring "
            "bolt centres on the bolt circle",
            "Check bolt_shank_diameter, bolt_circle_diameter and bolt_count.",
        )
    if d is not None:
        out["bolt_shear_stress"] = force / (math.pi * d**2 / 4.0)
        if v["flange_thickness"] is not None:
            out["bearing_stress"] = force / (d * v["flange_thickness"])
        for name, key in (("shear", "bolt_shear_stress"), ("bearing", "bearing_stress")):
            allowable = v[f"allowable_{name}_stress"]
            if allowable is not None and key in out:
                out[f"{name}_utilization"] = out[key] / allowable
                if out[f"{name}_utilization"] > 1.0:
                    ctx.warn(
                        f"allowable_{name}_exceeded",
                        f"The {name} stress is {out[f'{name}_utilization']:.2f} times the allowable stress given.",
                    )
    elif v["flange_thickness"] is not None:
        ctx.warn(
            "shank_diameter_missing",
            "flange_thickness was given without bolt_shank_diameter, so no bearing stress is computed.",
        )
    if mu is None and d is None:
        raise reject(
            CALC_ID,
            "neither friction_coefficient nor bolt_shank_diameter is given",
            "Give friction_coefficient for a friction-type coupling, bolt_shank_diameter for fitted bolts in "
            "shear, or both.",
        )
    return out


def _optional(name: str, text: str, unit: str, symbol: str | None = None, **limits) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, required=False, **limits)


register(
    Calculation(
        id=CALC_ID,
        name="Flange coupling bolts: torque by friction or by bolt shear",
        version="1.1.0",
        summary=(
            "Bolts of a rigid flange coupling (or any bolted flange on a shaft) transmitting a torque. Gives the "
            "tangential force per bolt on the bolt circle and, for a friction-type coupling, the clamp force each "
            "bolt must supply to just prevent slip and the slip safety factor for a given preload; for fitted "
            "bolts that carry the torque in shear, the shear stress in the bolt shank and the bearing stress "
            "on the flange."
        ),
        keywords=(
            "flange coupling",
            "coupling bolts",
            "torque transmission",
            "bolt circle",
            "friction torque",
            "fitted bolt",
            "联轴器",
            "凸缘联轴器",
            "联轴器螺栓",
            "传递扭矩",
            "摩擦传扭",
            "铰制孔螺栓",
        ),
        inputs=(
            Param(
                "torque",
                "Torque to transmit (include any service or shock factor you need).",
                unit="N*m",
                symbol="T",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0e9,
            ),
            Param(
                "bolt_circle_diameter",
                "Diameter D_b of the circle through the bolt centres.",
                unit="mm",
                symbol="D_b",
                hard_min=1.0,
                hard_max=1.0e4,
            ),
            Param("bolt_count", "Number of bolts n on the bolt circle.", symbol="n", hard_min=1.0, hard_max=200.0),
            _optional(
                "friction_coefficient",
                "Coefficient of friction μ between the flange faces, for a friction-type coupling. Optional and "
                "without default: it depends on the surfaces.",
                "1",
                "μ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "friction_interfaces",
                "Number of friction faces that transmit the torque.",
                symbol="m",
                required=False,
                default=1.0,
                default_reason="A flange coupling has one joint face between its two halves.",
                hard_min=1.0,
                hard_max=10.0,
            ),
            _optional(
                "clamp_force_per_bolt",
                "Lowest clamp force (preload remaining in service) of one bolt, to get the slip safety factor.",
                "N",
                "F_K",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _optional(
                "bolt_shank_diameter",
                "Shank diameter d of fitted (reamed-hole) bolts that carry the torque in shear.",
                "mm",
                "d",
                hard_min=0.5,
                hard_max=500.0,
            ),
            _optional(
                "flange_thickness",
                "Thickness t of the thinner flange in contact with the bolt shank, for the bearing stress.",
                "mm",
                "t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _optional(
                "allowable_shear_stress",
                "Allowable shear stress of the bolt. Optional and without default.",
                "MPa",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _optional(
                "allowable_bearing_stress",
                "Allowable bearing stress of the weaker of bolt and flange. Optional and without default.",
                "MPa",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("tangential_force_per_bolt", "Force on one bolt along the bolt circle, 2T / (n · D_b).", "N", "F_t"),
            Output(
                "clamp_force_to_slip",
                "Clamp force per bolt at which friction just carries the torque (no safety margin).",
                "N",
                "F_K,slip",
            ),
            Output(
                "friction_torque_capacity", "Torque the friction can carry with the given clamp force.", "N*m", "T_R"
            ),
            Output("slip_safety_factor", "friction_torque_capacity / torque.", "1", "S_slip"),
            Output("bolt_shear_stress", "Shear stress in a fitted bolt shank, F_t / (π d² / 4).", "MPa", "τ"),
            Output("bearing_stress", "Bearing stress of a fitted bolt on the flange, F_t / (d · t).", "MPa", "σ_br"),
            Output("shear_utilization", "bolt_shear_stress / allowable_shear_stress.", "1"),
            Output("bearing_utilization", "bearing_stress / allowable_bearing_stress.", "1"),
        ),
        formulas=(
            "F_t = 2 · T / (n · D_b)",
            "F_K,slip = F_t / (μ · m) ;  T_R = μ · m · n · F_K · D_b / 2 ;  S_slip = T_R / T",
            "τ = F_t / (π · d² / 4) ;  σ_br = F_t / (d · t)",
        ),
        assumptions=(
            "All bolts lie on one circle and share the torque equally.",
            "The friction force of each bolt acts at the bolt circle radius. Friction actually spreads over the "
            "clamped annulus around each bolt; for bolts that are small compared with the bolt circle the "
            "difference is negligible.",
            "Friction and bolt shear are alternative ways of carrying the torque; the calculation does not add them.",
        ),
        limitations=(
            "Torque only: bending moment and axial force on the coupling (for example from misalignment) are not "
            "included.",
            "Bolt tension from tightening is not checked here; use mechanical/B-02-short and B-05.",
            "No fatigue or code check.",
        ),
        sources=(MACHINE_DESIGN_TEXTS, OWN_STATICS),
        related=("mechanical/B-12", "mechanical/B-701", "mechanical/B-02-short", "mechanical/B-05"),
        formula=_formula,
    )
)
