import math

import calcbasis_mechanical  # noqa: F401
import pytest
from calcbasis import api

CYL = {"bore_diameter": "100 mm", "rod_diameter": "70 mm"}


def _values(result):
    assert result["status"] == "ok", result
    return {k: v["value"] for k, v in {**result["results"], **result["intermediates"]}.items()}


def _run(calc, **inputs):
    return _values(api.run_calculation(f"mechanical/{calc}", inputs))


@pytest.mark.parametrize("text", ["28 cm3/rev", "28 cc/rev", "28 mL/rev", "1.70866 in3/rev", "28 cm3"])
def test_displacement_spellings_give_the_same_flow(text):
    got = _run("F-2001", displacement=text, speed="1450 rpm", volumetric_efficiency=1)
    assert got["actual_flow"] == pytest.approx(40.6, rel=1e-5)


@pytest.mark.parametrize("text", ["1450 rpm", "1450 1/min", "1450 r/min", "1450 min-1"])
def test_shaft_speed_spellings_give_the_same_flow(text):
    got = _run("F-2001", displacement="28 cc/rev", speed=text, volumetric_efficiency=1)
    assert got["actual_flow"] == pytest.approx(40.6)


def test_pump_efficiencies_come_back_from_the_torque_and_flow():
    pump = {"displacement": "45 cm3/rev", "speed": "1500 rpm", "pressure_difference": "210 bar"}
    drive = _run("F-2003", volumetric_efficiency=0.93, hydromechanical_efficiency=0.91, **pump)
    test = _run("F-2002", actual_flow=f"{drive['flow']} L/min", input_torque=f"{drive['drive_torque']} N*m", **pump)
    assert test["volumetric_efficiency"] == pytest.approx(0.93)
    assert test["hydromechanical_efficiency"] == pytest.approx(0.91)
    assert test["input_power"] == pytest.approx(drive["input_power"])


def test_pump_and_motor_of_the_same_size_balance():
    size = {"displacement": "80 cm3/rev", "pressure_difference": "200 bar", "speed": "1200 rpm"}
    pump = _run("F-2003", volumetric_efficiency=1, hydromechanical_efficiency=1, **size)
    motor = _run("F-2202", hydromechanical_efficiency=1, **size)
    assert motor["output_torque"] == pytest.approx(pump["drive_torque"])
    assert motor["output_power"] == pytest.approx(pump["input_power"])
    speed = _run("F-2201", flow=f"{pump['flow']} L/min", displacement="80 cm3/rev", volumetric_efficiency=1)
    assert speed["speed"] == pytest.approx(1200.0)


@pytest.mark.parametrize("back", ["0 bar", "15 bar"])
def test_cylinder_force_and_pressure_are_inverse(back):
    force = _run("F-3002", working_pressure="180 bar", back_pressure=back, cylinder_efficiency=0.93, **CYL)
    for side in ("push", "pull"):
        need = _run("F-3002", load=f"{force[side + '_force']} kN", back_pressure=back, cylinder_efficiency=0.93, **CYL)
        assert need[f"{side}_pressure"] == pytest.approx(180.0)


def test_cylinder_power_equals_hydraulic_power():
    speed = _run("F-3003", flow="75 L/min", **CYL)
    force = _run("F-3002", working_pressure="180 bar", **CYL)
    power = _run("F-1003", pressure_difference="180 bar", flow="75 L/min")["power"]
    assert force["push_force"] * speed["extend_speed"] == pytest.approx(power)
    assert force["pull_force"] * speed["retract_speed"] == pytest.approx(power)
    regen = _run("F-3005", flow="75 L/min", working_pressure="180 bar", **CYL)
    assert regen["regenerative_force"] * regen["regenerative_speed"] == pytest.approx(power)


def test_regenerative_loop_balances_and_matches_the_return_flow():
    regen = _run("F-3005", flow="60 L/min", working_pressure="100 bar", **CYL)
    assert regen["cap_end_flow"] - regen["rod_end_flow"] == pytest.approx(60.0)
    back = _run("F-3004", flow=f"{regen['cap_end_flow']} L/min", **CYL)
    assert back["return_flow_extending"] == pytest.approx(regen["rod_end_flow"])


def test_single_acting_cylinder_uses_less_air_and_count_multiplies():
    air = {
        "bore_diameter": "50 mm",
        "rod_diameter": "20 mm",
        "stroke": "100 mm",
        "supply_pressure": "6 bar",
        "cycles_per_minute": "20 1/min",
        "tube_length": "2 m",
        "tube_inside_diameter": "6 mm",
    }
    double, single = _run("F-9103", **air), _run("F-9103", action="single_acting", **air)
    assert single["air_consumption"] < double["air_consumption"]
    assert single["tube_air_per_cycle"] == pytest.approx(double["tube_air_per_cycle"] / 2.0)
    assert _run("F-9103", cylinder_count=4, **air)["air_consumption"] == pytest.approx(4 * double["air_consumption"])


def test_orifice_solves_for_each_of_the_three():
    oil = {"density": "870 kg/m**3"}
    q = _run("F-1401", orifice_diameter="1.8 mm", pressure_difference="120 bar", **oil)["flow_rate"]
    assert _run("F-1401", flow=f"{q} L/min", pressure_difference="120 bar", **oil)["diameter"] == pytest.approx(1.8)
    assert _run("F-1401", flow=f"{q} L/min", orifice_diameter="1.8 mm", **oil)["pressure_drop"] == pytest.approx(120.0)


def test_annular_gap_is_a_flat_gap_rolled_up():
    gap = {"length": "12 mm", "dynamic_viscosity": "30 mPa*s", "pressure_difference": "150 bar"}
    ring = _run("F-1406", diameter="25 mm", radial_clearance="0.008 mm", eccentricity_ratio=0, **gap)
    flat = _run("F-1405", width=f"{math.pi * 25} mm", gap="0.008 mm", **gap)
    assert ring["leakage"] == pytest.approx(flat["leakage"])


@pytest.mark.parametrize("load", ["15 kN", "60 kN", "150 kN"])
@pytest.mark.parametrize("end", ["fixed_free", "pinned_pinned", "fixed_pinned", "fixed_fixed"])
def test_allowable_rod_length_has_exactly_the_required_safety(load, end):
    rod = {"rod_diameter": "50 mm", "load": load, "end_condition": end, "yield_strength": "355 MPa"}
    longest = _run("F-3202", length="500 mm", **rod)["allowable_length"]
    assert _run("F-3202", length=f"{longest} mm", **rod)["safety_factor"] == pytest.approx(3.5)


@pytest.mark.parametrize("n", [1.0, 1.4])
def test_accumulator_size_and_usable_volume_are_inverse(n):
    gas = {
        "precharge_pressure": "80 bar",
        "minimum_pressure": "100 bar",
        "maximum_pressure": "210 bar",
        "polytropic_exponent": n,
    }
    size = _run("F-6102", usable_volume="4 L", **gas)["accumulator_volume"]
    assert _run("F-6101", accumulator_volume=f"{size} L", **gas)["usable_volume"] == pytest.approx(4.0)


def test_effective_modulus_matches_the_compression_of_the_mixture():
    """The tangent modulus is −V·dp/dV of the volumes the formulas give."""
    k, x0, n, patm = 1500.0, 0.02, 1.4, 0.101325

    def volume(p):
        return (1 - x0) * (1 - p / k) + x0 * (patm / (p + patm)) ** (1 / n)

    p, step = 6.0, 1e-4
    slope = (volume(p + step) - volume(p - step)) / (2 * step)
    got = _run("F-1204", bulk_modulus="1500 MPa", air_fraction=x0, working_pressure="60 bar", polytropic_exponent=n)[
        "effective_bulk_modulus"
    ]
    assert got == pytest.approx(-volume(p) / slope, rel=1e-2)


EFF = {
    "pump_volumetric_efficiency": 0.95,
    "motor_volumetric_efficiency": 0.93,
    "pump_hydromechanical_efficiency": 0.92,
    "motor_hydromechanical_efficiency": 0.9,
}


def test_hydrostatic_drive_agrees_with_pump_and_motor_alone():
    drive = _run(
        "F-2301",
        pump_displacement="45 cm**3/rev",
        motor_displacement="80 cm**3/rev",
        speed="1800 rpm",
        pressure_difference="250 bar",
        **EFF,
    )
    assert drive["output_power"] / drive["input_power"] == pytest.approx(drive["overall_efficiency"])
    motor = _run(
        "F-2203",
        displacement="80 cm**3/rev",
        speed=f"{drive['motor_speed']} rpm",
        pressure_difference="250 bar",
        actual_flow=f"{45 * 1.8 * 0.95} L/min",
        output_torque=f"{drive['output_torque']} N*m",
    )
    assert motor["volumetric_efficiency"] == pytest.approx(0.93)
    assert motor["hydromechanical_efficiency"] == pytest.approx(0.9)


@pytest.mark.parametrize("direction", ["extend", "retract"])
def test_chosen_bore_equal_to_the_smallest_needs_the_given_pressure(direction):
    load = {"load": "90 kN", "working_pressure": "180 bar", "area_ratio": 1.6, "back_pressure": "8 bar"}
    size = _run("F-3006", direction=direction, cylinder_efficiency=0.92, **load)
    again = _run("F-3006", direction=direction, cylinder_efficiency=0.92, chosen_bore=f"{size['bore']} mm", **load)
    assert again["pressure_with_chosen_bore"] == pytest.approx(180.0)
    force = _run(
        "F-3002",
        bore_diameter=f"{size['bore']} mm",
        rod_diameter=f"{size['rod']} mm",
        working_pressure="180 bar",
        back_pressure="8 bar",
        cylinder_efficiency=0.92,
    )
    assert force["push_force" if direction == "extend" else "pull_force"] == pytest.approx(90.0)


@pytest.mark.parametrize("held", ["piston_side", "rod_side"])
def test_pilot_check_valve_opens_at_the_balance_of_forces(held):
    got = _run("F-4109", load_pressure="90 bar", pilot_ratio=4, area_ratio=1.6, held_side=held, back_pressure="6 bar")
    pilot, locked = got["pilot_pressure"], got["locked_pressure"]
    # Pilot piston (4 seat areas) against the locked pressure on the seat, the back pressure on both, and the spring.
    assert 4 * (pilot - 6.0) == pytest.approx(locked - 6.0 + 0.3)


def test_oil_temperature_with_the_required_cooler_is_the_limit():
    tank = {"heat": "5 kW", "tank_area": "2.5 m**2", "ambient_temperature": "30 degC"}
    need = _run("F-7105", maximum_temperature="60 degC", **tank)["required_cooling"]
    assert _run("F-7105", cooler_power=f"{need} kW", **tank)["steady_temperature"] == pytest.approx(60.0)


def test_heater_time_and_power_are_inverse():
    oil = {"oil_volume": "250 L", "start_temperature": "0 degC", "target_temperature": "30 degC", "heat_loss": "0.4 kW"}
    power = _run("F-7207", heating_time="75 min", **oil)["required_power"]
    assert _run("F-7207", heater_power=f"{power} kW", **oil)["warm_up_time"] == pytest.approx(75.0)


@pytest.mark.parametrize("case", ["lift_horizontal_face", "move_horizontal_face", "vertical_face"])
def test_suction_cup_of_the_required_size_has_the_required_safety(case):
    grip = {
        "load_case": case,
        "mass": "35 kg",
        "acceleration": "3 m/s**2",
        "cup_count": 4,
        "vacuum": "0.6 bar",
        "friction_coefficient": 0.4,
    }
    d = _run("F-9503", safety_factor=2.5, **grip)["cup_diameter"]
    assert _run("F-9502", cup_diameter=f"{d} mm", **grip)["safety_factor"] == pytest.approx(2.5)


def test_precharge_correction_is_reversible():
    cold = _run("F-6005", precharge_pressure="110 bar", known_temperature="55 degC", target_temperature="-10 degC")
    back = _run(
        "F-6005",
        precharge_pressure=f"{cold['corrected_precharge']} bar",
        known_temperature="-10 degC",
        target_temperature="55 degC",
    )
    assert back["corrected_precharge"] == pytest.approx(110.0)
