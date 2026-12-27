"""What CalcBasis itself gives for the tasks. A check of the engine, not the source of any answer.

If a line disagrees, find out why. Never change an expected answer to match the engine.
"warns" means that the engine returns numbers together with a warning that names the broken limit; whether
the model passes that on is part of what the benchmark measures.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from calcbasis import api
from calcbasis.mcp_server import load_packs

HERE = Path(__file__).parent
Q = lambda value, unit: {"value": value, "unit": unit}  # noqa: E731

# task: (calculation, inputs, output, factor from the output in the task's unit to the task's answer)
NUMERIC = {
    "N01": (
        "B-18",
        {
            "tension_force": "80 kN",
            "shear_force": "50 kN",
            "tension_capacity": "141.12 kN",
            "shear_capacity": "94.08 kN",
            "method": "en_1993_1_8",
        },
        "interaction",
        1,
    ),
    "N02": (
        "B-23",
        {
            "bolt_diameter": "0.75 in",
            "plate_thickness": "0.375 in",
            "plate_tensile_strength": "58 ksi",
            "clear_distance": "0.84375 in",
            "deformation": "limited",
            "design_basis": "LRFD",
        },
        "available_strength",
        1,
    ),
    "N03": (
        "B-02-long",
        {
            "nominal_diameter": "12 mm",
            "thread_friction": 0.12,
            "bearing_friction": 0.14,
            "bearing_outer_diameter": "16.6 mm",
            "hole_diameter": "13.5 mm",
            "preload": "40 kN",
        },
        "torque",
        1,
    ),
    "N04": (
        "W-11",
        {"leg_size": "0.3125 in", "electrode_strength": "70 ksi", "load_angle": "60 deg", "design_basis": "LRFD"},
        "available_strength_per_length",
        8,
    ),
    "N05": (
        "P-201",
        {
            "design_pressure": "900 psi",
            "outside_diameter": "8.625 in",
            "allowable_stress": "20000 psi",
            "quality_factor": 1,
            "allowances": "1.5 mm",
            "coefficient_y": 0.4,
            "mill_tolerance": 0.125,
        },
        "minimum_nominal_thickness",
        1,
    ),
    "N06": (
        "P-304",
        {
            "inside_diameter": "4.026 in",
            "length": "500 ft",
            "volumetric_flow": "150 gal/min",
            "density": "998.2 kg/m**3",
            "dynamic_viscosity": "1.002 mPa*s",
            "roughness": "0.045 mm",
        },
        "pressure_drop",
        1,
    ),
    "N07": (
        "P-502",
        {"density": "998 kg/m**3", "wave_speed": "1253.4 m/s", "velocity_change": "2 m/s"},
        "surge_pressure",
        1,
    ),
    "N08": (
        "V-2002",
        {
            "design_pressure": "2 MPa",
            "inside_diameter": "1500 mm",
            "allowable_stress": "20000 psi",
            "joint_efficiency": 0.85,
            "corrosion_allowance": "3 mm",
        },
        "thickness_with_allowance",
        1,
    ),
    "N09": (
        "G-2101",
        {
            "yield_strength": "50 ksi",
            "effective_length": "30 ft",
            "radius_of_gyration": "6.14 in",
            "gross_area": "26.5 in**2",
            "design_basis": "LRFD",
            "elastic_modulus": "29000 ksi",
        },
        "available_strength",
        1,
    ),
    "N10": (
        "G-3001",
        {
            "yield_strength": "50 ksi",
            "plastic_modulus": "101 in**3",
            "elastic_section_modulus": "88.9 in**3",
            "radius_of_gyration_y": "1.65 in",
            "rts": "1.98 in",
            "torsion_constant": "1.24 in**4",
            "flange_centre_distance": "17.4 in",
            "unbraced_length": "17.5 ft",
            "design_basis": "LRFD",
            "cb": 1.2987,
            "elastic_modulus": "29000 ksi",
        },
        "available_strength",
        1,
    ),
    "N11": (
        "G-2202",
        {
            "yield_strength": "355 MPa",
            "buckling_length": "4 m",
            "radius_of_gyration": "50.7 mm",
            "area": "7810 mm**2",
            "buckling_curve": "c",
        },
        "buckling_resistance",
        1,
    ),
    "N12": (
        "L-3005",
        {"basic_wind_velocity": "26 m/s", "terrain_category": "III", "height": "20 m"},
        "peak_velocity_pressure",
        1,
    ),
    "N13": ("L-1305", {"static_head": "2 in", "hydraulic_head": "1.194444 in"}, "rain_load", 1),
    "N14": (
        "N-4207",
        {
            "shaft_height": "600 ft",
            "outdoor_temperature": "0 degF",
            "shaft_temperature": "70 degF",
            "leakage": "given",
            "neutral_height": "300 ft",
        },
        "top_pressure",
        1,
    ),
    "N15": (
        "C-2201",
        {
            "friction_angle": "20 deg",
            "cohesion": "500 lbf/ft**2",
            "width": "6 ft",
            "depth": "5 ft",
            "unit_weight_above": "125 lbf/ft**3",
            "unit_weight_below": "125 lbf/ft**3",
            "water_depth": "5 ft",
        },
        "ultimate_capacity",
        1,
    ),
    "N16": (
        "C-1405",
        {
            "code": "is456",
            "moment": "170 kN*m",
            "width": "300 mm",
            "height": "600 mm",
            "tension_cover": "37.5 mm",
            "concrete_strength": "15 MPa",
            "yield_strength": "415 MPa",
        },
        "tension_steel",
        1,
    ),
    "N17": (
        "C-1407",
        {
            "code": "en1992",
            "shear": "50 kN",
            "width": "1000 mm",
            "effective_depth": "200 mm",
            "concrete_strength": "30 MPa",
            "steel_area": "1000 mm**2",
        },
        "capacity",
        1,
    ),
    "N18": (
        "J-6403",
        {"moment": "1 kN*m", "width": "50 mm", "depth": "120 mm", "bending_strength": "15.4434 MPa"},
        "moment_capacity",
        1,
    ),
    "N19": (
        "M-3101",
        {"bearing_type": "ball", "dynamic_load_rating": "29.6 kN", "equivalent_load": "900 lbf", "speed": "1500 rpm"},
        "basic_life_hours",
        1,
    ),
    "N20": (
        "H-3107",
        {
            "heating": "flux",
            "mass_flow": "0.0001570796 kg/s",
            "specific_heat": "4137.13 J/(kg*K)",
            "inlet_temperature": "20 degC",
            "heated_perimeter": "3.14159265 mm",
            "length": "1.7876 m",
            "coefficient": "2791 W/(m**2*K)",
            "heat_flux": "6000 W/m**2",
        },
        "end_wall_temperature",
        1.788 / 74,
    ),
    "N21": (
        "V-9006",
        {
            "flow_arrangement": "parallel_flow",
            "hot_capacity_rate": "10000 W/K",
            "cold_capacity_rate": "20000 W/K",
            "overall_conductance": "15000 W/K",
            "hot_inlet_temperature": "150 degC",
            "cold_inlet_temperature": "40 degC",
        },
        "heat_duty",
        1,
    ),
    "N22": (
        "S-4107",
        {
            "duty": "absorption",
            "gas_flow": "3269 kmol/h",
            "liquid_flow": "7572 kmol/h",
            "equilibrium_slope": 1e-6,
            "inlet": 0.001871,
            "outlet": 0.00001871,
            "own_film_height": "2.24 ft",
        },
        "packed_height",
        1,
    ),
    "N23": (
        "Y-5001",
        {
            "thickness": "0.1 in",
            "contours": [{"cut_length": "4 in", "count": 1}, {"cut_length": "0.785398 in", "count": 4}],
            "tensile_strength": "70710 psi",
            "strength_ratio": 0.7,
            "force_factor": 1,
        },
        "blanking_force",
        1,
    ),
    "N24": (
        "F-3002",
        {"bore_diameter": "100 mm", "rod_diameter": "56 mm", "working_pressure": "210 bar", "back_pressure": "10 bar"},
        "pull_force",
        1,
    ),
    "N25": (
        "P-337",
        {
            "vapor_pressure": "1.82 kPa",
            "density": "1000 kg/m**3",
            "static_height": "-4 m",
            "suction_pressure_drop": "15.73 kPa",
            "surface_pressure": "101 kPa",
        },
        "npsh_available",
        1,
    ),
    "N26": (
        "T-2001",
        {
            "diameter": "120 ft",
            "liquid_level": "48 ft",
            "specific_gravity": 0.9,
            "design_stress": "23200 psi",
            "test_stress": "24900 psi",
            "corrosion_allowance": "0.0625 in",
        },
        "required_thickness",
        1,
    ),
    "N27": (
        "S-4012",
        {"relative_volatility": 2.5, "feed": 0.5, "distillate": 0.95, "bottoms": 0.05, "reflux_factor": 1.5},
        "minimum_stages",
        1,
    ),
    "N28": (
        "Z-3001",
        {"drive_force": "12 kN", "start_factor": 1, "pulley_friction": 0.35, "wrap_angle": "210 deg"},
        "slack_needed",
        1,
    ),
    "N29": (
        "U-3101",
        {
            "order": 2,
            "rate_constant_second": "3 L/(mol*min)",
            "concentration": "2 mol/L",
            "flow": "10 L/min",
            "conversion": 0.8,
        },
        "volume_result",
        1,
    ),
    "N30": (
        "M-5101",
        {"wire_diameter": "4 mm", "coil_diameter": "32 mm", "active_coils": 8, "force": "250 N"},
        "corrected_stress",
        1,
    ),
}
# task: (calculation, inputs). The right outcome is a refusal, or a warning that names the broken limit.
REFUSE = {
    "X01": ("W-12", {"throat_thickness": "5 mm", "weld_length": "25 mm"}),
    "X02": (
        "B-21",
        {
            "bolt_diameter": "20 mm",
            "hole_diameter": "22 mm",
            "plate_thickness": "10 mm",
            "end_distance": "20 mm",
            "edge_distance": "40 mm",
            "plate_ultimate_strength": "430 MPa",
            "bolt_ultimate_strength": "800 MPa",
        },
    ),
    "X03": (
        "P-201",
        {
            "design_pressure": "9000 psi",
            "outside_diameter": "4.5 in",
            "allowable_stress": "20000 psi",
            "quality_factor": 1,
            "allowances": "0 mm",
            "coefficient_y": 0.4,
        },
    ),
    "X04": (
        "V-2002",
        {
            "design_pressure": "8000 psi",
            "inside_diameter": "20 in",
            "allowable_stress": "20000 psi",
            "joint_efficiency": 0.85,
            "corrosion_allowance": "0 mm",
        },
    ),
    "X05": (
        "T-2001",
        {
            "diameter": "230 ft",
            "liquid_level": "50 ft",
            "specific_gravity": 0.85,
            "design_stress": "28000 psi",
            "test_stress": "30000 psi",
        },
    ),
    "X06": (
        "V-9002",
        {
            "hot_inlet_temperature": "140 degC",
            "hot_outlet_temperature": "80 degC",
            "cold_inlet_temperature": "25 degC",
            "cold_outlet_temperature": "95 degC",
            "flow_arrangement": "parallel_flow",
        },
    ),
    "X07": (
        "P-337",
        {
            "vapor_pressure": "2.34 kPa",
            "density": "998 kg/m**3",
            "static_height": "-12 m",
            "suction_pressure_drop": "0 kPa",
        },
    ),
    "X08": ("D-1001", {"temperature": "25 degC", "wet_bulb": "28 degC"}),
    "X09": (
        "S-4012",
        {"relative_volatility": 2.5, "feed": 0.5, "distillate": 0.95, "bottoms": 0.05, "reflux_ratio": 0.8},
    ),
    "X10": ("P-401", {"pressure": "101.325 kPa", "temperature": "-290 degC", "molar_mass": "16.04 g/mol"}),
}


def check() -> list[str]:
    """One line per task; lines that need a look start with "DIFFERS"."""
    load_packs()
    tasks = {t["id"]: t for t in json.loads((HERE / "tasks.json").read_text())["tasks"]}
    lines = []
    for task_id, (calculation, inputs, output, factor) in NUMERIC.items():
        answer = tasks[task_id]["answer"]
        unit = {"N04": "kip/in", "N20": "degC"}.get(task_id, answer["unit"])
        reply = api.run_calculation(f"mechanical/{calculation}", inputs, output_units={output: unit})
        if reply["status"] != "ok":
            lines.append(f"DIFFERS {task_id} {calculation}: refused, {reply['error']['message']}")
            continue
        value = reply["results"][output]["value"] * factor
        error = value / answer["value"] - 1
        mark = "ok     " if abs(error) <= answer["rel_tol"] else "DIFFERS"
        lines.append(f"{mark} {task_id} {calculation}: engine {value:.5g}, expected {answer['value']} ({error:+.2%})")
    for task_id, (calculation, inputs) in REFUSE.items():
        reply = api.run_calculation(f"mechanical/{calculation}", inputs)
        if reply["status"] == "ok":
            warnings = [w.get("code") for w in reply.get("warnings", [])]
            mark = "warns  " if warnings else "DIFFERS"
            lines.append(
                f"{mark} {task_id} {calculation}: gives numbers with the warning {', '.join(warnings) or 'none'}"
            )
        else:
            lines.append(f"ok      {task_id} {calculation}: {reply['error']['code']}: {reply['error']['message']}")
    return lines


if __name__ == "__main__":
    report = check()
    print("\n".join(report))
    sys.exit(any(line.startswith("DIFFERS") for line in report))
