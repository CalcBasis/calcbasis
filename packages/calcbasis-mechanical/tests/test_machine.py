import math

import calcbasis_mechanical  # noqa: F401
import pytest
from calcbasis import api


def _values(result):
    assert result["status"] == "ok", result
    return {k: v["value"] for k, v in {**result["results"], **result["intermediates"]}.items()}


def _run(calc, **inputs):
    return _values(api.run_calculation(f"mechanical/{calc}", inputs))


def _link(nominal, half, coefficient=1):
    return {
        "nominal": f"{nominal} mm",
        "upper_deviation": f"{half} mm",
        "lower_deviation": f"{-half} mm",
        "coefficient": coefficient,
    }


FIT = {
    "nominal_size": "40 mm",
    "hole_upper_deviation": "25 um",
    "hole_lower_deviation": "0 um",
    "shaft_upper_deviation": "42 um",
    "shaft_lower_deviation": "26 um",
}


def test_fit_feeds_the_fit_at_temperature():
    fit = _run("M-1003", **FIT)
    warm = _run(
        "M-1014",
        nominal_size="40 mm",
        max_clearance=f"{fit['max_clearance']} mm",
        min_clearance=f"{fit['min_clearance']} mm",
        hole_expansion_coefficient="1.2e-5 1/K",
        shaft_expansion_coefficient="1.2e-5 1/K",
        hole_temperature="90 degC",
        shaft_temperature="90 degC",
    )
    # The same material at the same temperature: only the clearance itself stays.
    assert warm["clearance_change"] == pytest.approx(0.0, abs=1e-12)
    assert warm["min_clearance_operating"] == pytest.approx(fit["min_clearance"])


def test_fit_is_a_two_link_chain():
    fit = _run("M-1003", **FIT)
    links = [
        {"nominal": "40 mm", "upper_deviation": "25 um", "lower_deviation": "0 um", "coefficient": 1},
        {"nominal": "40 mm", "upper_deviation": "42 um", "lower_deviation": "26 um", "coefficient": -1},
    ]
    chain = _run("M-1010", links=links)
    assert chain["closing_max"] == pytest.approx(fit["max_clearance"])
    assert chain["closing_min"] == pytest.approx(fit["min_clearance"])
    assert chain["closing_tolerance"] == pytest.approx(fit["fit_variation"])


def test_statistical_chain_lies_inside_the_worst_case():
    links = [_link(20, 0.1), _link(30, 0.05, -1), _link(40, 0.2)]
    worst, stat = _run("M-1010", links=links), _run("M-1011", links=links)
    assert worst["closing_min"] < stat["closing_min"] < stat["closing_max"] < worst["closing_max"]
    assert stat["worst_case_tolerance"] == pytest.approx(worst["closing_tolerance"])


def test_equal_links_gain_with_the_square_root_of_their_number():
    nine = _run("M-1011", links=[_link(10, 0.1)] * 9)
    assert nine["closing_tolerance"] == pytest.approx(nine["worst_case_tolerance"] / 3)


@pytest.mark.parametrize("speed", ["1500 rpm", "1500 1/min", "1500 r/min", "25 Hz", "25 1/s", "157.0796327 rad/s"])
def test_speed_units_mean_the_same_speed(speed):
    assert _run("M-2001", power="10 kW", speed=speed)["speed"] == pytest.approx(1500.0)


def test_torque_of_m2001_round_trips():
    torque = _run("M-2001", power="7.5 kW", speed="960 rpm")["torque"]
    assert _run("M-2001", torque=f"{torque} N*m", speed="960 rpm")["power"] == pytest.approx(7.5)


@pytest.mark.parametrize("bore", ["0 mm", "30 mm"])
def test_required_diameter_puts_the_shaft_at_the_allowable_stress(bore):
    base = {"torque": "900 N*m", "allowable_shear_stress": "50 MPa"}
    ratio = float(bore.split()[0]) / 60
    needed = _run("M-2005", outer_diameter="60 mm", inner_diameter=bore, **base)["required_diameter"]
    again = _run("M-2005", outer_diameter=f"{needed} mm", inner_diameter=f"{needed * ratio} mm", **base)
    assert again["stress_utilization"] == pytest.approx(1.0)


def test_required_diameter_under_combined_load():
    load = {"bending_moment": "700 N*m", "torque": "1100 N*m", "allowable_stress": "90 MPa"}
    needed = _run("M-2006", outer_diameter="50 mm", **load)["required_diameter"]
    assert _run("M-2006", outer_diameter=f"{needed} mm", **load)["utilization"] == pytest.approx(1.0)


def test_shear_stress_agrees_between_the_two_shaft_calculations():
    shaft = {"torque": "1000 N*m", "outer_diameter": "50 mm", "inner_diameter": "20 mm"}
    pure = _run("M-2005", **shaft)["shear_stress"]
    combined = _run("M-2006", bending_moment="0 N*m", **shaft)
    assert combined["shear_stress"] == pytest.approx(pure)
    assert combined["equivalent_stress"] == pytest.approx(math.sqrt(3) * pure)


def test_key_at_its_torque_capacity_is_fully_used():
    key = {
        "shaft_diameter": "40 mm",
        "key_width": "12 mm",
        "key_height": "8 mm",
        "key_length": "50 mm",
        "allowable_pressure": "110 MPa",
        "allowable_shear_stress": "60 MPa",
    }
    capacity = _run("M-2205", torque="100 N*m", **key)["torque_capacity"]
    full = _run("M-2205", torque=f"{capacity} N*m", **key)
    assert max(full["pressure_utilization"], full["shear_utilization"]) == pytest.approx(1.0)


@pytest.mark.parametrize("bearing_type", ["ball", "roller"])
def test_selected_rating_gives_the_required_life_back(bearing_type):
    need = _run(
        "M-3107", bearing_type=bearing_type, equivalent_load="6 kN", required_hours="25000 hour", speed="900 rpm"
    )["required_load_rating"]
    life = _run(
        "M-3101",
        bearing_type=bearing_type,
        equivalent_load="6 kN",
        dynamic_load_rating=f"{need} kN",
        speed="900 rpm",
    )
    assert life["basic_life_hours"] == pytest.approx(25000.0)


def test_equivalent_load_lies_between_the_steps_and_ignores_their_order():
    steps = [
        {"load": "4 kN", "speed": "1000 rpm", "time_share": 0.6},
        {"load": "9 kN", "speed": "1000 rpm", "time_share": 0.4},
    ]
    one = _run("M-3106", bearing_type="ball", steps=steps)["equivalent_load"]
    two = _run("M-3106", bearing_type="ball", steps=steps[::-1])["equivalent_load"]
    assert one == pytest.approx(two)
    assert 0.6 * 4 + 0.4 * 9 < one < 9


SHAFT_FATIGUE = {
    "outer_diameter": "40 mm",
    "inner_diameter": "0 mm",
    "tensile_strength": "700 MPa",
    "yield_strength": "500 MPa",
    "fatigue_limit_bending": "150 MPa",
}


def test_required_shaft_diameter_gives_the_wanted_safety_factor():
    loads = {"moment_alternating": "300 N*m", "torque_mean": "400 N*m"}
    first = _run("M-2007", **SHAFT_FATIGUE, **loads, required_safety_factor=2.5)
    sized = {**SHAFT_FATIGUE, "outer_diameter": f"{first['required_diameter']} mm"}
    second = _run("M-2007", **sized, **loads)
    assert min(second["safety_factor_fatigue"], second["safety_factor_yield"]) == pytest.approx(2.5)


def test_uniform_stepped_shaft_twists_like_a_plain_one():
    step = {"length": "500 mm", "outer_diameter": "50 mm", "inner_diameter": "20 mm"}
    stepped = _run("M-2103", sections=[step, step], torque="1000 N*m", shear_modulus="79300 MPa")
    plain = _run(
        "M-2005",
        torque="1000 N*m",
        outer_diameter="50 mm",
        inner_diameter="20 mm",
        length="1 m",
        shear_modulus="79300 MPa",
    )
    assert stepped["twist_angle"] == pytest.approx(plain["twist_angle"])


def test_static_deflection_of_one_disk_gives_the_same_critical_speed():
    disk = _run(
        "M-2104",
        arrangement="overhung",
        disk_mass="12 kg",
        disk_position="150 mm",
        bearing_span="600 mm",
        outer_diameter="45 mm",
        inner_diameter="0 mm",
        bearing_stiffness="80 kN/mm",
    )
    row = {"mass": "12 kg", "deflection": f"{disk['static_deflection']} mm"}
    assert _run("M-2105", masses=[row])["critical_speed"] == pytest.approx(disk["critical_speed"])


@pytest.mark.parametrize(
    ("supports", "first", "second"),
    [
        ("hinged_hinged", math.pi, 2.0),
        ("clamped_hinged", 3.926602, 7.068583 / 3.926602),
        ("clamped_clamped", 4.730041, 7.853205 / 4.730041),
        ("cantilever", 1.875104, 4.694091 / 1.875104),
    ],
)
def test_beam_eigenvalues(supports, first, second):
    r = _run("M-2107", supports=supports, length="1 m", outer_diameter="40 mm", inner_diameter="0 mm")
    assert r["eigenvalue"] == pytest.approx(first, rel=1e-6)
    assert math.sqrt(r["second_critical_speed"] / r["critical_speed"]) == pytest.approx(second, rel=1e-6)


def test_heavy_third_rotor_acts_as_a_wall():
    # Rotors 1 and 2 behind an immovable third one: ω² from the 2 x 2 problem.
    r = _run(
        "M-2109",
        inertia_1="0.1 kg*m**2",
        inertia_2="0.1 kg*m**2",
        inertia_3="1e7 kg*m**2",
        stiffness_1="1000 N*m/rad",
        stiffness_2="1000 N*m/rad",
    )
    low = 1e4 * (3 - math.sqrt(5)) / 2
    assert r["first_natural_frequency"] * 2 * math.pi == pytest.approx(math.sqrt(low), rel=1e-6)


def test_equivalent_load_is_continuous_at_the_limit_for_double_row_rollers():
    limit = 1.5 * math.tan(math.radians(12))
    loads = [
        _run(
            "M-3005",
            bearing_type="double_row_roller",
            radial_load="10 kN",
            axial_load=f"{10 * limit * factor} kN",
            contact_angle="12 deg",
        )["equivalent_load"]
        for factor in (1 - 1e-9, 1 + 1e-9)
    ]
    assert loads[0] == pytest.approx(loads[1], rel=1e-6)


@pytest.mark.parametrize(("kind", "low", "x", "high"), [("roller", 0.45, 0.67, 0.67), ("ball", 0.42, 0.65, 0.65)])
def test_iso_281_factors_meet_at_e(kind, low, x, high):
    # 1 + 1.5·low against x + 1.5·high: the factors of the standard are rounded, the step stays within 0.5 %.
    assert 1 + 1.5 * low == pytest.approx(x + 1.5 * high, rel=5e-3)


def test_shaft_deflection_does_not_depend_on_how_the_shaft_is_cut():
    def run(sections):
        return api.run_calculation(
            "mechanical/M-2101",
            {
                "sections": sections,
                "bearing_a_position": {"value": 40, "unit": "mm"},
                "bearing_b_position": {"value": 560, "unit": "mm"},
                "loads": [
                    {"position": {"value": 200, "unit": "mm"}, "force": {"value": 3, "unit": "kN"}},
                    {"position": {"value": 600, "unit": "mm"}, "force": {"value": -1, "unit": "kN"}},
                ],
            },
        )["results"]

    def step(length):
        return {"length": {"value": length, "unit": "mm"}, "outer_diameter": {"value": 45, "unit": "mm"}}

    whole, cut = run([step(600)]), run([step(110), step(290), step(200)])
    for name, entry in whole.items():
        assert cut[name]["value"] == pytest.approx(entry["value"], rel=1e-6)


def test_equal_chain_has_the_frequencies_of_the_closed_formula():
    count = 12
    rotors = [
        {"inertia": {"value": 0.2, "unit": "kg*m**2"}, "stiffness": {"value": 5000, "unit": "N*m/rad"}}
        for _ in range(count)
    ]
    results = api.run_calculation("mechanical/M-2110", {"rotors": rotors})["results"]
    for order, name in enumerate(("first", "second", "third"), 1):
        omega = 2.0 * math.sqrt(5000 / 0.2) * math.sin(order * math.pi / (2 * count))
        assert results[f"{name}_natural_frequency"]["value"] == pytest.approx(omega / (2 * math.pi), rel=1e-9)


def test_system_life_agrees_with_the_product_of_the_single_reliabilities():
    lives, time = (18000.0, 40000.0, 95000.0), 12000.0
    product = 1.0
    for life in lives:
        single = api.run_calculation(
            "mechanical/M-3108",
            {"basic_life": {"value": life, "unit": "h"}, "service_time": {"value": time, "unit": "h"}},
        )["results"]
        product *= single["reliability_at_time"]["value"] / 100
    system = api.run_calculation(
        "mechanical/M-3109",
        {
            "bearings": [{"basic_life": {"value": life, "unit": "h"}} for life in lives],
            "service_time": {"value": time, "unit": "h"},
        },
    )["results"]
    assert system["system_reliability"]["value"] == pytest.approx(product * 100, rel=1e-9)


STEEL_PAIR = {"modulus_1": "206 GPa", "poisson_ratio_1": 0.3, "modulus_2": "210 GPa", "poisson_ratio_2": 0.28}


def test_elliptical_contact_of_almost_equal_radii_is_the_circular_contact():
    circle = _run("M-1401", load="800 N", radius_1="12 mm", radius_2="30 mm", **STEEL_PAIR)
    ellipse = _run(
        "M-1403",
        load="800 N",
        radius_1x="12 mm",
        radius_1y="12.0001 mm",
        radius_2x="30 mm",
        radius_2y="30 mm",
        **STEEL_PAIR,
    )
    assert ellipse["max_pressure"] == pytest.approx(circle["max_pressure"], rel=1e-4)
    assert ellipse["semi_major_axis"] == pytest.approx(circle["contact_radius"], rel=1e-4)
    assert ellipse["approach"] == pytest.approx(circle["approach"], rel=1e-4)


def test_hertz_pressure_carries_the_load():
    result = _run("M-1402", load="5 kN", contact_length="20 mm", radius_1="15 mm", radius_2="40 mm", **STEEL_PAIR)
    carried = math.pi / 2 * result["max_pressure"] * result["half_width"] * 20
    assert carried == pytest.approx(5000, rel=1e-9)


@pytest.mark.parametrize("rule", ["goodman", "gerber", "soderberg"])
def test_part_loaded_up_to_the_failure_line_has_a_safety_factor_of_one(rule):
    strength = {"fatigue_limit": "220 MPa", "tensile_strength": "700 MPa", "yield_strength": "480 MPa"}
    first = _run("M-1303", stress_amplitude="60 MPa", mean_stress="110 MPa", failure_line=rule, **strength)
    second = _run(
        "M-1303",
        stress_amplitude=f"{first['amplitude_at_failure']} MPa",
        mean_stress=f"{first['mean_at_failure']} MPa",
        failure_line=rule,
        **strength,
    )
    assert second["safety_factor_fatigue"] == pytest.approx(1.0, rel=1e-6)


def test_two_pulleys_give_the_same_belt_either_way():
    two = _run("M-6001", small_diameter="125 mm", large_diameter="375 mm", centre_distance="600 mm")
    many = _run(
        "M-6002",
        pulleys=[
            {"x": "0 mm", "y": "0 mm", "diameter": "125 mm"},
            {"x": "600 mm", "y": "0 mm", "diameter": "375 mm"},
        ],
    )
    assert many["belt_length"] == pytest.approx(two["belt_length_result"])
    assert many["smallest_wrap"] == pytest.approx(two["wrap_small"])
    assert many["longest_span"] == pytest.approx(two["free_span"])


def test_required_initial_tension_gives_the_euler_tensions():
    drive = {"power": "7.5 kW", "belt_speed": "20 m/s", "friction_coefficient": 0.3, "wrap_angle": "165 deg"}
    euler = _run("M-6003", **drive, mass_per_length="0.2 kg/m")
    start = _run("M-6005", **drive, mass_per_length="0.2 kg/m")
    assert start["required_initial_tension"] == pytest.approx(
        (euler["tight_side_tension"] + euler["slack_side_tension"]) / 2
    )
    assert start["tight_side_tension"] == pytest.approx(euler["tight_side_tension"])


def test_chain_sag_tension_is_the_shallow_catenary():
    drive = _run(
        "M-6307",
        power="5 kW",
        speed="300 rpm",
        teeth=20,
        pitch="25 mm",
        mass_per_length="2.6 kg/m",
        span_length="800 mm",
        breaking_load="60 kN",
    )
    # Parabola in M-6307 (2 % sag) against the exact catenary: they differ by about f²/l².
    exact = _run("M-6311", span_length="800 mm", mass_per_length="2.6 kg/m", sag="16 mm")
    assert drive["sag_tension"] == pytest.approx(exact["end_tension"], rel=1e-3)


def test_gear_pair_from_centre_distance_to_contact():
    pair = {"module": "4 mm", "teeth_1": 18, "teeth_2": 40}
    fit = _run("M-4005", **pair, centre_distance="118 mm")
    split = _run("M-4006", teeth_1=18, teeth_2=40, shift_sum=fit["shift_sum_result"])
    x = {"profile_shift_1": split["profile_shift_1"], "profile_shift_2": split["profile_shift_2"]}
    k = fit["tip_shortening"]
    contact = _run("M-4007", **pair, **x, tip_shortening=k)
    assert contact["centre_distance_result"] == pytest.approx(118.0)
    # The shortening restores the standard bottom clearance of 0.25·m on both sides.
    assert contact["tip_clearance_1"] == pytest.approx(1.0)
    assert contact["tip_clearance_2"] == pytest.approx(1.0)
    pinion = _run("M-4003", module="4 mm", teeth=18, profile_shift=x["profile_shift_1"], tip_shortening=k)
    given = _run(
        "M-4007",
        **pair,
        **x,
        tip_diameter_1=f"{pinion['tip_diameter']} mm",
        tip_shortening=k,
    )
    assert given["transverse_contact_ratio"] == pytest.approx(contact["transverse_contact_ratio"])


def test_span_pins_and_thickness_describe_the_same_tooth():
    gear = {"module": "3 mm", "teeth": 28, "helix_angle": "12 deg"}
    made = {**gear, "profile_shift": 0.22}
    span = _run("M-4101", **made)["span"]
    pins = _run("M-4102", **made)["dimension"]
    by_span = _run("M-4101", **gear, measured_span=f"{span} mm")
    by_pins = _run("M-4102", **gear, measured_dimension=f"{pins} mm")
    assert by_span["shift_from_measurement"] == pytest.approx(0.22)
    assert by_pins["shift_from_measurement"] == pytest.approx(0.22)
    assert by_span["thickness_deviation"] == pytest.approx(by_pins["thickness_deviation"])
    # The arc on the reference circle in M-4103 is the thickness in M-4012.
    size = _run("M-4003", **made)
    chord = _run("M-4103", **made)
    arc = _run("M-4012", **made, diameter=f"{size['reference_diameter']} mm")
    assert arc["thickness_normal"] == pytest.approx(chord["arc_thickness"])
