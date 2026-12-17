import math

import calcbasis_mechanical  # noqa: F401
import pytest
from calcbasis import api


def _values(result):
    assert result["status"] == "ok", result
    return {k: v["value"] for k, v in {**result["results"], **result["intermediates"]}.items()}


def _run(calc, **inputs):
    return _values(api.run_calculation(f"mechanical/{calc}", inputs))


def test_return_period_round_trips_through_the_lifetime_probability():
    forward = _run("L-1005", return_period="475 year", design_life="50 year")
    back = _run("L-1005", lifetime_probability=forward["lifetime_probability"], design_life="50 year")
    assert back["return_period"] == pytest.approx(475.0)
    assert forward["lifetime_probability"] == pytest.approx(0.10, abs=1e-4)


def test_gb_interpolation_returns_the_tabulated_values_at_10_and_100_years():
    common = {"method": "gb_50009", "value_10_year": "0.3 kPa", "value_100_year": "0.5 kPa"}
    assert _run("L-1006", return_period="10 year", **common)["adjusted_value"] == pytest.approx(0.3)
    assert _run("L-1006", return_period="100 year", **common)["adjusted_value"] == pytest.approx(0.5)


def test_probability_factor_grows_with_the_return_period():
    factors = [_run("L-1006", method="en_1991_1_4", return_period=f"{r} year")["probability_factor"]
               for r in (5, 10, 50, 100, 500)]  # fmt: skip
    assert factors == sorted(factors)
    assert factors[2] == pytest.approx(1.0)


@pytest.mark.parametrize("exposure", ["B", "C", "D"])
def test_kz_editions_agree_near_the_ground_and_grow_with_height(exposure):
    new = [_run("L-2006", edition="asce_7_22", exposure=exposure, height=f"{z} ft")["exposure_coefficient"]
           for z in (15, 30, 60, 100, 200, 500)]  # fmt: skip
    old = [_run("L-2006", edition="asce_7_16", exposure=exposure, height=f"{z} ft")["exposure_coefficient"]
           for z in (15, 30, 60, 100, 200, 500)]  # fmt: skip
    assert new == sorted(new) and old == sorted(old)
    assert new[0] == pytest.approx(old[0], abs=0.006)
    assert new[1] == pytest.approx(old[1], abs=0.015)


def test_kz_is_higher_over_smoother_terrain():
    b, c, d = (_run("L-2006", edition="asce_7_22", exposure=e, height="20 m")["exposure_coefficient"] for e in "BCD")
    assert b < c < d


def test_velocity_pressure_forms_agree_and_scale_with_speed_squared():
    us = _run("L-2007", edition="asce_7_22", wind_speed="120 mph", exposure_coefficient=1.0)
    si = _run("L-2007", edition="asce_7_22", wind_speed="120 mph", exposure_coefficient=1.0, equation_units="si")
    assert us["velocity_pressure"] == pytest.approx(si["velocity_pressure"], rel=1e-3)
    half = _run("L-2007", edition="asce_7_22", wind_speed="60 mph", exposure_coefficient=1.0)
    assert us["velocity_pressure"] == pytest.approx(4.0 * half["velocity_pressure"])
    # Independent check: q = 1/2 rho V^2 with the standard sea-level air density 1.225 kg/m^3.
    assert us["velocity_pressure"] == pytest.approx(0.5 * 1.225 * (120 * 0.44704) ** 2, rel=2e-3)


def test_asce_7_16_with_kd_equals_asce_7_22_times_kd():
    new = _run("L-2007", edition="asce_7_22", wind_speed="50 m/s", exposure_coefficient=1.1, ground_elevation="1000 m")
    old = _run("L-2007", edition="asce_7_16", wind_speed="50 m/s", exposure_coefficient=1.1, ground_elevation="1000 m",
               directionality_factor=0.85)  # fmt: skip
    assert old["velocity_pressure"] == pytest.approx(0.85 * new["velocity_pressure"])
    assert new["elevation_factor"] == pytest.approx(math.exp(-0.000119 * 1000), rel=2e-3)


def test_eurocode_profile_is_continuous_at_zmin_and_rougher_terrain_is_slower_but_gustier():
    at = _run("L-3005", basic_wind_velocity="25 m/s", terrain_category="III", height="5 m")
    below = _run("L-3005", basic_wind_velocity="25 m/s", terrain_category="III", height="2 m")
    assert below["peak_velocity_pressure"] == pytest.approx(at["peak_velocity_pressure"])
    rows = [
        _run("L-3005", basic_wind_velocity="25 m/s", terrain_category=c, height="20 m")
        for c in ("0", "I", "II", "III", "IV")
    ]
    speeds = [r["mean_wind_velocity"] for r in rows]
    gusts = [r["turbulence_intensity"] for r in rows]
    assert speeds == sorted(speeds, reverse=True)
    assert gusts == sorted(gusts)
    # Category II at 10 m is the reference: the mean velocity is close to the basic velocity.
    ref = _run("L-3005", basic_wind_velocity="25 m/s", terrain_category="II", height="10 m")
    assert ref["mean_wind_velocity"] == pytest.approx(25.0, rel=0.01)


TABLE_8_2_1 = {  # GB 50009-2012 Table 8.2.1, a few rows: height -> (A, B, C, D)
    5: (1.09, 1.00, 0.65, 0.51),
    10: (1.28, 1.00, 0.65, 0.51),
    15: (1.42, 1.13, 0.65, 0.51),
    20: (1.52, 1.23, 0.74, 0.51),
    30: (1.67, 1.39, 0.88, 0.51),
    50: (1.89, 1.62, 1.10, 0.69),
    100: (2.23, 2.00, 1.50, 1.04),
    300: (2.91, 2.77, 2.43, 2.02),
    550: (2.91, 2.91, 2.91, 2.91),
}


@pytest.mark.parametrize("height", sorted(TABLE_8_2_1))
def test_gb_height_factor_reproduces_the_table(height):
    for roughness, expected in zip("ABCD", TABLE_8_2_1[height], strict=True):
        got = _run("L-4003", terrain_roughness=roughness, height=f"{height} m")["height_factor"]
        assert got == pytest.approx(expected, abs=0.0101), (roughness, height)


def test_gb_wind_load_uses_the_same_height_factor_either_way():
    mu = _run("L-4003", terrain_roughness="C", height="60 m")["height_factor"]
    computed = _run(
        "L-4005", basic_wind_pressure="0.5 kPa", shape_coefficient=1.3, terrain_roughness="C", height="60 m"
    )
    given = _run("L-4005", basic_wind_pressure="0.5 kPa", shape_coefficient=1.3, height_factor=mu)
    assert computed["wind_load"] == pytest.approx(given["wind_load"])
    assert computed["wind_load"] == pytest.approx(1.3 * mu * 0.5)
