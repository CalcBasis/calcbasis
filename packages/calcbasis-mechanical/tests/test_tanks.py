"""Checks between the storage tank calculations that single verification cases cannot make."""

from __future__ import annotations

import calcbasis_mechanical  # noqa: F401
import pytest
from calcbasis import run


def q(value, unit):
    return {"value": value, "unit": unit}


def out(calc_id, **inputs):
    result = run(f"mechanical/{calc_id}", inputs)
    assert result["status"] == "ok", result
    return {name: item["value"] for name, item in {**result["results"], **result["intermediates"]}.items()}


SHELL = {
    "diameter": q(30.0, "m"),
    "specific_gravity": 0.9,
    "design_stress": q(160.0, "MPa"),
    "test_stress": q(171.0, "MPa"),
}


@pytest.mark.parametrize("level", [6.0, 11.0, 17.5])
def test_the_highest_level_is_the_inverse_of_the_course_thickness(level):
    course = out("T-2001", liquid_level=q(level, "m"), corrosion_allowance=q(1.0, "mm"), **SHELL)
    back = out(
        "T-2010",
        courses=[{"height": q(30.0, "m"), "thickness": q(course["design_thickness"], "mm")}],
        corrosion_allowance=q(1.0, "mm"),
        **SHELL,
    )
    assert back["strength_level"] == pytest.approx(level)


def test_the_allowable_stresses_lead_to_full_use_of_the_plate():
    stress = out("T-1101", yield_strength=q(250.0, "MPa"), tensile_strength=q(400.0, "MPa"))
    shell = {
        **SHELL,
        "design_stress": q(stress["design_stress"], "MPa"),
        "test_stress": q(stress["test_stress"], "MPa"),
    }
    course = out("T-2001", liquid_level=q(12.0, "m"), **shell)
    again = out("T-2001", liquid_level=q(12.0, "m"), nominal_thickness=q(course["design_thickness"], "mm"), **shell)
    assert again["product_stress"] == pytest.approx(stress["design_stress"])


def test_the_bottom_course_formula_is_the_membrane_stress_at_0_3_m():
    course = out("T-2001", liquid_level=q(12.0, "m"), nominal_thickness=q(14.0, "mm"), **SHELL)
    wall = out(
        "T-2107",
        diameter=q(30.0, "m"),
        thickness=q(14.0, "mm"),
        liquid_level=q(12.0, "m"),
        elevation=q(0.3, "m"),
        specific_gravity=0.9,
    )
    # The code rounds g·ρ/2 to 4.9.
    assert course["product_stress"] == pytest.approx(wall["hoop_stress"], rel=2e-3)


def test_roof_area_is_the_same_in_the_volume_and_the_roof_calculation():
    cone = out("T-4001", diameter=q(9.0, "m"), roof_slope=q(20.0, "deg"))
    shape = out("T-1004", shape="cone", diameter=q(9.0, "m"), slope_angle=q(20.0, "deg"))
    assert cone["roof_area"] == pytest.approx(shape["surface_area"])
    assert cone["roof_rise"] == pytest.approx(shape["height_change"])
    dome = out("T-4002", diameter=q(9.0, "m"), roof_radius=q(9.0, "m"))
    shape = out("T-1004", shape="dome", diameter=q(9.0, "m"), sphere_radius=q(9.0, "m"))
    assert dome["roof_area"] == pytest.approx(shape["surface_area"])
    assert dome["roof_rise"] == pytest.approx(shape["height_change"])


def test_enough_equal_courses_give_the_same_girders_as_one_high_course():
    one = out("T-5002", diameter=q(40.0, "m"), courses=[{"height": q(18.0, "m"), "thickness": q(8.0, "mm")}])
    six = out("T-5002", diameter=q(40.0, "m"), courses=[{"height": q(3.0, "m"), "thickness": q(8.0, "mm")}] * 6)
    assert six == pytest.approx(one)


def test_more_wind_asks_for_more():
    ratios = [
        out(
            "T-5101",
            diameter=q(10.0, "m"),
            shell_height=q(12.0, "m"),
            liquid_level=q(11.0, "m"),
            shell_weight=q(200.0, "kN"),
            bottom_thickness=q(6.0, "mm"),
            bottom_yield=q(250.0, "MPa"),
            wind_speed=q(speed, "km/hour"),
        )["utilization"]
        for speed in (100.0, 150.0, 200.0)
    ]
    assert ratios[1] / ratios[0] == pytest.approx(2.25)
    assert ratios[2] / ratios[0] == pytest.approx(4.0)
