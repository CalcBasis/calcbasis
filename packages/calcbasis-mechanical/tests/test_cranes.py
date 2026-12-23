"""Checks between the crane structure calculations that single verification cases cannot make."""

from __future__ import annotations

import calcbasis_mechanical  # noqa: F401
import pytest
from calcbasis import CalcError, run


def q(value, unit):
    return {"value": value, "unit": unit}


def out(calc_id, **inputs):
    result = run(f"mechanical/{calc_id}", inputs)
    assert result["status"] == "ok", result
    return {name: item["value"] for name, item in {**result["results"], **result["intermediates"]}.items()}


# ISO 4301-1:1986, table 3. None marks a field that the standard leaves empty.
TABLE_3 = {
    1: (None, None, 1, 2, 3, 4, 5, 6, 7, 8),
    2: (None, 1, 2, 3, 4, 5, 6, 7, 8, None),
    3: (1, 2, 3, 4, 5, 6, 7, 8, None, None),
    4: (2, 3, 4, 5, 6, 7, 8, None, None, None),
}
CYCLES = (1e4, 3e4, 6e4, 1.2e5, 2.4e5, 4.5e5, 9e5, 1.9e6, 3.9e6, 5e6)


@pytest.mark.parametrize("state", TABLE_3)
def test_every_field_of_the_group_table(state):
    ratio = (0.125 * 2 ** (state - 1)) ** (1 / 3)
    for cycles, group in zip(CYCLES, TABLE_3[state], strict=True):
        loads = [{"load_ratio": min(ratio, 1.0), "cycles": q(cycles, "1")}]
        if group is None and cycles > 1e5:
            with pytest.raises(CalcError, match="beyond group A8"):
                run("mechanical/K-1001", {"loads": loads})
            continue
        result = run("mechanical/K-1001", {"loads": loads})
        if group is not None:
            assert result["results"]["group"]["value"] == group
            assert not result["warnings"]
        else:
            assert result["warnings"][0]["code"] == "below_a1"


def test_the_outrigger_loads_balance_the_crane_at_every_angle():
    base = {
        "base_length": q(7.0, "m"),
        "base_width": q(6.0, "m"),
        "carrier_mass": q(20.0, "t"),
        "upper_mass": q(28.0, "t"),
        "upper_radius": q(1.0, "m"),
        "slew_offset": q(-0.8, "m"),
        "load_mass": q(18.0, "t"),
        "load_radius": q(9.0, "m"),
    }
    worst = out("K-6001", **base)["largest_load"]
    for angle in range(-180, 181, 15):
        got = out("K-6001", slew_angle=q(float(angle), "deg"), **base)
        feet = [got[name] for name in ("front_left", "front_right", "rear_left", "rear_right")]
        assert sum(feet) == pytest.approx(got["total_weight"])
        assert min(feet) >= 0.0
        assert max(feet) <= worst * (1 + 1e-9)


def test_the_largest_stable_load_uses_the_whole_moment():
    crane = {
        "crane_mass": q(60.0, "t"),
        "front_arm": q(3.0, "m"),
        "rear_arm": q(2.0, "m"),
        "load_arm": q(20.0, "m"),
        "service_wind_moment": q(400.0, "kN*m"),
    }
    first = out("K-7002", load_mass=q(1.0, "t"), **crane)
    again = out("K-7002", load_mass=q(first["largest_load"], "t"), **crane)
    assert max(again["basic_utilization"], again["dynamic_utilization"]) == pytest.approx(100.0)


def test_the_rated_load_of_a_mobile_crane_is_the_load_with_full_use():
    crane = {
        "crane_mass": q(40.0, "t"),
        "mass_arm": q(3.5, "m"),
        "load_arm": q(8.0, "m"),
        "jib_head_mass": q(1.0, "t"),
        "wind_moment": q(120.0, "kN*m"),
    }
    for support in ("outriggers_or_crawlers", "wheels", "travel_slow", "travel_fast"):
        rated = out("K-7003", support=support, **crane)["rated_load"]
        assert out("K-7003", support=support, load_mass=q(rated, "t"), **crane)["utilization"] == pytest.approx(100.0)


def test_the_smallest_stroke_gives_the_allowed_deceleration():
    crane = {"moving_mass": q(80.0, "t"), "rated_speed": q(2.0, "m/s"), "driving_force": q(15.0, "kN")}
    stroke = out("K-1306", **crane)["least_stroke"]
    assert out("K-1306", stroke=q(stroke, "m"), **crane)["deceleration"] == pytest.approx(5.0)


def test_a_tower_is_two_frames_behind_each_other():
    tower = out("K-1404", width=q(2.0, "m"), height=q(30.0, "m"), solidity=0.35, wind_speed=q(20.0, "m/s"))
    frames = out(
        "K-1402",
        shape="flat_frame",
        length=q(30.0, "m"),
        breadth=q(2.0, "m"),
        solidity=0.35,
        wind_speed=q(20.0, "m/s"),
        frames=2,
        spacing=q(2.0, "m"),
    )
    assert frames["total_force"] == pytest.approx(tower["face_force"])


def test_allowable_stresses_fit_the_girder_check():
    basic = out("K-2002", yield_strength=q(250, "MPa"), tensile_strength=q(410, "MPa"))
    girder = out(
        "K-3007",
        web_depth=q(1200, "mm"),
        web_thickness=q(6, "mm"),
        web_spacing=q(450, "mm"),
        flange_width=q(500, "mm"),
        top_thickness=q(12, "mm"),
        bottom_thickness=q(10, "mm"),
        vertical_moment=q(500, "kN*m"),
        allowable_stress=q(basic["basic_stress"], "MPa"),
    )
    assert girder["allowable_compression"] == pytest.approx(basic["compression"])
    assert girder["allowable_shear"] == pytest.approx(basic["shear"])


@pytest.mark.parametrize("ratio", (0.0, -1.0))
def test_panel_coefficient_has_no_step_where_its_formula_changes(ratio):
    def coefficient(value):
        return out(
            "K-2301",
            panel_length=q(500, "mm"),
            panel_width=q(1000, "mm"),
            thickness=q(8, "mm"),
            compression_stress=q(20, "MPa"),
            stress_ratio=q(value, "1"),
            yield_strength=q(250, "MPa"),
        )["coefficient"]

    assert coefficient(ratio + 1e-7) == pytest.approx(coefficient(ratio - 1e-7), rel=1e-5)


@pytest.mark.parametrize("shape", ("tapered_both_ends", "tapered_one_end", "curved_both_ends", "curved_one_end"))
def test_tapered_member_gets_stiffer_with_its_ends(shape):
    def factor(end):
        return out(
            "K-2407",
            shape=shape,
            length=q(20, "m"),
            largest_inertia=q(10000, "cm**4"),
            end_inertia=q(end, "cm**4"),
            area=q(40, "cm**2"),
        )["reduction_factor"]

    values = [factor(end) for end in (100, 400, 1600, 4900, 10000)]
    assert values == sorted(values)
    assert values[-1] == pytest.approx(1.0)
