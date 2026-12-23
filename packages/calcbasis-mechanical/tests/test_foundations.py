"""Checks between the foundation calculations that single verification cases cannot make."""

from __future__ import annotations

import math

import calcbasis_mechanical  # noqa: F401
import pytest
from calcbasis import run


def q(value, unit):
    return {"value": value, "unit": unit}


def out(calc_id, **inputs):
    result = run(f"mechanical/{calc_id}", inputs)
    assert result["status"] == "ok", result
    return {name: item["value"] for name, item in {**result["results"], **result["intermediates"]}.items()}


@pytest.mark.parametrize("moment", [0.0, 100.0, 299.999, 300.001, 600.0])
def test_the_soil_pressure_is_in_equilibrium_with_load_and_moment(moment):
    r = out("C-2001", column_load=q(600.0, "kN"), moment=q(moment, "kN*m"), width=q(3.0, "m"), length=q(2.0, "m"))
    top, low, c = r["maximum_pressure"], r["minimum_pressure"], r["contact_length"]
    load = (top + low) / 2.0 * c * 2.0
    centroid = c / 3.0 * (top + 2.0 * low) / (top + low)  # from the loaded edge
    assert load == pytest.approx(600.0)
    assert load * (1.5 - centroid) == pytest.approx(moment, abs=1e-6)


def test_a_strip_is_a_rectangle_of_one_metre():
    strip = out("C-2008", wall_load=q(200.0, "kN/m"), moment=q(70.0, "kN*m/m"), width=q(1.8, "m"))
    pad = out("C-2001", column_load=q(200.0, "kN"), moment=q(70.0, "kN*m"), width=q(1.8, "m"), length=q(1.0, "m"))
    assert strip["maximum_pressure"] == pytest.approx(pad["maximum_pressure"])
    assert strip["contact_width"] == pytest.approx(pad["contact_length"])


FOOTING = {
    "width": q(3.0, "m"),
    "length": q(2.4, "m"),
    "column_width": q(0.5, "m"),
    "column_length": q(0.4, "m"),
}


def test_net_and_gross_pressures_give_the_same_moments():
    gross = out(
        "C-4103",
        **FOOTING,
        height=q(600.0, "mm"),
        maximum_pressure=q(230.0, "kPa"),
        minimum_pressure=q(150.0, "kPa"),
        footing_weight=q(144.0, "kN"),
    )
    net = out(
        "C-4103",
        **FOOTING,
        height=q(600.0, "mm"),
        maximum_pressure=q(210.0, "kPa"),
        minimum_pressure=q(130.0, "kPa"),
    )
    assert net["moment_1"] == pytest.approx(gross["moment_1"])
    assert net["moment_2"] == pytest.approx(gross["moment_2"])


@pytest.mark.parametrize(("width", "length"), [(3.0, 2.4), (4.0, 2.0), (2.6, 3.4)])
def test_the_four_punching_areas_and_the_cone_make_up_the_base(width, length):
    def side(b, l_, bt, at):
        return out(
            "C-4101",
            width=q(b, "m"),
            length=q(l_, "m"),
            column_width=q(bt, "m"),
            column_length=q(at, "m"),
            height=q(500.0, "mm"),
            effective_depth=q(450.0, "mm"),
            net_pressure=q(100.0, "kPa"),
            tensile_strength=q(1.27, "MPa"),
        )["loaded_area"]

    cone = (0.5 + 0.9) * (0.4 + 0.9)
    total = 2.0 * side(width, length, 0.5, 0.4) + 2.0 * side(length, width, 0.4, 0.5)
    # In a long footing the corners beyond the 45° lines belong to the long overhang.
    c, s = (width - 1.4) / 2.0, (length - 1.3) / 2.0
    assert total + cone == pytest.approx(width * length)
    assert min(c, s) > 0.0


def test_wall_footing_and_rebar_calculation_agree():
    wall = out(
        "C-4005",
        width=q(2.4, "m"),
        wall_width=q(0.3, "m"),
        maximum_pressure=q(200.0, "kPa"),
        height=q(350.0, "mm"),
        effective_depth=q(300.0, "mm"),
        tensile_strength=q(1.27, "MPa"),
        steel_strength=q(360.0, "MPa"),
    )
    bars = out(
        "C-4104",
        moment=q(wall["moment"], "kN*m"),
        steel_strength=q(360.0, "MPa"),
        effective_depth=q(300.0, "mm"),
        height=q(350.0, "mm"),
        spread_side=q(1.0, "m"),
    )
    assert bars["required_steel"] == pytest.approx(wall["required_steel"])


@pytest.mark.parametrize("phi", [1e-7, 1e-3, 0.1])
def test_the_bearing_factors_run_smoothly_into_the_case_without_friction(phi):
    r = out(
        "C-2102",
        friction_angle=q(phi, "deg"),
        cohesion=q(10.0, "kPa"),
        width=q(3.0, "m"),
        depth=q(1.0, "m"),
        unit_weight_below=q(18.0, "kN/m**3"),
        unit_weight_above=q(18.0, "kN/m**3"),
    )
    assert r["cohesion_factor"] == pytest.approx(math.pi, rel=0.01)
    assert r["depth_factor"] == pytest.approx(1.0, abs=0.01)


def _resultants(chord, half_depth, top, low, contact, steps=20000):
    """Load and moment of a pressure that falls linearly from the loaded edge, integrated strip by strip."""
    dy = contact / steps
    load = moment = 0.0
    for i in range(steps):
        s = (i + 0.5) * dy  # distance from the loaded edge
        force = (top + (low - top) * s / contact) * chord(half_depth - s) * dy
        load += force
        moment += force * (half_depth - s)
    return load, moment


def _circle(diameter):
    return lambda y: 2.0 * math.sqrt(max(diameter**2 / 4.0 - y**2, 0.0))


@pytest.mark.parametrize("moment", [0.0, 300.0, 600.0, 1200.0])
@pytest.mark.parametrize("inner", [0.0, 2.0])
def test_round_and_ring_pressures_balance_load_and_moment(inner, moment):
    common = {"column_load": q(1000.0, "kN"), "moment": q(moment, "kN*m")}
    if inner:
        r = out("C-2004", outer_diameter=q(4.0, "m"), inner_diameter=q(inner, "m"), **common)
    else:
        r = out("C-2003", diameter=q(4.0, "m"), **common)
    outside, inside = _circle(4.0), _circle(inner)
    found = _resultants(
        lambda y: outside(y) - inside(y), 2.0, r["maximum_pressure"], r["minimum_pressure"], r["contact_width"]
    )
    assert found[0] == pytest.approx(1000.0, rel=1e-3)
    assert found[1] == pytest.approx(moment, rel=1e-3, abs=0.5)


@pytest.mark.parametrize("moment", [0.0, 300.0, 1200.0])
def test_octagon_pressure_across_a_side_balances_load_and_moment(moment):
    r = out("C-2005", column_load=q(1000.0, "kN"), moment=q(moment, "kN*m"), width=q(4.0, "m"), direction="side")
    side = 4.0 * (math.sqrt(2.0) - 1.0)
    found = _resultants(
        lambda y: 4.0 if abs(y) <= side / 2.0 else 4.0 - 2.0 * (abs(y) - side / 2.0),
        2.0,
        r["maximum_pressure"],
        r["minimum_pressure"],
        r["contact_width"],
    )
    assert found[0] == pytest.approx(1000.0, rel=1e-3)
    assert found[1] == pytest.approx(moment, rel=1e-3, abs=0.5)


def test_loads_moved_to_the_base_agree_with_the_overturning_check():
    column = {"column_load": q(500.0, "kN"), "footing_weight": q(120.0, "kN")}
    base = out(
        "C-1006", height=q(1.5, "m"), shear_x=q(60.0, "kN"), moment_x=q(80.0, "kN*m"), offset_x=q(0.2, "m"), **column
    )
    tip = out(
        "C-2402",
        width=q(3.0, "m"),
        moment=q(80.0, "kN*m"),
        horizontal_force=q(60.0, "kN"),
        force_height=q(1.5, "m"),
        column_distance=q(1.3, "m"),
        **column,
    )
    assert base["base_load"] == pytest.approx(620.0)
    assert base["eccentricity_x"] == pytest.approx(tip["eccentricity"])


def _layers(*rows):
    return [{"thickness": q(h, "m"), "modulus": q(e, "MPa")} for h, e in rows]


def test_layered_settlement_agrees_with_the_mean_stress_factor():
    """Splitting a uniform soil into layers changes nothing, and the factor of Appendix K gives the same."""
    base = {"pressure": q(120.0, "kPa"), "width": q(2.5, "m"), "length": q(4.0, "m"), "experience_factor": q(1.0, "1")}
    one = out("C-3001", layers=_layers((9.0, 6.0)), **base)
    three = out("C-3001", layers=_layers((1.7, 6.0), (3.3, 6.0), (4.0, 6.0)), **base)
    factor = out("C-1307", shape="rectangle_centre", width=q(2.5, "m"), length=q(4.0, "m"), depth=q(9.0, "m"))[
        "mean_factor"
    ]
    assert three["settlement"] == pytest.approx(one["settlement"], rel=1e-6)
    assert one["settlement"] == pytest.approx(120.0 / 6.0 * factor * 9.0, rel=1e-6)


def test_a_footing_without_neighbours_settles_as_in_the_single_calculation():
    layers = _layers((2.0, 5.0), (6.0, 9.0))
    single = out(
        "C-3001",
        pressure=q(150.0, "kPa"),
        width=q(2.0, "m"),
        length=q(3.0, "m"),
        layers=layers,
        experience_factor=q(1.0, "1"),
    )
    row = {"x": q(0.0, "m"), "y": q(0.0, "m"), "width": q(2.0, "m"), "length": q(3.0, "m"), "pressure": q(150.0, "kPa")}
    assert out("C-3003", loads=[row], layers=layers)["settlement"] == pytest.approx(single["settlement"], rel=1e-6)


@pytest.mark.parametrize("depth", [0.5, 2.0, 10.0])
def test_a_trapezoid_is_an_even_load_plus_a_triangle(depth):
    area = {"width": q(3.0, "m"), "length": q(2.0, "m"), "depth": q(depth, "m")}
    even = out("C-1303", pressure=q(50.0, "kPa"), **area)["corner_stress"]
    triangle = out("C-1304", high_pressure=q(100.0, "kPa"), **area)
    both = out("C-1304", low_pressure=q(50.0, "kPa"), high_pressure=q(150.0, "kPa"), **area)
    assert both["low_corner_stress"] == pytest.approx(even + triangle["low_corner_stress"])
    assert both["high_corner_stress"] == pytest.approx(even + triangle["high_corner_stress"])


def test_a_small_loaded_area_acts_like_a_point_load_far_away():
    far = {"depth": q(20.0, "m")}
    area = out("C-1303", pressure=q(100.0, "kPa"), width=q(1.0, "m"), length=q(1.0, "m"), offset_x=q(8.0, "m"), **far)
    point = out("C-1302", point_load=q(100.0, "kN"), distance=q(8.0, "m"), **far)
    assert area["stress"] == pytest.approx(point["stress"], rel=2e-3)


def test_consolidation_time_and_degree_are_inverse():
    clay = {
        "consolidation_coefficient": q(1.5, "m**2/year"),
        "thickness": q(6.0, "m"),
        "drainage": "both_faces",
        "final_settlement": q(200.0, "mm"),
    }
    for wanted in (10.0, 24.0, 26.0, 75.0, 99.0):
        years = out("C-3201", time=q(1.0, "year"), wanted_degree=q(wanted, "percent"), **clay)["time_for_degree"]
        assert out("C-3201", time=q(years, "year"), **clay)["degree"] == pytest.approx(wanted, rel=1e-6)


def test_soil_values_feed_each_other():
    """C-1106 gives the compression modulus that C-1108 turns into the elastic one and back."""
    clay = out("C-1106", void_ratio_1=q(0.8, "1"), void_ratio_2=q(0.77, "1"))["compression_modulus"]
    elastic = out("C-1108", known="compression", modulus=q(clay, "MPa"), poisson=q(0.35, "1"))["elastic_modulus"]
    back = out("C-1108", known="elastic", modulus=q(elastic, "MPa"), poisson=q(0.35, "1"))
    assert back["compression_modulus"] == pytest.approx(clay)


def test_blow_count_correction_matches_the_friction_relation():
    """C-1203 corrects for the overburden in the same way as the power rule of C-1202."""
    stress = q(140.0, "kPa")
    test = out("C-1202", blow_count=q(18.0, "1"), hammer_energy=q(75.0, "percent"), overburden=stress)
    sand = out("C-1203", energy_count=q(test["energy_count"], "1"), overburden=stress)
    assert sand["corrected_count"] == pytest.approx(test["corrected_count"])


def test_water_never_helps_the_bearing_capacity():
    """The capacity of C-2201 grows as the water table falls, and ends at the value without water."""
    base = {
        "friction_angle": q(30.0, "deg"),
        "width": q(2.0, "m"),
        "depth": q(1.5, "m"),
        "unit_weight_above": q(18.0, "kN/m**3"),
        "unit_weight_below": q(19.0, "kN/m**3"),
    }
    values = [
        out("C-2201", water_depth=q(depth, "m"), **base)["ultimate_capacity"] for depth in (0.0, 0.7, 1.5, 3.0, 4.5)
    ]
    assert values == sorted(values)
    assert values[-1] == pytest.approx(out("C-2201", **base)["ultimate_capacity"])


def test_bending_steel_agrees_with_the_footing_rule():
    """The full stress block of C-1403 needs a little less steel than the lever arm of 0.9·h0 in C-4104."""
    section = out(
        "C-1403",
        moment=q(300.0, "kN*m"),
        width=q(1000.0, "mm"),
        height=q(600.0, "mm"),
        tension_cover=q(60.0, "mm"),
        concrete="C30",
        steel="HRB400",
    )
    rule = 300e6 / (0.9 * 360.0 * section["effective_depth"])
    assert 0.9 * rule < section["steel_by_moment"] < rule


def test_strengths_feed_the_slab_shear():
    """C-1406 uses the tensile strength that C-1401 gives."""
    strength = out("C-1401", concrete="C35", steel="HRB400")["tensile_strength"]
    slab = out("C-1406", shear=q(100.0, "kN"), width=q(1000.0, "mm"), effective_depth=q(500.0, "mm"), concrete="C35")
    assert slab["capacity"] == pytest.approx(0.7 * strength * 500.0)


def test_frost_depth_feeds_the_least_depth():
    """The base depth of C-1008 is a lower limit in C-1007."""
    frost = out("C-1008", standard_frost_depth=q(2.0, "m"), soil="clay", frost_heave="weak")["least_depth"]
    assert out("C-1007", foundation="footing", frost_depth=q(frost, "m"))["least_depth"] == pytest.approx(1.9)


STRIP = {
    "moment": q(400.0, "kN*m"),
    "width": q(1000.0, "mm"),
    "height": q(600.0, "mm"),
    "tension_cover": q(60.0, "mm"),
}


def test_the_codes_need_similar_steel_for_the_same_strip():
    """Cylinder strength of 30 MPa and cube strength of 37 MPa stand for the same concrete."""
    steel = q(500.0, "MPa")
    areas = [
        out("C-1405", code=code, concrete_strength=q(f, "MPa"), yield_strength=steel, **STRIP)["steel_by_moment"]
        for code, f in (("en1992", 30.0), ("is456", 37.0), ("hk2013", 37.0))
    ]
    areas.append(out("C-1404", concrete_strength=q(30.0, "MPa"), yield_strength=steel, **STRIP)["steel_by_moment"])
    areas.append(out("C-1403", concrete="C35", steel="HRB500", **STRIP)["steel_by_moment"])
    assert max(areas) < 1.06 * min(areas)


@pytest.mark.parametrize(
    "code, strength, bars", [("en1992", 60.0, 500.0), ("is456", 25.0, 415.0), ("hk2013", 60.0, 500.0)]
)
def test_compression_steel_starts_without_a_jump(code, strength, bars):
    beam = {
        "code": code,
        "width": q(300.0, "mm"),
        "height": q(600.0, "mm"),
        "tension_cover": q(50.0, "mm"),
        "compression_cover": q(50.0, "mm"),
        "concrete_strength": q(strength, "MPa"),
        "yield_strength": q(bars, "MPa"),
    }
    limit = out("C-1405", moment=q(100.0, "kN*m"), **beam)["singly_moment"]
    below = out("C-1405", moment=q(limit * 0.99999, "kN*m"), **beam)
    above = out("C-1405", moment=q(limit * 1.00001, "kN*m"), **beam)
    assert below["compression_steel"] == 0.0 < above["compression_steel"] < 1.0
    assert above["tension_steel"] == pytest.approx(below["tension_steel"], rel=1e-3)


@pytest.mark.parametrize(
    "grade, values",
    [
        (15.0, (0.28, 0.46, 0.60, 0.71, 0.71)),
        (25.0, (0.29, 0.49, 0.64, 0.82, 0.92)),
        (40.0, (0.30, 0.51, 0.68, 0.88, 1.01)),
    ],
)
def test_the_shear_formula_gives_the_table_of_is456(grade, values):
    for percent, printed in zip((0.15, 0.50, 1.00, 2.00, 3.00), values, strict=True):
        strength = out(
            "C-1407",
            code="is456",
            shear=q(10.0, "kN"),
            width=q(1000.0, "mm"),
            effective_depth=q(400.0, "mm"),
            concrete_strength=q(grade, "MPa"),
            steel_area=q(percent * 4000.0, "mm**2"),
        )["shear_strength"]
        assert strength == pytest.approx(printed, abs=0.011)


def test_hansen_without_a_horizontal_force_is_close_to_meyerhof():
    footing = {
        "friction_angle": q(30.0, "deg"),
        "width": q(2.0, "m"),
        "length": q(4.0, "m"),
        "depth": q(1.0, "m"),
        "unit_weight": q(18.0, "kN/m**3"),
        "water_depth": q(20.0, "m"),
    }
    meyerhof = out("C-2202", **footing)["ultimate_capacity"]
    hansen = out("C-2203", vertical_load=q(1000.0, "kN"), **footing)["ultimate_capacity"]
    assert hansen == pytest.approx(meyerhof, rel=0.15)
    pushed = [
        out("C-2203", vertical_load=q(1000.0, "kN"), horizontal_force=q(force, "kN"), **footing)["ultimate_capacity"]
        for force in (1.0, 50.0, 100.0, 200.0)
    ]
    assert hansen > pushed[0] > pushed[1] > pushed[2] > pushed[3]


def test_is6403_goes_from_local_to_general_shear_with_the_density():
    def capacity(density):
        return out(
            "C-2304",
            friction_angle=q(33.0, "deg"),
            shape="square",
            width=q(2.0, "m"),
            depth=q(1.0, "m"),
            unit_weight_above=q(18.0, "kN/m**3"),
            unit_weight_below=q(18.0, "kN/m**3"),
            water_depth=q(20.0, "m"),
            failure="by_density",
            density_index=q(density, "percent"),
        )

    loose, middle, dense = capacity(20.0), capacity(45.0), capacity(70.0)
    assert loose["net_ultimate_capacity"] == pytest.approx(loose["local_shear_capacity"])
    assert dense["net_ultimate_capacity"] == pytest.approx(dense["general_shear_capacity"])
    assert loose["net_ultimate_capacity"] < middle["net_ultimate_capacity"] < dense["net_ultimate_capacity"]


def test_rigid_footing_tilts_the_same_way_when_turned():
    soil = {"load": q(1000.0, "kN"), "modulus": q(20000.0, "kPa"), "poisson_ratio": q(0.3, "1")}
    one = out("C-3305", width=q(2.0, "m"), length=q(4.0, "m"), moment_b=q(200.0, "kN*m"), **soil)
    other = out("C-3305", width=q(4.0, "m"), length=q(2.0, "m"), moment_l=q(200.0, "kN*m"), **soil)
    assert one["tilt_b"] == pytest.approx(other["tilt_l"])
    assert one["largest_settlement"] == pytest.approx(other["largest_settlement"])
    middle = (one["largest_settlement"] + one["smallest_settlement"]) / 2
    assert middle == pytest.approx(one["centre_settlement"])


def test_plain_footing_height_is_just_enough_at_the_largest_overhang():
    footing = {"concrete_strength": q(25.0, "MPa"), "ground_pressure": q(250.0, "kPa"), "height": q(600.0, "mm")}
    first = out("C-4004", overhang=q(300.0, "mm"), **footing)
    again = out("C-4004", overhang=q(first["maximum_overhang"], "mm"), **footing)
    assert again["required_height"] == pytest.approx(600.0)
    assert again["utilization"] == pytest.approx(100.0)


def pad(width, length, **more):
    return {
        "load": q(1800.0, "kN"),
        "width": q(width, "m"),
        "length": q(length, "m"),
        "height": q(700.0, "mm"),
        "steel_cover": q(70.0, "mm"),
        "concrete_strength": q(30.0, "MPa"),
        **more,
    }


def column(long, wide):
    return {"column_length": q(long, "mm"), "column_width": q(wide, "mm")}


@pytest.mark.parametrize(
    ("calc_id", "more"),
    [
        ("C-4202", {}),
        ("C-4203", {"yield_strength": q(400.0, "MPa")}),
        ("C-4301", {"steel_ratio": q(0.4, "percent")}),
        ("C-4306", {"yield_strength": q(500.0, "MPa")}),
        ("C-4307", {"yield_strength": q(415.0, "MPa")}),
    ],
)
def test_a_pad_footing_turned_by_90_degrees_gives_the_same_answer(calc_id, more):
    one = out(calc_id, **pad(2.4, 3.2, **column(500.0, 300.0), **more))
    other = out(calc_id, **pad(3.2, 2.4, **column(300.0, 500.0), **more))
    for name, value in one.items():
        twin = name[:-2] + "_b" if name.endswith("_l") else name[:-2] + "_l" if name.endswith("_b") else name
        if name in ("moment_share", "polar_property", "moment_factor"):  # these belong to a moment along the length
            continue
        assert other[twin] == pytest.approx(value), name


def test_the_moment_factor_agrees_in_both_eurocode_punching_calculations():
    footing = pad(4.0, 4.5, moment=q(250.0, "kN*m"), steel_ratio=q(0.4, "percent"), **column(600.0, 300.0))
    alone = out(
        "C-4302",
        effective_depth=q(630.0, "mm"),
        shear=q(1800.0, "kN"),
        moment_1=q(250.0, "kN*m"),
        **column(600.0, 300.0),
    )
    assert out("C-4301", **footing)["load_factor"] == pytest.approx(alone["beta"])


ROW = ((1.2, 900.0, 40.0), (6.6, 1500.0, -30.0), (12.6, 1700.0, 25.0), (17.4, 1100.0, 60.0))


def strip_beam(length, row):
    return {
        "beam_length": q(length, "m"),
        "columns": [{"position": q(x, "m"), "load": q(n, "kN"), "moment": q(m, "kN*m")} for x, n, m in row],
    }


@pytest.mark.parametrize("calc_id", ["C-4404", "C-4405"])
def test_a_strip_beam_seen_from_the_other_side_gives_the_same_answer(calc_id):
    one = out(calc_id, **strip_beam(18.8, ROW))
    other = out(calc_id, **strip_beam(18.8, [(18.8 - x, n, -m) for x, n, m in reversed(ROW)]))
    for name in ("column_moment", "span_moment", "shear"):
        assert other[name] == pytest.approx(one[name]), name
    for name in ("column_place", "span_place"):
        assert other[name] == pytest.approx(18.8 - one[name], abs=1e-6), name
    assert other["left_reaction"] == pytest.approx(one["right_reaction"])


def test_a_combined_footing_is_a_strip_beam_with_two_columns():
    footing = out(
        "C-4401",
        service_load_1=q(900.0, "kN"),
        service_load_2=q(1200.0, "kN"),
        design_load_1=q(1300.0, "kN"),
        design_load_2=q(1550.0, "kN"),
        column_length_1=q(450.0, "mm"),
        column_width_1=q(450.0, "mm"),
        column_length_2=q(500.0, "mm"),
        column_width_2=q(400.0, "mm"),
        spacing=q(4.5, "m"),
        edge_distance=q(0.4, "m"),
        net_allowable_pressure=q(200.0, "kPa"),
    )
    beam = out("C-4405", **strip_beam(footing["length"], [(0.4, 1300.0, 0.0), (4.9, 1550.0, 0.0)]))
    assert beam["span_moment"] == pytest.approx(footing["top_moment"])
    assert beam["span_place"] == pytest.approx(footing["top_place"])
    assert max(beam["left_reaction"], beam["right_reaction"]) == pytest.approx(
        footing["design_pressure"] * footing["needed_width"]
    )


def test_starter_bars_use_the_anchorage_length_of_the_anchorage_calculation():
    bar = {"bar_diameter": q(28.0, "mm"), "concrete": "C35", "steel": "HRB400"}
    starter = out("C-4507", footing_height=q(1500.0, "mm"), bottom_cover=q(80.0, "mm"), seismic_grade="one", **bar)
    assert starter["anchorage_length"] == pytest.approx(out("C-1411", **bar)["anchorage_length"])
    assert starter["seismic_length"] == pytest.approx(1.15 * starter["anchorage_length"])
