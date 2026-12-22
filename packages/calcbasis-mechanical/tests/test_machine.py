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
