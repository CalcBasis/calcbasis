"""mechanical/B-05 — bolt stress under working load and yield safety factor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, Param, register

from ._common import MACHINE_DESIGN_TEXTS, NASA_RP_1228, VDI_2230


def _formula(v, ctx):
    preload = v["preload"]
    external = v["external_axial_load"]
    phi = v["bolt_load_fraction"]
    area = v["stress_area"]
    yield_strength = v["yield_strength"]

    separated = external > 0.0 and preload - (1.0 - phi) * external <= 0.0
    if separated:
        bolt_force = external
        ctx.warn(
            "joint_separated",
            "The external load exceeds what the preload can hold: the clamped parts separate and the bolt "
            "carries the whole external load. A separated joint is normally unacceptable; increase the preload "
            "or reduce the load.",
        )
    else:
        bolt_force = preload + phi * external

    stress = bolt_force / area
    out = {
        "bolt_force": bolt_force,
        "tensile_stress": stress,
        "yield_safety_factor": yield_strength / stress,
    }
    if stress > yield_strength:
        ctx.warn(
            "yield_exceeded",
            f"Tensile stress {stress:.0f} MPa exceeds the yield strength {yield_strength:.0f} MPa "
            "(safety factor below 1).",
        )

    if not separated and phi * external > 0.0:
        out["external_load_safety_factor"] = (yield_strength * area - preload) / (phi * external)

    thread_torque = v["thread_torque"]
    if thread_torque is not None:
        stress_diameter = math.sqrt(4.0 * area / math.pi)
        polar_modulus = math.pi * stress_diameter**3 / 16.0
        shear = thread_torque * 1000.0 / polar_modulus
        assembly_tension = preload / area
        equivalent = math.sqrt(assembly_tension**2 + 3.0 * shear**2)
        out["assembly_torsional_stress"] = shear
        out["assembly_equivalent_stress"] = equivalent
        out["assembly_utilization"] = equivalent / yield_strength
        if equivalent > yield_strength:
            ctx.warn(
                "assembly_yield_exceeded",
                f"As-tightened equivalent stress {equivalent:.0f} MPa exceeds the yield strength "
                f"{yield_strength:.0f} MPa: the bolt yields during tightening.",
            )
    else:
        ctx.warn(
            "torsion_not_included",
            "No thread_torque was given, so the torsional stress from tightening is not included. "
            "Get thread_torque from mechanical/B-02-long to check the as-tightened equivalent stress.",
        )
    return out


register(
    Calculation(
        id="mechanical/B-05",
        name="Bolt stress under working load and yield safety factor",
        version="1.0.0",
        summary=(
            "Static check of one preloaded bolt under an external tensile load along its axis: bolt force "
            "(preload plus the share of the external load taken by the bolt), tensile stress on the stress "
            "area and safety factor against yield. Optionally adds the as-tightened equivalent (von Mises) "
            "stress from thread torque. Not a fatigue, shear or bending check."
        ),
        keywords=(
            "bolt stress",
            "yield",
            "safety factor",
            "preload",
            "axial load",
            "working load",
            "von Mises",
            "tensile stress",
            "bolt",
            "螺栓应力",
            "屈服",
            "安全系数",
            "工作载荷",
        ),  # fmt: skip
        inputs=(
            Param(
                "preload",
                "Bolt preload F_i in the assembled joint (after any expected loss).",
                unit="N",
                symbol="F_i",
                hard_min=0.0,
            ),
            Param(
                "external_axial_load",
                "External tensile load on this bolt along its axis, F_ext. Use 0 N for the preload-only state.",
                unit="N",
                symbol="F_ext",
                hard_min=0.0,
                range_reason="Only tensile (joint-opening) loads are covered; compressive loads need a different check.",
            ),
            Param(
                "bolt_load_fraction",
                "Fraction Φ of the external load that is added to the bolt force (load factor, joint stiffness "
                "constant C). It follows from bolt and clamped-part stiffness. No default: stiff clamped steel "
                "parts typically give small values; using 1.0 is a conservative upper bound for the bolt stress.",
                symbol="Φ",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "stress_area",
                "Tensile stress area of the thread As (from mechanical/B-01).",
                unit="mm**2",
                symbol="As",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength",
                "Yield strength (0.2 % proof stress) of the bolt material Rp0.2. For ISO property classes the "
                "nominal value follows from the designation: first number × 100 MPa × second number / 10 "
                "(class 8.8 → 800 × 0.8 = 640 MPa).",
                unit="MPa",
                symbol="Rp0.2",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=100.0,
                soft_max=2000.0,
                range_reason="Bolt materials normally have a yield strength between 100 and 2000 MPa; check the unit.",
            ),
            Param(
                "thread_torque",
                "Optional. Torque carried by the thread during tightening M_th (output of mechanical/B-02-long). "
                "When given, the as-tightened equivalent stress is also checked.",
                unit="N*m",
                symbol="M_th",
                required=False,
                hard_min=0.0,
            ),
        ),
        checks=(
            Check(
                "no_load",
                "hard",
                "preload and external_axial_load are both zero, so there is no stress to evaluate",
                lambda v: v["preload"] + v["external_axial_load"] > 0.0,
                hint="Give the preload, the external load, or both.",
            ),
        ),
        outputs=(
            Output("yield_safety_factor", "Safety factor against yield under working load, Rp0.2 / σ.", "1", "S_F"),
            Output("tensile_stress", "Tensile stress on the stress area under working load.", "MPa", "σ"),
            Output("bolt_force", "Total bolt force under working load.", "N", "F_b"),
            Output(
                "external_load_safety_factor",
                "Factor by which the external load could grow before the bolt yields (preload unchanged). "
                "Only returned when the bolt takes part of an external load.",
                "1",
                "n_L",
            ),
            Output(
                "assembly_equivalent_stress",
                "As-tightened von Mises stress from preload and thread torque (returned when thread_torque is given).",
                "MPa",
                "σ_red,M",
            ),
            Output(
                "assembly_utilization",
                "As-tightened equivalent stress divided by the yield strength.",
                "1",
                "ν",
            ),
            Output(
                "assembly_torsional_stress",
                "Torsional shear stress in the thread cross-section during tightening.",
                "MPa",
                "τ",
                intermediate=True,
            ),
        ),
        formulas=(
            "F_b = F_i + Φ · F_ext        (joint closed: F_i − (1 − Φ) · F_ext > 0)",
            "F_b = F_ext                  (joint separated)",
            "σ = F_b / As",
            "S_F = Rp0.2 / σ",
            "n_L = (Rp0.2 · As − F_i) / (Φ · F_ext)",
            "τ = M_th / W_p,  W_p = π · ds³ / 16,  ds = √(4 · As / π)",
            "σ_red,M = √[ (F_i / As)² + 3 · τ² ]",
        ),
        assumptions=(
            "Static load, pure tension along the bolt axis; no bending, shear or prying.",
            "Linear-elastic joint with a constant load fraction Φ while the joint is closed.",
            "The working-load safety factor uses tensile stress only; residual torsion after tightening is neglected.",
            "The as-tightened check uses the preload and thread torque present during tightening (no external load).",
        ),
        limitations=(
            "Not a fatigue check and not a thread-stripping check.",
            "Does not calculate Φ; it must come from a joint stiffness calculation or a conservative assumption.",
            "Temperature effects, embedding loss and relaxation must already be included in the preload.",
            "The torsional stress uses the elastic section modulus π·ds³/16, which is the cautious choice. "
            "mechanical/B-16 follows the systematic bolted-joint method and uses the fully plastic modulus "
            "π·ds³/12, so for the same bolt it reports a lower equivalent stress during tightening.",
        ),
        sources=(MACHINE_DESIGN_TEXTS, NASA_RP_1228, VDI_2230),
        related=("mechanical/B-01", "mechanical/B-02-long"),
        formula=_formula,
    )
)
