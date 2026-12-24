"""Checks between the concrete calculations that single verification cases cannot make."""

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


TEE = {
    "width": q(300.0, "mm"),
    "height": q(700.0, "mm"),
    "tension_cover": q(60.0, "mm"),
    "flange_width": q(600.0, "mm"),
    "flange_height": q(100.0, "mm"),
    "concrete": "C30",
    "steel": "HRB400",
}


@pytest.mark.parametrize("moment", [300.0, 506.2, 506.3, 700.0, 1000.0])
def test_the_designed_section_carries_its_moment(moment):
    design = out("R-2001", **TEE, moment=q(moment, "kN*m"), compression_cover=q(40.0, "mm"))
    steel = {"compression_steel": q(design["compression_steel"], "mm**2"), "compression_cover": q(40.0, "mm")}
    check = out(
        "R-2002",
        **TEE,
        tension_steel=q(design["steel_by_moment"], "mm**2"),
        **(steel if design["compression_steel"] > 0.0 else {}),
    )
    assert check["capacity"] == pytest.approx(moment)
    assert check["block_depth"] == pytest.approx(design["block_depth"])


BEAM = {
    "width": q(250.0, "mm"),
    "height": q(600.0, "mm"),
    "concrete": "C30",
    "stirrup_diameter": q(8.0, "mm"),
}


@pytest.mark.parametrize("shear", [200.0, 300.0, 450.0])
def test_the_largest_spacing_carries_the_shear_force(shear):
    beam = {**BEAM, "effective_depth": q(560.0, "mm"), "shear": q(shear, "kN")}
    spacing = out("R-2102", **beam)["largest_spacing"]
    result = out("R-2102", **beam, spacing=q(spacing, "mm"))
    assert result["utilization"] <= 100.0 + 1e-9
    if spacing < result["table_spacing"] and result["needed_steel"] > 2.5 * result["minimum_ratio"] * 1.000001:
        assert result["utilization"] == pytest.approx(100.0)


def test_bending_with_torsion_agrees_with_shear_and_torsion_alone():
    torsion = {
        **BEAM,
        "shear": q(150.0, "kN"),
        "torsion": q(20.0, "kN*m"),
        "core_cover": q(35.0, "mm"),
        "steel": "HRB400",
    }
    alone = out("R-2204", **torsion, effective_depth=q(560.0, "mm"))
    together = out("R-2205", **torsion, moment=q(100.0, "kN*m"), tension_cover=q(40.0, "mm"))
    for name in ("outer_leg", "torsion_bars", "torsion_factor", "torsion_modulus", "bar_levels"):
        assert together[name] == pytest.approx(alone[name]), name
    levels = together["bar_levels"]
    total = together["tension_side"] + together["compressed_side"] + (levels - 2.0) * together["each_level"]
    assert total == pytest.approx(together["bending_steel"] + together["torsion_bars"])


def test_torsion_shares_add_up():
    section = {
        "width": q(300.0, "mm"),
        "height": q(700.0, "mm"),
        "flange_width": q(900.0, "mm"),
        "flange_height": q(120.0, "mm"),
        "concrete": "C35",
    }
    parts = out("R-2201", **section, effective_depth=q(640.0, "mm"), torsion=q(40.0, "kN*m"))
    steel = out(
        "R-2202",
        **section,
        torsion=q(40.0, "kN*m"),
        core_cover=q(35.0, "mm"),
        steel="HRB400",
        stirrup_diameter=q(10.0, "mm"),
    )
    assert steel["torsion_modulus"] == pytest.approx(parts["torsion_modulus"])
    assert steel["web_torsion"] + steel["flange_torsion"] == pytest.approx(40.0)
    assert steel["web_torsion"] / 40.0 == pytest.approx(parts["web_modulus"] / parts["torsion_modulus"])


DEEP = {
    "width": q(250.0, "mm"),
    "height": q(3000.0, "mm"),
    "system": "simple",
    "concrete": "C30",
    "steel": "HRB400",
    "tension_cover": q(100.0, "mm"),
}


@pytest.mark.parametrize("span", [2.5, 6.0, 9.0, 14.0])
def test_the_needed_steel_of_a_deep_beam_carries_its_moment(span):
    moment = q(6000.0, "kN*m")
    needed = out("R-2301", **DEEP, span=q(span, "m"), moment=moment)
    check = out("R-2301", **DEEP, span=q(span, "m"), moment=moment, steel_area=q(needed["steel_area_needed"], "mm**2"))
    if needed["steel_by_moment"] >= needed["least_steel"]:
        assert check["utilization"] == pytest.approx(100.0)
    else:
        assert check["utilization"] < 100.0


def test_the_largest_spacing_of_a_frame_beam_carries_the_shear_force():
    beam = {
        **BEAM,
        "effective_depth": q(560.0, "mm"),
        "clear_span": q(6.0, "m"),
        "shear": q(300.0, "kN"),
    }
    spacing = out("R-2802", **beam)["largest_spacing"]
    assert out("R-2802", **beam, spacing=q(spacing, "mm"))["utilization"] == pytest.approx(100.0)


@pytest.mark.parametrize("edges", [{}, {"long_edge": "fixed"}, {"long_edge": "fixed", "short_edge": "fixed"}])
@pytest.mark.parametrize("long_side", [4.0, 6.0, 9.0])
def test_a_slab_fails_at_the_load_that_its_moment_was_found_for(edges, long_side):
    slab = {"short_side": q(4.0, "m"), "long_side": q(long_side, "m"), **edges}
    moment = out("R-3102", **slab, load=q(10.0, "kPa"))["short_moment"]
    assert out("R-3102", **slab, strength=q(moment, "kN*m/m"))["failure_load"] == pytest.approx(10.0)


def test_a_square_slab_with_equal_bars_needs_one_twenty_fourth():
    slab = {"short_side": q(5.0, "m"), "long_side": q(5.0, "m"), "load": q(10.0, "kPa")}
    assert out("R-3102", **slab)["coefficient"] == pytest.approx(1.0 / 24.0)


@pytest.mark.parametrize("long_side", [4.0, 5.0, 8.0])
def test_the_beams_around_a_slab_carry_its_whole_load(long_side):
    share = out("R-3107", short_side=q(4.0, "m"), long_side=q(long_side, "m"), load=q(10.0, "kPa"))
    assert 2.0 * (share["short_beam_total"] + share["long_beam_total"]) == pytest.approx(10.0 * 4.0 * long_side)


COLUMN = {
    "force": q(500.0, "kN"),
    "column_width": q(400.0, "mm"),
    "column_depth": q(600.0, "mm"),
    "thickness": q(250.0, "mm"),
    "effective_depth": q(220.0, "mm"),
    "concrete": "C30",
}


@pytest.mark.parametrize("place", ["inner", "edge", "corner"])
def test_punching_agrees_between_its_calculations(place):
    plain = out("R-3301", **COLUMN, place=place)
    moment = out("R-3303", **COLUMN, place=place, moment=q(0.0, "kN*m"))
    stirrups = out("R-3302", **COLUMN, place=place, stirrup_area=q(1500.0, "mm**2"), zone_length=q(400.0, "mm"))
    assert moment["capacity"] == pytest.approx(plain["capacity"])
    assert moment["perimeter"] == pytest.approx(plain["perimeter"])
    assert stirrups["perimeter"] == pytest.approx(plain["perimeter"])
    assert stirrups["concrete_share"] == pytest.approx(plain["capacity"] * 0.5 / 0.7)
    if place == "inner":
        assert moment["equivalent_force"] == pytest.approx(500.0)
    else:
        assert moment["equivalent_force"] > 500.0


def test_the_needed_stirrups_hold_the_column():
    load = {**COLUMN, "force": q(900.0, "kN"), "zone_length": q(500.0, "mm")}
    area = out("R-3302", **load)["stirrups_needed"]
    assert area > 0.0
    assert out("R-3302", **load, stirrup_area=q(area, "mm**2"))["utilization"] == pytest.approx(100.0)


SECTION = {
    "width": q(400.0, "mm"),
    "height": q(600.0, "mm"),
    "tension_cover": q(45.0, "mm"),
    "concrete": "C35",
    "steel": "HRB400",
}


@pytest.mark.parametrize("layout", ["equal", "least"])
@pytest.mark.parametrize(("force", "moment"), [(900.0, 550.0), (2500.0, 500.0), (3600.0, 300.0)])
def test_the_bars_of_a_column_carry_the_load_they_were_found_for(layout, force, moment):
    load = {"force": q(force, "kN"), "moment": q(moment, "kN*m")}
    bars = out("R-4104", **SECTION, **load, layout=layout)
    given = {"far_steel": q(bars["far_steel"], "mm**2"), "near_steel": q(bars["near_steel"], "mm**2")}
    check = out("R-4105", **SECTION, **load, **given)
    # exactly 100 % where the load governs and not the least steel
    assert check["utilization"] <= 100.0 + 1e-6
    if bars["total_steel"] == pytest.approx(bars["steel_by_force"]):
        assert check["utilization"] == pytest.approx(100.0)
    assert check["moment_capacity"] >= moment * (1.0 - 1e-9)


def test_different_bars_are_never_more_than_equal_ones():
    for force, moment in ((600.0, 600.0), (1500.0, 700.0), (3300.0, 400.0)):
        load = {"force": q(force, "kN"), "moment": q(moment, "kN*m")}
        equal = out("R-4104", **SECTION, **load)["total_steel"]
        assert out("R-4104", **SECTION, **load, layout="least")["total_steel"] <= equal * (1.0 + 1e-9)


def test_the_strength_curve_and_the_check_agree():
    bars = {"far_steel": q(1964.0, "mm**2")}
    check = out("R-4105", **SECTION, **bars, force=q(2000.0, "kN"), moment=q(300.0, "kN*m"))
    curve = out("R-4109", **SECTION, **bars, force=q(2000.0, "kN"))
    extra = 2000.0 * check["extra_eccentricity"] / 1000.0
    assert curve["moment_at_force"] - extra == pytest.approx(check["moment_capacity"])
    assert curve["squash_load"] == pytest.approx(check["squash_load"])
    assert curve["moment_at_force"] <= curve["balanced_moment"]


def test_a_column_without_a_force_bends_like_a_beam_with_shallow_compression():
    # x < 2·a's: both use f_y·A_s·(h_0 − a's)
    curve = out("R-4109", **SECTION, far_steel=q(1500.0, "mm**2"))
    assert curve["bending_moment"] == pytest.approx(360.0 * 1500.0 * (600.0 - 90.0) / 1e6)


@pytest.mark.parametrize("calc_id", ["R-4201", "R-4303"])
@pytest.mark.parametrize("kind", ["compression", "tension"])
def test_the_largest_spacing_of_column_ties_gives_the_shear_force(calc_id, kind):
    column = {
        "shear": q(330.0, "kN"),
        "force": q(300.0, "kN"),
        "axial_kind": kind,
        "width": q(400.0, "mm"),
        "height": q(600.0, "mm"),
        "effective_depth": q(555.0, "mm"),
        "concrete": "C35",
        "clear_height": q(3.2, "m"),
        "tie_diameter": q(10.0, "mm"),
    }
    spacing = out(calc_id, **column)["largest_spacing"]
    assert out(calc_id, **column, spacing=q(spacing, "mm"))["capacity"] == pytest.approx(330.0)


def test_the_first_size_of_a_column_meets_its_limit():
    frame = {"force": q(5400.0, "kN"), "concrete": "C40", "seismic_grade": "two", "system": "frame"}
    side = out("R-4004", **frame)["square_side"]
    assert out("R-4304", **frame, width=q(side, "mm"))["utilization"] <= 100.0


@pytest.mark.parametrize("bond", ["good", "poor"])
def test_two_calculations_give_the_same_eurocode_anchorage(bond):
    bar = {"bar_diameter": q(20.0, "mm"), "concrete_strength": q(30.0, "MPa"), "yield_strength": q(500.0, "MPa")}
    long = out("R-6401", **bar, bond=bond, concrete_around=q(35.0, "mm"))
    other = out(
        "C-1412",
        **bar,
        code="en1992",
        position="bottom" if bond == "good" else "top",
        cover=q(35.0, "mm"),
        spacing=q(90.0, "mm"),
    )
    assert long["basic_length"] == pytest.approx(other["basic_length"])
    assert long["anchorage_length"] == pytest.approx(other["anchorage_length"])


def test_the_steel_across_an_interface_gives_its_shear_strength():
    joint = {
        "shear": q(300.0, "kN"),
        "lever_arm": q(450.0, "mm"),
        "interface_width": q(300.0, "mm"),
        "surface": "rough",
        "concrete_strength": q(30.0, "MPa"),
        "yield_strength": q(500.0, "MPa"),
    }
    steel = out("R-6503", **joint)["needed_steel"]
    assert out("R-6503", **joint, steel_area=q(steel, "mm**2/m"))["utilization"] == pytest.approx(100.0)


@pytest.mark.parametrize("shear", [300.0, 540.0, 700.0])
def test_the_links_of_a_eurocode_beam_carry_its_shear(shear):
    beam = {
        "shear": q(shear, "kN"),
        "width": q(300.0, "mm"),
        "effective_depth": q(550.0, "mm"),
        "concrete_strength": q(30.0, "MPa"),
        "yield_strength": q(500.0, "MPa"),
    }
    links = out("R-2502", **beam)["links"]
    check = out("R-2502", **beam, link_area=q(links * 0.15, "mm**2"), link_spacing=q(150.0, "mm"))
    assert check["capacity"] == pytest.approx(shear)


def test_beam_and_slab_give_the_same_crack_width():
    bar = {"cover": q(35.0, "mm"), "bar_diameter": q(16.0, "mm"), "bar_spacing": q(150.0, "mm")}
    slab = out(
        "C-1415",
        **bar,
        code="en1992",
        moment=q(60.0, "kN*m/m"),
        thickness=q(250.0, "mm"),
        concrete_strength=q(30.0, "MPa"),
        steel_strength=q(500.0, "MPa"),
    )
    beam = out(
        "R-2509",
        **bar,
        loading="bending",
        moment=q(60.0, "kN*m"),
        width=q(1000.0, "mm"),
        height=q(250.0, "mm"),
        effective_depth=q(207.0, "mm"),
        steel_area=q(slab["steel_area"], "mm**2"),
        concrete_strength=q(30.0, "MPa"),
    )
    assert beam["crack_width"] == pytest.approx(slab["crack_width"])
    assert beam["steel_stress"] == pytest.approx(slab["steel_stress"])


EURO = {"concrete_strength": q(30.0, "MPa"), "yield_strength": q(500.0, "MPa")}


@pytest.mark.parametrize("strength", [30.0, 70.0])
def test_the_values_of_a_class_agree_with_its_design_curves(strength):
    given = {"concrete_strength": q(strength, "MPa")}
    values, curves = out("R-1007", **given), out("R-1008", **given)
    assert curves["largest_strain"] == pytest.approx(values["ultimate_strain"])
    assert out("R-1010", **given, age=q(28.0, "day"), cement_class="normal")["modulus"] == pytest.approx(
        values["modulus"]
    )


@pytest.mark.parametrize("force", [400.0, 1500.0, 2800.0])
def test_the_needed_steel_of_a_eurocode_column_carries_its_moment(force):
    section = {
        **EURO,
        "height": q(400.0, "mm"),
        "width": q(400.0, "mm"),
        "bar_distance": q(50.0, "mm"),
        "face_bars": 3,
        "axial_force": q(force, "kN"),
        "moment": q(250.0, "kN*m"),
    }
    needed = out("R-4506", **section, bar_diameter=q(20.0, "mm"))["needed_steel"]
    bar = q((needed / 6.0 * 4.0 / 3.141592653589793) ** 0.5, "mm")
    assert out("R-4506", **section, bar_diameter=bar)["utilization"] == pytest.approx(100.0, rel=1e-6)


def test_a_column_without_axial_force_bends_like_a_beam():
    column = out(
        "R-4506",
        **EURO,
        height=q(500.0, "mm"),
        width=q(300.0, "mm"),
        bar_distance=q(50.0, "mm"),
        bar_diameter=q(20.0, "mm"),
        face_bars=3,
        axial_force=q(0.0, "kN"),
        moment=q(100.0, "kN*m"),
    )
    assert column["moment_strength"] == pytest.approx(column["bending_strength"])


def test_both_second_order_methods_start_from_the_same_moment():
    column = {
        **EURO,
        "height": q(400.0, "mm"),
        "width": q(400.0, "mm"),
        "effective_length": q(6.0, "m"),
        "axial_force": q(1200.0, "kN"),
        "large_moment": q(100.0, "kN*m"),
        "small_moment": q(40.0, "kN*m"),
        "steel_area": q(3217.0, "mm**2"),
    }
    stiffness = out("R-4503", **column, steel_radius=q(150.0, "mm"))
    curvature = out("R-4504", **column, effective_depth=q(350.0, "mm"))
    for name in ("first_moment", "slenderness", "relative_force"):
        assert stiffness[name] == pytest.approx(curvature[name])
