"""mechanical/W-17 — circular fillet weld around a round bar or tube, treated as a line."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

WELD_AS_LINE = Source(
    title="Weld treated as a line: section properties of a circular weld (standard machine-design theory, for "
    "example Blodgett, Design of Welded Structures, section 7.4; Shigley's Mechanical Engineering Design, "
    "chapter on welding)",
    license_status="method_cited",
    note="Closed-form line properties of a circle and superposition of the force components. Restated in our "
    "own words.",
)


def _formula(v, ctx):
    d = v["weld_diameter"]
    axial, shear = v["axial_force"], v["shear_force"]
    bending, torsion = v["bending_moment"], v["torsion"]
    if axial == 0.0 and shear == 0.0 and bending == 0.0 and torsion == 0.0:
        raise CalcError(
            "missing_input",
            "Give at least one of axial_force, shear_force, bending_moment and torsion.",
            hint="All four default to zero.",
            details={"missing": ["axial_force, shear_force, bending_moment or torsion"]},
        )
    length = math.pi * d
    f_axial = axial / length
    f_shear = shear / length
    f_bending = bending / (math.pi * d * d / 4.0)
    f_torsion = torsion / (math.pi * d * d / 2.0)
    # Normal to the joint: axial and bending add at the point of largest bending. In the joint plane the
    # shear acts in one direction and the torsion along the tangent, and somewhere on the circle the two are
    # parallel. Their directions relative to the bending are not known here, so both sums are taken together.
    resultant = math.hypot(f_axial + f_bending, f_shear + f_torsion)
    out = {
        "force_per_length": resultant,
        "axial_force_per_length": f_axial,
        "bending_force_per_length": f_bending,
        "shear_force_per_length": f_shear,
        "torsion_force_per_length": f_torsion,
        "weld_length": length,
    }
    throat = v["throat_thickness"]
    if throat is not None:
        out["throat_stress"] = resultant / throat
    allowable = v["allowable_stress"]
    if allowable is not None:
        out["required_throat"] = resultant / allowable
        out["required_leg_size"] = math.sqrt(2.0) * out["required_throat"]
        if throat is not None:
            out["utilization"] = out["throat_stress"] / allowable
            if out["utilization"] > 1.0:
                ctx.warn("stress_exceeded", f"The throat stress exceeds the allowable: {out['utilization']:.2f}.")
    return out


_FORCE = dict(unit="N", default=0.0, default_reason="No such load.", hard_min=0.0)
_MOMENT = dict(unit="N*mm", default=0.0, default_reason="No such load.", hard_min=0.0)

register(
    Calculation(
        id="mechanical/W-17",
        name="Circular fillet weld on a round bar or tube",
        version="1.1.0",
        summary=(
            "Largest force per unit length in a fillet weld that runs all round a shaft, pin, tube or boss, under "
            "any mix of axial force, transverse shear, bending and torsion, by the weld-as-line method with the "
            "closed-form properties of a circle. With a throat thickness it gives the throat stress; with an "
            "allowable stress it gives the throat and leg size needed. Elastic method for machine design; the "
            "allowable stress is the user's choice."
        ),
        keywords=(
            "circular weld",
            "weld around shaft",
            "round tube weld",
            "all-round fillet weld",
            "weld as a line",
            "torsion",
            "bending",
            "圆形焊缝",
            "环形角焊缝",
            "轴",
            "管",
        ),  # fmt: skip
        inputs=(
            Param(
                "weld_diameter",
                "Diameter of the weld line: the outside diameter of the bar or tube.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("axial_force", "Force along the axis of the bar.", symbol="F", **_FORCE),
            Param("shear_force", "Force across the axis of the bar.", symbol="V", **_FORCE),
            Param("bending_moment", "Bending moment at the weld.", symbol="M", **_MOMENT),
            Param("torsion", "Torque about the axis of the bar.", symbol="T", **_MOMENT),
            Param(
                "throat_thickness",
                "Throat thickness of the weld. Optional: gives the throat stress.",
                unit="mm",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_stress",
                "Allowable stress on the weld throat. Optional: gives the throat needed. "
                "No default: it depends on the filler metal, the code and the kind of loading.",
                unit="MPa",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),  # fmt: skip
        outputs=(
            Output("force_per_length", "Largest resultant force per unit length of weld.", "N/mm", "f"),
            Output("throat_stress", "force_per_length / throat_thickness.", "MPa"),
            Output("utilization", "throat_stress / allowable_stress.", "1"),
            Output("required_throat", "Throat thickness needed for the allowable stress.", "mm"),
            Output("required_leg_size", "Leg size of an equal-leg fillet with that throat, √2 · a.", "mm"),
            Output("axial_force_per_length", "F / (π · d).", "N/mm", intermediate=True),
            Output("bending_force_per_length", "4 · M / (π · d²).", "N/mm", intermediate=True),
            Output("shear_force_per_length", "V / (π · d).", "N/mm", intermediate=True),
            Output("torsion_force_per_length", "2 · T / (π · d²).", "N/mm", intermediate=True),
            Output("weld_length", "π · d.", "mm", intermediate=True),
        ),
        formulas=(
            "f_F = F / (π · d);   f_V = V / (π · d)",
            "f_M = M / Z_w = 4 · M / (π · d²);   f_T = T · (d / 2) / J_w = 2 · T / (π · d²)",
            "f = √((f_F + f_M)² + (f_V + f_T)²)",
            "τ = f / a;   a_required = f / τ_allowable",
        ),
        assumptions=(
            "The weld is a thin line on a circle of diameter d, and the transverse shear is spread evenly over "
            "the weld length.",
            "Axial force and bending add at the most loaded point, whatever the sign of the axial force.",
            "Shear and torsion both act in the joint plane and are parallel at one point of the circle, so they "
            "are added. The directions of the shear force and of the bending are not inputs, so the largest "
            "normal and the largest in-plane component are combined as if they met at one point. This is exact "
            "for shear with torsion alone and for bending with axial force alone, and on the safe side (by a "
            "few percent in typical shaft loadings) when all four act.",
        ),
        limitations=(
            "Elastic weld-as-line method; not a code check. For Eurocode 3 or AISC use the force per unit length "
            "in mechanical/W-10 or W-11.",
            "Not for fatigue (hosted mechanical/W-08, W-09, W-31).",
            "Welds that do not run all round, and welds on both sides of a plate, are not covered.",
        ),
        sources=(WELD_AS_LINE,),
        related=("mechanical/W-03", "mechanical/W-06", "mechanical/W-01"),
        formula=_formula,
    )
)
