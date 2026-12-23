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


QUAKE = {"impulsive_acceleration": 0.2, "convective_acceleration": 0.05}


@pytest.mark.parametrize(("diameter", "level"), [(40.0, 10.0), (12.0, 15.0)])
def test_the_base_shear_uses_the_effective_weights(diameter, level):
    tank = {"diameter": q(diameter, "m"), "liquid_level": q(level, "m"), "specific_gravity": 0.9}
    liquid = out("T-6003", **tank)
    force = out("T-6004", shell_weight=q(500.0, "kN"), shell_centroid=q(5.0, "m"), **QUAKE, **tank)
    assert force["impulsive_shear"] == pytest.approx(0.2 * (500.0 + liquid["impulsive_weight"]))
    assert force["convective_shear"] == pytest.approx(0.05 * liquid["convective_weight"])
    assert force["slab_moment"] > force["ringwall_moment"]


def test_the_effective_weights_hardly_jump_where_the_formulas_change():
    wide, slim = (
        out("T-6003", diameter=q(20.0, "m"), liquid_level=q(level, "m"), specific_gravity=1.0)
        for level in (14.999, 15.001)
    )
    for name in ("impulsive_weight", "convective_weight", "impulsive_arm", "impulsive_slab_arm"):
        assert wide[name] == pytest.approx(slim[name], rel=0.01)


def test_the_two_anchor_calculations_agree_for_an_earthquake():
    seismic = out(
        "T-6008",
        ringwall_moment=q(3000.0, "kN*m"),
        diameter=q(10.0, "m"),
        shell_load=q(150.0 / (3.141592653589793 * 10.0), "kN/m"),
        anchors=12,
        anchor_yield=q(250.0, "MPa"),
        vertical_acceleration=0.1,
    )
    table = out(
        "T-5103",
        load_case="seismic",
        overturning_moment=q(3000.0, "kN*m"),
        diameter=q(10.0, "m"),
        dead_load=q(150.0, "kN"),
        anchors=12,
        anchor_yield=q(250.0, "MPa"),
        vertical_acceleration=0.1,
    )
    # The code rounds 4/π to 1.273.
    assert seismic["anchor_load"] == pytest.approx(table["anchor_load"], rel=1e-3)
    assert seismic["required_area"] == pytest.approx(table["required_area"], rel=1e-3)


def test_the_shell_compression_with_and_without_uplift_meets_at_the_limit():
    given = {
        "diameter": q(30.0, "m"),
        "liquid_level": q(12.0, "m"),
        "specific_gravity": 0.85,
    }
    ratio = out(
        "T-6006",
        ringwall_moment=q(30000.0, "kN*m"),
        shell_weight=q(900.0, "kN"),
        annular_thickness=q(8.0, "mm"),
        annular_yield=q(250.0, "MPa"),
        **given,
    )
    moment = 0.7851 * 900.0 * (ratio["shell_load"] + ratio["liquid_load"])
    shell = {
        "ringwall_moment": q(moment, "kN*m"),
        "shell_load": q(ratio["shell_load"], "kN/m"),
        "shell_thickness": q(12.0, "mm"),
        "yield_strength": q(250.0, "MPa"),
        **given,
    }
    without = out("T-6007", **shell)
    lifted = out("T-6007", anchorage_ratio=0.7851, liquid_load=q(ratio["liquid_load"], "kN/m"), **shell)
    assert lifted["compression_force"] == pytest.approx(without["compression_force"], rel=0.02)


def test_the_wave_height_follows_from_the_design_values():
    period = out("T-6002", diameter=q(30.0, "m"), liquid_level=q(12.0, "m"))["convective_period"]
    design = out(
        "T-6001",
        peak_acceleration=0.2,
        short_site_factor=1.2,
        long_site_factor=1.6,
        convective_period=q(period, "s"),
    )
    wave = out(
        "T-6009",
        diameter=q(30.0, "m"),
        convective_period=q(period, "s"),
        design_second_acceleration=design["design_second_acceleration"],
        design_short_acceleration=design["design_short_acceleration"],
    )
    # The sloshing force is reduced by R_wc = 2, the wave is not.
    assert wave["wave_acceleration"] == pytest.approx(2.0 * design["convective_acceleration"])


def test_a_shell_of_the_needed_thickness_just_stands_the_vacuum():
    given = {
        "diameter": q(20.0, "m"),
        "external_pressure": q(1.0, "kPa"),
        "elastic_modulus": q(200000.0, "MPa"),
        "yield_strength": q(250.0, "MPa"),
    }
    first = out(
        "T-5206",
        courses=[{"height": q(8.0, "m"), "thickness": q(8.0, "mm")}],
        **given,
    )
    again = out(
        "T-5206",
        courses=[{"height": q(8.0, "m"), "thickness": q(first["required_thickness"], "mm")}],
        **given,
    )
    assert again["utilization"] == pytest.approx(100.0, rel=2e-3)


def test_the_level_against_flood_brings_the_net_pressure_to_zero():
    given = {
        "diameter": q(20.0, "m"),
        "bottom_thickness": q(6.0, "mm"),
        "specific_gravity": 0.8,
        "flood_level": q(1.5, "m"),
    }
    level = out("T-5205", **given)["level_for_flood"]
    assert out("T-5205", liquid_level=q(level, "m"), **given)["flood_net"] == pytest.approx(0.0, abs=1e-6)


def test_pressure_and_added_head_give_the_same_shell():
    given = {"specific_gravity": 0.8, "diameter": q(20.0, "m"), "design_stress": q(160.0, "MPa")}
    given["test_stress"] = q(171.0, "MPa")
    gas = out("T-2006", liquid_level=q(12.0, "m"), internal_pressure=q(10.0, "kPa"), **given)
    head = 12.0 + gas["added_head"]
    assert gas["design_thickness"] == pytest.approx(4.9 * 20.0 * (head - 0.3) * 0.8 / 160.0)


@pytest.mark.parametrize("position", ["lower_two", "upper"])
def test_the_level_of_an_old_shell_is_the_inverse_of_its_thickness(position):
    tank = {"diameter": q(30.0, "m"), "specific_gravity": 0.85, "joint_efficiency": 0.85}
    lower = 0.0 if position == "lower_two" else 5.0
    plate = out(
        "T-7001",
        liquid_height=q(9.0, "m"),
        course_position=position,
        corrosion_allowance=q(1.0, "mm"),
        **tank,
    )["required_thickness"]
    thick = [{"height": q(2.5, "m"), "thickness": q(40.0, "mm")}] * (2 if lower else 0)
    shell = [*thick, {"height": q(12.0, "m"), "thickness": q(plate, "mm")}]
    back = out("T-7003", courses=shell, corrosion_allowance=q(1.0, "mm"), **tank)
    assert back["stress_level"] == pytest.approx(9.0 + lower)


def test_the_bottom_ends_at_the_smallest_thickness_after_the_longest_interval():
    bottom = {
        "soil_side_thickness": q(5.0, "mm"),
        "product_side_thickness": q(5.5, "mm"),
        "soil_side_rate": q(0.2, "mm/year"),
        "product_side_rate": q(0.05, "mm/year"),
    }
    longest = out("T-7005", interval=q(5.0, "year"), **bottom)["longest_interval"]
    end = out("T-7005", interval=q(longest, "year"), **bottom)
    assert end["remaining_thickness"] == pytest.approx(end["required_thickness"])


@pytest.mark.parametrize("thickness", [13.0, 17.0, 21.0, 25.0])
def test_old_steel_is_cleared_exactly_at_the_temperature_of_the_curve(thickness):
    tank = {
        "diameter": q(40.0, "m"),
        "liquid_height": q(14.0, "m"),
        "specific_gravity": 0.9,
        "shell_thickness": q(thickness, "mm"),
        "stressed_thickness": q(thickness, "mm"),
    }
    limit = out("T-7007", metal_temperature=q(-10.0, "degC"), **tank)["exemption_temperature"]
    assert out("T-7007", metal_temperature=q(limit + 0.01, "degC"), **tank)["acceptable"] == 1.0
    assert out("T-7007", metal_temperature=q(limit - 0.01, "degC"), **tank)["acceptable"] == 0.0


FLOATING = {
    "roof_diameter": q(39.6, "m"),
    "tank_diameter": q(40.0, "m"),
    "compartments": 16,
    "rim_height": q(900.0, "mm"),
    "roof_mass": q(150000.0, "kg"),
    "specific_gravity": 0.85,
}


def test_many_small_compartments_make_the_flooded_roof_sink_like_the_sound_one():
    roof = {**FLOATING, "compartments": 200, "ring_width": q(0.05, "m")}
    result = out("T-4202", **roof)
    assert result["flooded_draft"] == pytest.approx(result["normal_draft"], rel=1e-3)
    assert result["tilt"] < 0.01


def test_a_ring_of_pontoons_sinks_deeper_and_tilts_more_than_a_double_deck():
    pontoon = out("T-4201", pontoon_width=q(4.0, "m"), deck_mass=q(1.0, "kg"), **FLOATING)
    double = out("T-4202", ring_width=q(4.0, "m"), **FLOATING)
    assert pontoon["flooded_draft"] > double["flooded_draft"]
    assert pontoon["tilt"] > double["tilt"]


def test_the_needed_reinforcing_plate_just_replaces_the_hole():
    nozzle = {
        "hole_diameter": q(520.0, "mm"),
        "shell_thickness": q(12.0, "mm"),
        "required_shell_thickness": q(10.5, "mm"),
        "plate_width": q(1000.0, "mm"),
        "neck_thickness": q(9.5, "mm"),
        "neck_outside": q(150.0, "mm"),
    }
    needed = out("T-2201", plate_thickness=q(5.0, "mm"), **nozzle)["required_plate_thickness"]
    assert out("T-2201", plate_thickness=q(needed, "mm"), **nozzle)["utilization"] == pytest.approx(100.0)


def test_rafters_carry_the_whole_ring_of_the_roof():
    beam = {
        "plastic_modulus": q(800.0, "cm**3"),
        "elastic_section_modulus": q(700.0, "cm**3"),
        "radius_of_gyration_y": q(35.0, "mm"),
        "rts": q(41.0, "mm"),
        "torsion_constant": q(20.0, "cm**4"),
        "flange_centre_distance": q(300.0, "mm"),
        "unbraced_length": q(2.0, "m"),
        "yield_strength": q(250.0, "MPa"),
    }
    rafter = out(
        "T-4102",
        inner_radius=q(7.0, "m"),
        outer_radius=q(15.0, "m"),
        rafters=48,
        plate_pressure=q(0.5, "kPa"),
        added_pressure=q(1.0, "kPa"),
        beam_mass=q(1e-6, "kg/m"),
        **beam,
    )
    area = 3.141592653589793 * (15.0**2 - 7.0**2)
    assert 48 * (rafter["inner_reaction"] + rafter["outer_reaction"]) == pytest.approx(1.5 * area)


@pytest.mark.parametrize(("diameter", "level"), [(30.0, 12.0), (20.0, 14.0), (60.0, 10.0)])
def test_the_heights_of_housner_agree_with_the_code(diameter, level):
    tank = {"diameter": q(diameter, "m"), "liquid_level": q(level, "m"), "specific_gravity": 1.0}
    paper = out("T-6104", impulsive_acceleration=0.2, **tank)
    code = out("T-6003", **tank)
    assert paper["impulsive_mass"] * 9.80665 == pytest.approx(code["impulsive_weight"], rel=0.05)
    assert paper["convective_height"] == pytest.approx(code["convective_arm"], rel=0.01)


def test_a_nozzle_far_above_the_bottom_moves_with_the_free_shell():
    tank = {"diameter": q(60.0, "m"), "liquid_level": q(16.0, "m"), "specific_gravity": 0.9}
    nozzle = out(
        "T-2207",
        shell_thickness=q(20.0, "mm"),
        opening_height=q(8000.0, "mm"),
        elastic_modulus=q(200000.0, "MPa"),
        **tank,
    )
    wall = out("T-2107", thickness=q(20.0, "mm"), elevation=q(8.0, "m"), elastic_modulus=q(200000.0, "MPa"), **tank)
    assert nozzle["pressure_growth"] == pytest.approx(wall["radial_growth"], rel=0.01)
