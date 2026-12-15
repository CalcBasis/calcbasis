"""mechanical/W-18 — shear flow between the parts of a built-up beam, and the load on its welds."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

SHEAR_FLOW = Source(
    title="Shear flow in built-up beams, q = V · Q / I (standard mechanics of materials, for example Gere and "
    "Goodno, Mechanics of Materials, chapter on stresses in beams; Blodgett, Design of Welded Structures)",
    license_status="method_cited",
    note="Elementary beam theory. Restated in our own words.",
)


def _formula(v, ctx):
    lines = v["weld_lines"]
    weld, pitch = v["weld_length"], v["pitch"]
    if (weld is None) != (pitch is None):
        raise CalcError(
            "missing_input",
            "For intermittent welds give both weld_length and pitch.",
            hint="weld_length is the length of one weld segment, pitch the centre-to-centre spacing.",
            details={"missing": ["weld_length" if weld is None else "pitch"]},
        )
    if weld is not None and weld > pitch:
        raise CalcError(
            "out_of_scope",
            "mechanical/W-18 does not apply to these inputs: weld_length is larger than pitch. No result is returned.",
            hint="The pitch is measured centre to centre, so it is at least the segment length.",
        )
    flow = v["shear_force"] * v["first_moment"] / v["second_moment"]
    per_weld = flow / lines
    out = {"shear_flow": flow, "force_per_length": per_weld}
    if weld is not None:
        out["force_per_segment"] = per_weld * pitch
        per_weld = per_weld * pitch / weld
        out["force_per_length"] = per_weld
    throat = v["throat_thickness"]
    if throat is not None:
        out["throat_stress"] = per_weld / throat
    allowable = v["allowable_stress"]
    if allowable is not None:
        out["required_throat"] = per_weld / allowable
        out["required_leg_size"] = math.sqrt(2.0) * out["required_throat"]
        if throat is not None:
            out["utilization"] = out["throat_stress"] / allowable
            if out["utilization"] > 1.0:
                ctx.warn("stress_exceeded", f"The throat stress exceeds the allowable: {out['utilization']:.2f}.")
    return out


register(
    Calculation(
        id="mechanical/W-18",
        name="Shear flow in a built-up beam and load on its welds",
        version="1.0.0",
        summary=(
            "Longitudinal shear between the parts of a built-up beam (flange to web of a welded girder, a cover "
            "plate on a section) from q = V · Q / I, and the force per unit length on each of the welds that "
            "join them, for continuous or intermittent welds. With a throat thickness it gives the throat "
            "stress; with an allowable stress, the throat and leg size needed. The same force per segment "
            "applies to bolts or rivets at that pitch."
        ),
        keywords=(
            "shear flow",
            "VQ/I",
            "built-up beam",
            "plate girder",
            "flange to web weld",
            "cover plate",
            "intermittent weld",
            "stitch weld",
            "剪力流",
            "组合梁",
            "翼缘腹板焊缝",
            "断续焊缝",
        ),  # fmt: skip
        inputs=(
            Param(
                "shear_force",
                "Shear force in the beam at the section.",
                unit="N",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "first_moment",
                "First moment of area Q of the part that is joined on (for example one flange) "
                "about the neutral axis of the whole section: its area times the distance of its centroid "
                "from the neutral axis.",
                unit="mm**3",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "second_moment",
                "Second moment of area I of the whole section about its neutral axis.",
                unit="mm**4",
                symbol="I",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "weld_lines",
                "Number of welds that share the shear flow at this joint (2 for a fillet on each "
                "side of the web). No default.",
                symbol="n",
                hard_min=1.0,
                hard_max=8.0,
            ),
            Param(
                "weld_length",
                "Intermittent welds: length of one weld segment. Give it together with pitch.",
                unit="mm",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pitch",
                "Intermittent welds: centre-to-centre spacing of the segments.",
                unit="mm",
                symbol="p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "throat_thickness",
                "Throat thickness of each weld. Optional: gives the throat stress.",
                unit="mm",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_stress",
                "Allowable stress on the weld throat. Optional: gives the throat needed. No default.",
                unit="MPa",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),  # fmt: skip
        outputs=(
            Output("force_per_length", "Force per unit length on each weld, over its welded length.", "N/mm"),
            Output("shear_flow", "q, the longitudinal shear per unit length of beam at the joint.", "N/mm", "q"),
            Output("force_per_segment", "Intermittent welds: force on one segment, q · p / n.", "N"),
            Output("throat_stress", "force_per_length / throat_thickness.", "MPa"),
            Output("utilization", "throat_stress / allowable_stress.", "1"),
            Output("required_throat", "Throat thickness needed for the allowable stress.", "mm"),
            Output("required_leg_size", "Leg size of an equal-leg fillet with that throat, √2 · a.", "mm"),
        ),
        formulas=(
            "q = V · Q / I",
            "continuous welds: f = q / n;   intermittent welds: f = q · p / (n · l)",
            "τ = f / a;   a_required = f / τ_allowable",
        ),
        assumptions=(
            "Elastic beam theory; the welds at the joint share the shear flow equally.",
            "For intermittent welds the shear flow is taken as constant over one pitch.",
        ),
        limitations=(
            "Gives the longitudinal shear only; local loads applied through the flange add a transverse "
            "component that is not included.",
            "Code rules for intermittent welds (minimum length, maximum spacing) are in mechanical/W-12.",
            "Not for fatigue.",
        ),
        sources=(SHEAR_FLOW,),
        related=("mechanical/W-12", "mechanical/W-10", "mechanical/W-11", "mechanical/W-01"),
        formula=_formula,
    )
)
