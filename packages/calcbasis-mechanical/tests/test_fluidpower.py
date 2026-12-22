import math
from itertools import pairwise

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


def test_viscosity_and_temperature_are_inverse():
    oil = {
        "viscosity_1": "46 mm**2/s",
        "temperature_1": "40 degC",
        "viscosity_2": "6.8 mm**2/s",
        "temperature_2": "100 degC",
    }
    nu = _run("F-1103", temperature="65 degC", **oil)["viscosity"]
    assert _run("F-1103", target_viscosity=f"{nu} mm**2/s", **oil)["temperature_at_target"] == pytest.approx(65.0)


@pytest.mark.parametrize(("circuit", "load"), [("meter_in", 30), ("meter_out", 30), ("bleed_off", 30)])
def test_speed_stiffness_is_the_slope_of_load_over_speed(circuit, load):
    def speed(force):
        got = _run(
            "F-4203",
            circuit=circuit,
            bore_diameter="80 mm",
            rod_diameter="45 mm",
            load=f"{force} kN",
            supply_pressure="100 bar",
            rated_flow="15 L/min",
            rated_pressure_drop="10 bar",
            pump_flow="150 L/min",
        )
        return got["cylinder_speed"], got["speed_stiffness"]

    step = 0.01
    slope = 2 * step / (speed(load - step)[0] - speed(load + step)[0])
    assert speed(load)[1] == pytest.approx(slope, rel=1e-5)


def test_servo_valve_of_the_required_size_reaches_the_speed():
    axis = {"load": "30 kN", "speed": "0.5 m/s", "piston_area": "25 cm**2", "supply_pressure": "210 bar"}
    size = _run("F-4403", rated_pressure_drop="70 bar", flow_margin=0, **axis)
    flow = _run(
        "F-4402",
        rated_flow=f"{size['required_rated_flow']} L/min",
        rated_pressure_drop="70 bar",
        supply_pressure="210 bar",
        load_pressure=f"{size['load_pressure']} bar",
    )
    assert flow["load_flow"] == pytest.approx(75.0)
    assert flow["no_load_flow"] == pytest.approx(size["no_load_flow"])


def test_softest_position_is_the_lowest_stiffness_over_the_stroke():
    axis = {
        "piston_side_area": "50 cm**2",
        "rod_side_area": "30 cm**2",
        "stroke": "700 mm",
        "mass": "900 kg",
        "bulk_modulus": "1400 MPa",
        "piston_side_line_volume": "0.4 L",
        "rod_side_line_volume": "0.9 L",
    }
    got = _run("F-8301", **axis)
    for shift in (-5.0, 5.0):
        near = _run("F-8301", position=f"{got['softest_position'] + shift} mm", **axis)
        assert near["stiffness_at_position"] > got["lowest_stiffness"]


def test_dew_point_conversion_is_reversible_and_matches_the_condensate():
    down = _run("F-9003", dew_point="3 degC", pressure="7 bar", new_pressure="0 bar")
    up = _run("F-9003", dew_point=f"{down['new_dew_point']} degC", pressure="0 bar", new_pressure="7 bar")
    assert up["new_dew_point"] == pytest.approx(3.0)
    air = _run(
        "F-9004",
        intake_flow="5 m**3/min",
        intake_temperature="25 degC",
        relative_humidity=0.7,
        outlet_pressure="7 bar",
        outlet_temperature="35 degC",
    )
    assert air["intake_water"] == pytest.approx(air["condensate"] + air["remaining_water"])


def test_valve_flow_and_conductance_are_inverse():
    line = {"critical_pressure_ratio": 0.3, "inlet_pressure": "6 bar", "outlet_pressure": "5.2 bar"}
    need = _run("F-9201", flow="500 L/min", **line)["required_conductance"]
    assert _run("F-9201", sonic_conductance=f"{need} L/(s*bar)", **line)["flow_rate"] == pytest.approx(500.0)


def test_line_loss_falls_with_the_fourth_power_of_the_bore_in_laminar_flow():
    line = {"flow": "20 L/min", "length": "5 m", "kinematic_viscosity": "100 mm**2/s", "density": "870 kg/m**3"}
    thin = _run("F-5003", bore="16 mm", **line)["pressure_drop"]
    wide = _run("F-5003", bore="32 mm", **line)["pressure_drop"]
    assert thin / wide == pytest.approx(16.0)


def test_pump_inlet_uses_the_same_line_loss():
    line = {
        "flow": "60 L/min",
        "bore": "38 mm",
        "length": "1.2 m",
        "kinematic_viscosity": "46 mm**2/s",
        "density": "870 kg/m**3",
        "fittings_k": 1.5,
    }
    assert _run("F-2007", oil_level="0 m", **line)["line_pressure_drop"] == pytest.approx(
        _run("F-5003", **line)["pressure_drop"]
    )


def test_required_barrel_wall_uses_the_allowable_stress_exactly():
    tube = {"bore_diameter": "80 mm", "pressure": "280 bar", "allowable_stress": "180 MPa"}
    wall = _run("F-3102", **tube)["required_wall"]
    assert _run("F-3102", chosen_wall=f"{wall} mm", **tube)["shear_equivalent_stress"] == pytest.approx(180.0)


@pytest.mark.parametrize("length", [500, 900, 1300, 1700, 3000])
def test_rod_size_and_buckling_check_agree(length):
    column = {
        "load": "120 kN",
        "length": f"{length} mm",
        "end_condition": "pinned_pinned",
        "yield_strength": "355 MPa",
    }
    rod = _run("F-3204", **column)["required_rod_diameter"]
    assert _run("F-3202", rod_diameter=f"{rod} mm", **column)["safety_factor"] == pytest.approx(3.5, rel=1e-6)


def test_counterbalance_valve_opens_at_its_setting():
    got = _run("F-4108", load_side="rod_side", load_pressure="120 bar", pilot_ratio=3, area_ratio=1.6)
    assert got["load_side_pressure"] + 3 * got["pilot_pressure"] == pytest.approx(1.3 * 120)


def test_cycle_powers_are_ordered():
    phases = [
        {"duration": "3 s", "flow": "60 L/min", "pressure": "50 bar"},
        {"duration": "5 s", "flow": "20 L/min", "pressure": "200 bar"},
        {"duration": "4 s", "flow": "0 L/min", "pressure": "0 bar"},
    ]
    got = _run("F-8003", phases=phases, pump_efficiency=0.85)
    assert got["mean_power"] < got["rms_power"] < got["peak_power"]


def test_bulk_modulus_and_density_agree_on_the_compression():
    secant = _run("F-1202", known_secant_modulus="1600 MPa", pressure="300 bar")
    state = {"reference_density": "870 kg/m**3", "temperature": "15 degC", "pressure": "300 bar"}
    ratio = _run("F-1201", bulk_modulus=f"{secant['secant_modulus']} MPa", **state)["volume_ratio"]
    assert 1.0 - ratio == pytest.approx(secant["volume_reduction"])


def test_combined_orifice_acts_like_one_orifice_of_the_equivalent_size():
    fluid = {"pressure_difference": "80 bar", "density": "870 kg/m**3", "discharge_coefficient": 0.62}
    stages = [{"diameter": "1.2 mm", "count": 1}, {"diameter": "0.8 mm", "count": 2}, {"diameter": "1 mm", "count": 1}]
    got = _run("F-1412", arrangement="series", stages=stages, **fluid)
    size = {"diameter": f"{got['equivalent_diameter']} mm", "count": 1}
    twice = _run("F-1412", arrangement="parallel", stages=[size, size], **fluid)
    assert twice["flow"] == pytest.approx(2 * got["flow"])


def test_round_ports_open_to_half_at_half_their_diameter():
    holes = {"port_shape": "round_holes", "hole_diameter": "5 mm", "count": 6}
    half = _run("F-4006", spool_travel="2.5 mm", **holes)
    assert half["open_share"] == pytest.approx(0.5)
    step = _run("F-4006", spool_travel="2.501 mm", **holes)["flow_area"] - half["flow_area"]
    assert step / 0.001 == pytest.approx(half["area_gradient"], rel=1e-4)


@pytest.mark.parametrize("exponent", [0.0, 1.0, 1.2, 1.4])
def test_polytropic_state_obeys_the_general_gas_law(exponent):
    start = {"pressure_1": "50 bar", "volume_1": "10 L", "temperature_1": "20 degC", "volume_2": "6 L"}
    poly = _run("F-6001", polytropic_exponent=exponent, **start)
    gas = _run("F-6001", temperature_2=f"{poly['final_temperature']} degC", **start)
    assert gas["final_absolute_pressure"] == pytest.approx(poly["final_absolute_pressure"])


def test_pump_pressure_matches_the_cylinder_force():
    cylinder = {"bore_diameter": "80 mm", "rod_diameter": "45 mm"}
    pump = _run("F-8004", motion="extend", load_force="100 kN", **cylinder)["pump_pressure"]
    area = math.pi * 80.0**2 / 4.0
    assert pump * area / 1e4 == pytest.approx(100.0)


def test_free_air_and_gas_conversion_agree():
    line = {"line_pressure": "7 bar", "line_temperature": "35 degC"}
    there = _run("F-9001", flow="900 L/min", given_state="anr", **line)["compressed_flow"]
    assert _run("F-9001", flow=f"{there} L/min", given_state="compressed", **line)["anr_flow"] == pytest.approx(900.0)


def test_more_stages_bring_the_power_closer_to_the_isothermal_limit():
    unit = {"free_air_flow": "10 m**3/min", "discharge_pressure": "15 bar", "compressor_efficiency": 1}
    powers = [_run("F-9304", stages=n, **unit) for n in (1, 2, 3, 6)]
    values = [p["isentropic_power"] for p in powers]
    assert values == sorted(values, reverse=True)
    assert values[-1] > powers[0]["isothermal_power"]


def test_vacuum_forms_are_consistent():
    got = _run("F-9501", vacuum="0.6 bar", ambient_pressure="0.9 bar")
    back = _run("F-9501", absolute_pressure=f"{got['absolute']} mbar", ambient_pressure="0.9 bar")
    assert back["vacuum_share"] == pytest.approx(2.0 / 3.0) == got["vacuum_share"]


def test_poppets_open_alike_for_small_lifts():
    seat = {"seat_diameter": "10 mm", "lift": "0.001 mm"}
    cone = _run("F-4008", poppet_shape="cone", cone_angle="90 deg", **seat)["flow_area"]
    ball = _run("F-4008", poppet_shape="ball", ball_diameter=f"{10 * math.sqrt(2)} mm", **seat)["flow_area"]
    assert cone == pytest.approx(ball, rel=1e-3)


def test_flow_force_ways_agree():
    first = _run("F-4303", flow="60 L/min", pressure_difference="70 bar")
    area = f"{first['area']} mm**2"
    assert _run("F-4303", flow="60 L/min", opening_area=area)["pressure_drop"] == pytest.approx(70.0)
    assert _run("F-4303", opening_area=area, pressure_difference="70 bar")["flow_force"] == pytest.approx(
        first["flow_force"]
    )


def test_leakage_and_drift_are_inverse():
    held = {"bore_diameter": "80 mm", "rod_diameter": "45 mm", "load_side": "rod_side", "holding_time": "30 min"}
    drift = _run("F-3015", leakage="0.4 mL/min", **held)["drift"]
    assert _run("F-3015", measured_drift=f"{drift} mm", **held)["leakage_flow"] == pytest.approx(0.4)


def test_barrel_growth_moves_the_oil_springiness_of_a_thin_tube():
    thin = _run("F-3105", bore_diameter="100 mm", wall_thickness="0.1 mm", pressure="10 bar")["bore_growth"]
    assert thin == pytest.approx(1000 * 1.0 * 100**2 / (2 * 0.1 * 210000), rel=5e-3)


def test_tank_filled_in_two_steps_takes_the_same_time():
    valve = {
        "process": "fill",
        "tank_volume": "50 L",
        "outside_pressure": "6 bar",
        "sonic_conductance": "2 L/(s*bar)",
        "critical_pressure_ratio": 0.3,
    }
    whole = _run("F-9210", start_pressure="0 bar", end_pressure="5 bar", **valve)["time"]
    first = _run("F-9210", start_pressure="0 bar", end_pressure="2 bar", **valve)["time"]
    second = _run("F-9210", start_pressure="2 bar", end_pressure="5 bar", **valve)["time"]
    assert first + second == pytest.approx(whole)


def test_choked_tank_flow_matches_the_valve_calculation():
    valve = {"sonic_conductance": "2 L/(s*bar)", "critical_pressure_ratio": 0.3, "outside_pressure": "6 bar"}
    got = _run("F-9210", process="fill", tank_volume="50 L", start_pressure="0 bar", end_pressure="0.5 bar", **valve)
    flow = _run(
        "F-9201",
        sonic_conductance="2 L/(s*bar)",
        critical_pressure_ratio=0.3,
        inlet_pressure="6 bar",
        outlet_pressure="0.5 bar",
    )["flow_rate"]
    assert got["free_air"] / got["time"] * 60.0 == pytest.approx(flow)


def test_hydropneumatic_spring_rate_is_the_slope_of_the_force():
    unit = {
        "sprung_mass": "1500 kg",
        "piston_diameter": "50 mm",
        "precharge_pressure": "30 bar",
        "gas_volume": "0.75 L",
    }
    got = _run("F-6113", bump_travel="0.01 mm", **unit)
    slope = (got["bump_force"] * 1000.0 - 1500 * 9.80665) / 0.01
    assert slope == pytest.approx(got["spring_rate"], rel=1e-3)


def test_offline_filter_time_and_count_are_inverse():
    tank = {"tank_volume": "300 L", "filter_flow": "40 L/min", "beta_ratio": 50, "start_count": "5000 1/mL"}
    time = _run("F-1310", target_count="200 1/mL", ingression_rate="1e6 1/min", **tank)["cleaning_time"]
    after = _run("F-1310", filter_time=f"{time} min", ingression_rate="1e6 1/min", **tank)["count_after_time"]
    assert after == pytest.approx(200.0)


def test_line_values_give_the_wave_speed():
    line = {"length": "6 m", "bore": "12 mm", "dynamic_viscosity": "35 mPa*s", "bulk_modulus": "1400 MPa"}
    got = _run("F-1413", **line)
    # mL/bar × bar/(L/min/s) = 1e-3 L/(L/min/s) = 0.06 s²
    travel = math.sqrt(got["capacitance"] * got["inertance"] * 0.06)
    assert travel * 1000.0 == pytest.approx(got["travel_time"])


@pytest.mark.parametrize("odd", [5, 7, 9, 11])
def test_odd_piston_numbers_run_smoother_than_the_next_even_one(odd):
    first, second = (_run("F-2011", piston_count=z) for z in (odd, odd + 1))
    assert first["flow_ripple"] < second["flow_ripple"] / 2.0
    assert first["highest_flow_ratio"] > 1.0 > first["lowest_flow_ratio"]


def test_bent_axis_angle_and_displacement_are_inverse():
    motor = {"piston_count": 7, "piston_diameter": "20 mm", "flange_circle_diameter": "70 mm"}
    size = _run("F-2105", bend_angle="25 deg", **motor)["displacement"]
    assert _run("F-2105", wanted_displacement=f"{size} cm3/rev", **motor)["angle"] == pytest.approx(25.0)


def test_two_motors_keep_the_power_balance():
    motors = {
        "flow": "60 L/min",
        "displacement_1": "100 cc/rev",
        "displacement_2": "80 cc/rev",
        "torque_1": "150 N*m",
        "torque_2": "90 N*m",
    }
    for connection in ("series", "parallel_coupled"):
        got = _run("F-2208", connection=connection, **motors)
        assert got["inlet_pressure"] * 60.0 / 600.0 == pytest.approx(got["shaft_power"])


def test_drive_range_has_the_same_power_at_both_ends():
    got = _run(
        "F-2305",
        pump_displacement="71 cc/rev",
        pump_speed="2000 rpm",
        motor_displacement="107 cc/rev",
        smallest_motor_displacement="32 cc/rev",
        maximum_pressure="350 bar",
    )
    assert got["maximum_torque"] * got["base_speed"] == pytest.approx(
        got["torque_at_maximum_speed"] * got["maximum_speed"]
    )


def test_double_rod_cylinder_is_half_a_two_piston_tandem_pull():
    size = {"rod_diameter": "20 mm", "bore_diameter": "50 mm", "pressure": "6 bar"}
    double_rod = _run("F-3010", cylinder_type="double_rod", **size)["force"]
    assert _run("F-3012", **size)["retract_force"] == pytest.approx(2.0 * double_rod)


def test_longer_guide_lowers_the_bearing_force():
    rod = {"rod_diameter": "50 mm", "overhang": "1 m", "side_force": "500 N", "position": "vertical"}
    short, long = (_run("F-3118", guide_distance=f"{a} mm", **rod) for a in (100, 400))
    assert short["bearing_force"] > long["bearing_force"]
    assert short["bearing_force"] - short["piston_force"] == pytest.approx(500.0)


def test_thermal_accumulator_agrees_with_the_usable_volume():
    band = {"precharge_pressure": "18 bar", "maximum_pressure": "60 bar", "polytropic_exponent": 1}
    got = _run(
        "F-6107",
        oil_volume="20 L",
        cold_temperature="20 degC",
        hot_temperature="50 degC",
        working_pressure="20 bar",
        **band,
    )
    back = _run("F-6101", accumulator_volume=f"{got['accumulator_volume']} L", minimum_pressure="20 bar", **band)
    assert back["usable_volume"] == pytest.approx(got["extra_volume"])


def test_shock_accumulator_grows_with_the_square_of_the_flow():
    line = {
        "length": "30 m",
        "bore": "25 mm",
        "working_pressure": "100 bar",
        "maximum_pressure": "130 bar",
        "precharge_pressure": "90 bar",
    }
    one, two = (_run("F-6109", flow=f"{q} L/min", **line) for q in (75, 150))
    assert two["accumulator_volume"] == pytest.approx(4.0 * one["accumulator_volume"])
    assert two["accumulator_volume"] > two["volume_without_supply"]


def test_decompression_time_and_orifice_are_inverse():
    press = {"oil_volume": "50 L", "pressure": "250 bar", "end_pressure": "10 bar", "bulk_modulus": "1000 MPa"}
    time = _run("F-8103", orifice_diameter="4 mm", **press)["time"]
    assert _run("F-8103", decompression_time=f"{time} s", **press)["orifice"] == pytest.approx(4.0)


def test_parts_in_series_split_at_any_place():
    a, b, c = ((2.0, 0.3), (1.5, 0.25), (3.0, 0.4))

    def chain(*parts):
        rows = [{"sonic_conductance": f"{x} L/(s*bar)", "critical_pressure_ratio": y} for x, y in parts]
        return _run("F-9206", arrangement="series", parts=rows, inlet_pressure="6 bar", outlet_pressure="5 bar")

    whole = chain(a, b, c)
    assert whole["conductance"] < chain(a, b)["conductance"] < 1.5
    assert whole["flow"] < chain(a, b)["flow"]


def test_equal_valves_in_parallel_keep_their_pressure_ratio():
    part = {"sonic_conductance": "2 L/(s*bar)", "critical_pressure_ratio": 0.3}
    got = _run("F-9206", arrangement="parallel", parts=[part] * 3, inlet_pressure="6 bar", outlet_pressure="5 bar")
    assert got["pressure_ratio"] == pytest.approx(0.3)
    single = _run("F-9201", inlet_pressure="6 bar", outlet_pressure="5 bar", **part)["flow_rate"]
    assert got["flow"] == pytest.approx(3.0 * single)


def test_blow_nozzle_thrust_is_steady_where_the_flow_becomes_choked():
    below, above = (_run("F-9209", pressure=f"{p} bar", nozzle_diameter="3 mm") for p in (0.9040, 0.9056))
    assert (below["choked"], above["choked"]) == (0, 1)
    assert above["thrust"] == pytest.approx(below["thrust"], rel=2e-3)


def test_centred_load_gives_every_cup_the_same_share():
    grid = {"cups_x": 3, "cups_y": 2, "spacing_x": "400 mm", "spacing_y": "500 mm", "vacuum": "0.6 bar"}
    got = _run("F-9507", mass="40 kg", acceleration="5 m/s**2", offset_x="0 mm", **grid)
    assert got["highest_cup_force"] == pytest.approx(got["lowest_cup_force"]) == pytest.approx(got["total_force"] / 6)


def test_viscosity_doubles_with_every_step_of_the_doubling_pressure():
    got = [
        _run("F-1105", kinematic_viscosity="46 mm**2/s", pressure=f"{p} bar")["viscosity_at_pressure"]
        for p in (0, 350, 700)
    ]
    assert got == pytest.approx([46.0, 92.0, 184.0])


def test_best_gap_has_three_times_as_much_friction_as_leakage_loss():
    piston = {
        "gap_shape": "sliding_piston",
        "diameter": "50 mm",
        "length": "60 mm",
        "speed": "0.5 m/s",
        "dynamic_viscosity": "35 mPa*s",
        "pressure_difference": "200 bar",
    }
    best = _run("F-1410", gap="15 um", **piston)["best_gap"]
    at_best = _run("F-1410", gap=f"{best} um", **piston)
    assert at_best["best_gap"] == pytest.approx(best)
    assert at_best["power_loss"] == pytest.approx(3.0 * at_best["leakage_loss"])


def test_power_limiter_meets_the_full_flow_at_its_start():
    pump = {
        "displacement": "100 cm**3/rev",
        "speed": "1500 rpm",
        "power_limit": "30 kW",
        "cut_off_pressure": "280 bar",
        "pump_efficiency": 0.88,
    }
    start = _run("F-2013", load_pressure="200 bar", **pump)["limiter_start_pressure"]
    got = _run("F-2013", load_pressure=f"{start} bar", **pump)
    assert got["available_flow"] == pytest.approx(got["full_flow"])
    assert got["shaft_power"] == pytest.approx(30.0)


def test_matched_spool_takes_the_pressure_jump_away():
    cylinder = {"bore_diameter": "100 mm", "rod_diameter": "70 mm", "supply_pressure": "210 bar", "load_force": "0 kN"}
    matched = _run("F-4405", rod_side_opening=0.51, **cylinder)
    symmetric = _run("F-4405", **cylinder)
    assert matched["piston_pressure_jump"] == pytest.approx(0.0, abs=1e-9)
    assert symmetric["piston_pressure_jump"] > 50.0


def test_damper_size_and_pulsation_lead_back_to_each_other():
    pump = {"stroke_volume": "385 cm**3", "piston_count": 3, "pump_action": "single_acting", "mean_pressure": "200 bar"}
    size = _run("F-6108", residual_pulsation=0.005, **pump)["damper_volume"]
    assert _run("F-6108", gas_volume=f"{size} L", **pump)["pulsation"] == pytest.approx(0.005)


def test_circuit_losses_add_up():
    got = _run("F-8008", pump_pressure="160 bar", pump_flow="60 L/min", load_pressure="100 bar", load_flow="40 L/min")
    losses = sum(got[k] for k in ("pump_loss", "pressure_loss_power", "flow_loss_power", "actuator_loss"))
    assert got["useful_power"] + losses == pytest.approx(got["input_power"])
    assert got["heat_into_oil"] == pytest.approx(losses)


def test_filled_tank_gets_hotter_and_loses_pressure_when_it_cools():
    got = _run("F-9006", start_pressure="0 bar", end_pressure="6 bar")
    assert 20.0 < got["end_temperature"] < 20.0 + 0.4 * 293.15  # never above 1.4 x the supply temperature
    assert got["settled_pressure"] < 6.0


def test_ten_equal_pumps_are_ten_decibels_louder():
    got = _run("F-2021", sources=[{"sound_level": 72, "count": 10}])
    assert got["total_level"] == pytest.approx(82.0)


def test_piston_flows_add_up_to_the_displacement():
    pump = {"pitch_circle_diameter": "80 mm", "piston_diameter": "20 mm", "swash_angle": "18 deg", "speed": "1800 rpm"}
    one_turn = [_run("F-2108", rotation_angle=f"{angle} deg", **pump) for angle in range(0, 180, 2)]
    # mean over a full turn of the pistons that push oil out: area x stroke x speed
    mean = sum(got["piston_flow"] for got in one_turn) / 180.0
    area_cm2 = 3.14159265 * 2.0**2 / 4.0
    assert mean == pytest.approx(area_cm2 * one_turn[0]["stroke"] / 10.0 * 1.8, rel=1e-3)


def test_eccentric_rod_yields_exactly_at_the_yield_load():
    rod = {"rod_diameter": "56 mm", "buckling_length": "1500 mm", "eccentricity": "5 mm", "initial_bow": "2 mm"}
    load = _run("F-3205", force="100 kN", yield_strength="355 MPa", **rod)["yield_load"]
    assert _run("F-3205", force=f"{load} kN", **rod)["largest_stress"] == pytest.approx(355.0)


def test_impact_at_the_allowed_speed_gives_the_allowed_force():
    stop = {"mass": "500 kg", "driving_force": "20 kN", "stop_stiffness": "200 kN/mm"}
    speed = _run("F-3306", speed="0.3 m/s", allowed_force="150 kN", **stop)["allowed_speed"]
    assert _run("F-3306", speed=f"{speed} m/s", **stop)["peak_force"] == pytest.approx(150.0)


def test_scissor_lift_work_of_the_cylinder_is_the_lifting_work():
    lift = {
        "load_mass": "1000 kg",
        "arm_length": "1500 mm",
        "fixed_side_offset": "200 mm",
        "sliding_side_offset": "1100 mm",
    }
    states = [_run("F-3403", platform_height=f"{300 + step} mm", **lift) for step in range(0, 601, 10)]
    work = sum(
        (a["cylinder_force"] + b["cylinder_force"]) / 2.0 * (b["cylinder_length"] - a["cylinder_length"])
        for a, b in pairwise(states)
    )
    assert work == pytest.approx(9.80665 * 600.0, rel=1e-4)


def test_open_centre_valve_has_twice_the_flow_gain():
    valve = {"area_gradient": "25 mm", "supply_pressure": "140 bar", "density": "870 kg/m**3"}
    small = _run("F-4409", underlap="0.05 mm", spool_position="0.01 mm", **valve)
    edge = _run("F-4409", underlap="0.05 mm", spool_position="0.05 mm", **valve)
    assert small["load_flow"] == pytest.approx(0.01 * small["flow_gain"])
    assert edge["load_flow"] == pytest.approx(edge["supply_flow"])


def test_open_hose_end_pushes_with_twice_the_pressure_force():
    got = _run("F-5112", pressure="250 bar", bore="25 mm", density="870 kg/m**3")
    assert got["stored_reaction"] == pytest.approx(2.0 * got["pressure_force"])


def test_smallest_released_bubble_just_reaches_the_surface():
    tank = {
        "oil_volume": "300 L",
        "return_flow": "100 L/min",
        "oil_level": "500 mm",
        "density": "870 kg/m**3",
        "dynamic_viscosity": "40 mPa*s",
    }
    size = _run("F-7003", **tank)["smallest_bubble"]
    assert _run("F-7003", bubble_diameter=f"{size} mm", **tank)["time_reserve"] == pytest.approx(1.0)


def test_servo_stiffness_grows_with_the_square_of_the_area():
    axis = {"external_force": "20 kN", "loop_gain": "20 1/s", "leakage_flow": "0.8 L/min", "leakage_pressure": "70 bar"}
    small = _run("F-8308", piston_area="25 cm**2", **axis)
    large = _run("F-8308", piston_area="50 cm**2", **axis)
    assert large["closed_loop_stiffness"] == pytest.approx(4.0 * small["closed_loop_stiffness"])
    assert small["position_error"] * small["closed_loop_stiffness"] == pytest.approx(20.0)


def test_air_spring_is_softest_away_from_the_ends():
    cylinder = {
        "bore_diameter": "50 mm",
        "rod_diameter": "20 mm",
        "stroke": "200 mm",
        "cap_pressure": "5 bar",
        "rod_pressure": "5 bar",
    }
    near_end, middle, far_end = (
        _run("F-9117", piston_position=f"{x} mm", **cylinder)["stiffness"] for x in (10, 100, 190)
    )
    assert middle < near_end and middle < far_end


def test_torque_loss_model_returns_both_tests():
    machine = {
        "machine": "motor",
        "displacement": "100 cm**3/rev",
        "low_pressure": "70 bar",
        "low_efficiency": 0.88,
        "high_pressure": "280 bar",
        "high_efficiency": 0.95,
        "tested_speed": "1500 rpm",
        "tested_viscosity": "32 mm**2/s",
        "speed": "1500 rpm",
        "viscosity": "32 mm**2/s",
        "shear_share": 0.4,
    }
    assert _run("F-2009", pressure="70 bar", **machine)["hydromechanical_efficiency"] == pytest.approx(0.88)
    assert _run("F-2009", pressure="280 bar", **machine)["hydromechanical_efficiency"] == pytest.approx(0.95)


def test_cushion_orifice_and_peak_pressure_are_inverse():
    cushion = {
        "mass": "800 kg",
        "entry_speed": "0.4 m/s",
        "cushion_area": "30 cm**2",
        "cushion_length": "30 mm",
        "driving_force": "5 kN",
        "density": "870 kg/m**3",
    }
    hole = _run("F-3304", allowed_pressure="120 bar", **cushion)["used_orifice"]
    back = _run("F-3304", orifice_diameter=f"{hole} mm", **cushion)
    assert back["peak_pressure"] == pytest.approx(120.0)
    speeds = [
        _run("F-3304", orifice_diameter=f"{hole} mm", position=f"{x} mm", **cushion)["speed_at_position"]
        for x in (0, 10, 20, 30)
    ]
    assert speeds[0] == pytest.approx(0.4) and speeds[-1] == pytest.approx(back["end_speed"])
    assert all(a > b for a, b in pairwise(speeds))


def test_cold_start_limits_just_let_the_flow_pass():
    line = {"flow": "40 L/min", "length": "2 m", "density": "880 kg/m**3", "available_pressure": "0.25 bar"}
    got = _run("F-5006", bore="32 mm", kinematic_viscosity="1500 mm**2/s", **line)
    wide = _run("F-5006", bore=f"{got['smallest_bore']} mm", kinematic_viscosity="1500 mm**2/s", **line)
    thin = _run("F-5006", bore="32 mm", kinematic_viscosity=f"{got['largest_viscosity']} mm**2/s", **line)
    assert wide["pressure_drop"] == pytest.approx(0.25)
    assert thin["pressure_drop"] == pytest.approx(0.25)


def test_very_stiff_frame_leaves_the_oil_frequency():
    axis = {"mass": "2000 kg", "hydraulic_stiffness": "200 kN/mm"}
    stiff = _run("F-8309", attachment_stiffness="1e9 kN/mm", frame_mass="8000 kg", frame_stiffness="1e9 kN/mm", **axis)
    assert stiff["frequency_share"] == pytest.approx(1.0, rel=1e-6)
    soft = _run("F-8309", frame_mass="8000 kg", frame_stiffness="300 kN/mm", **axis)
    assert soft["natural_frequency"] < min(soft["hydraulic_frequency"], soft["frame_frequency"])


def test_choked_exhaust_keeps_the_piston_speed_when_the_load_changes():
    cylinder = {
        "bore_diameter": "50 mm",
        "rod_diameter": "20 mm",
        "direction": "extend",
        "supply_pressure": "6 bar",
        "sonic_conductance": "0.3 L/(s*bar)",
        "critical_pressure_ratio": 0.3,
    }
    empty, loaded = (_run("F-9215", load_force=f"{f} N", **cylinder) for f in (0, 400))
    assert empty["piston_speed"] == pytest.approx(loaded["piston_speed"])
    assert empty["exhaust_pressure"] > loaded["exhaust_pressure"]


def test_vacuum_reservoir_volume_and_vacuum_are_inverse():
    size = _run("F-9510", gripper_volume="3 L", reservoir_vacuum="0.8 bar", wanted_vacuum="0.7 bar")
    back = _run(
        "F-9510", gripper_volume="3 L", reservoir_vacuum="0.8 bar", reservoir_volume=f"{size['needed_reservoir']} L"
    )
    assert back["vacuum_after_opening"] == pytest.approx(0.7)


def test_tie_rods_lift_off_exactly_at_the_lift_off_pressure():
    cylinder = {
        "bore_diameter": "100 mm",
        "barrel_outer_diameter": "115 mm",
        "barrel_length": "300 mm",
        "rod_count": 4,
        "stress_area": "157 mm**2",
        "rod_length": "340 mm",
        "preload": "45 kN",
    }
    limit = _run("F-3108", pressure="160 bar", **cylinder)["lift_off_pressure"]
    at_limit = _run("F-3108", pressure=f"{limit} bar", **cylinder)
    assert at_limit["residual_clamp"] == pytest.approx(0.0, abs=1e-6)
    assert at_limit["rod_force"] == pytest.approx(at_limit["pressure_force"] / 4.0)


def test_warm_oil_brakes_less_in_a_plunger_gap():
    cushion = {
        "mass": "300 kg",
        "entry_speed": "0.3 m/s",
        "cushion_area": "40 cm**2",
        "cushion_length": "20 mm",
        "plunger_diameter": "40 mm",
        "radial_gap": "0.6 mm",
        "density": "870 kg/m**3",
    }
    speeds = [_run("F-3305", dynamic_viscosity=f"{mu} mPa*s", **cushion)["end_speed"] for mu in (10, 20, 40)]
    assert all(a > b for a, b in pairwise(speeds))


def test_pump_controlled_cylinder_gives_back_the_power_of_lifting():
    cylinder = {
        "bore_diameter": "100 mm",
        "rod_diameter": "70 mm",
        "speed": "0.1 m/s",
        "charge_pressure": "25 bar",
        "stroke": "500 mm",
        "load_force": "60 kN",
    }
    up, down = (_run("F-8111", direction=d, **cylinder) for d in ("extend", "retract"))
    assert up["hydraulic_power"] == pytest.approx(-down["hydraulic_power"])
    # the pump sees the load less the push of the charge pressure on the rod area
    assert up["hydraulic_power"] == pytest.approx((60.0 - up["turning_load"]) * 0.1)


def test_ring_main_does_not_depend_on_the_direction_of_the_positions():
    rows = [(40, 800), (90, 1500), (150, 600)]
    one = _run("F-9406", ring_length="200 m", consumers=[{"position": f"{x} m", "flow": f"{q} L/min"} for x, q in rows])
    two = _run(
        "F-9406", ring_length="200 m", consumers=[{"position": f"{200 - x} m", "flow": f"{q} L/min"} for x, q in rows]
    )
    assert one["first_arm_flow"] == pytest.approx(two["second_arm_flow"])
    assert one["meeting_point"] == pytest.approx(200.0 - two["meeting_point"])


def test_blow_off_time_shrinks_with_the_supply_pressure():
    gripper = {
        "gripper_volume": "0.05 L",
        "vacuum": "0.7 bar",
        "sonic_conductance": "0.4 L/(s*bar)",
        "critical_pressure_ratio": 0.3,
    }
    times = [_run("F-9511", supply_pressure=f"{p} bar", **gripper)["release_time"] for p in (0, 0.5, 2, 4)]
    assert all(a > b for a, b in pairwise(times))


def test_hydraulic_lock_changes_sign_with_the_taper():
    base = {"spool_diameter": "16 mm", "land_length": "12 mm", "pressure_difference": "200 bar"}
    centring = _run("F-1409", **base, high_pressure_clearance="8 um", low_pressure_clearance="5 um")
    locking = _run("F-1409", **base, high_pressure_clearance="5 um", low_pressure_clearance="8 um")
    assert centring["side_force"] == pytest.approx(-locking["side_force"])
    assert centring["side_force"] > 0


def test_compensated_flow_hardly_follows_the_load():
    valve = {
        "metering_area": "20 mm**2",
        "spool_diameter": "14 mm",
        "spring_force": "100 N",
        "spring_rate": "15 N/mm",
        "slot_width": "30 mm",
        "spool_travel": "2 mm",
        "inlet_pressure": "200 bar",
    }
    light = _run("F-4206", **valve, outlet_pressure="20 bar")["flow"]
    heavy = _run("F-4206", **valve, outlet_pressure="170 bar")["flow"]
    assert heavy == pytest.approx(light, rel=0.1)


def test_reservoir_wall_scales_with_thickness():
    panel = {"panel_length": "900 mm", "panel_height": "500 mm", "allowable_stress": "20 MPa"}
    first = _run("F-7007", **panel, wall_thickness="6 mm")
    again = _run("F-7007", **panel, wall_thickness=f"{first['thickness_for_stress']} mm")
    assert again["bending_stress"] == pytest.approx(20.0)


def test_roelands_without_pressure_meets_both_points():
    base = {
        "viscosity_1": "40 mPa*s",
        "temperature_1": "40 degC",
        "viscosity_2": "6 mPa*s",
        "temperature_2": "100 degC",
        "pressure_index": 0.6,
    }
    assert _run("F-1106", **base, temperature="100 degC", pressure="0 bar")["viscosity"] == pytest.approx(6.0)
    values = [_run("F-1106", **base, temperature="60 degC", pressure=f"{p} bar")["viscosity"] for p in (0, 500, 2000)]
    assert values == sorted(values)


def test_stick_slip_limit_falls_with_stiffness_and_damping():
    base = {"mass": "1000 kg", "static_friction": "800 N", "sliding_friction": "500 N"}
    soft = _run("F-3018", **base, stiffness="5000 N/mm", damping_ratio=0.1)["least_steady_speed"]
    stiff = _run("F-3018", **base, stiffness="20000 N/mm", damping_ratio=0.1)["least_steady_speed"]
    damped = _run("F-3018", **base, stiffness="5000 N/mm", damping_ratio=0.3)["least_steady_speed"]
    assert soft == pytest.approx(2.0 * stiff)
    assert damped < soft


def test_pilot_relief_valve_pressure_rises_with_flow():
    valve = {
        "pilot_seat_diameter": "3 mm",
        "pilot_spring_preload": "150 N",
        "pilot_spring_rate": "40 N/mm",
        "orifice_diameter": "0.8 mm",
        "main_seat_diameter": "16 mm",
        "main_spring_preload": "50 N",
        "main_spring_rate": "8 N/mm",
    }
    curve = [_run("F-4102", **valve, flow=f"{q} L/min")["inlet_pressure"] for q in (0.1, 0.5, 5, 50, 150)]
    assert curve == sorted(curve)


def test_disc_notch_is_deepest_at_its_open_end():
    notch = {"notch_shape": "disc_notch", "count": 1, "width": "2 mm", "depth": "1.5 mm", "cutter_radius": "10 mm"}
    end = _run("F-4007", **notch, opening="5.267 mm")
    assert end["depth_at_edge"] == pytest.approx(1.5, rel=1e-4)
    assert end["flow_area"] == pytest.approx(3.0, rel=1e-4)


def test_orifice_flow_goes_from_linear_to_square_root():
    hole = {"orifice_diameter": "0.5 mm", "dynamic_viscosity": "200 mPa*s"}
    creeping = [_run("F-1402", **hole, pressure_difference=f"{p} bar")["flow"] for p in (1e-6, 2e-6)]
    fast = [_run("F-1402", **hole, pressure_difference=f"{p} bar")["flow"] for p in (2000, 4000)]
    assert creeping[1] / creeping[0] == pytest.approx(2.0, rel=5e-3)
    assert fast[1] / fast[0] == pytest.approx(math.sqrt(2.0), rel=2e-2)


def test_short_hole_flow_hardly_jumps_between_its_two_laws():
    hole = {"diameter": "0.5 mm", "length": "5 mm", "dynamic_viscosity": "40 mPa*s"}
    runs = [_run("F-1404", **hole, pressure_difference=f"{0.2 * 1.02**i} bar") for i in range(300)]
    assert runs[0]["entrance_figure"] < 50 < runs[-1]["entrance_figure"]
    assert all(0.99 < b["flow"] / a["flow"] < 1.04 for a, b in pairwise(runs))


def test_pneumatic_muscle_does_the_work_of_the_air():
    muscle = {"pressure": "6 bar", "diameter": "20 mm", "length": "200 mm", "braid_angle": "25 deg"}
    points = [_run("F-9116", **muscle, contraction=0.3 * i / 60) for i in range(61)]
    work = sum((a["force"] + b["force"]) / 2 * (b["stroke"] - a["stroke"]) for a, b in pairwise(points))
    # kN·mm = J, and 1 bar times 1 L = 100 J
    assert work == pytest.approx(600.0 * (points[-1]["air_volume"] - points[0]["air_volume"]), rel=1e-3)


def test_throttle_drift_is_smaller_for_a_sharp_edge():
    setting = {
        "flow": "0.5 L/min",
        "pressure_difference": "8 bar",
        "viscosity_setting": "30 mPa*s",
        "viscosity_other": "120 mPa*s",
    }
    sharp = _run("F-4209", shape="sharp_edge", **setting)["flow_change"]
    drilled = _run("F-4209", shape="drilled_hole", length_ratio=10, **setting)["flow_change"]
    assert -0.75 < drilled < sharp < 0


def test_long_stop_tube_meets_the_allowed_bearing_force():
    cylinder = {"stroke": "2000 mm", "bearing_distance": "120 mm", "side_load": "0.5 kN"}
    need = _run("F-3206", **cylinder, allowable_bearing_force="3 kN")["needed_length"]
    assert _run("F-3206", **cylinder, stop_tube=f"{need} mm")["bearing_force"] == pytest.approx(3.0)


def test_conductance_fit_gives_back_the_valve_that_made_the_flows():
    valve = {"sonic_conductance": "3.1 L/(s*bar)", "critical_pressure_ratio": 0.27}
    points = []
    for outlet in (0, 1, 3, 5, 5.8):
        pressures = {"inlet_pressure": "6 bar", "outlet_pressure": f"{outlet} bar"}
        points.append({**pressures, "flow": f"{_run('F-9201', **valve, **pressures)['flow_rate']} L/min"})
    fit = _run("F-9212", points=points)
    assert fit["sonic_conductance"] == pytest.approx(3.1, rel=1e-6)
    assert fit["critical_pressure_ratio"] == pytest.approx(0.27, rel=1e-5)


def test_nitrogen_comes_close_to_the_ideal_gas_at_low_pressure():
    ratios = [
        _run(
            "F-6003",
            accumulator_volume="10 L",
            precharge_pressure=f"{0.45 * p} bar",
            minimum_pressure=f"{0.5 * p} bar",
            maximum_pressure=f"{p} bar",
            discharge="slow",
        )["ratio_to_ideal"]
        for p in (10, 200, 400)
    ]
    assert ratios[0] == pytest.approx(1.0, abs=0.01)
    assert ratios[0] > ratios[1] > ratios[2]


def test_mean_exponent_gives_the_gas_volumes_of_the_real_gas_accumulator():
    fast = _run(
        "F-6003",
        accumulator_volume="10 L",
        precharge_pressure="180 bar",
        minimum_pressure="220 bar",
        maximum_pressure="330 bar",
        gas_temperature="40 degC",
        discharge="fast",
    )
    n = _run("F-6002", pressure="330 bar", gas_temperature="40 degC", end_pressure="220 bar")["mean_exponent"]
    ratio = (331.01325 / 221.01325) ** (1.0 / n)
    assert fast["gas_volume_low"] / fast["gas_volume_high"] == pytest.approx(ratio, rel=1e-6)


def test_blend_does_not_depend_on_which_oil_is_named_first():
    one = _run("F-1108", viscosity_a="22 mm**2/s", viscosity_b="150 mm**2/s", share_b=0.3)
    other = _run("F-1108", viscosity_a="150 mm**2/s", viscosity_b="22 mm**2/s", share_b=0.7)
    assert one["blend_viscosity"] == pytest.approx(other["blend_viscosity"])


def test_oil_has_the_limit_viscosity_at_the_end_of_its_window():
    oil = {"viscosity_1": "46 mm**2/s", "viscosity_2": "6.8 mm**2/s"}
    window = _run("F-1107", **oil)
    for key, viscosity in (("lowest_start_temperature", 1000.0), ("highest_temperature", 10.0)):
        at_end = _run("F-1107", **oil, working_temperature=f"{window[key]} degC")
        assert at_end["viscosity_at_work"] == pytest.approx(viscosity)


def test_aftercooler_heat_does_not_depend_on_how_the_cooling_is_split():
    air = {"intake_flow": "10 m**3/min", "intake_temperature": "25 degC", "pressure": "7 bar"}
    dry = {**air, "relative_humidity": 0.0}
    whole = _run("F-9309", **dry, inlet_temperature="170 degC", outlet_temperature="30 degC")["heat_load"]
    first = _run("F-9309", **dry, inlet_temperature="170 degC", outlet_temperature="80 degC")["heat_load"]
    second = _run("F-9309", **dry, inlet_temperature="80 degC", outlet_temperature="30 degC")["heat_load"]
    assert first + second == pytest.approx(whole)


def test_heaviest_load_on_the_guide_brings_the_load_factor_to_one():
    guide = {
        "offset_along": "50 mm",
        "offset_height": "30 mm",
        "mean_speed": "400 mm/s",
        "allowed_mass": "40 kg",
        "allowed_static_pitch_moment": "20 N*m",
        "allowed_dynamic_pitch_moment": "15 N*m",
    }
    mass = _run("F-9109", mass="5 kg", **guide)["largest_mass"]
    assert _run("F-9109", mass=f"{mass} kg", **guide)["load_factor_sum"] == pytest.approx(1.0)


def test_each_nas_class_allows_twice_the_particles_of_the_one_below():
    limits = [_run("F-1302", count_5_15=250.0 * 2**k)["limit_5_15"] for k in range(13)]
    assert limits == [250.0 * 2**k for k in range(13)]
    assert [_run("F-1302", count_5_15=limit + 1)["nas_class"] for limit in limits] == list(range(1, 14))


def test_filter_reaches_the_allowed_drop_at_its_largest_flow():
    curve = {
        "kinematic_viscosity": "46 mm**2/s",
        "housing_drop": "0.1 bar",
        "housing_flow": "150 L/min",
        "element_factor": "1.5 mbar/(L/min)",
    }
    first = _run("F-1307", flow="80 L/min", **curve)
    at_limit = _run("F-1307", flow=f"{first['largest_flow']} L/min", **curve)
    assert at_limit["used_share"] == pytest.approx(1.0)
    assert at_limit["largest_element_factor"] == pytest.approx(1.5)


def test_thickest_flushing_oil_needs_just_the_flow_at_hand():
    pump = _run("F-1311", bore="50 mm", kinematic_viscosity="30 mm**2/s", available_flow="150 L/min")
    oil = f"{pump['largest_viscosity']} mm**2/s"
    assert _run("F-1311", bore="50 mm", kinematic_viscosity=oil)["flushing_flow"] == pytest.approx(150.0)


def test_priority_valve_loses_what_the_loads_do_not_get():
    for flow in (10, 20, 35, 90):
        for second in (0, 60, 200):
            out = _run(
                "F-4208",
                pump_flow=f"{flow} L/min",
                priority_flow="20 L/min",
                priority_pressure="90 bar",
                other_pressure=f"{second} bar",
            )
            losses = out["priority_loss"] + out["other_loss"]
            assert out["pump_power"] == pytest.approx(out["useful_power"] + losses)
            assert min(out["priority_loss"], out["other_loss"]) >= 0.0


def test_ramp_time_and_acceleration_of_a_proportional_valve_agree():
    axis = {"speed": "250 mm/s", "full_speed": "700 mm/s", "overlap": 0.15}
    for jump in ("yes", "no"):
        wanted = _run("F-4411", acceleration="1.3 m/s**2", dead_band_compensated=jump, **axis)
        ramp = f"{wanted['ramp_setting']} s"
        back = _run("F-4411", ramp_time=ramp, dead_band_compensated=jump, **axis)
        assert back["acceleration_used"] == pytest.approx(1.3)
        assert back["total_time"] == pytest.approx(wanted["total_time"])


def test_start_delay_of_an_air_cylinder_scales_with_volume_and_conductance():
    cylinder = {"bore_diameter": "40 mm", "rod_diameter": "16 mm", "load": "200 N", "supply_pressure": "6 bar"}
    small = _run("F-9213", **cylinder, sonic_conductance="1 L/(s*bar)", drive_volume="0.04 L", brake_volume="0.3 L")
    large = _run("F-9213", **cylinder, sonic_conductance="2 L/(s*bar)", drive_volume="0.12 L", brake_volume="0.9 L")
    assert large["pressure_time"] == pytest.approx(1.5 * small["pressure_time"], rel=1e-6)
    heavy = {**cylinder, "load": "500 N"}
    later = _run("F-9213", **heavy, sonic_conductance="1 L/(s*bar)", drive_volume="0.04 L", brake_volume="0.3 L")
    assert later["pressure_time"] > small["pressure_time"]


def test_dissolved_air_is_shared_between_oil_and_bubbles():
    out = _run("F-1207", oil_volume="3 L", saturation_pressure="4 bar", pressure="-0.2 bar", allowed_share=0.1)
    assert out["stays_dissolved"] + out["released_volume_normal"] == pytest.approx(out["dissolved_volume"])
    limit = f"{out['least_pressure']} bar"
    back = _run("F-1207", oil_volume="3 L", saturation_pressure="4 bar", pressure=limit)
    assert back["gas_share"] == pytest.approx(0.1)


def test_particle_sizes_survive_the_way_there_and_back():
    last = 0.0
    for size in (1, 3, 8, 14, 30, 75, 100):
        new = _run("F-1303", old_size=f"{size} um")["size_new_scale"]
        assert new > last
        last = new
        if size not in (1, 100):
            assert _run("F-1303", new_size=f"{new} um")["size_old_scale"] == pytest.approx(size)


def test_equal_throttle_stages_keep_out_of_cavitation():
    first = _run("F-1414", inlet_pressure="180 bar", outlet_pressure="3 bar")
    assert first["stages"] > 1
    stage = _run("F-1414", inlet_pressure="180 bar", outlet_pressure=f"{first['first_stage_outlet_pressure']} bar")
    assert stage["reserve"] >= 1.0
    assert stage["stages"] == 1


def test_pneumatic_coefficients_lead_back_to_the_same_valve():
    valve = _run("F-9202", sonic_conductance="3.7 L/(s*bar)", critical_pressure_ratio=0.27)
    units = {"effective_area": " mm**2", "kv": "", "cv": "", "nominal_flow": " L/min"}
    for name, unit in units.items():
        value = valve[f"{name}_result"]
        given = {name: f"{value}{unit}" if unit else value}
        back = _run("F-9202", critical_pressure_ratio=0.27, **given)
        assert back["sonic_conductance_result"] == pytest.approx(3.7)


def test_nominal_flow_agrees_with_the_iso_6358_flow():
    valve = _run("F-9202", sonic_conductance="2 L/(s*bar)", critical_pressure_ratio=0.35)
    flow = _run(
        "F-9201",
        sonic_conductance="2 L/(s*bar)",
        critical_pressure_ratio=0.35,
        inlet_pressure="6 bar",
        outlet_pressure="5 bar",
        atmospheric_pressure="1 bar",
        air_temperature="20 degC",
    )
    assert valve["nominal_flow_result"] == pytest.approx(flow["flow_rate"])


def test_regulator_spring_holds_the_new_balance():
    parts = {"seat_diameter": "8 mm", "diaphragm_diameter": "50 mm"}
    full = _run("F-9407", set_pressure="4 bar", inlet_pressure="150 bar", lowest_inlet_pressure="30 bar", **parts)
    empty = _run("F-9407", set_pressure=f"{full['outlet_without_flow']} bar", inlet_pressure="30 bar", **parts)
    assert empty["spring_force"] == pytest.approx(full["spring_force"])


def test_vane_pump_comes_close_to_the_simple_formula_with_many_vanes():
    pump = {"design": "unbalanced", "width": "20 mm", "vane_thickness": "0 mm", "ring_bore": "60 mm"}
    gaps = []
    for vanes in (7, 13, 41):
        out = _run("F-2103", vanes=vanes, eccentricity="3 mm", **pump)
        gaps.append(1.0 - out["displacement"] / out["simple_displacement"])
    assert gaps[0] > gaps[1] > gaps[2] > 0.0
    assert gaps[2] < 0.002


def test_relief_valve_at_its_lowest_setting_just_closes():
    valve = {"pressure_rise": "15 bar", "reseat_ratio": 0.85, "working_pressure": "160 bar"}
    lowest = _run("F-4104", full_flow_pressure="250 bar", **valve)["least_full_flow_pressure"]
    assert _run("F-4104", full_flow_pressure=f"{lowest} bar", **valve)["margin_to_reseat"] == pytest.approx(
        0.0, abs=1e-9
    )


def test_directional_valve_loss_is_the_heat_of_both_paths():
    curve = {"curve_flow": "50 L/min", "inlet_drop": "3 bar", "return_drop": "4 bar"}
    for direction in ("extending", "retracting"):
        out = _run("F-4301", pump_flow="35 L/min", area_ratio=1.6, direction=direction, **curve)
        heat = (35.0 * out["inlet_loss"] + out["return_flow"] * out["return_loss"]) / 600.0
        assert out["power_loss"] == pytest.approx(heat)


def test_tube_with_the_needed_wall_is_used_fully():
    tube = {"outside_diameter": "25 mm", "yield_strength": "235 MPa", "safety_factor": 2, "bend_radius": "60 mm"}
    first = _run("F-5007", wall="3 mm", pressure="180 bar", **tube)
    again = _run("F-5007", wall=f"{first['needed_wall']} mm", pressure="180 bar", **tube)
    assert again["use"] == pytest.approx(1.0)


def test_hose_loses_as_much_as_a_longer_hose_without_steps():
    hose = {"flow": "80 L/min", "bore": "16 mm", "kinematic_viscosity": "25 mm**2/s"}
    real = _run("F-5108", length="1.5 m", fitting_bore="12 mm", **hose)
    longer = f"{1.5 + real['equivalent_length']} m"
    smooth = _run("F-5108", length=longer, fitting_bore="16 mm", **hose)
    assert smooth["total_loss"] == pytest.approx(real["total_loss"])


def test_longest_air_tube_has_the_wanted_conductance():
    tube = {"inside_diameter": "5 mm", "material": "steel"}
    longest = _run("F-9208", length="1 m", wanted_conductance="1.2 L/(s*bar)", **tube)["longest_length"]
    assert _run("F-9208", length=f"{longest} m", **tube)["conductance"] == pytest.approx(1.2)


def test_air_tube_passes_less_when_longer_and_more_when_wider():
    values = [_run("F-9208", inside_diameter=f"{d} mm", length="3 m")["conductance"] for d in (4, 6, 8)]
    assert values == sorted(values)
    assert _run("F-9208", inside_diameter="6 mm", length="6 m")["conductance"] < values[1]
