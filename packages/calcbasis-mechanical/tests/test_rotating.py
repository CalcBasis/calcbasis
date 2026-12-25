import math

import calcbasis_mechanical  # noqa: F401
import pytest
from calcbasis import api


def _run(calc, **inputs):
    result = api.run_calculation(f"mechanical/{calc}", inputs)
    assert result["status"] == "ok", result
    return {k: v["value"] for k, v in {**result["results"], **result["intermediates"]}.items()}


@pytest.mark.parametrize("system", ("nq", "china_ns", "us_ns", "japan_ns", "type_number"))
def test_specific_speed_survives_a_round_trip(system):
    there = _run("Q-1005", specific_speed=40.0, system="nq")
    back = _run("Q-1005", specific_speed=there[system], system=system)
    assert back["nq"] == pytest.approx(40.0, rel=1e-9)


def test_speed_and_flow_are_inverse_on_a_system_curve():
    pump = {
        "static_head": "20 m",
        "shutoff_head": "50 m",
        "full_flow": "200 m**3/h",
        "full_head": "40 m",
        "full_speed": "1450 rpm",
    }
    for flow in (5.0, 30.0, 120.0, 200.0, 230.0):
        speed = _run("Q-2003", flow=f"{flow} m**3/h", **pump)["speed_needed"]
        assert _run("Q-2003", speed=f"{speed:.15g} rpm", **pump)["flow_delivered"] == pytest.approx(flow, abs=1e-3)


@pytest.mark.parametrize("ratio", (1.05, 2.0, 6.0))
def test_two_efficiencies_agree_between_calculations(ratio):
    work = _run(
        "Q-7001",
        suction_pressure="100 kPa",
        discharge_pressure=f"{100 * ratio} kPa",
        suction_temperature="20 degC",
        molar_mass="28.96 g/mol",
        heat_capacity_ratio=1.4,
        polytropic_efficiency=0.78,
    )
    both = _run(
        "Q-7002",
        pressure_ratio=ratio,
        heat_capacity_ratio=1.4,
        suction_temperature="20 degC",
        discharge_temperature=f"{work['discharge_temperature']:.15g} degC",
    )
    assert both["polytropic_result"] == pytest.approx(0.78, rel=1e-6)
    assert both["isentropic_result"] == pytest.approx(work["isentropic_result"], rel=1e-6)
    assert work["isothermal_work"] < work["isentropic_work"] < work["polytropic_work"] < work["work"]


def test_stages_add_up_to_the_pressure_ratio():
    given = {
        "suction_pressure": "100 kPa",
        "discharge_pressure": "4000 kPa",
        "suction_temperature": "15 degC",
        "intercooled_temperature": "40 degC",
        "molar_mass": "28.96 g/mol",
        "heat_capacity_ratio": 1.4,
        "polytropic_efficiency": 0.8,
        "cooler_loss": 0.03,
    }
    for n in (2, 3, 5):
        r = _run("Q-7009", stages=n, **given)
        total = r["first_stage_ratio"] * r["later_stage_ratio"] ** (n - 1) * 0.97 ** (n - 1)
        assert total == pytest.approx(40.0, rel=1e-9)
    # The stages found for a temperature limit are the fewest that hold it.
    found = _run("Q-7009", temperature_limit="160 degC", **given)
    assert found["discharge_temperature"] <= 160.0
    fewer = _run("Q-7009", stages=found["stage_count"] - 1, **given)
    assert fewer["discharge_temperature"] > 160.0


@pytest.mark.parametrize("basis", ("normal", "standard_15c", "standard_20c", "standard_60f"))
def test_gas_flow_round_trip(basis):
    state = {"suction_pressure": "95 kPa", "suction_temperature": "30 degC", "relative_humidity": 0.7}
    out = {"normal": "normal_flow", "standard_15c": "standard_flow_15c"}
    out |= {"standard_20c": "standard_flow_20c", "standard_60f": "standard_flow_60f"}
    there = _run("Q-7008", flow="500 m**3/h", basis="actual", **state)
    back = _run("Q-7008", flow=f"{there[out[basis]]:.15g} m**3/h", basis=basis, **state)
    assert back["actual_flow"] == pytest.approx(500.0, rel=1e-9)


def test_inflow_of_half_the_pump_flow_gives_the_most_starts():
    def starts(inflow):
        return _run("Q-5001", pump_flow="100 m**3/h", active_volume="3 m**3", inflow=f"{inflow} m**3/h")[
            "starts_at_inflow"
        ]

    assert max(range(10, 100, 10), key=starts) == 50


def test_ripple_of_plunger_pumps_matches_the_summed_flow():
    for cylinders in (1, 2, 3, 4, 5, 6, 7):
        flows = [
            sum(max(0.0, math.sin(2.0 * math.pi * (i / 5040 + j / cylinders))) for j in range(cylinders))
            for i in range(5040)
        ]
        mean = sum(flows) / len(flows)
        r = _run("Q-4001", bore="50 mm", stroke="80 mm", cylinders=cylinders, speed="300 rpm")
        assert r["peak_ratio"] == pytest.approx(max(flows) / mean, rel=1e-5)
        assert r["flow_ripple"] == pytest.approx((max(flows) - min(flows)) / mean, rel=1e-5)


@pytest.mark.parametrize("static", (0.0, 10.0, 25.0))
@pytest.mark.parametrize("share", (0.4, 0.6, 0.8, 0.95))
def test_speed_control_never_takes_more_than_throttling(static, share):
    r = _run(
        "Q-1105",
        static_head=f"{static} m",
        shutoff_head="50 m",
        full_flow="200 m**3/h",
        full_head="40 m",
        full_efficiency=0.8,
        flow=f"{200 * share} m**3/h",
        density="1000 kg/m**3",
    )
    assert r["speed_power"] < r["throttle_power"]
    assert r["bypass_pump_flow"] > 200.0


def test_cylinder_size_and_capacity_are_inverse():
    gas = {"suction_pressure": "120 kPa", "discharge_pressure": "420 kPa", "suction_temperature": "35 degC"}
    machine = {"stroke": "200 mm", "speed": "600 rpm", "rod_diameter": "50 mm", "acting": "double", "cylinders": 2}
    loss = {"clearance": 0.12, "expansion_exponent": 1.3, "other_losses": 0.04}
    bore = _run("Q-8003", normal_flow="900 m**3/h", **gas, **machine, **loss)["bore"]
    back = _run("Q-8002", bore=f"{bore:.15g} mm", heat_capacity_ratio=1.4, **gas, **machine, **loss)
    assert back["normal_flow"] == pytest.approx(900.0, rel=1e-9)


def test_volume_ratio_of_one_is_a_lobe_blower():
    r = _run("Q-8103", suction_pressure="100 kPa", discharge_pressure="160 kPa", volume_ratio=1, exponent=1.4)
    assert r["work_factor"] == pytest.approx(0.6, rel=1e-12)
    best = _run(
        "Q-8103",
        suction_pressure="100 kPa",
        discharge_pressure="160 kPa",
        volume_ratio=r["matching_ratio"],
        exponent=1.4,
    )
    assert best["adiabatic_share"] == pytest.approx(1.0, rel=1e-9)


def test_expander_gives_back_the_work_of_the_compressor():
    gas = {"molar_mass": "28.9647 g/mol", "heat_capacity_ratio": 1.4, "isentropic_efficiency": 1.0}
    up = _run("Q-7001", suction_pressure="100 kPa", discharge_pressure="500 kPa", suction_temperature="20 degC", **gas)
    down = _run(
        "Q-9001",
        mass_flow="1000 kg/hour",
        inlet_pressure="500 kPa",
        outlet_pressure="100 kPa",
        inlet_temperature=f"{up['discharge_temperature']:.15g} degC",
        **gas,
    )
    assert down["work"] == pytest.approx(up["work"], rel=1e-9)
    assert down["outlet_temperature"] == pytest.approx(20.0, abs=1e-6)


def test_duct_of_a_square_section_is_wider_than_none():
    flow = {"flow": "3000 m**3/h", "friction_rate": "0.8 Pa/m", "roughness": "0.15 mm"}
    round_duct = _run("Q-6105", **flow)
    width = _run("Q-6105", height=f"{round_duct['diameter']:.12g} mm", **flow)["width"]
    # A square of the same hydraulic diameter has more area, so less width is enough.
    assert width < round_duct["diameter"]


def test_equal_pumps_in_parallel_share_the_flow():
    pump = {"shutoff_head": "40 m", "flow": "100 m**3/h", "head": "32 m"}
    r = _run(
        "Q-2006", pumps=[pump] * 3, static_head="10 m", system_flow="200 m**3/h", system_loss="8 m", least_share=0.1
    )
    assert r["first_pump_flow"] == pytest.approx(r["flow"] / 3.0, rel=1e-9)
    assert r["flow_without_weakest"] < r["flow"]


def test_added_clearance_and_wanted_share_are_inverse():
    gas = {"suction_pressure": "200 kPa", "discharge_pressure": "700 kPa", "clearance": 0.12, "expansion_exponent": 1.3}
    added = _run("Q-8009", capacity_share=0.6, **gas)["pocket_clearance"]
    assert _run("Q-8009", added_clearance=added, **gas)["share"] == pytest.approx(0.6, rel=1e-12)


def test_solar_pump_volume_and_array_are_inverse():
    site = {"head": "30 m", "sun_energy": "5 kW*hour/m**2", "pump_set_efficiency": 0.45, "array_factor": 0.8}
    power = _run("Q-4207", daily_volume="35 m**3", **site)["required_array_power"]
    assert _run("Q-4207", array_power=f"{power:.15g} kW", **site)["water_per_day"] == pytest.approx(35.0, rel=1e-12)


def test_rise_test_gives_the_leak_of_the_pump_down():
    leak = _run("Q-8307", volume="2 m**3", start_pressure="100 Pa", end_pressure="700 Pa", duration="20 min")[
        "leak_rate"
    ]
    down = _run(
        "Q-8301",
        volume="2 m**3",
        pump_speed="90 m**3/h",
        start_pressure="100000 Pa",
        end_pressure="1000 Pa",
        leak_rate=f"{leak:.15g} Pa*m**3/s",
    )
    assert down["final_pressure"] == pytest.approx(leak / (90.0 / 3600.0), rel=1e-12)
    assert down["time"] > down["time_tight"]


@pytest.mark.parametrize("plungers", (3, 5, 7, 9))
def test_odd_numbers_of_plungers_pulsate_less(plungers):
    odd = _run("Q-4003", cylinders=plungers)["pulsation"]
    assert odd < _run("Q-4003", cylinders=plungers + 1)["pulsation"]


def test_internal_rate_leaves_no_present_value():
    saving = {"investment": 9000, "energy_saved": "20000 kW*hour", "energy_price": 0.15, "years": 8}
    rate = _run("Q-1108", interest=0.05, **saving)["internal_rate"]
    assert _run("Q-1108", interest=rate, **saving)["net_present_value"] == pytest.approx(0.0, abs=1e-6)


def test_static_regain_covers_the_loss_of_the_section():
    air = {"flow": "5000 m**3/h", "roughness": "0.15 mm"}
    r = _run("Q-6106", upstream_velocity="10 m/s", length="12 m", regain_factor=0.8, loss_factor=0.2, **air)
    row = {"flow": "5000 m**3/h", "diameter": f"{r['diameter']:.12g} mm", "length": "12 m", "loss_factor": 0.2}
    loss = _run("Q-6104", round_sections=[row | {"equipment_loss": "0 Pa"}], roughness="0.15 mm")["total_loss"]
    assert loss == pytest.approx(r["static_regain"], rel=1e-6)


def test_motor_is_fully_loaded_at_the_speed_given():
    load = {"load_power": "18 kW", "load_speed": "980 rpm", "motor_speed": "1480 rpm", "motor_frequency": "50 Hz"}
    for rating in ("37 kW", "75 kW"):
        limit = _run("Q-9106", largest_speed="980 rpm", motor_rating=rating, **load)["speed_at_full_load"]
        at = _run("Q-9106", largest_speed=f"{limit:.15g} rpm", motor_rating=rating, **load)
        assert at["motor_load"] == pytest.approx(1.0, rel=1e-9)


def test_more_plungers_need_less_acceleration_head():
    line = {"pipe_length": "8 m", "pipe_diameter": "100 mm", "surface_pressure": "101.325 kPa", "suction_height": "3 m"}
    rest = {"flow": "15 m**3/h", "speed": "150 rpm", "friction_loss": "0 m", "vapour_pressure": "2 kPa"}
    one, three = (
        _run("Q-4005", cylinders=n, density="1000 kg/m**3", **line, **rest)["acceleration_head"] for n in (1, 3)
    )
    assert three == pytest.approx(one / 6.0, rel=1e-9)


def test_volute_rules_agree_far_from_the_axis():
    # with a large base circle the swirl velocity hardly changes over the section, so both rules give one size
    vortex = _run(
        "Q-3005", flow="36 m**3/h", base_radius="100 m", method="constant_swirl_moment", swirl_moment="500 m**2/s"
    )
    steady = _run("Q-3005", flow="36 m**3/h", base_radius="100 m", method="constant_velocity", throat_velocity="5 m/s")
    assert vortex["throat_area"] == pytest.approx(steady["throat_area"], rel=1e-3)


def test_wear_ring_friction_is_that_of_the_friction_factor_module():
    water = {"density": "998 kg/m**3", "viscosity": "1 mPa*s"}
    ring = {"ring_diameter": "200 mm", "clearance": "0.3 mm", "length": "25 mm", "roughness": "0.003 mm"}
    r = _run("Q-3009", pressure_difference="500 kPa", **water, **ring)
    loss = 0.5 * 998.0 * r["gap_velocity"] ** 2 * (1.5 + r["friction_factor"] * 25.0 / 0.6)
    assert loss == pytest.approx(500e3, rel=1e-9)


def test_crank_torque_gives_the_power_of_the_flow():
    pump = {"cylinders": 5, "stroke": "100 mm", "speed": "250 rpm"}
    r = _run(
        "Q-4004",
        plunger_diameter="50 mm",
        discharge_pressure="20 MPa",
        mechanical_efficiency=1.0,
        rod_ratio=0.25,
        **pump,
    )
    flow = 5 * math.pi / 4 * 0.05**2 * 0.1 * 250 / 60
    assert r["shaft_power"] == pytest.approx(20e6 * flow / 1000.0, rel=1e-12)


def test_rod_load_agrees_with_the_dead_centre_calculation():
    cylinder = {"bore": "300 mm", "rod_diameter": "70 mm", "stroke": "250 mm", "connecting_rod_length": "625 mm"}
    gas = {"suction_pressure": "500 kPa", "discharge_pressure": "1500 kPa", "moving_mass": "0 kg", "speed": "600 rpm"}
    centre = _run("Q-8006", **cylinder, **gas)
    turn = _run("Q-8007", head_clearance=0.15, crank_clearance=0.18, exponent=1.3, **cylinder, **gas)
    assert turn["gas_compression"] == pytest.approx(centre["gas_compression"], rel=1e-9)
    assert turn["gas_tension"] == pytest.approx(centre["gas_tension"], rel=1e-9)


def test_least_pump_efficiency_agrees_with_the_example_of_the_regulation_shape():
    # the surface of the regulation has its top near a specific speed of 40 to 50, whatever the flow
    def least(ns):
        head = (2900.0 * math.sqrt(100.0 / 3600.0) / ns) ** (4.0 / 3.0)
        return _run("Q-2306", pump_type="ESOB", nominal_speed="2900", flow="100 m**3/h", head=f"{head} m")[
            "least_efficiency"
        ]

    values = [least(ns) for ns in (12.0, 25.0, 45.0, 75.0)]
    assert max(values) == values[2]


def test_vacuum_pipe_joins_the_line_calculation():
    pipe = _run("Q-8302", diameter="50 mm", length="1 m", pressure="0.001 Pa", outlet_pressure="0.0001 Pa")
    # 12.1 d³/L with d and L in cm is the usual value for air at 20 °C
    assert pipe["molecular_conductance"] == pytest.approx(12.1 * 5.0**3 / 100.0, rel=2e-3)
    assert pipe["entry_conductance"] == pytest.approx(11.6 * math.pi / 4.0 * 25.0, rel=3e-3)
    assert pipe["conductance_litres"] < pipe["molecular_conductance"]


def test_laminar_vacuum_pipe_is_that_of_the_text_book():
    pipe = _run("Q-8302", diameter="25 mm", length="2 m", pressure="300 Pa", outlet_pressure="250 Pa")
    # 135 d⁴/L·p with cm and mbar for air at 20 °C
    assert pipe["laminar_conductance"] == pytest.approx(135.0 * 2.5**4 / 200.0 * 2.75, rel=5e-3)


def test_compressor_curve_uses_the_same_compression_as_the_basic_module():
    curve = [{"flow": f"{q} m**3/h", "work": "55 kJ/kg", "efficiency": 0.8} for q in (8000, 12000)]
    gas = {"inlet_temperature": "30 degC", "molar_mass": "20 g/mol", "heat_capacity_ratio": 1.27}
    r = _run(
        "Q-7103",
        points=curve,
        reference_speed="10000 rpm",
        speed="10000 rpm",
        flow="10000 m**3/h",
        inlet_pressure="1000 kPa",
        **gas,
    )
    e = 0.27 / 1.27 / 0.8
    work = 8.314462618 * 303.15 / 20.0 / e * (r["pressure_ratio"] ** e - 1.0)
    assert work == pytest.approx(55.0, rel=1e-9)


def test_load_profile_of_one_state_is_the_power_chain():
    row = {"flow": "100 m**3/h", "head": "40 m", "efficiency": 0.78, "hours": "8000 hour"}
    r = _run("Q-1104", states=[row], density="998 kg/m**3", motor_efficiency=0.93)
    assert r["energy"] == pytest.approx(8000.0 * r["largest_power"], rel=1e-12)
    assert r["mean_pump_efficiency"] == pytest.approx(0.78, rel=1e-12)


def test_thermodynamic_method_agrees_with_the_heating_of_the_pump():
    # the losses of a pump of 80 % on 300 m: g·H·(1/η − 1)/c_p, plus the small heating by compression
    r = _run(
        "Q-1103",
        inlet_pressure="200 kPa",
        outlet_pressure=f"{200.0 + 998.2 * 9.80665 * 0.3} kPa",
        inlet_temperature="20 degC",
        temperature_rise="0.2 K",
    )
    assert r["head"] == pytest.approx(300.0, rel=2e-3)
    losses = 9.80665 * r["head"] * (1.0 / r["efficiency"] - 1.0) / 4184.0
    assert losses + r["rise_without_loss"] == pytest.approx(0.2, rel=2e-3)


def test_balance_drum_leaks_like_a_wear_ring():
    gap = {"clearance": "0.3 mm", "length": "200 mm", "density": "998 kg/m**3", "viscosity": "1 mPa*s"}
    gap["pressure_difference"] = "8000 kPa"
    drum = _run("Q-3103", thrust="320 kN", hub_diameter="120 mm", drum_diameter="250 mm", **gap)
    ring = _run("Q-3009", ring_diameter="250 mm", **gap)
    assert drum["leakage"] == pytest.approx(ring["leakage"], rel=1e-12)


def test_priming_time_grows_with_the_lift_and_falls_with_the_air_flow():
    base = {"pipe_diameter": "100 mm", "rising_length": "10.4 m", "air_flow": "20 m**3/h"}
    times = [_run("Q-4206", lift=f"{h} m", **base)["priming_time"] for h in (2.0, 6.0, 10.0, 10.3)]
    assert times == sorted(times)
    fast = _run("Q-4206", lift="10 m", **(base | {"air_flow": "40 m**3/h"}))["priming_time"]
    assert fast == pytest.approx(times[2] / 2.0, rel=1e-12)


def test_mixing_in_the_common_pipe_keeps_the_heat():
    for flow in (250.0, 400.0, 600.0):
        r = _run(
            "Q-5202",
            primary_flow="200 m**3/h",
            machines=2,
            secondary_flow=f"{flow} m**3/h",
            machine_outlet_temperature="6 degC",
            load_return_temperature="12 degC",
        )
        at_load = 1000.0 * 4.19 * flow / 3600.0 * (12.0 - r["supply_temperature"])
        assert at_load == pytest.approx(r["duty"], rel=1e-9)


def test_steam_turbine_gives_the_energy_that_leaves_the_steam():
    r = _run(
        "Q-9005",
        shaft_power="1000 kW",
        inlet_pressure="4000 kPa",
        inlet_temperature="400 degC",
        exhaust_pressure="500 kPa",
        isentropic_efficiency=0.6,
    )
    # IF97: 3214.4 kJ/kg at 40 bar and 400 °C
    assert r["exhaust_enthalpy"] + r["enthalpy_drop"] == pytest.approx(3214.4, abs=0.1)
    assert r["steam_flow"] / 3600.0 * r["enthalpy_drop"] == pytest.approx(1000.0, rel=1e-12)


def test_jet_pump_loses_efficiency_on_both_sides_of_the_best_flow_ratio():
    base = {"drive_pressure": "600 kPa", "suction_pressure": "100 kPa", "area_ratio": 0.25}
    base |= {"density": "998 kg/m**3", "vapour_pressure": "2.3 kPa"}
    best = _run("Q-4201", flow_ratio=1.0, **base)
    top = _run("Q-4201", flow_ratio=best["best_flow_ratio"], **base)["efficiency"]
    assert top == pytest.approx(best["best_efficiency"], rel=1e-9)
    for factor in (0.9, 1.1):
        assert _run("Q-4201", flow_ratio=factor * best["best_flow_ratio"], **base)["efficiency"] < top


def test_european_fan_lines_meet_near_ten_kilowatts():
    # the two lines of the regulation differ by less than a tenth of a percentage point at 10 kW
    low = _run("Q-6302", fan_type="axial", input_power="9.999999 kW")["least_efficiency"]
    high = _run("Q-6302", fan_type="axial", input_power="10 kW")["least_efficiency"]
    assert low == pytest.approx(high, abs=1e-3)


def test_bend_components_make_up_the_bend_force():
    for angle in (30, 90, 135, 180):
        r = _run("Q-6112", pressure="3000 Pa", diameter="800 mm", flow="30000 m**3/h", bend_angle=f"{angle} deg")
        assert math.hypot(r["bend_force_along"], r["bend_force_across"]) == pytest.approx(r["bend_force"], rel=1e-12)


def test_axial_fan_thrust_times_velocity_is_the_useful_power_without_hub():
    # a thin hub and no losses: thrust · axial velocity = flow · pressure rise = power of the rotor
    r = _run(
        "Q-6205",
        tip_diameter="1000 mm",
        hub_diameter="1 mm",
        flow="40000 m**3/h",
        total_rise="300 Pa",
        hydraulic_efficiency=0.999999,
        speed="1450 rpm",
        blades=8,
    )
    assert r["thrust"] * r["axial_velocity"] / 1000.0 == pytest.approx(r["power"], rel=1e-5)


def test_room_sound_is_never_below_the_open_air_level():
    walls = [{"area": "300 m**2", "absorption": 0.1}]
    for distance in (1, 5, 20):
        r = _run("Q-9205", power_level="95 dB", distance=f"{distance} m", surfaces=walls)
        assert r["level"] > max(r["direct_level"], r["reverberant_level"])


def test_fan_laws_go_back_to_the_start():
    there = _run("Q-6003", flow="10000 m**3/h", pressure="800 Pa", power="3 kW", speed="1000 rpm", new_speed="1130 rpm")
    back = _run(
        "Q-6003",
        flow=f"{there['new_flow']} m**3/h",
        pressure=f"{there['new_pressure']} Pa",
        power=f"{there['new_power']} kW",
        speed="1130 rpm",
        new_speed="1000 rpm",
    )
    assert back["new_power"] == pytest.approx(3.0, rel=1e-12)
    assert back["sound_change"] == pytest.approx(-there["sound_change"], rel=1e-12)


def test_opposed_stages_cancel_the_thrust():
    base = {"stage_pressure": "500 kPa", "seal_diameter": "200 mm", "hub_diameter": "90 mm"}
    assert _run("Q-3104", stages=4, opposed_stages=4, **base)["bearing_load"] == pytest.approx(0.0, abs=1e-12)


def test_vaneless_diffusers_in_a_row_equal_one_long_diffuser():
    k = 1.33
    whole = _run("Q-7303", inlet_mach=0.95, inlet_angle="28 deg", radius_ratio=1.8, heat_capacity_ratio=k)
    first = _run("Q-7303", inlet_mach=0.95, inlet_angle="28 deg", radius_ratio=1.2, heat_capacity_ratio=k)
    second = _run(
        "Q-7303",
        inlet_mach=first["outlet_mach"],
        inlet_angle=f"{first['outlet_angle']} deg",
        radius_ratio=1.5,
        heat_capacity_ratio=k,
    )
    assert second["outlet_mach"] == pytest.approx(whole["outlet_mach"], rel=1e-9)
    assert first["pressure_ratio"] * second["pressure_ratio"] == pytest.approx(whole["pressure_ratio"], rel=1e-9)


def test_diffuser_follows_the_impeller():
    # the state behind the impeller of Q-7301 brought to rest again gives its total pressure
    wheel = _run(
        "Q-7301",
        mass_flow="18000 kg/hour",
        diameter="400 mm",
        speed="15000 rpm",
        blade_angle="50 deg",
        slip_factor=0.88,
        flow_ratio=0.28,
        inlet_pressure="100 kPa",
        inlet_temperature="20 degC",
        heat_capacity_ratio=1.4,
        molar_mass="28.96 g/mol",
        efficiency=0.88,
    )
    total = wheel["static_pressure"] * (1.0 + 0.2 * wheel["outlet_mach"] ** 2) ** 3.5
    assert total == pytest.approx(100.0 * wheel["total_pressure_ratio"], rel=1e-12)


def test_indicated_work_agrees_with_the_flywheel_calculation():
    base = {"bore": "250 mm", "stroke": "180 mm", "rod_length": "450 mm", "clearance": 0.08}
    base |= {"suction_pressure": "100 kPa", "discharge_pressure": "400 kPa", "speed": "500 rpm"}
    one = _run("Q-8005", compression_exponent=1.3, **base)
    two = _run("Q-8008", exponent=1.3, acting="single", cranks=[{"angle": "0 deg"}], irregularity=0.02, **base)
    assert two["work_per_turn"] == pytest.approx(one["work"], rel=1e-12)


def test_moving_masses_do_no_work_over_a_turn():
    base = {"bore": "250 mm", "stroke": "180 mm", "rod_length": "450 mm", "clearance": 0.08, "exponent": 1.3}
    base |= {"suction_pressure": "100 kPa", "discharge_pressure": "400 kPa", "speed": "500 rpm", "irregularity": 0.02}
    light = _run("Q-8008", acting="double", cranks=[{"angle": "0 deg"}], **base)
    heavy = _run("Q-8008", acting="double", cranks=[{"angle": "0 deg"}], moving_mass="80 kg", **base)
    assert heavy["work_per_turn"] == pytest.approx(light["work_per_turn"], rel=1e-12)
    assert heavy["energy_swing"] != pytest.approx(light["energy_swing"], rel=1e-3)


def test_ram_with_many_waves_gives_the_energy_of_a_rigid_column():
    # with many pressure waves the lifted volume times the head difference equals the kinetic energy of the column
    r = _run(
        "Q-4205",
        drive_head="2 m",
        delivery_head="6 m",
        pipe_length="20 m",
        pipe_diameter="100 mm",
        steady_velocity="3 m/s",
        closing_velocity="2 m/s",
    )
    lifted = r["daily_volume"] / (1440.0 * r["beats"])
    area = math.pi / 4.0 * 0.1**2
    assert r["delivery_steps"] > 20
    assert lifted == pytest.approx(area * 20.0 * 2.0**2 / (2.0 * 9.80665 * 4.0), rel=1e-3)


def test_recycle_brings_the_machine_to_its_control_line():
    r = _run(
        "Q-7202",
        surge_flow="8000 m**3/h",
        net_mass_flow="30000 kg/hour",
        suction_pressure="500 kPa",
        suction_temperature="25 degC",
        recycle_temperature="45 degC",
        molar_mass="28.96 g/mol",
    )
    density = 500.0 * 28.96 / (8.314462618 * (r["mixed_temperature"] + 273.15))
    assert r["suction_mass_flow"] / density == pytest.approx(r["control_flow"], rel=1e-9)


def test_more_vanes_raise_the_displacement():
    base = {"cylinder_diameter": "200 mm", "rotor_diameter": "170 mm", "length": "250 mm", "outlet_angle": "40 deg"}
    base |= {"speed": "1450 rpm", "volumetric_efficiency": 0.9, "exponent": 1.3}
    sizes = [_run("Q-8105", vanes=z, **base)["displacement"] for z in (4, 6, 8, 12)]
    assert sizes == sorted(sizes)


def test_polytropic_work_lies_between_the_isentropic_and_the_real_work():
    r = _run(
        "Q-7004",
        suction_pressure="100 kPa",
        discharge_pressure="300 kPa",
        suction_volume="0.8 m**3/kg",
        discharge_volume="0.39 m**3/kg",
        isentropic_volume=f"{0.8 * 3 ** (-1 / 1.4)} m**3/kg",
        suction_enthalpy="280 kJ/kg",
        discharge_enthalpy=f"{3.5 * 300 * 0.39} kJ/kg",
        isentropic_enthalpy=f"{3.5 * 300 * 0.8 * 3 ** (-1 / 1.4)} kJ/kg",
    )
    assert r["isentropic_efficiency"] < r["polytropic_efficiency"] < 1.0


def test_storage_keeps_the_water_balance():
    inflow = [
        {"time": f"{t} min", "flow": f"{q} m**3/h"} for t, q in ((0, 100), (20, 900), (50, 1500), (90, 300), (300, 0))
    ]
    pumps = [
        {"flow": "350 m**3/h", "start_volume": "15 m**3", "stop_volume": "3 m**3"},
        {"flow": "350 m**3/h", "start_volume": "40 m**3", "stop_volume": "10 m**3"},
        {"flow": "350 m**3/h", "start_volume": "60 m**3", "stop_volume": "20 m**3"},
    ]
    r = _run("Q-5005", inflow=inflow, pumps=pumps, capacity="120 m**3", initial_volume="8 m**3")
    assert r["spilled_volume"] > 0.0
    left = 8.0 + r["inflow_volume"] - r["pumped_volume"] - r["spilled_volume"]
    assert r["final_volume"] == pytest.approx(left, abs=1e-6)


def test_ejector_draws_less_against_a_higher_back_pressure():
    base = {"primary_flow": "300 m**3/h", "nozzle_diameter": "50 mm", "tube_diameter": "120 mm", "recovery": 0.7}
    flows = [_run("Q-8404", back_pressure=f"{p} Pa", **base)["entrained_flow"] for p in (0, 50, 100, 200)]
    assert flows == sorted(flows, reverse=True)


def test_compressor_stages_keep_the_work_and_the_tip_speed_limit():
    for limit in (180, 240, 330):
        r = _run(
            "Q-7101",
            suction_flow="8000 m**3/h",
            polytropic_work="95 kJ/kg",
            head_coefficient=0.48,
            flow_coefficient=0.07,
            largest_tip_speed=f"{limit} m/s",
            suction_temperature="30 degC",
            molar_mass="19 g/mol",
            heat_capacity_ratio=1.27,
            polytropic_efficiency=0.79,
        )
        assert r["tip_speed"] <= limit * (1.0 + 1e-12)
        assert r["stages"] * 0.48 * r["tip_speed"] ** 2 == pytest.approx(95000.0, rel=1e-9)


def test_disc_friction_regimes_meet_without_a_jump():
    base = {"disc_diameter": "300 mm", "gap": "5 mm", "density": "900 kg/m**3", "viscosity": "60 mPa*s"}
    runs = [_run("Q-3008", speed=f"{30.0 * 1.02**i} rpm", **base) for i in range(320)]
    assert {r["regime"] for r in runs} >= {1, 2, 3}
    for slow, fast in zip(runs, runs[1:], strict=False):
        assert 1.0 < fast["torque"] / slow["torque"] < 1.05


def test_equivalent_duct_goes_back_and_forth():
    for shape in ("rectangular", "flat_oval"):
        there = _run("Q-6102", shape=shape, height="250 mm", width="700 mm")
        back = _run("Q-6102", shape=shape, height="250 mm", equivalent_diameter=f"{there['diameter']!r} mm")
        assert back["duct_width"] == pytest.approx(700.0, rel=1e-9)


def test_surge_disturbance_changes_sign_at_the_dynamic_limit():
    base = {
        "tip_speed": "300 m/s",
        "sound_speed": "340 m/s",
        "plenum_volume": "1.2 m**3",
        "duct_area": "0.02 m**2",
        "duct_length": "2 m",
        "throttle_slope": 5.0,
    }
    limit = _run("Q-7205", compressor_slope=0.1, **base)["dynamic_limit"]
    assert _run("Q-7205", compressor_slope=0.99 * limit, **base)["growth_rate"] < 0.0
    assert _run("Q-7205", compressor_slope=1.01 * limit, **base)["growth_rate"] > 0.0


def test_pump_runs_where_the_curves_cross():
    base = {"duty_flow": "80 m**3/h", "static_head": "12 m", "friction_head": "9 m", "flow_margin": 1.15}
    r = _run("Q-2001", pump_head="27 m", shutoff_head="33 m", **base)
    system = 12.0 + 9.0 * (r["running_flow"] / 80.0) ** 2
    pump = 33.0 - 6.0 * (r["running_flow"] / r["rated_flow"]) ** 2
    assert r["running_head"] == pytest.approx(system, rel=1e-12) == pytest.approx(pump, rel=1e-12)


def test_inducer_diameter_is_the_best_one():
    r = _run("Q-2108", flow="120 m**3/h", speed="3550 rpm", npsh="2 m", hub_ratio=0.25)
    back = _run(
        "Q-2108",
        flow="120 m**3/h",
        speed="3550 rpm",
        npsh="2 m",
        hub_ratio=0.25,
        known_cavitation_number=r["cavitation_number"],
    )
    assert back["least_npsh"] == pytest.approx(2.0, rel=1e-9)
    assert back["least_diameter"] == pytest.approx(r["tip_diameter"], rel=1e-9)


def test_impeller_eye_is_at_the_least_npsh():
    base = {"flow": "150 m**3/h", "speed": "1480 rpm", "hub_diameter": "40 mm", "velocity_coefficient": 1.2}
    best = _run("Q-3001", blade_coefficient=0.25, **base)
    for factor in (0.97, 1.03):
        other = _run("Q-3001", blade_coefficient=0.25, eye_diameter=f"{factor * best['best_diameter']} mm", **base)
        assert other["npsh"] > best["npsh"]


def test_air_lift_needs_less_air_with_more_submergence():
    base = {"water_flow": "20 m**3/h", "diameter": "100 mm", "lift": "3 m"}
    air = [_run("Q-4204", submergence=f"{s} m", **base)["air_flow"] for s in (4, 6, 8, 10)]
    assert air == sorted(air, reverse=True)


def test_repeated_motor_starts_settle_at_the_limit():
    r = _run(
        "Q-9105",
        inertia="2 kg*m**2",
        speed="1480 rpm",
        motor_torque="500 N*m",
        load_torque="100 N*m",
        rotor_heat_capacity="8 kJ/K",
        allowed_rise="70 delta_degC",
        cooling_time="25 min",
    )
    rise = 0.0
    for _ in range(500):
        peak = rise + r["rotor_rise"]
        rise = peak * math.exp(-r["time_between_starts"] / 25.0)
    assert peak == pytest.approx(70.0, rel=1e-9)


def test_npsh_keeps_the_suction_specific_speed():
    a = _run("Q-2104", flow="80 m**3/h", speed="1450 rpm", npsh="2 m", new_speed="1900 rpm")
    b = _run("Q-2104", flow=f"{a['new_flow']} m**3/h", speed="1900 rpm", npsh=f"{a['new_npsh']} m")
    assert b["suction_specific_speed"] == pytest.approx(a["suction_specific_speed"], rel=1e-12)


def test_impeller_size_agrees_with_the_velocity_triangle():
    r = _run(
        "Q-3004",
        flow="100 m**3/h",
        head="50 m",
        speed="2950 rpm",
        blades=6,
        blade_angle="25 deg",
        flow_coefficient=0.11,
        hydraulic_efficiency=0.85,
    )
    back = _run(
        "Q-3002",
        outlet_diameter=f"{r['outlet_diameter']} mm",
        outlet_width=f"{r['outlet_width']} mm",
        blade_angle="25 deg",
        flow="100 m**3/h",
        speed="2950 rpm",
        slip_factor=r["slip_factor"],
        hydraulic_efficiency=0.85,
    )
    assert back["head"] == pytest.approx(50.0, rel=1e-9)


def test_ejector_works_both_ways():
    base = {
        "motive_flow": "500 kg/hour",
        "motive_pressure": "800 kPa",
        "motive_temperature": "200 degC",
        "motive_heat_ratio": 1.3,
        "motive_molar_mass": "18 g/mol",
        "suction_pressure": "10 kPa",
        "suction_temperature": "50 degC",
        "suction_heat_ratio": 1.4,
        "suction_molar_mass": "29 g/mol",
        "nozzle_efficiency": 0.9,
        "mixing_efficiency": 0.85,
        "diffuser_efficiency": 0.8,
    }
    ends = [_run("Q-8401", entrainment=w, **base)["reached_pressure"] for w in (0.1, 0.3, 0.6, 1.0, 2.0)]
    assert ends == sorted(ends, reverse=True)
    back = _run("Q-8401", discharge_pressure=f"{ends[2]} kPa", **base)
    assert back["entrainment_ratio"] == pytest.approx(0.6, rel=1e-6)


def test_two_silencers_in_a_row_add_up():
    fan = {f"fan_{b}": "90 dB" for b in (63, 125, 250, 500, 1000, 2000, 4000, 8000)}
    one = _run("Q-9206", silencer="low_3ft", **fan)
    row = {k: f"{one[k]} dB" for k in one if k.startswith("loss_")}
    two = _run("Q-9206", silencer="low_3ft", other_losses=[row], **fan)
    assert two["loss_1000"] == pytest.approx(2.0 * one["loss_1000"])


@pytest.mark.parametrize("flow", ["99.9999 m**3/h", "250 m**3/h", "3000 m**3/h"])
def test_chinese_pump_grades_are_in_order(flow):
    for kind, stages in (
        ("inline", 1),
        ("multistage", 4),
        ("petrochemical_single_stage", 1),
        ("petrochemical_multistage", 4),
    ):
        r = _run("Q-2304", pump_type=kind, flow=flow, head=f"{40 * stages} m", speed="1180 rpm", stages=stages)
        assert r["grade_1"] > r["grade_2"] > r["grade_3"]
        at_limit = _run(
            "Q-2304",
            pump_type=kind,
            flow=flow,
            head=f"{40 * stages} m",
            speed="1180 rpm",
            stages=stages,
            measured_efficiency=r["grade_2"],
        )
        assert at_limit["grade"] == 2


def test_reference_motor_curve_meets_its_plateau():
    r = [_run("Q-6303", flow="250000 m**3/h", pressure=f"{p} Pa") for p in range(1400, 1800, 5)]
    motors = [x["reference_motor_efficiency"] for x in r]
    assert motors[-1] == 0.962 and motors[0] != 0.962
    assert max(abs(a - b) for a, b in zip(motors, motors[1:], strict=False)) < 5e-4


def test_impeller_disc_agrees_with_the_machine_element():
    a = _run("Q-3208", outer_diameter="500 mm", bore="120 mm", speed="9000 rpm")
    b = _run("M-7311", outer_diameter="500 mm", bore="120 mm", speed="9000 rpm")
    assert a["bore_stress"] == pytest.approx(b["largest_hoop_stress"], rel=1e-3)


def test_cordier_numbers_agree_with_the_coefficients():
    duty = {"flow": "100 m**3/h", "head": "50 m", "speed": "2950 rpm", "impeller_diameter": "209 mm"}
    a, b = _run("Q-1002", **duty), _run("Q-1001", **duty)
    assert a["flow_coefficient"] == pytest.approx(b["flow_coefficient"], rel=1e-12)
    assert a["head_coefficient"] == pytest.approx(b["head_coefficient"], rel=1e-12)


def test_axial_pump_stage_agrees_with_the_velocity_triangles():
    stage = {
        "flow": "4600 m**3/h",
        "head": "6 m",
        "speed": "730 rpm",
        "tip_diameter": "600 mm",
        "hub_diameter": "330 mm",
        "hydraulic_efficiency": 0.88,
        "rotor_blades": 5,
        "rotor_chord": "250 mm",
    }
    a = _run("Q-3007", **stage)
    assert a["rotor_diffusion_hub"] > a["rotor_diffusion_mean"] > a["rotor_diffusion_tip"]
    assert _run("Q-3007", **stage, reaction=a["reaction_mean"])["rotor_diffusion_tip"] == pytest.approx(
        a["rotor_diffusion_tip"], rel=1e-9
    )


def test_intake_model_at_the_largest_scale_keeps_both_numbers():
    big = {"flow": "18000 m**3/h", "throat_diameter": "1400 mm"}
    scale = _run("Q-5006", **big, scale=5)["largest_scale"]
    r = _run("Q-5006", **big, scale=scale)
    assert min(r["reynolds"] / 30000, r["weber"] / 120) == pytest.approx(1, rel=1e-9)


def test_speed_control_needs_least_power_at_part_load():
    for share in (0.0, 0.3, 0.6, 0.9):
        r = _run("Q-6008", full_power="100 kW", flow_share=share)
        assert r["speed_power"] < r["vane_power"] < r["damper_power"]
