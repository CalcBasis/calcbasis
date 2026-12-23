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
