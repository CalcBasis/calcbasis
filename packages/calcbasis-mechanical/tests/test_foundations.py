"""Checks between the foundation calculations that single verification cases cannot make."""

from __future__ import annotations

import math

import calcbasis_mechanical  # noqa: F401
import pytest
from calcbasis import default_registry, run
from calcbasis_mechanical.foundations import _gb, _ground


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


def test_the_round_load_factor_agrees_with_the_closed_form_and_vanishes_far_away():
    for z in (0.5, 2.0, 9.0):
        exact = z - (z * z + 2.0 * 9.0) / math.sqrt(z * z + 9.0) + 6.0
        assert _ground.round_area(3.0, 0.0, z)[0] == pytest.approx(exact)
        inside, outside = (_ground.round_area(3.0, 3.0 * (1.0 + s), z) for s in (-1e-6, 1e-6))
        assert inside == pytest.approx(outside, rel=1e-3)
    assert _ground.round_area(1.0, 60.0, 1.0)[0] < 1e-6


def test_a_raft_without_an_old_soil_weight_settles_like_a_footing():
    layers = ((3.0, 8.0), (12.0, 15.0))
    size = {"width": q(12.0, "m"), "length": q(20.0, "m"), "experience_factor": q(0.7, "1")}
    raft = out(
        "C-3007",
        pressure=q(140.0, "kPa"),
        soil_pressure=q(1e-9, "kPa"),
        excavation_depth=q(3.0, "m"),
        layers=[
            {"thickness": q(h, "m"), "modulus": q(e, "MPa"), "rebound_modulus": q(5.0 * e, "MPa")} for h, e in layers
        ],
        **size,
    )
    footing = out(
        "C-3001",
        pressure=q(140.0, "kPa"),
        layers=[{"thickness": q(h, "m"), "modulus": q(e, "MPa")} for h, e in layers],
        **size,
    )
    assert raft["settlement"] == pytest.approx(footing["settlement"], rel=1e-6)


def test_the_two_checks_of_local_pressure_agree():
    column = {"length": q(500.0, "mm"), "width": q(400.0, "mm")}
    plain = out(
        "C-1408", load=q(1000.0, "kN"), concrete="C25", edge_length=q(300.0, "mm"), edge_width=q(900.0, "mm"), **column
    )
    footing = out(
        "C-4105",
        load=q(1000.0, "kN"),
        column_length=column["length"],
        column_width=column["width"],
        length=q(1.1, "m"),
        width=q(2.2, "m"),
        column_concrete="C40",
        footing_concrete="C25",
    )
    assert footing["gain"] == pytest.approx(plain["gain"])
    assert footing["capacity"] == pytest.approx(plain["capacity"])


def test_a_pedestal_needs_no_less_steel_for_a_larger_moment():
    for shape in ({"width": q(500.0, "mm")}, {"shape": "circle"}):
        areas = [
            out(
                "C-4501",
                load=q(2600.0, "kN"),
                moment=q(m, "kN*m"),
                depth=q(700.0, "mm"),
                steel_cover=q(50.0, "mm"),
                concrete="C30",
                **shape,
            )["steel_by_force"]
            for m in range(0, 1500, 100)
        ]
        assert areas == sorted(areas)
        assert areas[-1] > 0.0


def slab(r4=None, **k):
    radii = {
        "outer_radius": 7.5,
        "wall_outer_radius": 5.3,
        "wall_inner_radius": 4.7,
        **({"inner_radius": r4} if r4 else {}),
    }
    return {**{a: q(b, "m") for a, b in radii.items()}, "net_pressure": q(300.0, "kPa"), **k}


def test_a_ring_slab_with_a_tiny_hole_bends_like_a_round_slab():
    ring, disc = out("C-4602", **slab(1e-4)), out("C-4601", bar_layout="radial", **slab())
    for name in ("radial_moment", "hoop_moment", "inside_moment"):
        assert ring[name] == pytest.approx(disc[name], rel=1e-4)


def test_a_long_beam_on_springs_agrees_with_the_endless_beam():
    beam = {"width": q(1.0, "m"), "subgrade_modulus": q(20.0, "MPa/m"), "place": q(21.0, "m")}
    short = out(
        "C-5004",
        length=q(40.0, "m"),
        concrete_modulus=q(30000.0, "MPa"),
        moment_of_inertia=q(1e10, "mm**4"),
        columns=[{"position": q(20.0, "m"), "load": q(500.0, "kN")}],
        **beam,
    )
    endless = out(
        "G-3610",
        load=q(500.0, "kN"),
        load_position="interior",
        elastic_modulus=q(30000.0, "MPa"),
        moment_of_inertia=q(1e10, "mm**4"),
        subgrade_modulus=beam["subgrade_modulus"],
        width=q(1000.0, "mm"),
        length=q(40.0, "m"),
        distance=q(1.0, "m"),
    )
    assert short["max_moment"] == pytest.approx(endless["max_moment"], rel=1e-5)
    assert short["max_settlement"] == pytest.approx(endless["max_deflection"], rel=1e-5)
    for name, other in (("moment", "moment"), ("shear", "shear"), ("settlement", "deflection")):
        assert short[name] == pytest.approx(endless[other], rel=1e-4)


def test_a_beam_on_springs_is_in_balance():
    from calcbasis_mechanical.foundations._raft import SpringBeam

    beam = SpringBeam(9.0, 6e5, 45000.0, [(0.0, 300.0, 40.0), (6.0, 700.0, -90.0)], [(2.0, 9.0, 50.0)])
    sizes = beam.factors()
    n = 9000
    xs = [9.0 * (i + 0.5) / n for i in range(n)]
    soil = [beam.k * beam.state(x, sizes)[0] * 9.0 / n for x in xs]
    assert sum(soil) == pytest.approx(300.0 + 700.0 + 350.0, rel=1e-6)
    assert sum(r * x for r, x in zip(soil, xs, strict=True)) == pytest.approx(
        40.0 + 700.0 * 6.0 - 90.0 + 350.0 * 5.5, rel=1e-6
    )
    assert beam.state(6.0, sizes)[1] - beam.state(6.0, sizes, False)[1] == pytest.approx(-90.0)


def test_the_raft_limit_matches_the_pressure_below_a_footing():
    raft = out(
        "C-5101",
        length=q(12.0, "m"),
        width=q(8.0, "m"),
        columns=[{"x": q(6.0, "m"), "y": q(4.0, "m"), "load": q(4000.0, "kN"), "moment_x": q(700.0, "kN*m")}],
    )
    assert raft["max_pressure"] == pytest.approx(4000.0 / 96.0 + 6.0 * 700.0 / (8.0 * 144.0))
    assert raft["utilization"] == pytest.approx(100.0 * 0.175 / 0.2)


def test_a_long_basement_wall_bends_like_a_strip():
    plate = out(
        "C-5402",
        length=q(16.0, "m"),
        wall_height=q(4.0, "m"),
        top_pressure=q(0.0, "kPa"),
        base_pressure=q(36.0, "kPa"),
        height=q(300.0, "mm"),
        effective_depth=q(250.0, "mm"),
        top_edge="pinned",
        side_edges="fixed",
        base_edge="fixed",
        concrete="C30",
        steel="HRB400",
    )
    strip = out(
        "C-5401",
        support="propped",
        height=q(4.0, "m"),
        unit_weight=q(18.0, "kN/m**3"),
        rest_coefficient=q(0.5, "1"),
    )
    assert plate["base_moment"] == pytest.approx(strip["base_moment"], rel=0.01)


@pytest.mark.parametrize("cross_span", [6.0, 7.0, 8.0])
def test_raft_strips_carry_the_whole_static_moment(cross_span):
    r = out(
        "C-5107",
        edge="interior",
        net_pressure=q(200.0, "kPa"),
        span=q(8.0, "m"),
        cross_span=q(cross_span, "m"),
        support_size=q(0.8, "m"),
        support_width=q(0.8, "m"),
        height=q(1400.0, "mm"),
    )
    column = min(8.0, cross_span) / 2.0
    middle = cross_span - column
    total = column * (r["column_support_moment"] + r["column_span_moment"])
    total += middle * (r["middle_support_moment"] + r["middle_span_moment"])
    assert total == pytest.approx(r["static_moment"])


def test_an_uplift_slab_splits_its_moment_like_a_raft():
    slab = out(
        "C-5404",
        water_head=q(4.0, "m"),
        dead_load=q(12.0, "kPa"),
        span=q(8.0, "m"),
        cross_span=q(8.0, "m"),
        support_size=q(2.0, "m"),
        height=q(400.0, "mm"),
        effective_depth=q(340.0, "mm"),
        edge="interior",
        concrete="C30",
        steel="HRB400",
    )
    raft = out(
        "C-5107",
        edge="interior",
        net_pressure=q(slab["net_uplift"], "kPa"),
        span=q(8.0, "m"),
        cross_span=q(8.0, "m"),
        support_size=q(2.0, "m"),
        support_width=q(2.0, "m"),
        height=q(1400.0, "mm"),
    )
    for name in ("static_moment", "column_support_moment", "column_span_moment", "middle_span_moment"):
        assert slab[name] == pytest.approx(raft[name])


def test_the_chosen_pile_group_gives_the_same_loads_as_its_layout():
    group = out(
        "C-6007",
        load=q(8000.0, "kN"),
        pile_capacity=q(1200.0, "kN"),
        moment_x=q(1500.0, "kN*m"),
        moment_y=q(600.0, "kN*m"),
        pile_size=q(0.5, "m"),
        spacing=q(1.75, "m"),
        cap_depth=q(2.5, "m"),
    )
    places = [
        {"x": q(1.75 * i, "m"), "y": q(1.75 * j, "m")}
        for i in range(round(group["piles_along"]))
        for j in range(round(group["piles_across"]))
    ]
    loads = out(
        "C-6001",
        piles=places,
        load=q(8000.0, "kN"),
        cap_weight=q(group["cap_weight"], "kN"),
        moment_x=q(1500.0, "kN*m"),
        moment_y=q(600.0, "kN*m"),
    )
    for name in ("max_load", "min_load", "mean_load"):
        assert loads[name] == pytest.approx(group[name])
    check = out(
        "C-6002",
        pile_capacity=q(1200.0, "kN"),
        mean_load=q(loads["mean_load"], "kN"),
        max_load=q(loads["max_load"], "kN"),
    )
    assert check["utilization"] == pytest.approx(group["utilization"])


def test_a_large_pile_starts_where_the_small_pile_ends():
    layers = [{"thickness": q(10.0, "m"), "side_resistance": q(50.0, "kPa")}]
    small = out(
        "C-6101", shape="round", pile_size=q(0.8, "m"), layers=layers, tip_resistance=q(2000.0, "kPa"), basis="ultimate"
    )
    large = out(
        "C-6103",
        shaft_diameter=q(0.8, "m"),
        layers=layers,
        tip_resistance=q(2000.0, "kPa"),
        tip_soil="sand_gravel",
    )
    assert large["capacity"] == pytest.approx(small["capacity"])


def test_open_pipe_piles_to_both_codes():
    common = {
        "layers": [{"thickness": q(20.0, "m"), "side_resistance": q(50.0, "kPa")}],
        "tip_resistance": q(5000.0, "kPa"),
        "embedment": q(1.0, "m"),
    }
    jgj94 = {"pile_kind": "hollow_round", "outer_size": q(0.5, "m"), "inner_diameter": q(0.25, "m")}
    jgj406 = {"outer_diameter": q(0.5, "m"), "wall_thickness": q(0.125, "m")}
    first, second = out("C-6104", **jgj94, **common), out("C-6111", **jgj406, **common)
    assert first["plug_factor"] == pytest.approx(2.0 * second["plug_factor"])
    assert first["capacity"] > second["capacity"]
    closed = [out(i, **own, **common, tip="closed") for i, own in (("C-6104", jgj94), ("C-6111", jgj406))]
    assert closed[0]["capacity"] == pytest.approx(closed[1]["capacity"])


def test_both_us_methods_for_driven_piles_agree_when_the_friction_does():
    """alpha times the strength equals beta times the stress in the middle of the layer."""
    common = {"shape": "square", "pile_size": q(0.3, "m")}
    layer = {"thickness": q(10.0, "m"), "unit_weight": q(10.0, "kN/m**3")}
    alpha = out(
        "C-6202",
        **common,
        layers=[{**layer, "undrained_strength": q(40.0, "kPa"), "adhesion_factor": q(0.5, "1")}],
        toe_strength=q(0.0, "kPa"),
    )
    beta = out("C-6203", **common, layers=[{**layer, "beta": q(0.4, "1")}], toe_factor=q(0.0, "1"))
    assert alpha["shaft_resistance"] == pytest.approx(beta["shaft_resistance"])


def test_downdrag_free_pile_has_the_capacity_of_an_ordinary_pile():
    rows = [
        {"thickness": q(8.0, "m"), "side_resistance": q(30.0, "kPa")},
        {"thickness": q(7.0, "m"), "side_resistance": q(70.0, "kPa")},
    ]
    more = {"unit_weight": q(9.0, "kN/m**3"), "negative_factor": q(0.25, "1")}
    free = out(
        "C-6501",
        pile_diameter=q(0.6, "m"),
        layers=[{**r, **more} for r in rows],
        soft_depth=q(8.0, "m"),
        bearing_layer="dense_sand",
        neutral_depth=q(0.0, "m"),
        tip_resistance=q(3000.0, "kPa"),
    )
    plain = out(
        "C-6101",
        shape="round",
        pile_size=q(0.6, "m"),
        layers=rows,
        tip_resistance=q(3000.0, "kPa"),
        basis="ultimate",
    )
    assert free["drag_load"] == pytest.approx(0.0)
    assert free["capacity"] == pytest.approx(plain["capacity"])


def test_uplift_to_jgj94_and_jgj476_differs_by_the_weight_of_the_pile():
    rows = [{"thickness": q(12.0, "m"), "side_resistance": q(60.0, "kPa"), "uplift_factor": q(0.7, "1")}]
    first = out("C-6503", shaft_diameter=q(0.6, "m"), layers=rows)
    second = out(
        "C-6507",
        pile_size=q(0.6, "m"),
        layers=[{**r, "liquefaction_factor": q(1.0, "1")} for r in rows],
        net_uplift=q(30.0, "kPa"),
        spacing_x=q(3.0, "m"),
        spacing_y=q(3.0, "m"),
        soil_unit_weight=q(10.0, "kN/m**3"),
    )
    assert first["pile_resistance"] == pytest.approx(second["ultimate_resistance"])
    assert first["capacity"] - first["pile_weight"] == pytest.approx(second["capacity"])


def test_pile_under_lateral_load_agrees_between_codes():
    """JGJ 94, Table 5.7.2 and FHWA GEC 3 give the same movement of a long pile with a free head."""
    pile = out(
        "C-6601",
        pile_type="bored",
        shape="round",
        pile_size=q(0.8, "m"),
        pile_length=q(25.0, "m"),
        steel_ratio=q(1.0, "%"),
        cover=q(50.0, "mm"),
        concrete_modulus=q(30000.0, "MPa"),
        tensile_strength=q(1.43, "MPa"),
        soil_growth=q(10.0, "MN/m**4"),
        head="pinned",
        allowed_movement=q(10.0, "mm"),
    )
    bending = q(pile["rigidity"], "kN*m**2")
    factor = out(
        "C-6602",
        shape="round",
        pile_size=q(0.8, "m"),
        rigidity=bending,
        layers=[{"thickness": q(20.0, "m"), "soil_growth": q(10.0, "MN/m**4")}],
    )
    assert factor["deformation_factor"] == pytest.approx(pile["deformation_factor"])
    springs = out("C-6612", rigidity=bending, modulus_growth=q(10.0 * pile["working_width"], "MN/m**3"))
    assert springs["stiffness_length"] == pytest.approx(factor["elastic_length"])
    assert 0.75 * 0.01 * springs["free_head_stiffness"] == pytest.approx(pile["resistance"], rel=0.01)


def test_shortening_of_a_pile_is_the_same_in_both_calculations():
    load = {"pile_length": q(18.0, "m")}
    spring = out(
        "C-6612",
        rigidity=q(2.5e5, "kN*m**2"),
        modulus_growth=q(12.0, "MN/m**3"),
        axial_rigidity=q(30000.0 * 0.5 * 1000.0, "kN"),
        axial_load=q(2000.0, "kN"),
        **load,
    )
    alone = out("C-6705", load=q(2000.0, "kN"), area=q(0.5, "m**2"), elastic_modulus=q(30000.0, "MPa"), **load)
    assert spring["full_shortening"] == pytest.approx(alone["full_shortening"])


def test_steel_of_a_round_section_gives_back_its_moment():
    section = {"diameter": q(900.0, "mm"), "bar_circle": q(770.0, "mm"), "concrete": "C35"}
    for axial in ({}, {"axial_load": q(1500.0, "kN")}, {"tension": q(400.0, "kN")}):
        steel = out("C-6803", moment=q(700.0, "kN*m"), **axial, **section)["steel_needed"]
        found = out("C-6803", steel_area=q(steel, "mm**2"), **axial, **section)
        assert found["moment_capacity"] == pytest.approx(700.0, rel=1e-6)


def test_lifting_at_the_best_place_makes_the_moments_equal():
    pile = {"pile_length": q(14.0, "m"), "pile_size": q(0.45, "m")}
    for lift in ("one_point", "two_point", "three_point"):
        best = out("C-6809", lift=lift, **pile)
        other = best["span_moment"] if lift != "three_point" else best["middle_moment"]
        assert best["end_moment"] == pytest.approx(other)
        for shift in (0.95, 1.05):
            place = q(shift * best["best_distance"], "m")
            assert out("C-6809", lift=lift, lifting_distance=place, **pile)["largest_moment"] > best["largest_moment"]


def test_the_tie_spacing_that_is_needed_carries_the_shear():
    pile = {"diameter": q(800.0, "mm"), "concrete": "C30", "tie_diameter": q(10.0, "mm")}
    for axial in ({}, {"axial_load": q(900.0, "kN")}, {"tension": q(300.0, "kN")}):
        first = out("C-6804", tie_spacing=q(150.0, "mm"), load=q(700.0, "kN"), **axial, **pile)
        again = out("C-6804", tie_spacing=q(first["spacing_needed"], "mm"), **axial, **pile)
        assert again["capacity"] == pytest.approx(700.0)


def test_both_trusses_of_a_pile_cap_agree():
    cap = {
        "load": q(3000.0, "kN"),
        "pile_count": "four",
        "spacing": q(1.8, "m"),
        "spacing_across": q(1.5, "m"),
        "column_x": q(0.6, "m"),
        "column_y": q(0.4, "m"),
        "truss_depth": q(1100.0, "mm"),
    }
    plain = out("C-7105", tie_strength=q(500.0 / 1.15, "MPa"), **cap)
    code = out(
        "C-7102",
        pile_size=q(0.6, "m"),
        effective_depth=q(1200.0, "mm"),
        concrete_strength=q(30.0, "MPa"),
        yield_strength=q(500.0, "MPa"),
        **cap,
    )
    for name in ("tie_steel", "tie_steel_across", "strut_force", "strut_angle", "pile_load"):
        assert code[name] == pytest.approx(plain[name])


def test_length_of_an_anchor_gives_twice_its_pull_in_the_group():
    for ground in ("rock", "soil"):
        anchor = {"ground": ground, "anchor_diameter": q(180.0, "mm")}
        length = out("C-7204", load=q(150.0, "kN"), bond_strength=q(150.0, "kPa"), **anchor)["length_needed"]
        layer = {"thickness": q(length, "m"), "bond": q(150.0, "kPa"), "factor": q(1.0, "1")}
        group = out(
            "C-7205",
            layers=[layer],
            spacing_x=q(2.0, "m"),
            spacing_y=q(2.0, "m"),
            buoyant_weight=q(11.0, "kN/m**3"),
            **anchor,
        )
        assert group["single_strength"] == pytest.approx(300.0)


def test_a_square_column_gives_the_same_moment_in_both_cap_formulas_of_three_piles():
    cap = {"pile_load": q(700.0, "kN"), "spacing": q(1.6, "m"), "column_x": q(0.45, "m")}
    equal = out("C-7002", **cap)["moment"]
    general = out("C-7002", short_spacing=q(1.6, "m"), **cap)
    assert general["moment"] == pytest.approx(equal)
    assert general["base_moment"] == pytest.approx(equal)


def test_a_block_from_its_parts_vibrates_as_its_springs_and_mass_say():
    block = {"size_x": q(4.0, "m"), "size_y": q(3.0, "m"), "size_z": q(2.0, "m"), "z": q(1.0, "m")}
    block |= {"x": q(0.0, "m"), "y": q(0.0, "m"), "density": q(2.5, "t/m**3")}
    body = out("C-8007", blocks=[block], base_x=q(4.0, "m"), base_y=q(3.0, "m"))
    soil = out("C-8001", base_area=q(12.0, "m**2"), soil="clay", bearing_capacity=q(150.0, "kPa"))
    springs = out("C-8002", coefficient=q(soil["coefficient"], "kN/m**3"), base_x=q(4.0, "m"), base_y=q(3.0, "m"))
    up = out(
        "C-8101",
        force=q(10.0, "kN"),
        speed=q(300.0, "rpm"),
        stiffness=q(springs["vertical_stiffness"], "kN/m"),
        damping=q(0.1, "1"),
        foundation_mass=q(body["mass"], "t"),
    )
    pump = out(
        "C-8405",
        machine_mass=q(1e-6, "t"),
        base_x=q(4.0, "m"),
        base_y=q(3.0, "m"),
        height=q(2.0, "m"),
        bearing_capacity=q(150.0, "kPa"),
        coefficient=q(soil["coefficient"], "kN/m**3"),
        speed=q(300.0, "rpm"),
        exciting_force=q(10.0, "kN"),
        damping=q(0.1, "1"),
    )
    assert pump["displacement"] == pytest.approx(up["displacement"], rel=1e-5)
    sway = {
        "speed": q(300.0, "rpm"),
        "mass": q(body["mass"], "t"),
        "inertia": q(body["inertia_y"], "t*m**2"),
        "horizontal_stiffness": q(springs["horizontal_stiffness"], "kN/m"),
        "rocking_stiffness": q(springs["rocking_stiffness_y"], "kN*m/rad"),
        "top_height": q(1.0, "m"),
        "base_height": q(body["centre_height"], "m"),
        "point_distance": q(2.0, "m"),
        "damping_1": q(0.05, "1"),
        "damping_2": q(0.05, "1"),
    }
    both = out("C-8103", horizontal_force=q(10.0, "kN"), moment=q(5.0, "kN*m"), **sway)
    force = out("C-8103", horizontal_force=q(10.0, "kN"), **sway)
    moment = out("C-8103", moment=q(5.0, "kN*m"), **sway)
    assert both["horizontal_displacement"] == pytest.approx(
        force["horizontal_displacement"] + moment["horizontal_displacement"]
    )
    assert both["first_frequency"] < both["sliding_frequency"] < both["second_frequency"]


def test_half_space_damping_agrees_with_its_dashpots():
    import math

    found = out(
        "C-8111",
        shear_modulus=q(60.0, "MPa"),
        poisson_ratio=q(0.35, "1"),
        soil_density=q(1.9, "t/m**3"),
        base_width=q(3.0, "m"),
        base_length=q(4.0, "m"),
        mass=q(70.0, "t"),
        rocking_inertia=q(120.0, "t*m**2"),
        torsional_inertia=q(140.0, "t*m**2"),
    )
    for name, body in (("vertical", 70.0), ("horizontal", 70.0), ("rocking", 120.0), ("torsional", 140.0)):
        critical = 2.0 * math.sqrt(found[f"{name}_stiffness"] * body)
        assert found[f"{name}_damping"] == pytest.approx(found[f"{name}_dashpot"] / critical, rel=3e-3)


def test_lean_concrete_columns_agree_with_the_single_steps():
    layers = [{"thickness": q(6.0, "m"), "shaft_resistance": q(22.0, "kPa")}]
    plan = {"diameter": q(0.4, "m"), "pattern": "triangle", "spacing": q(1.5, "m"), "soil_capacity": q(120.0, "kPa")}
    deep = {"depth": q(3.0, "m"), "soil_unit_weight": q(18.0, "kN/m**3")}
    tip = {"tip_resistance": q(900.0, "kPa"), "layers": layers}
    whole = out("C-9305", pressure=q(250.0, "kPa"), base_area=q(200.0, "m**2"), **plan, **deep, **tip)
    single = out("C-9303", diameter=plan["diameter"], **tip)["column_capacity"]
    ground = out(
        "C-9302",
        column_type="bonded",
        column_capacity=q(single, "kN"),
        column_factor=q(0.8, "1"),
        soil_factor=q(0.9, "1"),
        **plan,
        **deep,
    )
    assert whole["corrected_capacity"] == pytest.approx(ground["corrected_capacity"])
    strength = out(
        "C-9303",
        diameter=plan["diameter"],
        column_factor=q(0.8, "1"),
        corrected_capacity=q(ground["corrected_capacity"], "kPa"),
        **tip,
        **deep,
    )
    assert whole["needed_strength"] == pytest.approx(strength["needed_strength"])


def test_ground_without_gain_settles_like_natural_ground():
    base = {
        "pressure": q(130.0, "kPa"),
        "width": q(3.0, "m"),
        "length": q(5.0, "m"),
        "layers": [
            {"thickness": q(4.0, "m"), "modulus": q(6.0, "MPa")},
            {"thickness": q(8.0, "m"), "modulus": q(12.0, "MPa")},
        ],
        "experience_factor": q(1.0, "1"),
        "bottom": "rock",
    }
    treated = out(
        "C-9304",
        treated_depth=q(6.0, "m"),
        composite_capacity=q(150.0, "kPa"),
        natural_capacity=q(150.0, "kPa"),
        **base,
    )
    assert treated["settlement"] == pytest.approx(out("C-3001", **base)["settlement"])


def test_tower_crane_slab_agrees_with_footing_pressure():
    for moment in (500.0, 2500.0):
        crane = out(
            "C-9009",
            shape="rectangle",
            width=q(6.0, "m"),
            height=q(1.4, "m"),
            mast_width=q(1.6, "m"),
            vertical_load=q(600.0, "kN"),
            moment=q(moment, "kN*m"),
            soil_capacity=q(200.0, "kPa"),
        )
        weight = 36.0 * 1.4 * 25.0
        assert crane["foundation_weight"] == pytest.approx(weight)
        base = _gb.base_pressure(600.0 + weight, moment, 6.0, 6.0, "test")
        assert crane["largest_pressure"] == pytest.approx(base["max"])


def test_more_spacing_never_weakens_bonded_anchors():
    last = 0.0
    for spacing in (100.0, 150.0, 200.0, 300.0, 400.0, 500.0):
        group = out(
            "C-8704",
            anchor_type="bonded",
            group_tension=q(1.0, "kN"),
            count_1=q(2.0, "1"),
            spacing_1=q(spacing, "mm"),
            embedment=q(120.0, "mm"),
            member_thickness=q(500.0, "mm"),
            cube_strength=q(30.0, "MPa"),
            bolt_yield=q(640.0, "MPa"),
            bolt_area=q(84.3, "mm**2"),
            bolt_diameter=q(12.0, "mm"),
        )
        now = min(group["cone_resistance"], group["bond_resistance"])
        assert now >= last * (1.0 - 1e-9)
        last = now


def test_strip_stress_agrees_with_a_long_rectangle():
    for depth in (0.5, 2.0, 5.0):
        strip = out("C-1306", load=q(100.0, "kPa"), crest_width=q(2.0, "m"), depth=q(depth, "m"))
        area = out(
            "C-1303",
            pressure=q(100.0, "kPa"),
            width=q(2.0, "m"),
            length=q(400.0, "m"),
            depth=q(depth, "m"),
        )
        assert strip["stress_centre"] == pytest.approx(area["centre_stress"], rel=1e-3)


def test_stages_that_come_at_once_agree_with_the_drain_formula():
    drains = out(
        "C-3204",
        pattern="triangle",
        spacing=q(1.2, "m"),
        drain_diameter=q(66.0, "mm"),
        radial_coefficient=q(0.002, "m**2/day"),
        time=q(150.0, "day"),
        smear_ratio=q(2.0, "1"),
        permeability_ratio=q(3.0, "1"),
    )
    stages = out(
        "C-3203",
        stages=[{"load": q(80.0, "kPa"), "start": q(0.0, "day"), "end": q(1e-4, "day")}],
        time=q(150.0, "day"),
        drainage="radial",
        radial_coefficient=q(0.002, "m**2/day"),
        served_diameter=q(drains["served_diameter"], "m"),
        drain_factor=q(drains["drain_factor"], "1"),
    )
    assert stages["degree"] == pytest.approx(drains["degree"], rel=1e-5)


def test_hong_kong_and_chinese_capacity_agree_on_level_ground():
    for angle, cohesion in ((0.0, 80.0), (25.0, 10.0), (35.0, 0.0)):
        sides = {"width": q(2.0, "m"), "length": q(5.0, "m"), "depth": q(1.0, "m")}
        soil = {"friction_angle": q(angle, "deg"), "cohesion": q(cohesion, "kPa")}
        weight = q(18.0, "kN/m**3")
        hong_kong = out("C-2303", unit_weight=weight, vertical_load=q(10.0, "kN"), **sides, **soil)
        chinese = out("C-2108", shape="rectangle", unit_weight_above=weight, unit_weight_below=weight, **sides, **soil)
        # the shape factor for cohesion is 1 + 0.2 B/L in one code and 1 + B/L N_q/N_c in the other
        assert hong_kong["ultimate_capacity"] == pytest.approx(chinese["ultimate_capacity"], rel=2e-3)


def test_needed_thickness_of_a_plain_footing_uses_all_of_the_bending_strength():
    footing = {
        "support": "column",
        "factored_load": q(900.0, "kN"),
        "width": q(1800.0, "mm"),
        "length": q(1800.0, "mm"),
        "support_width": q(400.0, "mm"),
        "support_length": q(400.0, "mm"),
        "concrete_strength": q(20.0, "MPa"),
    }
    need = out("C-4003", thickness=q(700.0, "mm"), **footing)["needed_thickness"]
    again = out("C-4003", thickness=q(need, "mm"), **footing)
    assert again["bending_utilization"] == pytest.approx(100.0)
    section = out(
        "C-1410",
        code="aci318_95",
        width=q(1000.0, "mm"),
        height=q(need, "mm"),
        concrete_strength=q(20.0, "MPa"),
        moment=q(again["soil_pressure"] * 0.7**2 / 2.0, "kN*m"),
    )
    assert section["utilization"] == pytest.approx(100.0)


def test_slope_is_just_safe_at_the_allowed_depth():
    slope = {
        "slope_angle": q(30.0, "deg"),
        "cohesion": q(10.0, "kPa"),
        "friction_angle": q(25.0, "deg"),
        "unit_weight": q(18.0, "kN/m**3"),
        "saturated_weight": q(20.0, "kN/m**3"),
    }
    first = out("C-2406", slip_depth=q(2.0, "m"), water_height=q(1.0, "m"), **slope)
    depth = first["allowed_depth"]
    again = out("C-2406", slip_depth=q(depth, "m"), water_height=q(depth / 2.0, "m"), **slope)
    assert again["safety"] == pytest.approx(1.5)


def test_vertical_piles_in_a_raked_group_agree_with_the_stiff_cap_formula():
    columns = [(-2.0, 2), (0.0, 3), (2.0, 2)]
    rows = [{"x": q(x, "m"), "rake": q(0.0, "deg"), "count": q(float(n), "1")} for x, n in columns]
    group = out(
        "C-6005",
        vertical_load=q(7000.0, "kN"),
        moment=q(800.0, "kN*m"),
        rows=rows,
        axial_stiffness=q(2e5, "kN/m"),
        lateral_stiffness=q(1e4, "kN/m"),
    )
    assert group["largest_load"] == pytest.approx(7000.0 / 7.0 + 800.0 * 2.0 / 16.0)
    assert group["smallest_load"] == pytest.approx(7000.0 / 7.0 - 800.0 * 2.0 / 16.0)


def test_grouting_never_weakens_a_bored_pile():
    soil = [
        {"thickness": q(12.0, "m"), "side_resistance": q(45.0, "kPa"), "soil": q(2.0, "1")},
        {"thickness": q(9.0, "m"), "side_resistance": q(80.0, "kPa"), "soil": q(4.0, "1")},
    ]
    pile = {"pile_diameter": q(1.0, "m"), "layers": soil, "tip_resistance": q(2500.0, "kPa")}
    tip = {way: out("C-6106", drilling=way, **pile) for way in ("wet", "dry")}
    both = out("C-6106", drilling="wet", shaft_grouting=[{"depth": q(12.0, "m")}], **pile)
    assert both["capacity"] > tip["wet"]["capacity"] > tip["dry"]["capacity"]
    assert tip["dry"]["gain"] > 0.0


def test_the_final_set_and_the_ultimate_load_belong_together():
    hammer = {
        "hammer_weight": q(160.0, "kN"),
        "drop": q(3.0, "m"),
        "pile_weight": q(70.0, "kN"),
        "helmet_weight": q(10.0, "kN"),
        "restitution": q(0.32, "1"),
        "pile_soil_compression": q(25.0, "mm"),
        "safety_factor": q(2.0, "1"),
    }
    ordered = out("C-6402", wanted_load=q(6000.0, "kN"), **hammer)["calculated_set"]
    measured = out("C-6402", set_per_ten=q(ordered, "mm"), **hammer)
    assert measured["allowable_load"] == pytest.approx(6000.0)


def test_the_needed_penetration_gives_back_the_wanted_load():
    needed = out("C-6211", hammer_energy=q(60.0, "kJ"), wanted_capacity=q(600.0, "kN"))["needed_penetration"]
    again = out("C-6211", hammer_energy=q(60.0, "kJ"), penetration=q(needed, "mm"))
    assert again["allowable_load"] == pytest.approx(600.0)


@pytest.mark.parametrize(
    "soil",
    [
        {
            "soil": "soft_clay",
            "undrained_strength": q(20.0, "kPa"),
            "unit_weight": q(8.0, "kN/m**3"),
            "strain_50": q(0.02, "1"),
        },
        {"soil": "stiff_clay", "undrained_strength": q(100.0, "kPa"), "unit_weight": q(9.0, "kN/m**3")},
        {
            "soil": "sand",
            "density": "medium",
            "friction_angle": q(33.0, "deg"),
            "unit_weight": q(9.0, "kN/m**3"),
        },
        {
            "soil": "weak_rock",
            "rock_strength": q(2.0, "MPa"),
            "rock_modulus": q(200.0, "MPa"),
            "rqd": q(60.0, "%"),
        },
    ],
)
def test_static_p_y_curves_rise_to_the_ultimate_resistance(soil):
    pile = {"pile_diameter": q(0.8, "m"), "depth": q(3.0, "m"), "loading": "static"}
    curve = [out("C-6608", movement=q(0.05 * 1.12**i, "mm"), **pile, **soil) for i in range(90)]
    pushes = [point["resistance"] for point in curve]
    top = curve[0]["ultimate_resistance"]
    assert all(b >= a * (1.0 - 1e-9) for a, b in zip(pushes, pushes[1:], strict=False))
    assert all(b - a < 0.15 * top for a, b in zip(pushes, pushes[1:], strict=False))  # no jumps
    assert pushes[-1] == pytest.approx(top)


def test_forces_balance_at_the_neutral_plane():
    layers = [
        {"thickness": q(10.0, "m"), "side_resistance": q(20.0, "kPa"), "unit_weight": q(8.0, "kN/m**3")},
        {"thickness": q(10.0, "m"), "side_resistance": q(60.0, "kPa"), "unit_weight": q(10.0, "kN/m**3")},
    ]
    r = out(
        "C-6502",
        method="fhwa",
        perimeter=q(1.6, "m"),
        layers=layers,
        permanent_load=q(500.0, "kN"),
        toe_resistance=q(600.0, "kN"),
    )
    below = r["shaft_resistance"] - r["drag_force"] + r["toe_used"]
    assert r["largest_load"] == pytest.approx(below)


def test_two_equal_clay_layers_behave_like_one():
    base = {"width": q(2.0, "m"), "depth": q(1.0, "m"), "unit_weight": q(18.0, "kN/m**3")}
    soil = {"upper_strength": q(50.0, "kPa"), "lower_strength": q(50.0, "kPa")}
    for h in (0.3, 1.0, 3.0):
        assert out("C-2205", layer_thickness=q(h, "m"), **base, **soil)["n_c"] == pytest.approx(5.14)
        circles = out("C-2205", method="slip_circles", layer_thickness=q(h, "m"), **base, **soil)["n_c"]
        assert circles == pytest.approx(5.5202, abs=1e-3)


@pytest.mark.parametrize(
    "soil", [{"soil": "clay", "undrained_strength": q(50.0, "kPa")}, {"soil": "sand", "friction_angle": q(36.0, "deg")}]
)
def test_a_slope_never_helps_a_footing(soil):
    base = {"width": q(2.0, "m"), "depth": q(1.0, "m"), "slope_height": q(6.0, "m"), "unit_weight": q(18.0, "kN/m**3")}
    steep = [
        out("C-2206", place="on_slope", slope_angle=q(a, "deg"), **base, **soil)["slope_factor"]
        for a in range(0, 31, 3)
    ]
    far = [
        out("C-2206", slope_angle=q(25.0, "deg"), edge_distance=q(b, "m"), **base, **soil)["reduction"]
        for b in (0.0, 1.0, 2.0, 4.0, 8.0, 12.0)
    ]
    assert steep == sorted(steep, reverse=True)
    assert far == sorted(far)
    assert far[-1] > 95.0  # the sand chart ends just below level ground


def test_two_liquefaction_methods_are_close_for_clean_sand():
    stress = {"depth": q(6.0, "m"), "total_stress": q(110.0, "kPa"), "effective_stress": q(80.0, "kPa")}
    for count in (8.0, 14.0, 18.0):
        a = out(
            "C-2505",
            method="spt",
            surface_acceleration=0.2,
            magnitude=7.5,
            blow_count=count,
            fines_content=q(3.0, "percent"),
            **stress,
        )
        b = out(
            "C-2506",
            acceleration_ratio=0.2,
            soil_factor=1.0,
            magnitude=7.5,
            blow_count=count,
            fines_content=q(3.0, "percent"),
            **stress,
        )
        assert b["resistance_ratio"] == pytest.approx(a["resistance_ratio_7_5"], rel=0.15)


def test_round_slab_on_soft_ground_bends_like_one_on_even_pressure():
    load = {"column_load": q(1000.0, "kN"), "column_radius": q(0.3, "m"), "radius": q(3.0, "m")}
    even = out("C-4608", support="ground", **load)
    slab = {"thickness": q(1.0, "m"), "elastic_modulus": q(30.0, "GPa")}
    soft = out("C-5006", subgrade_modulus=q(0.5, "MN/m**3"), **slab, **load)
    firm = out("C-5006", subgrade_modulus=q(100.0, "MN/m**3"), **slab, **load)
    assert soft["centre_moment"] == pytest.approx(even["centre_moment"], rel=1e-3)
    assert soft["edge_hoop_moment"] == pytest.approx(even["edge_hoop_moment"], rel=2e-3)
    assert firm["centre_moment"] < soft["centre_moment"]


def test_long_overhang_makes_an_edge_node_an_inner_node():
    strips = {
        "column_load": q(1000.0, "kN"),
        "subgrade_modulus": q(20.0, "MN/m**3"),
        "width_x": q(2.0, "m"),
        "bending_stiffness_x": q(640.0, "MN*m**2"),
        "width_y": q(1.5, "m"),
        "bending_stiffness_y": q(400.0, "MN*m**2"),
    }
    inner = out("C-4407", node="inner", **strips)["load_y"]
    edge = [out("C-4407", node="edge", overhang_y=q(a, "m"), **strips)["load_y"] for a in (0.0, 1.0, 2.0, 30.0)]
    assert edge[:3] == sorted(edge[:3])
    assert edge[-1] == pytest.approx(inner, rel=1e-3)


def test_equal_columns_need_a_rectangular_footing():
    result = out(
        "C-4402",
        **{f"{kind}_load_{i}": q(1000.0, "kN") for kind in ("service", "design") for i in (1, 2)},
        **{f"edge_distance_{i}": q(1.0, "m") for i in (1, 2)},
        **{f"column_length_{i}": q(400.0, "mm") for i in (1, 2)},
        spacing=q(4.0, "m"),
        net_allowable_pressure=q(100.0, "kPa"),
    )
    assert result["width_1"] == pytest.approx(result["width_2"])


def test_one_wheel_bends_the_slab_like_a_column():
    slab = {"thickness": q(200.0, "mm"), "elastic_modulus": q(30.0, "GPa"), "subgrade_modulus": q(50.0, "MN/m**3")}
    radius = math.sqrt(200.0 / (math.pi * 700.0))
    row = {"x": q(0.0, "m"), "y": q(0.0, "m"), "force": q(200.0, "kN"), "contact_pressure": q(700.0, "kPa")}
    wheel = out("C-5304", loads=[row], poisson_ratio=0.2, **slab)
    column = out("C-5006", column_load=q(200.0, "kN"), column_radius=q(radius, "m"), poisson_ratio=0.2, **slab)
    assert wheel["bottom_moment"] == pytest.approx(column["centre_moment"], rel=1e-3)


def test_both_pile_cap_codes_use_the_same_moment_at_the_column():
    piles = [{"x": q(x, "m"), "y": q(y, "m"), "force": q(700.0, "kN")} for x in (-0.8, 0.8) for y in (-0.8, 0.8)]
    cap = {
        "piles": piles,
        "pile_diameter": q(0.5, "m"),
        "column_x": q(0.6, "m"),
        "cap_x": q(2.6, "m"),
        "cap_y": q(2.6, "m"),
        "height": q(900.0, "mm"),
        "effective_depth": q(800.0, "mm"),
        "concrete_strength": q(30.0, "MPa"),
    }
    hong_kong = out("C-7103", theory="bending", yield_strength=q(500.0, "MPa"), **cap)
    india = out("C-7104", yield_strength=q(415.0, "MPa"), **cap)
    assert hong_kong["moment_x"] == pytest.approx(india["moment_x"])


def test_closer_bars_give_finer_cracks():
    widths = [
        out(
            "C-5406",
            method="is3370_tension",
            thickness=q(300.0, "mm"),
            axial_force=q(450.0, "kN/m"),
            bar_diameter=q(d, "mm"),
            bar_spacing=q(s, "mm"),
            cover=q(45.0, "mm"),
            yield_strength=q(415.0, "MPa"),
        )["crack_width"]
        for d, s in ((20.0, 200.0), (16.0, 128.0), (12.0, 72.0))
    ]
    assert widths == sorted(widths, reverse=True)
    assert widths[-1] > 0


def test_block_to_the_indian_code_moves_like_the_chinese_one_without_damping():
    # the Chinese stiffness about the base has no term for the weight, so it is taken off here
    mass, high, area, inertia = 180.0, 1.6, 24.0, 420.0
    cu, ct, cf, base = 45000.0, 24000.0, 85000.0, 72.0
    india = out(
        "C-8109",
        mass=q(mass, "t"),
        mass_inertia=q(inertia, "t*m**2"),
        centre_height=q(high, "m"),
        base_area=q(area, "m**2"),
        base_inertia=q(base, "m**4"),
        compression_modulus=q(cu, "kN/m**3"),
        shear_modulus=q(ct, "kN/m**3"),
        rocking_modulus=q(cf, "kN/m**3"),
        speed=q(300.0, "rpm"),
        vertical_force=q(20.0, "kN"),
        top_height=q(1.0, "m"),
    )
    china = out(
        "C-8101",
        force=q(20.0, "kN"),
        speed=q(300.0, "rpm"),
        stiffness=q(cu * area, "kN/m"),
        damping=0.0,
        foundation_mass=q(mass, "t"),
    )
    assert india["vertical_amplitude"] == pytest.approx(china["displacement"])
    assert india["vertical_frequency"] == pytest.approx(china["natural_frequency"])


def test_square_footing_is_close_to_the_circle_of_equal_area():
    soil = {"shear_modulus": q(50.0, "MPa"), "poisson_ratio": 0.3}
    gazetas = out("C-8112", width=q(3.0, "m"), length=q(3.0, "m"), **soil)
    circle = out("C-8111", base_width=q(3.0, "m"), base_length=q(3.0, "m"), soil_density=q(1.8, "t/m**3"), **soil)
    assert gazetas["vertical_stiffness"] == pytest.approx(circle["vertical_stiffness"], rel=0.05)
    assert gazetas["sliding_y_stiffness"] == pytest.approx(circle["horizontal_stiffness"], rel=0.05)


def test_harder_blow_moves_the_hammer_in_proportion():
    hammer = {
        "drive": "given",
        "falling_weight": q(30.0, "kN"),
        "work": "die_steel",
        "total_weight": q(4000.0, "kN"),
        "stiffness": q(1.2e6, "kN/m"),
        "ground": "natural",
    }
    slow = out("C-8301", impact_speed=q(3.0, "m/s"), **hammer)
    fast = out("C-8301", impact_speed=q(6.0, "m/s"), **hammer)
    assert fast["displacement"] == pytest.approx(2.0 * slow["displacement"])
    assert fast["natural_frequency"] == pytest.approx(slow["natural_frequency"])


def test_soil_cement_ground_equals_the_general_formula_for_bonded_columns():
    shared = {
        "diameter": q(0.5, "m"),
        "pattern": "square",
        "spacing": q(1.2, "m"),
        "soil_capacity": q(80.0, "kPa"),
        "soil_factor": 0.4,
        "column_factor": 1.0,
    }
    layers = [{"thickness": q(8.0, "m"), "shaft_resistance": q(12.0, "kPa")}]
    mixed = out(
        "C-9306",
        method="wet_mixing",
        layers=layers,
        tip_resistance=q(100.0, "kPa"),
        cube_strength=q(4.0, "MPa"),
        **shared,
    )
    general = out("C-9302", column_type="bonded", column_capacity=q(mixed["column_capacity"], "kN"), **shared)
    assert mixed["composite_capacity"] == pytest.approx(general["composite_capacity"])


def test_treating_all_loess_leaves_no_collapse_and_both_calculations_agree():
    layers = [
        {"thickness": q(h, "m"), "collapse": a, "self_weight_collapse": b}
        for h, a, b in ((2.0, 0.05, 0.0), (5.0, 0.04, 0.02), (6.0, 0.03, 0.02))
    ]
    ground = {"layers": layers, "region": "guanzhong", "water_from_below": "no"}
    amount = out("C-9201", **ground)
    grade = out("C-9202", building_class="a", **ground)
    assert grade["total_collapse"] == pytest.approx(amount["total_collapse"])
    assert grade["treated_thickness"] == pytest.approx(amount["collapsible_depth"])
    assert grade["collapse_left"] == 0.0


def test_line_load_behind_a_wall_gives_the_closed_form_thrust_and_offsets_are_symmetric():
    wall = {"wall_height": q(5.0, "m"), "depth": q(2.0, "m")}
    line = out("C-9407", line_loads=[{"load": q(20.0, "kN/m"), "distance": q(3.0, "m")}], **wall)
    assert line["thrust"] == pytest.approx(0.64 * 20.0 / (0.6**2 + 1.0))
    left, right = (
        out("C-9407", point_loads=[{"load": q(20.0, "kN"), "distance": q(3.0, "m"), "offset": q(y, "m")}], **wall)
        for y in (-1.0, 1.0)
    )
    assert left["thrust"] == pytest.approx(right["thrust"])


def test_piles_in_a_circle_and_the_general_pile_group_agree():
    circle = [(4.0 * math.cos(math.pi * i / 4.0), 4.0 * math.sin(math.pi * i / 4.0)) for i in range(8)]
    ring = out(
        "C-7013",
        rings=[{"radius": q(4.0, "m"), "count": q(8.0, "1")}],
        load=q(6000.0, "kN"),
        moment=q(5000.0, "kN*m"),
    )
    piles = [{"x": q(x, "m"), "y": q(y, "m")} for x, y in circle]
    group = out("C-6001", piles=piles, load=q(6000.0, "kN"), moment_x=q(5000.0, "kN*m"))
    assert ring["max_load"] == pytest.approx(group["max_load"])
    crane = out(
        "C-9010",
        piles=piles,
        load=q(6000.0, "kN"),
        moment=q(5000.0, "kN*m"),
        cap_height=q(1.0, "m"),
        cap_weight=q(0.0, "kN"),
    )
    assert crane["max_load"] == pytest.approx(ring["max_load"])


def test_rock_anchors_of_towers_and_buildings_agree_for_short_anchors():
    shared = {
        "anchors": [{"x": q(x, "m"), "y": q(y, "m")} for x in (0.0, 1.0) for y in (0.0, 1.0)],
        "load": q(-250.0, "kN"),
        "moment_x": q(30.0, "kN*m"),
        "hole_diameter": q(110.0, "mm"),
        "bar_diameter": q(32.0, "mm"),
        "bond_length": q(1.4, "m"),
    }
    tower = out("C-7202", rock="hard", **shared)
    building = out("C-7201", bond_strength=q(0.4, "MPa"), **shared)
    assert tower["largest_pull"] == pytest.approx(building["largest_pull"])
    assert tower["capacity"] == pytest.approx(building["capacity"])


def test_turbine_base_equals_the_round_base_on_a_half_space():
    turbine = out(
        "C-9007",
        radius=q(8.0, "m"),
        shear_modulus=q(100.0, "MPa"),
        modulus_factor=0.4,
        poisson_ratio=0.3,
    )
    base = out(
        "C-8111",
        shape="round",
        base_width=q(16.0, "m"),
        shear_modulus=q(40.0, "MPa"),
        poisson_ratio=0.3,
        soil_density=q(1.9, "t/m**3"),
    )
    assert turbine["rotational_stiffness"] * 1000.0 == pytest.approx(base["rocking_stiffness"])


def test_tie_beam_without_load_leaves_equal_piers_under_equal_push_with_equal_moments():
    legs = {
        "pier_height": q(3.0, "m"),
        "load_1": q(500.0, "kN"),
        "load_2": q(500.0, "kN"),
        "horizontal_1": q(40.0, "kN"),
        "horizontal_2": q(40.0, "kN"),
        "tie_beam": "yes",
        "span": q(5.0, "m"),
        "pier_side": q(600.0, "mm"),
        "pier_width": q(600.0, "mm"),
        "beam_height": q(500.0, "mm"),
        "beam_width": q(300.0, "mm"),
    }
    found = out("C-9002", **legs)
    assert found["foot_moment_1"] == pytest.approx(found["foot_moment_2"])
    assert found["beam_force"] == pytest.approx(0.0, abs=1e-9)
    assert found["foot_moment_1"] < found["free_moment_1"]


def test_pit_of_one_stage_equals_the_pit_of_the_quantities():
    whole = out(
        "C-9509",
        boxes=[{"length": q(4.0, "m"), "width": q(3.0, "m"), "height": q(0.8, "m")}],
        depth=q(2.0, "m"),
        blinding_overhang=q(0.1, "m"),
        working_space=q(0.4, "m"),
        side_slope=0.5,
    )
    pit = out(
        "C-9510",
        length=q(4.0, "m"),
        width=q(3.0, "m"),
        working_space=q((whole["pit_top_length"] - whole["pit_depth"] - 4.0) / 2.0, "m"),
        stages=[{"depth": q(whole["pit_depth"], "m"), "slope": 0.5, "bench": q(0.0, "m")}],
        loose_factor=1.2,
    )
    assert pit["volume"] == pytest.approx(whole["excavation_volume"])


def test_wall_without_earthquake_equals_the_gravity_wall():
    quake = out(
        "C-9405",
        code="gec3",
        horizontal_coefficient=1e-12,
        height=q(4.0, "m"),
        base_width=q(2.8, "m"),
        wall_weight=q(170.0, "kN/m"),
        weight_arm=q(1.5, "m"),
        weight_height=q(1.8, "m"),
        friction=0.5,
        soil_unit_weight=q(18.0, "kN/m**3"),
        friction_angle=q(32.0, "deg"),
        material_factor=1.0,
        wall_friction_angle=q(12.0, "deg"),
    )
    calm = out(
        "C-9401",
        height=q(4.0, "m"),
        base_width=q(2.8, "m"),
        wall_weight=q(170.0, "kN/m"),
        weight_arm=q(1.5, "m"),
        back_angle=q(90.0, "deg"),
        earth_pressure=q(quake["static_force"], "kN/m"),
        wall_friction_angle=q(12.0, "deg"),
        friction=0.5,
    )
    assert quake["sliding_safety"] == pytest.approx(calm["sliding_safety"], rel=1e-6)
    assert quake["overturning_safety"] == pytest.approx(calm["overturning_safety"], rel=1e-6)


def test_enlarged_footing_agrees_with_the_thrust_block_on_the_same_base():
    footing = out(
        "C-9601",
        load=q(200.0, "kN"),
        footing_weight=q(88.0, "kN"),
        moment=q(60.0, "kN*m"),
        old_length=q(2.0, "m"),
        old_width=q(1.5, "m"),
        widening_front=q(0.5, "m"),
        widening_back=q(0.5, "m"),
        widening_side=q(0.25, "m"),
        soil_capacity=q(100.0, "kPa"),
    )
    block = out(
        "C-9106",
        thrust=q(100.0, "kN"),
        thrust_height=q(0.6, "m"),
        length=q(3.0, "m"),
        width=q(2.0, "m"),
        height=q(2.0, "m"),
        base_depth=q(0.0, "m"),
        friction=0.6,
        soil_unit_weight=q(18.0, "kN/m**3"),
        friction_angle=q(30.0, "deg"),
    )
    assert footing["max_pressure"] == pytest.approx(block["max_pressure"])


def test_two_equal_kinds_of_columns_equal_one_kind():
    common = {"soil_capacity": q(110.0, "kPa")}
    two = out(
        "C-9309",
        second_type="bonded",
        layout="rectangle",
        diameter_1=q(0.4, "m"),
        diameter_2=q(0.4, "m"),
        spacing_1=q(1.6, "m"),
        spacing_2=q(1.6, "m"),
        column_capacity_1=q(400.0, "kN"),
        column_factor_1=0.85,
        column_capacity_2=q(400.0, "kN"),
        column_factor_2=0.85,
        soil_factor=0.9,
        **common,
    )
    one = out(
        "C-9302",
        column_type="bonded",
        diameter=q(0.4, "m"),
        pattern="square",
        spacing=q(1.6, "m"),
        column_capacity=q(400.0, "kN"),
        column_factor=0.85,
        soil_factor=0.9,
        **common,
    )
    # C-9302 takes the served circle of 1.13 s, which is 0.3 % larger than the square.
    assert two["composite_capacity"] == pytest.approx(one["composite_capacity"], rel=5e-3)


def test_added_load_settles_like_a_new_footing_with_the_same_pressure():
    layers = [{"thickness": q(h, "m"), "modulus": q(e, "MPa")} for h, e in ((3.0, 6.0), (6.0, 10.0))]
    added = out(
        "C-9602",
        added_load=q(300.0, "kN"),
        length=q(3.0, "m"),
        width=q(2.0, "m"),
        layers=layers,
        past_settlement=q(30.0, "mm"),
        settlement_factor=0.8,
    )
    new = out(
        "C-3001",
        pressure=q(50.0, "kPa"),
        length=q(3.0, "m"),
        width=q(2.0, "m"),
        layers=layers,
        experience_factor=0.8,
    )
    assert added["added_settlement"] == pytest.approx(new["settlement"], rel=1e-6)


def test_rock_envelope_touches_the_circle_of_the_triaxial_test():
    rock = {"core_strength": q(50.0, "MPa"), "m_factor": 0.5, "s_factor": 0.001}
    low = 400.0
    high = out("C-1210", confining_stress=q(low, "kPa"), **rock)["major_stress"]
    # Slope of the major stress over the minor stress at failure.
    slope = 1 + 0.5 * 50000.0 / (2 * (high - low))
    sine = (slope - 1) / (slope + 1)
    radius = (high - low) / 2
    plane = out("C-1210", normal_stress=q((high + low) / 2 - radius * sine, "kPa"), **rock)
    assert plane["shear_strength"] == pytest.approx(radius * math.cos(math.asin(sine)), rel=1e-6)
    assert plane["friction_angle"] == pytest.approx(math.degrees(math.asin(sine)), rel=1e-6)


def test_echo_time_and_frequency_step_give_the_same_depth():
    speed = q(3900.0, "m/s")
    time = out("C-6905", wave_speed=speed, defect_time=q(5.0, "ms"))
    step = out("C-6905", wave_speed=speed, defect_frequency_step=q(200.0, "Hz"))
    assert time["defect_depth"] == pytest.approx(step["defect_depth"], rel=1e-9)


def test_mill_and_frozen_footing_share_the_pressure_below_a_base():
    mill = out(
        "C-8402",
        media_weight=q(800.0, "kN"),
        bearing_height=q(7.0, "m"),
        weight=q(6000.0, "kN"),
        base_width=q(6.0, "m"),
        base_length=q(10.0, "m"),
    )
    footing = out(
        "C-9207",
        load=q(6000.0, "kN"),
        moment=q(840.0, "kN*m"),
        base_width=q(10.0, "m"),
        base_length=q(6.0, "m"),
        allowed_pressure=q(200.0, "kPa"),
    )
    assert mill["largest_pressure"] == pytest.approx(footing["largest_pressure"], rel=1e-9)
    assert mill["smallest_pressure"] == pytest.approx(footing["smallest_pressure"], rel=1e-9)


def test_slow_motor_moves_the_frame_like_a_steady_force():
    frames = [
        {
            "beam_inertia": q(0.05, "m**4"),
            "column_inertia": q(0.02, "m**4"),
            "column_height": q(6.0, "m"),
            "column_spacing": q(5.0, "m"),
            "distance": q(x, "m"),
        }
        for x in (4.0, 4.0)
    ]
    result = out(
        "C-8207",
        force=q(10.0, "kN"),
        speed=q(1.0, "rpm"),
        frames=frames,
        elastic_modulus=q(30000.0, "MPa"),
        sliding_stiffness=q(8e5, "kN/m"),
        rocking_stiffness=q(9e6, "kN*m"),
        total_height=q(7.0, "m"),
        machine_mass=q(20.0, "t"),
        slab_mass=q(60.0, "t"),
        column_mass=q(30.0, "t"),
        slab_length=q(8.0, "m"),
        control_distance=q(4.0, "m"),
    )
    steady = 10.0 / result["total_stiffness"]
    assert result["slab_displacement"] == pytest.approx(steady * 1e6, rel=1e-3)


def test_scour_without_general_part_only_removes_the_friction_of_the_hole():
    layers = [
        {
            "thickness": q(12.0, "m"),
            "unit_weight": q(9.0, "kN/m**3"),
            "beta": q(0.3, "1"),
            "constant_friction": q(0.0, "kPa"),
        }
    ]
    common = {"layers": layers, "perimeter": q(2.0, "m"), "tip_area": q(0.25, "m**2"), "tip_coefficient": q(40.0, "1")}
    local = out("C-6508", **common, general_scour=q(0.0, "m"), local_scour=q(3.0, "m"))
    general = out("C-6508", **common, general_scour=q(3.0, "m"), local_scour=q(0.0, "m"))
    hole = 2.0 * 0.3 * 9.0 * 3.0**2 / 2.0
    assert local["resistance_before"] - local["resistance_after"] == pytest.approx(hole, rel=1e-9)
    assert general["resistance_after"] < local["resistance_after"]


def test_liquefied_crust_pushes_with_the_same_pressure_in_both_methods():
    crust = {
        "liquefied_thickness": q(3.0, "m"),
        "crust_thickness": q(2.0, "m"),
        "crust_unit_weight": q(18.0, "kN/m**3"),
        "crust_friction_angle": q(30.0, "deg"),
    }
    row = out("C-6614", method="row_gb50011", **crust, row_width=q(6.0, "m"), liquefied_unit_weight=q(19.0, "kN/m**3"))
    single = out("C-6614", method="piles_fhwa", **crust, pile_diameter=q(0.5, "m"), pile_count=q(4.0, "1"))
    assert row["crust_force"] == pytest.approx(single["crust_force"], rel=1e-9)


def test_stress_in_layered_clay_follows_a_load_from_the_far_side_too():
    common = {
        "soil": "layered_clay",
        "pressure": q(100.0, "kPa"),
        "length": q(3.0, "m"),
        "width": q(2.0, "m"),
        "depth": q(2.0, "m"),
        "poisson_ratio": q(0.0, "1"),
    }
    left = out("C-1309", **common, offset_x=q(-2.0, "m"), offset_y=q(0.7, "m"))
    right = out("C-1309", **common, offset_x=q(2.0, "m"), offset_y=q(-0.7, "m"))
    assert left["stress"] == pytest.approx(right["stress"], rel=1e-9)


def test_hill_wall_agrees_with_the_gravity_wall_without_water():
    level = {
        "height": q(4.0, "m"),
        "base_width": q(2.4, "m"),
        "top_width": q(0.8, "m"),
        "wall_unit_weight": q(22.0, "kN/m**3"),
        "soil_unit_weight": q(18.0, "kN/m**3"),
        "friction_angle": q(32.0, "deg"),
        "base_friction_angle": q(30.0, "deg"),
        "water_height": q(0.001, "m"),
        "surcharge": q(0.0, "kPa"),
    }
    wall = out("C-9406", **level)
    push = wall["earth_force"]
    weight = 22.0 * 4.0 * 1.6
    assert push == pytest.approx(math.tan(math.radians(29.0)) ** 2 * 18.0 * 16.0 / 2.0, rel=1e-9)
    assert wall["sliding_safety"] == pytest.approx(weight * math.tan(math.radians(30.0)) / push, rel=1e-3)


def test_saw_cuts_of_a_floor_get_closer_with_more_shrinkage():
    normal = out("C-5305", thickness=q(150.0, "mm"), shrinkage="normal")
    high = out("C-5305", thickness=q(150.0, "mm"), shrinkage="high")
    assert high["plain_joint_spacing"] < normal["plain_joint_spacing"]


def test_side_by_side_footing_height_goes_with_its_use():
    common = {
        "dead_load": q(800.0, "kN"),
        "imposed_load": q(400.0, "kN"),
        "height": q(650.0, "mm"),
        "steel_cover": q(60.0, "mm"),
        "concrete": "C30",
    }
    one = {"width": q(2.0, "m"), "length": q(3.0, "m"), "column_length": q(600.0, "mm"), "column_width": q(400.0, "mm")}
    long = out("C-4309", **common, **one)
    for code in ("gb", "en", "aci", "is", "hk"):
        assert long[f"steel_l_{code}"] > 0.0
        assert long[f"height_{code}"] <= 650.0 or long[f"utilization_{code}"] > 100.0
    assert long["largest_height"] >= long["smallest_height"]


def test_water_behind_a_wall_adds_to_the_drained_thrust():
    wall = {
        "wall_height": q(5.0, "m"),
        "earth_factor": q(0.33, "1"),
        "unit_weight": q(18.0, "kN/m**3"),
        "saturated_unit_weight": q(20.0, "kN/m**3"),
        "base_width": q(3.0, "m"),
    }
    low = out("C-9408", **wall, water_height=q(1.0, "m"))
    high = out("C-9408", **wall, water_height=q(4.0, "m"))
    assert low["drained_thrust"] == pytest.approx(high["drained_thrust"], rel=1e-9)
    assert high["thrust_ratio"] > low["thrust_ratio"] > 1.0
    seeping = out("C-9408", **wall, water_height=q(4.0, "m"), seepage="yes")
    assert seeping["water_thrust"] < high["water_thrust"]


def test_pile_methods_side_by_side_agree_with_the_jgj94_sum():
    layers = [
        {
            "thickness": q(10.0, "m"),
            "unit_weight": q(18.0, "kN/m**3"),
            "undrained_strength": q(60.0, "kPa"),
            "friction_angle": q(0.0, "deg"),
            "beta": q(0.0, "1"),
            "side_resistance": q(50.0, "kPa"),
        }
    ]
    pile = out("C-6408", diameter=q(0.5, "m"), layers=layers, tip_resistance=q(1000.0, "kPa"))
    assert pile["ultimate_jgj94"] == pytest.approx(math.pi * (0.5 * 50.0 * 10.0 + 0.25 * 0.25 * 1000.0), rel=1e-9)
    assert pile["safe_load"] == pytest.approx(pile["lowest"] / 2.5, rel=1e-9)


def test_notes_are_sentences():
    """A missing comma after a single string turns the note into a list of letters."""
    for calc in default_registry.latest():
        if calc.id.startswith("mechanical/C-"):
            for notes in (calc.assumptions, calc.limitations):
                assert all(len(note) > 10 for note in notes), calc.id
