#!/usr/bin/env python3
"""Three end-to-end walkthroughs, run through the same API the MCP tools call.

    uv run python examples/run_examples.py           # writes docs/examples.md
    uv run python examples/run_examples.py --check   # fails if docs/examples.md is out of date

Every number in docs/examples.md is produced by this script, so the document cannot drift from
the engine. The inputs are illustrative; they are not a design for any real joint.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import calcbasis_mechanical  # noqa: F401  (importing registers the calculations)
from calcbasis import api

OUT = Path(__file__).resolve().parent.parent / "docs" / "examples.md"


class Walkthrough:
    def __init__(self, title: str, intro: str) -> None:
        self.lines = [f"## {title}", "", intro, ""]
        self.step = 0

    def say(self, text: str) -> None:
        self.lines += [text, ""]

    def run(self, why: str, calculation_id: str, inputs: dict, show: tuple[str, ...]) -> dict[str, float]:
        """Run one calculation, record the call and the chosen results, return all result values."""
        self.step += 1
        answer = api.run_calculation(calculation_id, inputs)
        if answer["status"] != "ok":
            raise SystemExit(f"{calculation_id} failed: {answer['error']}")
        values = {name: item["value"] for name, item in answer["results"].items()}
        self.lines += [
            f"### Step {self.step}: {why}",
            "",
            f"`run_calculation` with `{calculation_id}` (version {answer['calculation']['version']}):",
            "",
            "```json",
            json.dumps(inputs, indent=2, ensure_ascii=False),
            "```",
            "",
            "| Result | Value |",
            "| --- | --- |",
        ]
        for name in show:
            item = answer["results"][name]
            unit = "" if item["unit"] in ("1", "dimensionless") else f" {item['unit']}"
            value = item["value"]
            shown = f"{value:,.0f}" if abs(value) >= 1.0e4 else f"{value:.4g}"
            self.lines.append(f"| `{name}` | {shown}{unit} |")
        self.lines.append("")
        for warning in answer["warnings"]:
            self.lines.append(f"- Warning `{warning['code']}`: {warning['message']}")
        if answer["warnings"]:
            self.lines.append("")
        return values


def bolted_joint() -> Walkthrough:
    w = Walkthrough(
        "1. A preloaded M12 bolt in a tapped aluminium housing",
        "A steel cover is held on an aluminium housing by M12 class 8.8 screws in tapped holes. Each screw is "
        "tightened with a torque wrench to 70 % of its nominal yield load and then sees an external tensile "
        "load of 8 kN. The questions: what torque, how much can the preload vary, does the screw yield, and "
        "do the housing threads strip?",
    )
    thread = w.run(
        "thread geometry",
        "mechanical/B-01",
        {"nominal_diameter": "12 mm"},
        ("pitch", "pitch_diameter", "stress_area"),
    )
    area = round(thread["stress_area"], 2)
    strength = w.run(
        "strength from the property class",
        "mechanical/B-10",
        {"property_class": "8.8", "stress_area": f"{area} mm**2"},
        ("nominal_tensile_strength", "nominal_yield_strength", "nominal_yield_load"),
    )
    target = round(0.7 * strength["nominal_yield_load"], -2)
    w.say(f"Target preload: 70 % of the nominal yield load, rounded to {target:.0f} N.")
    friction = {"bearing_outer_diameter": "16.6 mm", "hole_diameter": "13.5 mm"}
    torque = w.run(
        "tightening torque for the target preload",
        "mechanical/B-02-long",
        {
            "nominal_diameter": "12 mm",
            "thread_friction": 0.12,
            "bearing_friction": 0.12,
            **friction,
            "preload": f"{target:.0f} N",
        },
        ("torque", "thread_torque", "equivalent_nut_factor"),
    )
    wrench = round(torque["torque"])
    scatter = w.run(
        f"preload range when the wrench is set to {wrench} N·m",
        "mechanical/B-03",
        {
            "nominal_diameter": "12 mm",
            "thread_friction_min": 0.10,
            "thread_friction_max": 0.14,
            "bearing_friction_min": 0.10,
            "bearing_friction_max": 0.14,
            **friction,
            "torque": f"{wrench} N*m",
            "torque_tolerance": 0.05,
        },
        ("preload_min", "preload_nominal", "preload_max", "tightening_factor"),
    )
    highest = round(scatter["preload_max"], -1)
    w.say(
        "The yield check uses the highest preload. The share of the external load taken by the bolt "
        "(`bolt_load_fraction`) depends on the stiffness of bolt and clamped parts; 0.2 is assumed here."
    )
    loaded = w.run(
        "bolt stress under the working load",
        "mechanical/B-05",
        {
            "preload": f"{highest:.0f} N",
            "external_axial_load": "8 kN",
            "bolt_load_fraction": 0.2,
            "stress_area": f"{area} mm**2",
            "yield_strength": f"{strength['nominal_yield_strength']:.0f} MPa",
            "thread_torque": f"{torque['thread_torque']:.1f} N*m",
        },
        ("bolt_force", "tensile_stress", "yield_safety_factor", "assembly_utilization"),
    )
    w.say(
        "Thread stripping: 18 mm of engagement in the housing. Shear strengths assumed for this example: "
        "480 MPa for the screw (0.6 of its nominal tensile strength) and 180 MPa for the aluminium."
    )
    w.run(
        "thread stripping in the tapped hole",
        "mechanical/B-07",
        {
            "nominal_diameter": "12 mm",
            "engagement_length": "18 mm",
            "external_shear_strength": "480 MPa",
            "internal_shear_strength": "180 MPa",
            "axial_force": f"{loaded['bolt_force']:.0f} N",
        },
        ("strip_force", "safety_factor", "engagement_length_required"),
    )
    return w


def welded_bracket() -> Walkthrough:
    w = Walkthrough(
        "2. A bracket welded on three sides",
        "A bracket plate is fillet-welded to a column along three edges: a 150 mm vertical run and two 100 mm "
        "horizontal runs (a C shape). A 60 kN vertical load acts in the plane of the welds, 250 mm from the "
        "vertical run. The questions: what fillet size is needed for an allowable weld stress of 140 MPa, what "
        "is the stress with the size chosen, and does the plate need preheating?",
    )
    segments = [
        {"x1": "100 mm", "y1": "0 mm", "x2": "0 mm", "y2": "0 mm"},
        {"x1": "0 mm", "y1": "0 mm", "x2": "0 mm", "y2": "150 mm"},
        {"x1": "0 mm", "y1": "150 mm", "x2": "100 mm", "y2": "150 mm"},
    ]
    load = {"force_y": "-60 kN", "load_point_x": "250 mm", "load_point_y": "75 mm"}
    w.run(
        "properties of the weld group",
        "mechanical/W-02",
        {"segments": segments},
        ("total_length", "centroid_x", "centroid_y", "unit_polar_inertia"),
    )
    w.run(
        "required fillet size",
        "mechanical/W-06",
        {"segments": segments, **load, "allowable_stress": "140 MPa"},
        ("max_force_per_length", "required_throat", "required_leg_size"),
    )
    w.say("A 10 mm fillet is chosen.")
    throat = w.run(
        "throat of the chosen fillet",
        "mechanical/W-01",
        {"leg_size": "10 mm", "weld_length": "350 mm", "end_condition": "full_size_ends"},
        ("throat_thickness",),
    )
    w.run(
        "stress with the chosen size",
        "mechanical/W-03",
        {
            "segments": segments,
            "throat_thickness": f"{throat['throat_thickness']:.2f} mm",
            **load,
            "allowable_stress": "140 MPa",
        },
        ("max_stress", "utilization", "location_x", "location_y"),
    )
    w.say("Preheat for a 30 mm plate with the analysis below, 5 ml/100 g hydrogen and 1.0 kJ/mm heat input.")
    w.run(
        "carbon equivalents and preheat",
        "mechanical/W-07",
        {
            "carbon": "0.18 %",
            "manganese": "1.45 %",
            "silicon": "0.35 %",
            "chromium": "0.05 %",
            "molybdenum": "0.02 %",
            "vanadium": "0.03 %",
            "nickel": "0.05 %",
            "copper": "0.10 %",
            "plate_thickness": "30 mm",
            "hydrogen_content": "5 ml/100g",
            "heat_input": "1.0 kJ/mm",
        },
        ("ce_iiw", "cet", "pcm", "preheat_temperature"),
    )
    return w


def eurocode_lap_joint() -> Walkthrough:
    w = Walkthrough(
        "3. A lap joint to Eurocode 3, bolted and then welded",
        "A 12 mm S355 tie plate (f_u = 470 MPa) is lapped onto a gusset and carries a design force of 240 kN. "
        "First with four M20 class 8.8 bolts in single shear (two rows of two), then with two fillet welds "
        "along the sides of the plate instead. The questions: do the bolts and the plate carry the force, is "
        "the hole layout allowed, and what weld is needed?",
    )
    thread = w.run(
        "thread geometry",
        "mechanical/B-01",
        {"nominal_diameter": "20 mm"},
        ("pitch", "stress_area"),
    )
    area = round(thread["stress_area"], 1)
    w.say("Each of the four bolts takes 240 / 4 = 60 kN. The threads are assumed to lie in the shear plane.")
    w.run(
        "bolt shear resistance",
        "mechanical/B-19",
        {
            "property_class": "8.8",
            "bolt_diameter": "20 mm",
            "stress_area": f"{area} mm**2",
            "shear_plane": "threads",
            "shear_force": "60 kN",
        },
        ("shear_resistance", "tension_resistance", "shear_utilization"),
    )
    w.run(
        "hole layout and bearing on the plate",
        "mechanical/B-21",
        {
            "bolt_diameter": "20 mm",
            "hole_diameter": "22 mm",
            "plate_thickness": "12 mm",
            "end_distance": "45 mm",
            "edge_distance": "40 mm",
            "pitch": "70 mm",
            "gauge": "70 mm",
            "plate_ultimate_strength": "470 MPa",
            "bolt_ultimate_strength": "800 MPa",
            "bearing_force": "60 kN",
        },
        ("min_end_distance", "min_pitch", "bearing_resistance_end", "bearing_resistance_inner", "utilization"),
    )
    w.say(
        "The welded alternative: two side fillet welds, each 150 mm long, share the force: "
        "240 000 / (2 × 150) = 800 N/mm."
    )
    sized = w.run(
        "required weld size, simplified method",
        "mechanical/W-10",
        {"force_per_length": "800 N/mm", "ultimate_strength": "470 MPa", "correlation_factor": 0.9},
        ("design_shear_strength", "required_throat", "required_leg_size"),
    )
    w.say(f"The force needs a throat of {sized['required_throat']:.2f} mm; a 4 mm throat is chosen.")
    w.run(
        "check with the chosen throat",
        "mechanical/W-10",
        {
            "force_per_length": "800 N/mm",
            "throat_thickness": "4 mm",
            "ultimate_strength": "470 MPa",
            "correlation_factor": 0.9,
        },
        ("resistance_per_length", "utilization"),
    )
    w.run(
        "minimum size, minimum length and long-joint rule",
        "mechanical/W-12",
        {"throat_thickness": "4 mm", "weld_length": "150 mm", "joint_length": "150 mm"},
        ("minimum_length", "length_to_minimum", "long_joint_limit", "long_joint_factor"),
    )
    w.run(
        "weld metal for the two welds",
        "mechanical/W-15",
        {"joint_type": "fillet", "leg_size": "5.7 mm", "weld_length": "300 mm"},
        ("cross_section", "deposited_mass"),
    )
    return w


def render() -> str:
    head = [
        "# Worked examples",
        "",
        "<!-- Generated by examples/run_examples.py. Do not edit by hand. -->",
        "",
        "Three walkthroughs of the kind an AI agent does through the MCP tools: find the calculation, read what it "
        "needs, run it, and carry results into the next step. The inputs are illustrative and several are plain "
        "assumptions (friction, load share, shear strengths, allowable stress). They show how the calculations "
        "chain together; they are not a design for any real joint, and every calculation used is still pending "
        "engineering review.",
        "",
    ]
    return "\n".join(head + bolted_joint().lines + welded_bracket().lines + eurocode_lap_joint().lines).rstrip() + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="fail if docs/examples.md is out of date")
    args = parser.parse_args()
    text = render()
    if args.check:
        if not OUT.is_file() or OUT.read_text(encoding="utf-8") != text:
            sys.exit("docs/examples.md is out of date: run `uv run python examples/run_examples.py`.")
        print("docs/examples.md is up to date.")
        return
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
