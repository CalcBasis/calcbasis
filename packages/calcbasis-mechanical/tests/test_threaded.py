import calcbasis_mechanical  # noqa: F401
import pytest
from calcbasis import api, default_registry

LONG = {
    "nominal_diameter": "12 mm",
    "thread_friction": 0.12,
    "bearing_friction": 0.12,
    "bearing_outer_diameter": "18 mm",
    "hole_diameter": "13.5 mm",
}


def _values(result):
    assert result["status"] == "ok", result
    return {k: v["value"] for k, v in {**result["results"], **result["intermediates"]}.items()}


def test_pack_registers_open_calculations_with_sources():
    ids = [i for i in default_registry.ids() if i.startswith("mechanical/")]
    assert ids == ["mechanical/B-01", "mechanical/B-02-long", "mechanical/B-02-short", "mechanical/B-05"]
    for calc_id in ids:
        info = api.describe_calculation(calc_id)
        assert info["tier"] == "open" and info["sources"] and info["formulas"] and info["assumptions"]


def test_long_form_round_trip_and_torque_shares_add_up():
    forward = _values(api.run_calculation("mechanical/B-02-long", {**LONG, "preload": "40 kN"}))
    back = _values(
        api.run_calculation("mechanical/B-02-long", {**LONG, "torque": {"value": forward["torque"], "unit": "N*m"}})
    )
    assert back["preload"] == pytest.approx(40000.0, rel=1e-12)
    shares = forward["torque_pitch"] + forward["torque_thread_friction"] + forward["torque_bearing_friction"]
    assert shares == pytest.approx(forward["torque"], rel=1e-12)
    assert forward["thread_torque"] == pytest.approx(forward["torque_pitch"] + forward["torque_thread_friction"])


def test_long_and_short_forms_agree_through_the_equivalent_nut_factor():
    long = _values(api.run_calculation("mechanical/B-02-long", {**LONG, "preload": "40 kN"}))
    short = _values(
        api.run_calculation(
            "mechanical/B-02-short",
            {"nominal_diameter": "12 mm", "nut_factor": long["equivalent_nut_factor"], "preload": "40 kN"},
        )
    )
    assert short["torque"] == pytest.approx(long["torque"], rel=1e-12)


def test_more_friction_means_less_preload_for_the_same_torque():
    low = _values(api.run_calculation("mechanical/B-02-long", {**LONG, "torque": "80 N*m"}))
    high = _values(api.run_calculation("mechanical/B-02-long", {**LONG, "thread_friction": 0.2, "torque": "80 N*m"}))
    assert high["preload"] < low["preload"]


def test_chain_geometry_to_torque_to_stress():
    geometry = _values(api.run_calculation("mechanical/B-01", {"nominal_diameter": "12 mm"}))
    tightening = _values(api.run_calculation("mechanical/B-02-long", {**LONG, "torque": "80 N*m"}))
    stress = api.run_calculation(
        "mechanical/B-05",
        {
            "preload": {"value": tightening["preload"], "unit": "N"},
            "external_axial_load": "15 kN",
            "bolt_load_fraction": 0.2,
            "stress_area": {"value": geometry["stress_area"], "unit": "mm**2"},
            "yield_strength": "640 MPa",
            "thread_torque": {"value": tightening["thread_torque"], "unit": "N*m"},
        },
    )
    values = _values(stress)
    assert 1.0 < values["yield_safety_factor"] < 2.0
    assert values["assembly_equivalent_stress"] > tightening["preload"] / geometry["stress_area"]
    assert stress["warnings"] == []


def test_torque_and_energy_units_are_not_confused_with_force():
    result = api.run_calculation("mechanical/B-02-long", {**LONG, "torque": "80 N"})
    assert result["error"]["code"] == "wrong_dimension"
