"""Data for the calculators on calculation pages, written by export_site_data.py.

A calculator is a copy of an engine calculation in the browser (src/calculators). This runs the engine over a grid of
inputs and over the calculation's own verification cases; check-calculators.mjs then compares the copy with it. The
tables on the same pages (steam, pipes, ducts, bolts and so on) are engine results too.
"""

from __future__ import annotations

import itertools
import json
import re
from pathlib import Path

from calcbasis import api, validation

STEAM, FRICTION, REYNOLDS, GEAR = "mechanical/P-123", "mechanical/P-303", "mechanical/P-301", "mechanical/M-4003"
HUMID_AIR, DUCT, PIPE = "mechanical/D-1001", "mechanical/Q-6105", "mechanical/P-101"
CUTTING, BOLT = "mechanical/Y-1001", "mechanical/B-02-short"
WATER, GEAR_RATIO, BELT = "mechanical/P-122", "mechanical/M-4019", "mechanical/M-6001"
BEAM, I_SECTION = "mechanical/G-3601", "mechanical/G-1201"
PRESSURE_DROP, MANNING, AFFINITY = "mechanical/P-304", "mechanical/P-308", "mechanical/P-339"
EXPANSION, SPRING, SHOULDER = "mechanical/P-601", "mechanical/M-5101", "mechanical/M-1201"


PIPE_SCHEDULES = ("10", "20", "30", "STD", "40", "60", "XS", "80", "100", "120", "140", "160", "XXS")
PIPE_SIZES = (
    *("1/8", "1/4", "3/8", "1/2", "3/4", "1", "1-1/4", "1-1/2", "2", "2-1/2", "3", "3-1/2", "4", "5", "6"),
    *("8", "10", "12", "14", "16", "18", "20", "24"),
)
BEAM_CASES = (
    *("simple_uniform", "simple_point_midspan", "simple_point_anywhere", "cantilever_uniform", "cantilever_point_end"),
    *("fixed_uniform", "fixed_point_midspan", "propped_uniform", "propped_point_midspan"),
)


def _grid(**axes: list) -> list[dict]:
    return [
        {k: v for k, v in zip(axes, row, strict=True) if v is not None} for row in itertools.product(*axes.values())
    ]


def _steam() -> list[dict]:
    pressures = [0.5, 0.6117, 1, 10, 101.325, 500, 1000, 3000, 10000, 16000, 16529, 16530, 25000, 60000, 100000, 100001]
    temperatures = [-5, 0.01, 5, 60, 99.9, 100, 180, 250, 349, 350, 351, 400, 550, 800, 801]
    return [
        *_grid(pressure=[None, *pressures], temperature=[None, *temperatures]),
        *_grid(pressure=[1, 101.325, 1000, 16000], quality=[-0.1, 0, 0.35, 0.9, 1, 1.1]),
        *_grid(temperature=[20, 100, 340], quality=[0, 0.5, 1]),
        {"pressure": 1000, "temperature": 300, "quality": 0.5},
        {"pressure": 0},
        {"temperature": -300},
    ]


def _humid_air() -> list[dict]:
    return [
        *_grid(temperature=[-101, -40, -5, 0, 0.01, 20, 25, 60, 99, 120, 201],
               relative_humidity=[-0.1, 0, 1e-9, 0.3, 0.8, 1, 1.1], altitude=[None, 1500, 12000]),
        *_grid(temperature=[-20, 0, 5, 35, 110, 180], wet_bulb=[-30, -20.5, -10, -1, 0, 3, 20, 35, 60],
               absolute_pressure=[None, 9, 60, 500]),
        *_grid(temperature=[-20, 10, 40, 150], dew_point=[-101, -99, -25, 0, 9.5, 40, 100, 120],
               absolute_pressure=[None, 80, 1000]),
        *_grid(temperature=[-20, 10, 40, 150], humidity_ratio=[-0.1, 0, 1e-9, 0.001, 0.0076, 0.04, 2],
               altitude=[None, -400, 3000]),
        {"temperature": 25},
        {"temperature": 25, "relative_humidity": 0.5, "wet_bulb": 18},
        {"temperature": 25, "relative_humidity": 0.5, "altitude": 100, "absolute_pressure": 100},
        {"relative_humidity": 0.5},
    ]  # fmt: skip


CASES = {
    STEAM: _steam(),
    FRICTION: _grid(
        reynolds_number=[0, 1, 500, 1999, 2000, 3000, 4000, 4001, 5000, 1e5, 1e6, 1e8, 1.0005e8, 2e8],
        relative_roughness=[-0.001, 0, 1e-7, 1e-6, 1.0005e-6, 1e-5, 1e-3, 0.01, 0.010005, 0.02, 0.06, 0.1, 0.11],
        method=[None, "colebrook", "churchill", "swamee_jain", "haaland", "serghides"],
    ),
    REYNOLDS: _grid(
        velocity=[0, 0.02, 0.04, 2, 30],
        inside_diameter=[None, 25, 100],
        density=[None, 1.2, 998.2],
        dynamic_viscosity=[None, 0.0181, 1.002],
        kinematic_viscosity=[None, 0, 1, 2],
    ),
    GEAR: [
        *_grid(
            module=[1, 2.5],
            teeth=[0.5, 1, 8, 17, 20.5, 40, 200],
            helix_angle=[None, 15, 45, 61],
            pressure_angle=[None, 14.5, 25],
            profile_shift=[-0.5, None, 0.4, 1.2],
        ),
        *_grid(
            module=[2],
            teeth=[6, 25],
            addendum_coefficient=[0.8, 1, 2.1],
            dedendum_coefficient=[1.25, 1.4],
            tip_shortening=[0, 0.1],
            straight_dedendum_coefficient=[None, 0.9],
        ),
        {"teeth": 20},
    ],
    HUMID_AIR: _humid_air(),
    DUCT: [
        *_grid(
            flow=[0, 0.5, 50, 1000, 40000],
            friction_rate=[1e-9, 0.6, 1, 5],
            roughness=[0, 0.09, 3, 20],
            height=[None, 100, 300],
            largest_velocity=[None, 3],
        ),
        *_grid(
            flow=[1500],
            friction_rate=[0.8],
            roughness=[-1, 0.15],
            length=[None, 0, 25],
            density=[None, 1.0],
            viscosity=[None, 0.02],
        ),
        *_grid(flow=[3000], friction_rate=[1], height=[160, 170, 180, 190, 200], roughness=[0.09]),
        {"flow": 1000, "friction_rate": 1},
    ],
    PIPE: [
        *_grid(nominal_size=PIPE_SIZES, schedule=PIPE_SCHEDULES),
        {"nominal_size": "DN150", "schedule": "80"},
        {"nominal_size": "4"},
    ],
    CUTTING: [
        *_grid(
            diameter=[0, 0.5, 12, 300],
            cutting_speed=[None, 0, 30, 400],
            spindle_speed=[None, 50, 12000],
            highest_speed=[None, 0, 1000, 20000],
        ),
        {"cutting_speed": 100},
    ],
    BOLT: _grid(
        nominal_diameter=[None, 0, 6, 12.7, 36],
        nut_factor=[None, 0, 0.05, 0.08, 0.2, 0.35, 0.4, 1.1],
        torque=[None, 0, 96],
        preload=[None, 0, 40000],
    ),
    WATER: _grid(temperature=[-1, 0, 0.01, 4, 20, 37.5, 60, 99.9, 100, 101, 130, 150, 151]),
    GEAR_RATIO: [
        *_grid(
            ratio=[0.9, 1, 1.03, 3.14159, 3.7, 7.5, 40],
            least_teeth=[None, 12, 20.5],
            most_teeth=[None, 60, 200, 201],
            teeth_sum=[None, 30, 90, 91.5, 150, 500],
            hunting_tooth=[None, "yes"],
        ),
        *_grid(
            ratio=[1, 3.14159, 12, 47.3, 60, 10000],
            stages=["two"],
            least_teeth=[None, 14],
            most_teeth=[10, 80, None],
            hunting_tooth=["no", "yes"],
            tolerance=[None, 0, 0.001],
        ),
        {"ratio": 5, "stages": "two", "teeth_sum": 100},
        {"stages": "one"},
    ],
    BEAM: [
        *_grid(
            case=BEAM_CASES,
            span=[0, 0.8, 6],
            uniform_load=[None, 0, 12.5],
            point_load=[None, 0, 40],
            load_position=[None, 0.5, 3.2],
            elastic_modulus=[None, 205000],
            inertia=[None, 8.356e7],
        ),
        {"case": "simple_point_anywhere", "span": 6, "point_load": 40, "load_position": 6},
        {"case": "simple_uniform"},
    ],
    I_SECTION: [
        *_grid(
            depth=[0, 20, 300, 1200],
            flange_width=[10, 150, 400],
            flange_thickness=[1, 10.7, 40],
            web_thickness=[0.5, 7.1, 30],
        ),
        *_grid(depth=[50, 60, 300], flange_width=[100], flange_thickness=[25, 25.02], web_thickness=[5]),
        {"depth": 300},
    ],
    BELT: [
        *_grid(
            small_diameter=[0, 63, 100, 400],
            large_diameter=[100, 355],
            centre_distance=[None, 100, 228, 260, 1000],
            belt_length=[None, 300, 1000, 1600, 9000],
            arrangement=[None, "crossed"],
        ),
        {"small_diameter": 100},
    ],
    PRESSURE_DROP: [
        *_grid(
            inside_diameter=[0, 15.8, 102.26, 600],
            length=[100],
            volumetric_flow=[0, 0.05, 0.12, 3, 50, 2000],
            density=[1.2, 998.2],
            dynamic_viscosity=[0.0181, 1.002, 80],
            roughness=[-0.1, 0, 0.046, 1.5],
            method=[None, "churchill", "swamee_jain", "haaland", "serghides"],
        ),
        *_grid(inside_diameter=[100], length=[10], volumetric_flow=[5], roughness=[5, 5.004]),
        {"inside_diameter": 100, "length": 10, "volumetric_flow": 5},
    ],
    MANNING: _grid(
        inside_diameter=[None, 0, 100, 300, 1200],
        slope=[0, 0.0005, 0.01, 0.2],
        manning_n=[0, 0.007, 0.013, 0.04],
        depth_ratio=[None, 0, 0.05, 0.5, 0.9, 0.95, 1, 1.01],
    ),
    AFFINITY: [
        *_grid(volumetric_flow_1=[100], head_1=[30], speed_1=[1000], speed_2=[500, 500.4, 1200, 1201]),
        *_grid(volumetric_flow_1=[100], head_1=[30], impeller_diameter_1=[250], impeller_diameter_2=[200, 200.1]),
        *_grid(
            volumetric_flow_1=[0, 100],
            head_1=[30],
            speed_1=[None, 1750],
            speed_2=[None, 700, 1450, 2200],
            impeller_diameter_1=[None, 250],
            impeller_diameter_2=[None, 190, 230, 250, 260],
            power_1=[None, 11],
            npsh_required_1=[None, 3],
        ),
    ],
    EXPANSION: _grid(
        length=[None, 0, 30],
        mean_expansion_coefficient=[0, 1.2e-5, 4e-4],
        operating_temperature=[-274, -160, 20, 400],
        installation_temperature=[None, -300, 5],
    ),
    SPRING: [
        *_grid(
            wire_diameter=[0, 0.5, 2, 5],
            coil_diameter=[4, 16, 45],
            active_coils=[None, 7.5],
            force=[None, 60, 400],
            deflection=[None, 10],
            preload_force=[None, 20, 100],
            shear_modulus=[None, 70000],
        ),
        *_grid(wire_diameter=[5], coil_diameter=[20, 100, 102], active_coils=[8], force=[60]),
        *_grid(
            wire_diameter=[2],
            coil_diameter=[16],
            active_coils=[8],
            force=[60, 150],
            free_length=[None, 20, 50],
            solid_length=[None, 20],
            allowable_stress=[None, 300, 800],
            tensile_strength=[None, 900, 1900],
        ),
    ],
    SHOULDER: [
        *_grid(
            small_diameter=[50],
            large_diameter=[50, 50.4, 50.5, 53, 70, 150, 200],
            notch_radius=[0.4, 0.5, 0.9, 4, 12, 25, 26],
            axial_force=[None, -30],
            bending_moment=[None, 0, 400],
            torque=[None, 600],
            yield_strength=[None, 60, 900],
        ),
        {"small_diameter": 50},
    ],
}


def _run(calc_id: str, inputs: dict, **options) -> dict:
    result = api.run_calculation(calc_id, inputs, **options)
    if result["status"] != "ok":
        raise SystemExit(f"{calc_id} with {inputs}: {result['error']}")
    return {k: v["value"] for k, v in result["results"].items()}


def _case(calc_id: str, inputs: dict, canonical: dict[str, str | None]) -> dict:
    """Inputs in the engine's units, with what the engine answers: results and warning codes, or an error code."""
    given = {k: v if isinstance(v, str) else {"value": v, "unit": canonical[k]} for k, v in inputs.items()}
    result = api.run_calculation(calc_id, given)
    if result["status"] != "ok":
        return {"inputs": inputs, "error": result["error"]["code"]}
    values = {**result["results"], **result["intermediates"]}
    return {
        "inputs": inputs,
        "results": {k: v["value"] for k, v in values.items()},
        "warnings": [w["code"] for w in result.get("warnings", [])],
    }


def _own_cases(cases: list[validation.Case], canonical: dict[str, str | None]) -> list[dict]:
    """The inputs of the calculation's verification cases, converted to the engine's units (None for a choice)."""
    out = []
    for case in cases:
        if not set(case.data.get("inputs", {})) <= set(canonical):
            continue  # a case about a wrong input name
        inputs = {}
        for name, given in case.data.get("inputs", {}).items():
            value, unit = (given["value"], given.get("unit", "1")) if isinstance(given, dict) else (given, "1")
            if isinstance(value, str) and canonical[name] is not None:  # "40 degC"
                number, _, unit = value.partition(" ")
                value, unit = float(number), unit or "1"
            if canonical[name] not in (None, unit):
                converted = api.convert_units(value, unit, canonical[name])
                if converted["status"] != "ok":
                    break  # a case about a wrong or missing unit, which a calculator cannot be given
                value = converted["result"]["value"]
            inputs[name] = value
        else:
            out.append(inputs)
    return out


def _units(source: str) -> list[dict]:
    """Every unit the calculators offer (src/calculators/units.ts), converted by the engine."""
    samples = []
    for quantity, block in re.findall(r"^  (\w+): \{ (.+) \},$", source, flags=re.M):
        names = re.findall(r"(?:'([^']+)'|(\w+)): \{ label", block)
        units = [a or b for a, b in names]
        for unit in units:
            for value in (1, 37.5):
                converted = api.convert_units(value, unit, units[0])["result"]["value"]
                samples.append({"quantity": quantity, "unit": unit, "value": value, "engine": converted})
    if not samples:
        raise SystemExit("export_calculators: no units found in src/calculators/units.ts")
    return samples


def _q(value: float, unit: str) -> dict:
    return {"value": value, "unit": unit}


def _pipes() -> list[dict]:
    """Every size and schedule of mechanical/P-101, in metric and US units."""
    us = {k: "inch" for k in ("outside_diameter", "wall_thickness", "inside_diameter")} | {"mass_per_length": "lb/ft"}
    rows = []
    for size, schedule in itertools.product(PIPE_SIZES, PIPE_SCHEDULES):
        inputs = {"nominal_size": size, "schedule": schedule}
        if api.run_calculation(PIPE, inputs)["status"] == "ok":
            rows.append({"nps": size, "schedule": schedule, "metric": _run(PIPE, inputs),
                         "us": _run(PIPE, inputs, output_units=us)})  # fmt: skip
    return rows


def _ducts() -> dict:
    """Round and rectangular sizes at one friction rate, for galvanized steel as in the ASHRAE friction chart."""

    def table(flows: tuple, flow_unit: str, rate: dict, heights: tuple, length: str, velocity: str) -> list[dict]:
        rows = []
        for flow in flows:
            given = {"flow": _q(flow, flow_unit), "friction_rate": rate, "roughness": _q(0.0003, "ft")}
            round_duct = _run(DUCT, given, output_units={"diameter": length, "velocity": velocity})
            widths = [_run(DUCT, {**given, "height": _q(h, length)}, output_units={"width": length})["width"]
                      for h in heights]  # fmt: skip
            rows.append({"flow": flow, "diameter": round_duct["diameter"], "velocity": round_duct["velocity"],
                         "widths": widths})  # fmt: skip
        return rows

    cfm = (50, 75, 100, 150, 200, 250, 300, 400, 500, 600, 800, 1000, 1200, 1500, 2000, 2500, 3000, 4000, 5000)
    m3h = (100, 150, 200, 300, 400, 500, 600, 800, 1000, 1200, 1500, 2000, 2500, 3000, 4000, 5000, 6000, 8000, 10000)
    return {
        "us": table(cfm, "ft**3/min", _q(0.1, "inH2O/hft"), (6, 8, 10, 12, 16), "inch", "ft/min"),
        "metric": table(m3h, "m**3/h", _q(1, "Pa/m"), (150, 200, 250, 300, 400), "mm", "m/s"),
    }


def _speeds() -> dict:
    """Spindle speeds by diameter and cutting speed."""

    def table(diameters: tuple, unit: str, speeds: tuple, speed_unit: str) -> list[dict]:
        return [{"diameter": d, "rpm": [
            _run(CUTTING, {"diameter": _q(d, unit), "cutting_speed": _q(s, speed_unit)})["spindle_speed"]
            for s in speeds]} for d in diameters]  # fmt: skip

    sfm, metres = (50, 100, 200, 300, 500, 800, 1000), (20, 30, 60, 100, 150, 250, 300)
    inches = (0.125, 0.1875, 0.25, 0.375, 0.5, 0.625, 0.75, 1, 1.5, 2, 3, 4)
    return {
        "us": {"speeds": sfm, "rows": table(inches, "inch", sfm, "ft/min")},
        "metric": {"speeds": metres, "rows": table((3, 4, 5, 6, 8, 10, 12, 16, 20, 25, 50, 80), "mm", metres, "m/min")},
    }


def _bolts() -> dict:
    """Tightening torques: inch bolts with a nut factor of 0.2, metric bolts by VDI 2230 with a friction of 0.12."""
    inch = []
    for size in (0.25, 0.3125, 0.375, 0.4375, 0.5, 0.5625, 0.625, 0.75, 0.875, 1, 1.125, 1.25, 1.5):
        thread = _run("mechanical/B-15", {"nominal_diameter": _q(size, "inch"), "series": "UNC"},
                      output_units={"stress_area": "inch**2"})  # fmt: skip
        row = {"size": size, "threads_per_inch": thread["threads_per_inch"], "stress_area": thread["stress_area"]}
        for grade in (2, 5, 8):
            strength = _run("mechanical/B-104", {"grade": f"SAE_J429_grade_{grade}", "diameter": _q(size, "inch")},
                            output_units={"proof_stress": "psi"})  # fmt: skip
            preload = 0.75 * strength["proof_stress"] * thread["stress_area"]
            torque = _run(BOLT, {"nominal_diameter": _q(size, "inch"), "nut_factor": 0.2,
                                 "preload": _q(preload, "lbf")}, output_units={"torque": "lbf*ft"})  # fmt: skip
            row[f"grade_{grade}"] = {"preload": preload, "torque": torque["torque"]}
        inch.append(row)
    metric = []
    for size in (3, 4, 5, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 27, 30, 33, 36):
        row = {"size": size}
        for grade in ("8.8", "10.9", "12.9"):
            r = api.run_calculation(
                "mechanical/B-202",
                {"nominal_diameter": _q(size, "mm"), "property_class": grade, "friction": 0.12},
                output_units={"permissible_preload": "kN", "tightening_torque": "N*m"},
            )
            if r["status"] != "ok":
                break
            values = {k: v["value"] for k, v in {**r["results"], **r["intermediates"]}.items()}
            row["pitch"] = values["pitch"]
            row[grade] = {"preload": values["permissible_preload"], "torque": values["tightening_torque"]}
        else:
            metric.append(row)
    return {"inch": inch, "metric": metric}


def _waters() -> dict:
    """Properties of water by temperature, in °C and in °F."""
    us = {"density": "lb/ft**3", "dynamic_viscosity": "lbf*s/ft**2", "kinematic_viscosity": "ft**2/s",
          "vapour_pressure": "psi"}  # fmt: skip
    celsius = (0, 2, 4, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95, 100, 110, 120, 130)
    fahrenheit = (32, 40, 50, 60, 68, 70, 80, 90, 100, 110, 120, 130, 140, 150, 160, 170, 180, 190, 200, 212, 250, 300)
    return {
        "metric": [{"t": t, **_run(WATER, {"temperature": _q(t, "degC")})} for t in (*celsius, 140, 150)],
        "us": [{"t": t, **_run(WATER, {"temperature": _q(t, "degF")}, output_units=us)} for t in fahrenheit],
    }


def _ratios() -> dict:
    """The smallest gears of 17 to 120 teeth for common ratios."""
    one = (1, 1.25, 1.5, 1.75, 2, 2.25, 2.5, 3, 3.5, 4, 4.5, 5, 6, 7)
    two = (8, 10, 12, 15, 16, 20, 25, 30, 40, 48)
    return {
        "one": [{"wanted": i, **_run(GEAR_RATIO, {"ratio": i})} for i in one],
        "two": [{"wanted": i, **_run(GEAR_RATIO, {"ratio": i, "stages": "two"})} for i in two],
    }


def _wraps() -> list[dict]:
    """Arc of contact on the small pulley by (D − d)/C, for an open belt."""
    rows = []
    for tenth in range(11):
        inputs = {"small_diameter": _q(500, "mm"), "large_diameter": _q(500 + 200 * tenth, "mm"),
                  "centre_distance": _q(2000, "mm")}  # fmt: skip
        rows.append({"x": tenth / 10, **_run(BELT, inputs)})
    return rows


def _drops() -> dict:
    """Pressure drop of water in schedule 40 steel pipe, at common velocities."""

    def table(
        flows: tuple, unit: str, length: dict, pressure: str, velocity: str, slowest: float, fastest: float, water: dict
    ) -> dict:
        rows = []
        for flow in flows:
            cells = []
            for size in sizes:
                bore = _run(PIPE, {"nominal_size": size, "schedule": "40"})["inside_diameter"]
                r = _run(PRESSURE_DROP, {"inside_diameter": _q(bore, "mm"), "length": length,
                                         "volumetric_flow": _q(flow, unit), "density": _q(water["density"], "kg/m**3"),
                                         "dynamic_viscosity": _q(water["dynamic_viscosity"], "mPa*s"),
                                         "roughness": _q(0.046, "mm")},
                         output_units={"pressure_drop": pressure, "velocity": velocity})  # fmt: skip
                cells.append(r["pressure_drop"] if slowest <= r["velocity"] <= fastest else None)
            rows.append({"flow": flow, "cells": cells})
        return {"sizes": sizes, "rows": rows}

    sizes = ("1", "1-1/2", "2", "3", "4", "6", "8", "10")
    gpm = (5, 10, 15, 20, 30, 50, 75, 100, 150, 200, 300, 500, 750, 1000, 1500, 2000)
    m3h = (1, 2, 3, 5, 7.5, 10, 15, 20, 30, 50, 75, 100, 150, 200, 300, 500)
    return {
        "us": table(gpm, "gal/min", _q(100, "ft"), "psi", "ft/s", 1, 12, _run(WATER, {"temperature": _q(60, "degF")})),
        "metric": table(m3h, "m**3/h", _q(1, "m"), "Pa", "m/s", 0.3, 3.5, _run(WATER, {"temperature": _q(20, "degC")})),
    }


def _sewers() -> dict:
    """Part-full pipes against full ones, and the flow of full pipes with n = 0.013."""

    def table(sizes: tuple, unit: str, flow: str) -> list[dict]:
        return [{"size": d, "flows": [
            _run(MANNING, {"inside_diameter": _q(d, unit), "slope": _q(s, "percent"), "manning_n": 0.013},
                 output_units={"volumetric_flow": flow})["volumetric_flow"]
            for s in slopes]} for d in sizes]  # fmt: skip

    slopes = (0.25, 0.5, 1, 2, 4)
    depths = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1)
    return {
        "slopes": slopes,
        "us": table((4, 6, 8, 10, 12, 15, 18, 24, 30, 36), "inch", "gal/min"),
        "metric": table((100, 150, 200, 250, 300, 400, 500, 600, 800, 1000), "mm", "L/s"),
        "depths": [{"depth": y, **_run(MANNING, {"inside_diameter": _q(300, "mm"), "slope": 0.01, "manning_n": 0.013,
                                                 "depth_ratio": y})} for y in depths],
    }  # fmt: skip


def _expansions() -> dict:
    """Expansion of pipe materials between installation and operating temperature (mechanical/P-111)."""
    materials = ("carbon_steel", "austenitic_stainless_steel", "copper", "aluminium")

    def table(start: dict, temperatures: tuple, unit: str, per_length: str, coefficient: str) -> list[dict]:
        rows = []
        for t in temperatures:
            cells = []
            for material in materials:
                r = api.run_calculation(
                    "mechanical/P-111",
                    {"material": material, "installation_temperature": start, "operating_temperature": _q(t, unit)},
                    output_units={"unit_expansion": per_length, "mean_expansion_coefficient": coefficient},
                )
                ok = r["status"] == "ok"
                cells.append({k: r["results"][k]["value"] for k in ("unit_expansion", "mean_expansion_coefficient")}
                             if ok else None)  # fmt: skip
            rows.append({"t": t, "cells": cells})
        return rows

    return {
        "metric": table(_q(20, "degC"), (-50, 0, 60, 80, 100, 150, 200, 250, 300, 400, 500), "degC", "mm/m", "um/(m*K)"),
        "us": table(_q(70, "degF"), (-50, 32, 140, 180, 212, 300, 400, 500, 600, 800, 1000), "degF", "inch/hft",
                    "uinch/(inch*delta_degF)"),
    }  # fmt: skip


def _shoulders() -> dict:
    """Stress concentration factors by r/d and D/d."""
    steps = (1.05, 1.1, 1.2, 1.5, 2, 3)
    rows = []
    for r in (0.01, 0.02, 0.03, 0.05, 0.075, 0.1, 0.15, 0.2, 0.3):
        cells = [_run(SHOULDER, {"small_diameter": _q(100, "mm"), "large_diameter": _q(100 * s, "mm"),
                                 "notch_radius": _q(100 * r, "mm")}) for s in steps]  # fmt: skip
        rows.append({"r": r, "cells": cells})
    return {"steps": steps, "rows": rows}


def _pump_speeds() -> list[dict]:
    """Flow, head and power of a pump by speed, in percent."""
    rows = []
    for speed in (110, 100, 95, 90, 85, 80, 75, 70, 60, 50):
        inputs = {"volumetric_flow_1": _q(100, "m**3/h"), "head_1": _q(100, "m"), "power_1": _q(100, "kW"),
                  "speed_1": _q(100, "rpm"), "speed_2": _q(speed, "rpm")}  # fmt: skip
        rows.append({"speed": speed, **_run(AFFINITY, inputs)})
    return rows


def _spring_factors() -> list[dict]:
    """Stress correction factor by spring index."""
    rows = []
    for w in (4, 5, 6, 7, 8, 10, 12, 15, 20):
        inputs = {"wire_diameter": _q(1, "mm"), "coil_diameter": _q(w, "mm"), "active_coils": 8, "force": _q(1, "N")}
        rows.append({"index": w, **_run(SPRING, inputs)})
    return rows


US = {
    "saturation_temperature": "degF", "saturation_pressure": "psi",
    "liquid_specific_volume": "ft**3/lb", "vapour_specific_volume": "ft**3/lb",
    "liquid_enthalpy": "Btu/lb", "evaporation_enthalpy": "Btu/lb", "vapour_enthalpy": "Btu/lb",
    "liquid_entropy": "Btu/(lb*delta_degF)", "vapour_entropy": "Btu/(lb*delta_degF)",
}  # fmt: skip


def _tables() -> dict:
    by_temperature = [0.01, *range(5, 100, 5), *range(100, 351, 10)]
    by_pressure = [
        *(1, 2, 3, 5, 7.5, 10, 15, 20, 30, 40, 50, 75, 100, 101.325, 125, 150, 175, 200, 250, 300, 350, 400, 450, 500),
        *(600, 700, 800, 900, 1000, 1200, 1400, 1600, 1800, 2000, 2500, 3000, 3500, 4000, 5000, 6000, 7000, 8000),
        *(9000, 10000, 12000, 14000, 16000),
    ]
    by_psi = [
        *(1, 2, 3, 5, 7.5, 10, 14.696, 15, 20, 25, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120, 130, 140, 150, 175, 200),
        *(225, 250, 300, 350, 400, 450, 500, 600, 700, 800, 900, 1000, 1200, 1400, 1600, 1800, 2000, 2200),
    ]
    superheated = []
    for pressure in (10, 50, 100, 200, 300, 500, 700, 1000, 1500, 2000, 3000, 4000, 6000, 8000, 10000, 15000):
        saturated = _run(STEAM, {"pressure": {"value": pressure, "unit": "kPa"}})
        above = [t for t in (100, 150, 200, 250, 300, 350, 400, 450, 500, 550, 600, 700, 800)
                 if t > saturated["saturation_temperature"]]  # fmt: skip
        rows = [
            {"t": t, **_run(STEAM, {"pressure": {"value": pressure, "unit": "kPa"},
                                    "temperature": {"value": t, "unit": "degC"}})} for t in above
        ]  # fmt: skip
        superheated.append({"pressure": pressure, "saturated": saturated, "rows": rows})

    roughness = []
    for material in next(p for p in api.describe_calculation("mechanical/P-106")["inputs"] if p["name"] == "material")[
        "choices"
    ]:
        result = api.run_calculation("mechanical/P-106", {"material": material})
        low, high = (result["intermediates"][k]["value"] for k in ("roughness_low", "roughness_high"))
        roughness.append({"material": material, "low": low, "high": high})

    water = []
    for t in (0.01, 5, 10, 15, 20, 25, 30, 40, 50, 60, 70, 80, 90, 100):
        water.append({"t": t, **_run("mechanical/P-122", {"temperature": {"value": t, "unit": "degC"}})})

    gears = [
        {"teeth": z, **_run(GEAR, {"module": {"value": 1, "unit": "mm"}, "teeth": z})}
        for z in (
            12,
            13,
            14,
            15,
            16,
            17,
            18,
            19,
            20,
            22,
            24,
            25,
            28,
            30,
            32,
            36,
            40,
            45,
            48,
            50,
            60,
            72,
            80,
            90,
            100,
            120,
        )
    ]
    return {
        "steam": {
            "by_temperature": [{"t": t, **_run(STEAM, {"temperature": {"value": t, "unit": "degC"}})}
                               for t in by_temperature],
            "by_pressure": [{"p": p, **_run(STEAM, {"pressure": {"value": p, "unit": "kPa"}})} for p in by_pressure],
            "by_psi": [{"p": p, **_run(STEAM, {"pressure": {"value": p, "unit": "psi"}}, output_units=US)}
                       for p in by_psi],
            "superheated": superheated,
        },
        "roughness": roughness,
        "water": water,
        "gears": gears,
        "pipes": _pipes(),
        "ducts": _ducts(),
        "speeds": _speeds(),
        "bolts": _bolts(),
        "waters": _waters(),
        "ratios": _ratios(),
        "wraps": _wraps(),
        "drops": _drops(),
        "sewers": _sewers(),
        "expansions": _expansions(),
        "shoulders": _shoulders(),
        "pump_speeds": _pump_speeds(),
        "spring_factors": _spring_factors(),
    }  # fmt: skip


def write(site: Path, catalog: dict, by_calc: dict[str, list[validation.Case]]) -> int:
    """Write src/data/calculators.json; returns the number of comparison cases."""
    entries = {c["id"]: c for c in catalog["calculations"]}
    checks = {}
    for calc_id, grid in CASES.items():
        canonical = {
            p["name"]: None if p["kind"] == "choice" else p.get("unit", "1") for p in entries[calc_id]["inputs"]
        }
        cases = [*_own_cases(by_calc[calc_id], canonical), *grid]
        checks[calc_id] = {
            "version": entries[calc_id]["version"],
            "cases": [_case(calc_id, inputs, canonical) for inputs in cases],
        }
    units = _units((site / "src" / "calculators" / "units.ts").read_text(encoding="utf-8"))
    (site / "src" / "data" / "calculators.json").write_text(
        json.dumps({"checks": checks, "units": units, "tables": _tables()}, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return sum(len(c["cases"]) for c in checks.values())
