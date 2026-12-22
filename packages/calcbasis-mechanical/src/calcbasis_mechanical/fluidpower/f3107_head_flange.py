"""mechanical/F-3107 — bolted head flange of a cylinder."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, Param, Source, register

from ._common import pressure
from ._oil import positive

CALC_ID = "mechanical/F-3107"

HEAD_FLANGE = Source(
    title="CalcBasis derivation: flange bent like a strip between the bolts and the barrel",
    license_status="own_derivation",
    note="All bolt forces act at the bolt circle and bend the flange about the outside of the barrel; the stiffness of the "
    "ring is left out, which is on the safe side.",
)


def _formula(v, ctx):
    count = v["bolt_count"]
    force = v["pressure"] / 10.0 * math.pi * v["seal_diameter"] ** 2 / 4.0  # N
    share = force / count
    preload = v["preload"] * 1000.0
    bolt = preload + share
    arm = (v["bolt_circle"] - v["barrel_diameter"]) / 2.0
    moment = count * bolt * arm  # N·mm
    modulus = math.pi * v["barrel_diameter"] * v["flange_thickness"] ** 2 / 6.0
    bending = moment / modulus
    out = {
        "pressure_force": force / 1000.0,
        "working_load": share / 1000.0,
        "largest_bolt_force": bolt / 1000.0,
        "bolt_stress": bolt / v["bolt_stress_area"],
        "flange_stress": bending,
        "bolt_spacing": v["bolt_circle"] * math.sin(math.pi / count),
        "clamping_ratio": preload / share,
    }
    if preload < share * (1.0 - 1e-9):
        ctx.warn(
            "joint_opens", "The preload is smaller than the share of the pressure force: the head lifts off its seat."
        )
    if v["allowable_stress"] is not None:
        out["needed_thickness"] = v["flange_thickness"] * math.sqrt(bending / v["allowable_stress"])
        if bending > v["allowable_stress"] * (1.0 + 1e-9):
            ctx.warn("flange_too_thin", "The bending stress is above the allowable stress of the flange.")
    if v["bolt_yield"] is not None:
        out["bolt_safety"] = v["bolt_yield"] * v["bolt_stress_area"] / bolt
        if out["bolt_safety"] < 1.0 - 1e-9:
            ctx.warn("bolts_yield", "The largest bolt force is above the yield strength of the bolts.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cylinder head flange: thickness and bolt load",
        version="1.0.0",
        summary=(
            "Bending stress and needed thickness of the flange that holds the head of a hydraulic cylinder with a "
            "ring of bolts, the force and stress in each bolt from preload and pressure, and whether the head "
            "stays on its seat."
        ),
        keywords=(
            "cylinder head flange thickness",
            "hydraulic cylinder head bolts",
            "bolted cylinder cover",
            "flange thickness of a hydraulic cylinder",
            "head bolts load pressure",
            "缸盖法兰厚度",
            "缸盖螺栓载荷",
            "液压缸端盖螺栓",
            "缸筒法兰",
            "缸盖连接螺栓",
        ),
        inputs=(
            pressure(
                "pressure",
                "Pressure in the cylinder; take the test pressure for the strength.",
                "p",
                hard_min_exclusive=True,
            ),
            positive("seal_diameter", "Diameter on which the head is sealed.", "mm", "D_s"),
            positive("barrel_diameter", "Outside diameter of the barrel at the flange.", "mm", "D_a"),
            positive("bolt_circle", "Diameter of the bolt circle.", "mm", "D_L"),
            positive("flange_thickness", "Thickness of the flange.", "mm", "h"),
            Param("bolt_count", "Number of bolts.", symbol="z", hard_min=3.0, whole=True),
            positive("bolt_stress_area", "Stress area of one bolt, for example 84.3 mm² for M12.", "mm**2", "A_S"),
            Param("preload", "Preload of one bolt.", unit="kN", symbol="F_V", hard_min=0.0),
            positive("allowable_stress", "Allowable bending stress of the flange.", "MPa", "σ_all", required=False),
            positive("bolt_yield", "Yield strength of the bolts.", "MPa", "R_e", required=False),
        ),
        checks=(
            Check(
                "bolts_outside_barrel",
                "hard",
                "The bolt circle must be larger than the barrel.",
                lambda v: v["bolt_circle"] > v["barrel_diameter"],
                hint="Check that the diameters were not swapped.",
            ),
            Check(
                "seal_inside_barrel",
                "hard",
                "The seal must lie inside the outer diameter of the barrel.",
                lambda v: v["seal_diameter"] < v["barrel_diameter"],
                hint="Check that the diameters were not swapped.",
            ),
        ),
        outputs=(
            Output("pressure_force", "Force of the pressure on the head.", "kN", "F_p"),
            Output("working_load", "Share of one bolt in the pressure force.", "kN", "F_A"),
            Output("largest_bolt_force", "Largest force in a bolt: preload and its share together.", "kN", "F_B"),
            Output("bolt_stress", "Tensile stress in the bolt at that force.", "MPa", "σ_B"),
            Output("flange_stress", "Bending stress of the flange at the barrel.", "MPa", "σ_F"),
            Output("bolt_spacing", "Distance from bolt to bolt.", "mm", "t_B"),
            Output(
                "clamping_ratio", "Preload over the share of the pressure force; the head opens below 1.", "1", "k_V"
            ),
            Output("needed_thickness", "Flange thickness for the allowable stress.", "mm", "h_w"),
            Output("bolt_safety", "Yield strength over the tensile stress of the bolt.", "1", "S_B"),
        ),
        formulas=(
            "F_p = p·π·D_s²/4, F_A = F_p/z",
            "F_B = F_V + F_A, σ_B = F_B/A_S",
            "M = z·F_B·(D_L − D_a)/2",
            "σ_F = 6·M/(π·D_a·h²)",
            "h_w = h·√(σ_F/σ_all)",
            "t_B = D_L·sin(π/z), k_V = F_V/F_A, S_B = R_e/σ_B",
        ),
        assumptions=(
            ("The flange and the head touch at the barrel only, inside the bolt circle, so the bolts bend the flange."),
            ("The bolt takes its full share of the pressure force on top of the preload; in a stiff joint it is less."),
        ),
        limitations=(
            ("The weld or the thread between flange and barrel is not checked."),
            ("Fatigue of the bolts needs the true load share: see mechanical/B-02-long for a joint calculation."),
            ("A flat cover of its own is in mechanical/V-2302."),
        ),
        sources=(HEAD_FLANGE,),
        related=(
            "mechanical/F-3108",
            "mechanical/F-3109",
            "mechanical/F-3111",
            "mechanical/F-3102",
            "mechanical/V-2302",
        ),
        formula=_formula,
    )
)
