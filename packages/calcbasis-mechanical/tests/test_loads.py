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


# --- batch 2 -------------------------------------------------------------------------------------------


def test_life_factor_is_monotonic_and_hits_the_table_points():
    values = [_run("L-1003", safety_class="II", design_working_life=f"{t} year")["live_load_life_factor"]
              for t in (5, 20, 50, 75, 100)]  # fmt: skip
    assert values == sorted(values)
    assert (values[0], values[2], values[4]) == pytest.approx((0.9, 1.0, 1.1))
    assert values[3] == pytest.approx(1.05)


def test_basic_wind_velocity_uses_the_same_probability_factor_as_l1006():
    vb = _run("L-3001", fundamental_wind_velocity="25 m/s", return_period="200 year")
    cp = _run("L-1006", method="en_1991_1_4", return_period="200 year")["probability_factor"]
    assert vb["probability_factor"] == pytest.approx(cp)
    assert vb["basic_wind_velocity"] == pytest.approx(25.0 * cp)


@pytest.mark.parametrize("category", ["0", "I", "II", "III", "IV"])
def test_mean_wind_and_turbulence_rebuild_the_peak_velocity_pressure(category):
    common = {"basic_wind_velocity": "27 m/s", "terrain_category": category, "height": "35 m"}
    mean = _run("L-3004", **common)
    peak = _run("L-3005", **common)
    cr = _run("L-3002", terrain_category=category, height="35 m")["roughness_factor"]
    assert mean["mean_wind_velocity"] == pytest.approx(cr * 27.0)
    rebuilt = (1 + 7 * mean["turbulence_intensity"]) * 0.5 * 1.25 * mean["mean_wind_velocity"] ** 2
    assert peak["peak_velocity_pressure"] == pytest.approx(rebuilt)


def test_basic_wind_pressure_at_sea_level_is_v_squared_over_1600():
    for v in (22.0, 28.3, 35.0):
        assert _run("L-4001", basic_wind_speed=f"{v} m/s")["basic_wind_pressure"] == pytest.approx(v * v / 1600.0)


# Spot values of GB 50009-2012 Table 8.6.1 (not the whole table): (roughness, height m, β_gz)
GUST_SPOTS = [("A", 5, 1.65), ("A", 100, 1.46), ("B", 30, 1.59), ("B", 200, 1.45), ("C", 20, 1.99),
              ("C", 150, 1.63), ("D", 40, 2.29), ("D", 400, 1.64)]  # fmt: skip


@pytest.mark.parametrize(("roughness", "height", "table"), GUST_SPOTS)
def test_gust_factor_reproduces_table_8_6_1(roughness, height, table):
    got = _run("L-4203", terrain_roughness=roughness, height=f"{height} m")["gust_factor"]
    assert got == pytest.approx(table, abs=0.0051)


@pytest.mark.parametrize("roughness", ["A", "B", "C", "D"])
def test_gust_factor_decreases_with_height(roughness):
    values = [_run("L-4203", terrain_roughness=roughness, height=f"{z} m")["gust_factor"]
              for z in (5, 20, 50, 100, 200, 300)]  # fmt: skip
    assert values == sorted(values, reverse=True)


def test_cladding_load_with_computed_factors_matches_the_parts():
    site = {"terrain_roughness": "C", "height": "60 m"}
    beta = _run("L-4203", **site)["design_gust_factor"]
    mu = _run("L-4003", **site)["height_factor"]
    wk = _run("L-4006", basic_wind_pressure="0.6 kPa", local_shape_coefficient=-1.8, **site)["wind_load"]
    assert wk == pytest.approx(beta * mu * -1.8 * 0.6)


def _along_wind(**over):
    base = {"terrain_roughness": "B", "structure_type": "building", "total_height": "150 m", "height": "150 m",
            "width": "40 m", "natural_frequency": "0.3 Hz", "damping_ratio": 0.05,
            "basic_wind_pressure": "0.55 kPa", "mode_shape": 1.0}  # fmt: skip
    base.update(over)
    return _run("L-4201", **base)


def test_along_wind_resonance_factor_by_hand():
    out = _along_wind()
    x1 = 30 * 0.3 / math.sqrt(0.55)
    r = math.sqrt(math.pi / (6 * 0.05) * x1**2 / (1 + x1**2) ** (4 / 3))
    assert out["resonance_factor"] == pytest.approx(r)
    assert out["vibration_factor"] == pytest.approx(1 + 5 * 0.14 * out["background_factor"] * math.sqrt(1 + r * r))


def test_along_wind_factor_grows_as_damping_falls():
    assert _along_wind(damping_ratio=0.01)["vibration_factor"] > _along_wind(damping_ratio=0.05)["vibration_factor"]


def test_uniform_width_ratios_change_nothing():
    plain = _along_wind(structure_type="tower")
    ratio = _along_wind(structure_type="tower", top_width_ratio=1.0, width_ratio_at_height=1.0)
    assert ratio["vibration_factor"] == pytest.approx(plain["vibration_factor"])


def test_along_wind_background_factor_falls_with_the_mode_shape():
    assert _along_wind(height="75 m", mode_shape=0.3)["background_factor"] < _along_wind()["background_factor"]


# --- batch 3 -------------------------------------------------------------------------------------------


def test_terrain_factor_falls_linearly_from_the_crest_to_the_foot():
    common = {"terrain_type": "hill", "upwind_slope": 0.2, "hill_height": "50 m", "height": "10 m",
              "downwind_length": "200 m"}  # fmt: skip
    values = [_run("L-4004", distance_from_crest=f"{x} m", **common)["terrain_factor"] for x in (0, 50, 100, 150, 200)]
    steps = [a - b for a, b in zip(values[:-1], values[1:], strict=True)]
    assert steps == pytest.approx([steps[0]] * 4)
    assert values[-1] == pytest.approx(1.0)


def test_local_coefficient_reduction_is_monotonic_in_area():
    values = [_run("L-4108", surface="roof", local_coefficient=-2.0, member="supporting", tributary_area=f"{a} m**2")
              ["local_coefficient"] for a in (1, 2, 5, 10, 20, 25)]  # fmt: skip
    assert values == sorted(values)
    assert values[0] == pytest.approx(-2.0)
    assert values[-1] == pytest.approx(-1.2)


def test_snow_load_matches_the_distribution_coefficient():
    for angle in (10, 27, 42, 58):
        mu = _run("L-5203", roof_shape="single_pitch", roof_angle=f"{angle} deg")["uniform_coefficient"]
        sk = _run("L-5202", basic_snow_pressure="0.6 kPa", roof_shape="single_pitch", roof_angle=f"{angle} deg")
        assert sk["snow_load"] == pytest.approx(mu * 0.6)


def test_slope_coefficient_hits_the_tabulated_points():
    table = {25: 1.0, 35: 0.7, 45: 0.4, 55: 0.1, 60: 0.0}
    for angle, mu in table.items():
        got = _run("L-5203", roof_shape="single_pitch", roof_angle=f"{angle} deg")["uniform_coefficient"]
        assert got == pytest.approx(mu, abs=1e-12)


def test_period_feeds_the_along_wind_factor():
    f1 = _run("L-4204", structure_type="concrete_chimney", height="100 m", diameter="7 m")["natural_frequency"]
    assert f1 == pytest.approx(1 / (0.41 + 0.10e-2 * 100**2 / 7))


# --- batch 4: GB seismic action ------------------------------------------------------------------------


def test_seismic_curve_is_continuous_at_the_breaks():
    for zeta in (0.02, 0.05, 0.1, 0.2):
        common = {"alpha_max": 0.16, "characteristic_period": "0.4 s", "damping_ratio": zeta}
        for t in (0.1, 0.4, 2.0):
            lo = _run("L-8005", period=f"{t - 1e-9} s", **common)["seismic_coefficient"]
            hi = _run("L-8005", period=f"{t + 1e-9} s", **common)["seismic_coefficient"]
            assert lo == pytest.approx(hi, rel=1e-6)


def test_more_damping_gives_less_on_the_plateau():
    values = [_run("L-8005", period="0.3 s", alpha_max=0.08, characteristic_period="0.4 s", damping_ratio=z)
              ["seismic_coefficient"] for z in (0.02, 0.05, 0.1, 0.2)]  # fmt: skip
    assert values == sorted(values, reverse=True)


def test_base_shear_forces_add_up():
    rows = [{"gravity": "3000 kN", "height": f"{3 * i} m"} for i in range(1, 6)]
    out = _run("L-8101", storeys=rows, structure_type="rc_steel_multistorey", fundamental_period="0.8 s",
               characteristic_period="0.45 s", alpha_max=0.08)  # fmt: skip
    assert out["storey_shear"] == pytest.approx(out["base_shear"])
    assert out["top_factor"] == pytest.approx(0.08 * 0.8 + 0.01)


def test_minimum_shear_factor_is_continuous():
    lam = [_run("L-8103", design_acceleration="0.20g", fundamental_period=f"{t} s")["minimum_shear_coefficient"]
           for t in (3.5, 4.25, 5.0, 5.5)]  # fmt: skip
    assert lam == pytest.approx([0.032, 0.032 * 5.25 / 6, 0.024, 0.024])


# --- batch 5: GB seismic checks ------------------------------------------------------------------------


def test_vertical_forces_add_up_to_the_total():
    rows = [{"gravity": "5000 kN", "height": f"{3 * i} m"} for i in range(1, 9)]
    out = _run("L-8106", method="tall_building", intensity="9", storeys=rows, alpha_max=0.32, storey=1)
    assert out["storey_axial_force"] == pytest.approx(out["vertical_action"])
    assert out["vertical_action"] == pytest.approx(0.65 * 0.32 * 0.75 * 40000)


def test_joint_width_grows_with_intensity():
    widths = [_run("L-8114", height="33 m", intensity=i, structural_system="frame")["joint_width"]
              for i in ("6", "7", "8", "9")]  # fmt: skip
    assert widths == pytest.approx([172, 190, 220, 280])


def test_drift_limits_order():
    limits = [_run("L-8109", structure_type=t, storey_height="3000 mm")["allowable_drift"]
              for t in ("rc_wall_tube_in_tube", "rc_frame_wall", "rc_frame", "steel")]  # fmt: skip
    assert limits == sorted(limits)


# --- batch 6: GB site, liquefaction and analysis rules ------------------------------------------------


def test_site_class_table_corners():
    from calcbasis_mechanical.loads.l8002_gb_site_class import site_class

    assert [site_class(v, d) for v, d in ((900, 0), (600, 0), (300, 4.9), (300, 5), (200, 50), (200, 50.1))] == [
        "I0", "I1", "I1", "II", "II", "III"]  # fmt: skip
    assert [site_class(120, d) for d in (2.9, 15, 15.1, 80, 80.1)] == ["I1", "II", "III", "III", "IV"]


def test_liquefaction_weight_and_critical_count():
    from calcbasis_mechanical.loads.l8008_gb_liquefaction_index import critical_blow_count, weight

    assert [weight(z) for z in (2, 5, 12.5, 20, 25)] == pytest.approx([10, 10, 5, 0, 0])
    # Ncr grows with depth and falls as the clay content rises.
    assert critical_blow_count(12, 0.8, 10, 2, 3) > critical_blow_count(12, 0.8, 5, 2, 3)
    assert critical_blow_count(12, 0.8, 5, 2, 12) == pytest.approx(critical_blow_count(12, 0.8, 5, 2, 3) / 2)


def test_semi_rigid_floor_is_the_mean():
    members = [{"stiffness": f"{k} kN/m", "tributary_gravity": f"{g} kN"} for k, g in ((1, 3), (2, 1), (5, 4))]
    got = [_run("L-8104", storey_shear="800 kN", floor_type=f, members=members, member=3)["member_shear"]
           for f in ("rigid", "flexible", "semi_rigid")]  # fmt: skip
    assert got[2] == pytest.approx((got[0] + got[1]) / 2)


# --- batch 7: GB floor and roof live loads ------------------------------------------------------------


def test_storey_reduction_never_increases():
    from calcbasis_mechanical.loads.l1207_gb_live_load_reduction import storey_factor

    factors = [storey_factor(n) for n in range(1, 30)]
    assert factors == sorted(factors, reverse=True)
    assert (factors[0], factors[1], factors[-1]) == (1.0, 0.85, 0.55)


def test_dust_slope_factor_is_continuous():
    from calcbasis_mechanical.loads.l1211_gb_roof_dust_load import slope_factor

    assert [slope_factor(a) for a in (0, 25, 30, 40, 45, 60)] == pytest.approx([1, 1, 0.75, 0.25, 0, 0])


def test_en_area_factor_floor_and_cap():
    from calcbasis_mechanical.loads.l1206_en_imposed_load_reduction import area_factor, storey_factor

    assert area_factor(0.7, 5.0, "A") == 1.0
    assert area_factor(0.7, 1000.0, "C") == 0.6
    assert area_factor(0.7, 1000.0, "A") == pytest.approx(0.51)
    assert storey_factor(0.7, 2) == 1.0
    assert storey_factor(0.7, 3) == pytest.approx(0.9)


def test_gb_car_park_two_way_meets_one_way_at_3_m():
    from calcbasis_mechanical.loads.l1214_vehicle_traffic_area_load import gb_value

    assert gb_value("car", "two_way", 3.0) == gb_value("car", "one_way", None)
    assert gb_value("fire_truck", "two_way", 3.0) == pytest.approx(35.0)
    assert gb_value("fire_truck", "two_way", 6.0) == pytest.approx(20.0)


def _fixed_end_moment(load, length, steps=20000):
    h = length / steps
    return (
        sum(load((i + 0.5) * h) * ((i + 0.5) * h) * (length - (i + 0.5) * h) ** 2 for i in range(steps)) * h / length**2
    )


def test_tributary_equivalent_loads_match_fixed_end_moments():
    from calcbasis_mechanical.loads.l1107_tributary_load_transfer import trapezoid_factor

    length = 6.0
    for alpha in (0.2, 1 / 3, 0.5):
        a = alpha * length

        def trapezoid(x, a=a):
            return min(1.0, x / a, (length - x) / a)

        assert _fixed_end_moment(trapezoid, length) == pytest.approx(trapezoid_factor(alpha) * length**2 / 12, rel=1e-6)
    assert trapezoid_factor(0.5) == pytest.approx(5 / 8)


def test_three_moment_matches_four_span_coefficients():
    from calcbasis_mechanical.loads.l1218_pattern_live_load import support_moments

    m = support_moments([1.0] * 4, [1.0] * 4)
    assert m[1:4] == pytest.approx([-3 / 28, -2 / 28, -3 / 28])


def test_gb_active_coefficient_reduces_to_rankine_and_coulomb():
    from calcbasis_mechanical.loads.l1301_gb_active_earth_pressure import active_coefficient

    r = math.radians
    for phi in (20, 30, 40):
        rankine = (1 - math.sin(r(phi))) / (1 + math.sin(r(phi)))
        assert active_coefficient(r(90), 0.0, r(phi), 0.0, 1.0, 0.0) == pytest.approx(rankine)
    p, d, b = r(34), r(20), r(15)
    coulomb = math.cos(p) ** 2 / (
        math.cos(d) * (1 + math.sqrt(math.sin(p + d) * math.sin(p - b) / (math.cos(d) * math.cos(b)))) ** 2
    )
    assert active_coefficient(r(90), b, p, d, 1.0, 0.0) == pytest.approx(coulomb)


def test_en_snow_shape_coefficients_are_continuous():
    from calcbasis_mechanical.loads._en_snow import mu1, mu2

    assert [mu1(a) for a in (0, 30, 45, 60, 75)] == pytest.approx([0.8, 0.8, 0.4, 0.0, 0.0])
    assert [mu2(a) for a in (0, 15, 30, 45)] == pytest.approx([0.8, 1.2, 1.6, 1.6])


def test_en_orography_factor_is_continuous_at_the_joins():
    from calcbasis_mechanical.loads.l3003_en_orography_factor import location_factor

    for z in (0.0, 5.0, 30.0, 120.0):
        up = location_factor("cliff", 0.0, z, 100.0, None, 100.0)
        assert location_factor("cliff", 1e-9, z, 100.0, None, 100.0) == pytest.approx(up)
        assert location_factor("hill", 1e-9, z, 100.0, 80.0, 100.0) == pytest.approx(up)
        near = location_factor("cliff", 10.0 - 1e-9, z, 100.0, None, 100.0)
        assert location_factor("cliff", 10.0 + 1e-9, z, 100.0, None, 100.0) == pytest.approx(near)


def test_en_displacement_and_neighbour_heights_are_continuous():
    from calcbasis_mechanical.loads.l3007_en_displacement_height import displacement, neighbour_height

    assert displacement(15.0, 30.0 + 1e-9, 100.0) == pytest.approx(displacement(15.0, 30.0, 100.0))
    assert displacement(15.0, 90.0 - 1e-9, 100.0) == pytest.approx(0.0, abs=1e-6)
    for x in (60.0, 120.0):
        below, above = (neighbour_height(80.0, 30.0, 12.0, x + e)[0] for e in (-1e-9, 1e-9))
        assert below == pytest.approx(above)


def test_en_cylinder_coefficient_matches_the_corners_of_figure_7_28():
    from calcbasis_mechanical.loads._en_wind import cylinder_coefficient

    assert cylinder_coefficient(1.0e5, 1e-3) == pytest.approx(1.2)
    assert cylinder_coefficient(4.0e5, 1e-5) == pytest.approx(0.4, abs=0.01)
    ends = [cylinder_coefficient(1e7, k) for k in (1e-2, 1e-3, 1e-4, 1e-5)]
    assert ends == pytest.approx([1.07, 0.94, 0.81, 0.69], abs=0.01)


def test_en_end_effect_factor_rises_with_slenderness_and_falls_with_solidity():
    from calcbasis_mechanical.loads.l3213_en_end_effect_factor import end_effect

    for phi in (0.1, 0.5, 0.9, 0.95, 1.0):
        values = [end_effect(lam, phi) for lam in (1, 3, 10, 30, 70, 200)]
        assert values == sorted(values)
    for lam in (1, 10, 70):
        values = [end_effect(lam, phi) for phi in (0.1, 0.5, 0.9, 0.95, 1.0)]
        assert values == sorted(values, reverse=True)


def test_en_mode_coefficient_is_the_closed_form_of_the_integral():
    import math

    from calcbasis_mechanical.loads.l3304_en_along_wind_acceleration import mode_coefficient

    # expression (B.11) with v_m ~ ln(z/z0), phi = (z/h)^zeta and z_s = 0.6 h, integrated numerically; the
    # approximation (B.12) replaces the integral of ln^2, so they agree within a few per cent
    for zeta in (1.0, 1.5, 2.0):
        for r in (100.0, 1000.0):
            h = r / 0.6
            n = 20000
            top = bottom = 0.0
            for i in range(n):
                z = 1.0 + (h - 1.0) * (i + 0.5) / n
                top += math.log(z) ** 2 * (z / h) ** zeta
                bottom += (z / h) ** (2 * zeta)
            assert mode_coefficient(zeta, r) == pytest.approx(top / bottom / math.log(r) ** 2, rel=0.05)


def test_gb_acceleration_factor_is_just_below_the_code_table():
    from calcbasis_mechanical.loads.l4209_gb_wind_acceleration import resonance_factor

    # single points of GB 50009 Table J.1.2
    for x, zeta, table in ((5, 0.01, 4.14), (20, 0.02, 1.90), (100, 0.03, 0.91), (160, 0.05, 0.61), (300, 0.05, 0.49)):
        assert 0.97 * table < resonance_factor(x, zeta) <= table


def test_en_seismic_spectra():
    from calcbasis_mechanical.loads._en_seismic import SPECTRUM, design_spectrum, elastic_spectrum
    from calcbasis_mechanical.vessels import v6403_en_design_spectrum_base_shear as vessel

    for kind, grounds in SPECTRUM.items():
        for ground, shape in grounds.items():
            assert tuple(shape) == vessel.SPECTRUM[kind][ground]
            # Every branch meets the next one
            for corner in (shape.t_b, shape.t_c, shape.t_d):
                left = elastic_spectrum(corner * (1 - 1e-12), 1.0, 2.5, shape)
                assert abs(left - elastic_spectrum(corner * (1 + 1e-12), 1.0, 2.5, shape)) < 1e-9
            # q = 1 gives the elastic spectrum with 5 % damping beyond T_B
            assert abs(design_spectrum(shape.t_c, 1.0, shape, 1.0, 0.2)[0] - 2.5 * shape.soil) < 1e-12


def _pulse_history(pulse: str, ratio: float) -> float:
    """Largest u/u_st of u'' + ω²u = ω²p(t) with T = 1 by the central difference method."""
    import math

    shapes = {
        "ramp_step": lambda x: min(x, 1.0),
        "rectangular": lambda x: 1.0 if x < 1.0 else 0.0,
        "triangular": lambda x: max(1.0 - x, 0.0),
        "half_sine": lambda x: math.sin(math.pi * x) if x < 1.0 else 0.0,
    }
    steps, omega = 4000, 2.0 * math.pi
    dt = 1.0 / steps
    k = (omega * dt) ** 2
    load = shapes[pulse]
    before, now, best = 0.0, 0.5 * k * load(0.0), 0.0
    for i in range(1, int((ratio + 1.5) * steps)):
        before, now = now, 2.0 * now - before + k * (load(i * dt / ratio) - now)
        best = max(best, abs(now))
    return best


def test_pulse_load_factors_match_time_integration():
    from calcbasis_mechanical.loads.l9006_pulse_dynamic_load_factor import load_factor

    for pulse in ("ramp_step", "rectangular", "triangular", "half_sine"):
        for ratio in (0.13, 0.4, 0.71, 1.3, 2.6):
            assert abs(load_factor(pulse, ratio) - _pulse_history(pulse, ratio)) < 3e-3, (pulse, ratio)


def test_beam_point_mass_shares():
    from calcbasis_mechanical.loads.l9002_beam_natural_frequency import POINT, eigenvalue

    n = 2000
    shapes = {  # deflection over the deflection at the point load
        "cantilever": lambda x: x * x * (3.0 - x) / 2.0,
        "simply_supported": lambda x: (lambda s: s * (3.0 - 4.0 * s * s))(min(x, 1.0 - x)),
        "fixed_pinned": lambda x: 8 / 7 * (x * x * (9 - 11 * x) if x < 0.5 else (1 - x) * (3 - 5 * (1 - x) ** 2)),
        "fixed_fixed": lambda x: (lambda s: 4.0 * s * s * (3.0 - 4.0 * s))(min(x, 1.0 - x)),
    }
    for supports, (stiffness, share) in POINT.items():
        values = [shapes[supports]((i + 0.5) / n) ** 2 for i in range(n)]
        assert abs(sum(values) / n - share) < 1e-5, supports
        exact = eigenvalue(supports, 1) ** 2
        assert 1.0 < (stiffness / share) ** 0.5 / exact < 1.018, supports


def test_shade_temperature_ratios_are_near_one_at_the_reference_probability():
    from calcbasis_mechanical.loads.l5403_en_shade_air_temperature import ratios

    assert ratios(0.02) == (1.0, 1.0)
    for p in (0.0199, 0.0201):
        high, low = ratios(p)
        assert abs(high - 1.0) < 1e-3 and abs(low - 1.0) < 3e-3
    assert ratios(0.005)[1] > ratios(0.01)[1] > 1.0 > ratios(0.1)[1]


def test_element_temperature_flux_is_the_same_in_every_layer():
    layers = [(15.0, 0.5), (240.0, 1.4), (120.0, 0.035), (20.0, 0.9)]
    table = [
        {"thickness": {"value": h, "unit": "mm"}, "conductivity": {"value": k, "unit": "W/(m*K)"}} for h, k in layers
    ]
    fluxes, last = [], None
    for number, (h, k) in enumerate(layers, 1):
        inputs = {
            "season": "winter",
            "air_temperature": {"value": -12, "unit": "degC"},
            "layers": table,
            "layer_number": number,
        }
        result = api.run_calculation("mechanical/L-5404", inputs)["results"]
        warm, cool = result["layer_inner_face"]["value"], result["layer_outer_face"]["value"]
        if last is not None:
            assert abs(warm - last) < 1e-9
        last = cool
        fluxes.append((warm - cool) * k / (h / 1000.0))
    assert max(fluxes) - min(fluxes) < 1e-6
    assert abs(fluxes[0] - (last + 12.0) / 0.04) < 1e-6


def test_hard_impact_force_matches_a_mass_on_a_spring():
    mass, stiffness, speed = 1500.0, 300e3, 5.0
    x, v, dt, peak = 0.0, speed, 1e-5, 0.0
    while v > 0.0:
        v -= stiffness * x / mass * dt
        x += v * dt
        peak = max(peak, stiffness * x)
    result = api.run_calculation(
        "mechanical/L-9106",
        {
            "mass": {"value": mass, "unit": "kg"},
            "speed": {"value": speed, "unit": "m/s"},
            "stiffness": {"value": stiffness, "unit": "N/m"},
        },
    )["results"]
    assert abs(result["dynamic_force"]["value"] * 1000.0 / peak - 1.0) < 1e-3


def test_strip_surcharge_force_and_moment_are_the_integral_of_the_pressure():
    common = {"load": "strip", "surcharge": "15 kPa", "wall_height": "4 m", "strip_distance": "0.8 m"}
    total = _run("L-1302", **common, strip_width="1.7 m")
    n = 200
    force = first = peak = 0.0
    for i in range(n):
        z = (i + 0.5) * 4.0 / n
        p = _run("L-1302", **common, strip_width="1.7 m", depth=f"{z} m")["pressure_at_depth"]
        force += p * 4.0 / n
        first += p * z * 4.0 / n
        peak = max(peak, p)
    assert total["wall_force"] == pytest.approx(force, rel=1e-3)
    assert total["force_depth"] == pytest.approx(first / force, rel=1e-3)
    assert total["largest_pressure"] == pytest.approx(peak, rel=1e-3)
    assert total["largest_pressure"] >= peak


def test_line_load_limit_of_the_strip_is_the_doubled_flamant_solution():
    narrow = _run(
        "L-1302",
        load="strip",
        surcharge="1000 kPa",
        wall_height="5 m",
        strip_distance="1.999 m",
        strip_width="0.002 m",
        depth="1.5 m",
    )
    line = 2.0 * 2.0 * 2.0 * 2.0**2 * 1.5 / (math.pi * (2.0**2 + 1.5**2) ** 2)
    assert narrow["pressure_at_depth"] == pytest.approx(line, rel=1e-5)


def test_mononobe_okabe_is_the_largest_wedge_force():
    phi, delta, theta, beta = (math.radians(a) for a in (33.0, 15.0, 8.0, 6.0))
    kh, kv, gamma, height = 0.18, 0.06, 18.5, 5.0
    psi = math.atan2(kh, 1.0 - kv)
    best = 0.0
    for i in range(1, 9000):
        rho = math.radians(90.0 * i / 9000)  # slip plane from the horizontal, through the foot
        if rho <= max(phi - psi, beta):
            continue
        # wall top at x = -H tan θ, plane x = z/tan ρ, ground z = H + (x - x_top) tan β
        top = (-height * math.tan(theta), height)
        s = (height - top[0] * math.tan(beta)) / (math.sin(rho) - math.cos(rho) * math.tan(beta))
        if s <= 0.0:
            continue
        end = (s * math.cos(rho), s * math.sin(rho))
        area = 0.5 * abs(top[0] * end[1] - top[1] * end[0])
        weight = gamma * area * (1.0 - kv) / math.cos(psi)
        push = math.sin(rho - phi + psi) / math.cos(rho - phi - delta - theta)
        best = max(best, weight * push)
    result = _run(
        "L-1309",
        wall_height="5 m",
        unit_weight="18.5 kN/m^3",
        friction_angle="33 deg",
        wall_friction="15 deg",
        wall_batter="8 deg",
        backfill_slope="6 deg",
        horizontal_coefficient=kh,
        vertical_coefficient=kv,
    )
    assert result["seismic_force"] == pytest.approx(best, rel=1e-5)


@pytest.mark.parametrize("height", [4.5, 7.0, 12.0])
def test_silo_wall_friction_and_vertical_pressure_carry_the_weight(height):
    r = _run(
        "L-1304",
        diameter="5 m",
        solid_height=f"{height} m",
        unit_weight="9 kN/m^3",
        wall_friction=0.4,
        lateral_pressure_ratio=0.5,
        repose_angle="30 deg",
    )
    area, perimeter = math.pi * 25.0 / 4.0, math.pi * 5.0
    carried = r["vertical_pressure_filling"] * area + r["wall_force_filling"] * perimeter
    assert carried == pytest.approx(9.0 * area * height)


def test_topographic_step_rule_gives_the_table_of_the_commentary():
    table = {"soil": (4.0, 10.0, 20.0, 30.0), "rock": (10.0, 30.0, 50.0, 70.0)}
    rows = {0.2: (0.0, 0.1, 0.2, 0.3), 0.4: (0.1, 0.2, 0.3, 0.4), 0.8: (0.2, 0.3, 0.4, 0.5), 1.2: (0.3, 0.4, 0.5, 0.6)}
    for ground, heights in table.items():
        for slope, increases in rows.items():
            for height, increase in zip(heights, increases, strict=True):
                r = _run(
                    "L-8009",
                    ground=ground,
                    terrain_height=f"{height} m",
                    slope_run=f"{height / slope} m",
                    edge_distance="0 m",
                )
                assert r["increase"] == pytest.approx(increase)


def test_piston_force_matches_the_exact_slider_crank_motion():
    radius, rod, mass, omega = 0.1, 0.45, 50.0, 2.0 * math.pi * 10.0

    def position(t):
        return radius * math.cos(omega * t) + math.sqrt(rod**2 - (radius * math.sin(omega * t)) ** 2)

    dt = 1e-5
    exact = [
        -mass * (position(t + dt) - 2.0 * position(t) + position(t - dt)) / dt**2 / 1000.0
        for t in (i * 0.1 / 40 for i in range(40))
    ]
    r = _run(
        "L-9011",
        machine="reciprocating",
        speed="600 rpm",
        reciprocating_mass="50 kg",
        crank_radius="100 mm",
        rod_length="450 mm",
    )
    assert r["dynamic_force"] == pytest.approx(max(exact), rel=1e-4)
    for i, force in enumerate(exact):
        angle = 2.0 * math.pi * i / 40
        series = r["primary_force"] * math.cos(angle) + r["secondary_force"] * math.cos(2.0 * angle)
        assert series == pytest.approx(force, abs=0.01 * r["primary_force"])


def test_hong_kong_pressure_and_size_factor_match_the_tables_of_the_code():
    from calcbasis_mechanical.loads.l4307_hk_along_wind_load import reference_pressure, size_factor

    table = {5: 1.77, 10: 1.98, 20: 2.21, 30: 2.36, 50: 2.56, 75: 2.73, 100: 2.86, 150: 3.05, 200: 3.20, 400: 3.57}
    for height, pressure in table.items():
        assert reference_pressure(height) == pytest.approx(pressure, abs=0.0055)
    # Appendix C1: the corner and edge zone lines meet the overall curve at a half-perimeter of 15 m.
    assert size_factor(15.0) == pytest.approx(1.3 - math.log(15.0) / 9.0, abs=0.01)
    assert size_factor(15.0) == pytest.approx(1.5 - math.log(15.0) / 5.4, abs=0.01)


def test_sheltered_hong_kong_base_shear_is_the_sum_of_the_line_loads():
    building = dict(
        building_height="120 m",
        breadth="30 m",
        depth="25 m",
        height_reduction="35 m",
        natural_frequency="0.4 Hz",
        damping_ratio=0.02,
    )
    n = 240
    step = 120.0 / n
    loads = [
        (z, _run("L-4307", **building, check_height=f"{z} m")["line_load"])
        for z in ((i + 0.5) * step for i in range(n))
    ]
    r = _run("L-4307", **building)
    assert r["base_shear"] == pytest.approx(sum(w for _, w in loads) * step, rel=1e-4)
    assert r["base_moment"] == pytest.approx(sum(z * w for z, w in loads) * step, rel=1e-4)


def test_effective_slab_width_has_no_large_jump_between_its_formulas():
    from calcbasis_mechanical.loads.l1204_gb_equivalent_uniform_load import slab_width

    span = 3.0
    assert slab_width(2.0, 0.6 * span, span) == pytest.approx(slab_width(2.0, 0.6 * span + 1e-9, span), rel=1e-6)
    assert slab_width(1.0, 2.2 * span, span) == pytest.approx(slab_width(1.0, 2.2 * span + 1e-9, span), rel=2e-3)
    assert slab_width(1.0, 1.0, span) == pytest.approx(slab_width(1.0, 1.0 + 1e-9, span), rel=0.11)


@pytest.mark.parametrize("load", ["20 MJ/m^2", "120 MJ/m^2", "900 MJ/m^2"])
def test_heat_release_curve_burns_the_whole_fire_load(load):
    r = _run(
        "L-9110",
        fire_load_density=load,
        floor_area="250 m^2",
        occupancy_risk="office_residence_hotel",
        growth_rate="fast",
        heat_release_density="250 kW/m^2",
    )
    top, t1, t2, t3 = (r[k] for k in ("peak_heat_release", "growth_end", "decay_start", "fire_end"))

    def rate(t):
        return (t / 150.0) ** 2 if t < t1 else top if t < t2 else top * (t3 - t) / (t3 - t2)

    n = 20000
    step = t3 / n
    burnt = [rate((i + 0.5) * step) * step for i in range(n)]
    assert sum(burnt) == pytest.approx(r["fire_energy"], rel=1e-3)
    assert sum(burnt[: round(t2 / step)]) == pytest.approx(0.7 * r["fire_energy"], rel=1e-3)


def test_partial_snow_beam_solver_agrees_with_the_pattern_loading_solver():
    from calcbasis_mechanical.loads.l1218_pattern_live_load import support_moments
    from calcbasis_mechanical.loads.l5007_asce7_02_partial_snow import beam_moments, cases

    spans = [4.0, 7.5, 5.0, 6.0]
    for _, loads in cases(4):
        assert beam_moments(spans, loads, 0.0, 0.0) == pytest.approx(support_moments(spans, loads))
    assert len(cases(4)) == 1 + 4 + 3


def test_partial_snow_cantilever_equals_a_beam_with_that_end_moment():
    from calcbasis_mechanical.loads.l5007_asce7_02_partial_snow import beam_moments

    # Fixed-end moments of a symmetric beam: three equal spans under w with end moments -w L²/12 keep -w L²/12.
    w, span = 3.0, 6.0
    end = -w * span**2 / 12.0
    assert beam_moments([span] * 3, [w] * 3, end, end) == pytest.approx([end] * 4)


def test_snow_slope_factor_falls_from_one_to_zero_at_70_degrees():
    from calcbasis_mechanical.loads._asce7_02 import slope_factor

    for start in (5.0, 10.0, 15.0, 30.0, 37.5, 45.0):
        assert slope_factor(start, start) == 1.0
        assert slope_factor((start + 70.0) / 2.0, start) == pytest.approx(0.5)
        assert slope_factor(70.0, start) == 0.0


@pytest.mark.parametrize("step", ["1.2 m", "1.6 m", "2.5 m"])
def test_limited_snow_drift_keeps_the_cross_section_until_the_width_limit(step):
    r = _run(
        "L-5010",
        location="roof_step",
        ground_snow_load="2 kN/m^2",
        balanced_load="1.4 kN/m^2",
        step_height=step,
        upper_length="60 m",
        lower_length="60 m",
    )
    free = 2.0 * r["leeward_height"] ** 2
    area = r["drift_height"] * r["drift_width"] / 2.0
    if r["drift_width"] < 8.0 * r["clear_height"] * (1 - 1e-9):
        assert area == pytest.approx(free)
    else:
        assert area < free
    assert r["drift_height"] <= r["clear_height"] * (1 + 1e-12)


def test_live_load_reduction_starts_without_a_jump():
    common = {"live_load": "2.4 kN/m^2", "element": "interior_beam"}
    below = _run("L-1205", tributary_area="18.57 m^2", **common)["reduction_factor"]
    above = _run("L-1205", tributary_area="18.59 m^2", **common)["reduction_factor"]
    assert below == 1.0
    assert above == pytest.approx(1.0, abs=1e-3)


# Exposure A of ASCE 7-98, which the example in the commentary of ASCE 7-02 still uses (Table C6-4).
EXPOSURE_A_98 = (0.2, 0.64, 1 / 3, 0.30, 0.45, 180.0, 0.5, 60.0)


def test_gust_factor_reproduces_the_example_of_the_asce_7_02_commentary():
    from calcbasis_mechanical.loads._asce7_02_wind import flexible, response

    r = flexible(EXPOSURE_A_98, 600.0, 100.0, 100.0, 0.2, 0.01, 132.0)
    assert r["z"] == pytest.approx(360.0)
    assert r["intensity"] == pytest.approx(0.302, abs=5e-4)
    assert r["scale"] == pytest.approx(594.52, abs=0.01)
    assert r["q"] ** 2 == pytest.approx(0.589, abs=1e-3)
    assert r["mean"] == pytest.approx(87.83, abs=0.01)
    assert r["r"] ** 2 == pytest.approx(0.580, rel=0.01)
    assert r["gr"] == pytest.approx(3.787, abs=1e-3)
    assert r["g"] == pytest.approx(1.01, abs=5e-3)
    # Table C6-6: 0.75 ft, 0.19 ft/s² and 0.72 ft/s² at the top; 0.37 ft and 0.36 ft/s² at half height.
    top = response(EXPOSURE_A_98, 600.0, 100.0, r, 0.2, 132.0, 1.3, 0.0024, 745400.0, 1.0, 600.0)
    half = response(EXPOSURE_A_98, 600.0, 100.0, r, 0.2, 132.0, 1.3, 0.0024, 745400.0, 1.0, 300.0)
    assert top == pytest.approx((0.75, 0.19, 0.72), rel=0.02)
    assert half[0] == pytest.approx(0.37, rel=0.02)
    assert half[2] == pytest.approx(0.36, rel=0.02)


def test_flexible_gust_factor_tends_to_the_rigid_one_without_resonance():
    from calcbasis_mechanical.loads._asce7_02_wind import TERRAIN, flexible, rigid_gust

    for terrain in TERRAIN.values():
        stiff = flexible(terrain, 100.0, 80.0, 80.0, 50.0, 0.05, 130.0)
        assert stiff["g"] == pytest.approx(rigid_gust(terrain, 100.0, 80.0), rel=2e-3)


def test_topographic_multipliers_match_the_table_of_figure_6_4():
    from calcbasis_mechanical.loads.l2004_asce7_02_topographic_factor import multipliers

    table = {"ridge": (0.29, 0.72), "escarpment": (0.17, 0.43), "hill": (0.21, 0.53)}
    for shape, (low, high) in table.items():
        assert multipliers(shape, "C", 20.0, 100.0, 0.0, True, 0.0)[0] == pytest.approx(low, abs=0.006)
        assert multipliers(shape, "C", 50.0, 100.0, 0.0, True, 0.0)[0] == pytest.approx(high, abs=0.006)
    assert multipliers("escarpment", "C", 40.0, 100.0, 300.0, True, 50.0)[1:] == pytest.approx((0.25, 0.29), abs=0.006)
    assert multipliers("hill", "C", 40.0, 100.0, 50.0, False, 50.0)[1:] == pytest.approx((0.67, 0.14), abs=0.006)


def test_floor_forces_keep_the_resultant_of_the_wall_pressures():
    from calcbasis_mechanical.loads.l2111_wind_floor_forces import floor_forces

    rows = [{"height": h, "windward": p, "leeward": 0.4} for h, p in ((5.0, 0.5), (3.6, 0.7), (3.6, 0.8), (3.0, 0.9))]
    forces, bands = floor_forces(rows, 24.0)
    assert sum(forces) + bands[0] / 2.0 == pytest.approx(sum(bands))
    # Simply supported walls keep the moment of the pressure about the ground as well.
    z, levels, moment = 0.0, [], 0.0
    for row, band in zip(rows, bands, strict=True):
        moment += band * (z + row["height"] / 2.0)
        z += row["height"]
        levels.append(z)
    assert sum(f * level for f, level in zip(forces, levels, strict=True)) == pytest.approx(moment)


def test_flat_roof_coefficients_match_figure_6_6_of_asce_7_02():
    from calcbasis_mechanical.loads.l2101_asce7_02_wall_roof_pressure import area_factor, leeward_wall, roof_suction

    assert [leeward_wall(r) for r in (0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 9.0)] == pytest.approx(
        [-0.5, -0.5, -0.4, -0.3, -0.25, -0.2, -0.2]
    )
    assert [roof_suction(0.3, d) for d in (0.2, 0.9, 1.5, 3.0)] == pytest.approx([-0.9, -0.9, -0.5, -0.3])
    assert [roof_suction(1.4, d) for d in (0.2, 0.9)] == pytest.approx([-1.3, -0.7])
    assert area_factor(23.2) == pytest.approx(0.9, abs=1e-3)
    assert area_factor(92.9) == pytest.approx(0.8, abs=1e-3)


def test_seismic_response_coefficient_follows_the_design_spectrum():
    from calcbasis_mechanical.loads.l6005_asce7_02_design_spectrum import spectrum
    from calcbasis_mechanical.loads.l6104_asce7_02_base_shear import response_coefficient

    for period in (0.3, 0.6, 0.9, 1.4):  # on and beyond the flat part C_s = S_a I/R
        cs, _ = response_coefficient(0.6, 0.36, None, period, 5.0, 1.25, False)
        assert cs == pytest.approx(spectrum(period, 0.6, 0.36) * 1.25 / 5.0)
    assert spectrum(0.12, 0.6, 0.36) == pytest.approx(0.6)  # no jump at T_0


def test_redundancy_factor_agrees_with_the_metric_equation_of_asce_7_02():
    # The standard prints 6.1 for m² beside 20 for ft².
    assert 20.0 * 0.3048 == pytest.approx(6.1, abs=0.01)


def test_seismic_distribution_keeps_the_base_shear_and_moves_up_with_the_period():
    from calcbasis_mechanical.loads.l6106_asce7_02_vertical_distribution import distribution, exponent

    rows = [{"weight": 1000.0, "height": 4.0 * i} for i in range(1, 9)]
    shares = [distribution(rows, exponent(t)) for t in (0.3, 0.5, 1.5, 2.5, 4.0)]
    assert all(sum(s) == pytest.approx(1.0) for s in shares)
    assert shares[0] == shares[1] and shares[3] == shares[4]
    assert shares[0][-1] < shares[2][-1] < shares[3][-1]


def test_seismic_anchor_reactions_agree_with_a_search_over_all_directions():
    from calcbasis_mechanical.loads.l6308_seismic_anchor_reactions import group

    rows = [{"x": x, "y": y} for x, y in ((0.0, 0.0), (1.2, 0.1), (1.0, 0.9), (0.2, 0.7), (0.6, 1.3))]
    out = _run(
        "L-6308",
        anchors=[{"x": f"{r['x']} m", "y": f"{r['y']} m"} for r in rows],
        horizontal_force="20 kN",
        weight="40 kN",
        vertical_force="5 kN",
        centre_height="1.1 m",
        centre_x="0.7 m",
        centre_y="0.4 m",
    )
    xc, yc, points, sxx, syy, sxy = group(rows)
    det, j, n = sxx * syy - sxy**2, sxx + syy, len(rows)
    ex, ey, up = 0.7 - xc, 0.4 - yc, 0.9 * 40.0 - 5.0
    tension = shear = 0.0
    for step in range(7200):
        u, w = math.cos(step * math.pi / 3600.0), math.sin(step * math.pi / 3600.0)
        mx, my = 22.0 * u - up * ex, 22.0 * w - up * ey
        a, b = (syy * mx - sxy * my) / det, (sxx * my - sxy * mx) / det
        torsion = 20.0 * (ex * w - ey * u) / j
        for x, y in points:
            tension = max(tension, a * x + b * y - up / n)
            shear = max(shear, math.hypot(20.0 * u / n - torsion * y, 20.0 * w / n + torsion * x))
    assert out["anchor_tension"] == pytest.approx(tension, rel=1e-5)
    assert out["anchor_shear"] == pytest.approx(shear, rel=1e-5)


def test_flood_and_ice_limits_of_asce_7_02_agree_in_both_unit_systems():
    from calcbasis_mechanical.loads.l5301_asce7_02_design_ice_thickness import height_factor

    assert (900.0 / 33.0) ** 0.1 == pytest.approx(height_factor(275.0), rel=0.002)
    assert 0.133 * 0.376 == pytest.approx(0.05, rel=0.001)
    assert 280.0 * 4.4482216 / 0.3048 / 1000.0 == pytest.approx(4.09, abs=0.005)
    assert 400.0 * 4.4482216 / 0.3048 / 1000.0 == pytest.approx(5.84, abs=0.005)


def test_petrochemical_frame_factors_reproduce_the_commentary_examples():
    """GB 51006-2014, commentary to Appendix B: two frames with their floor and equipment factors."""
    rows = [(4.133, 0.30, 23.686, 6.045, 0.949, 0.1447), (3.13, 0.314, 15.5, 6.42, 0.917, 0.2556)]
    for coefficient, solidity, area, beam, floor, equipment in rows:
        r = _run(
            "L-4401",
            basic_wind_pressure="0.5 kN/m^2",
            height_factor=1.0,
            frame_coefficient=coefficient,
            solidity=solidity,
            level_area=f"{area} m^2",
            floor_beam_area=f"{beam} m^2",
            equipment_shielded="yes",
        )
        assert round(r["floor_factor"], 3) == floor
        assert round(r["equipment_factor"], 4) == equipment


def test_restraint_factor_of_pipe_racks_is_continuous_and_grows_with_the_hot_pipe():
    from calcbasis_mechanical.loads.l5406_gb_pipe_rack_thermal_thrust import restraint_factor

    for count in (3, 4, 20):
        values = [restraint_factor(count, i / 1000.0) for i in range(1, 1001)]
        steps = [b - a for a, b in zip(values, values[1:], strict=False)]
        assert min(steps) >= 0.0 and max(steps) < 0.02
        assert values[0] >= 0.2 and values[-1] == 1.0


def test_indian_risk_coefficient_reproduces_table_1():
    """IS 875 (Part 3):2015, Table 1: k1 for 5, 25 and 100 years, printed to two decimals."""
    from calcbasis_mechanical.loads.l4303_is_875_wind_load import risk_coefficient

    table = {
        "33": (0.82, 0.94, 1.05),
        "39": (0.76, 0.92, 1.06),
        "44": (0.73, 0.91, 1.07),
        "47": (0.71, 0.90, 1.07),
        "50": (0.70, 0.90, 1.08),
        "55": (0.67, 0.89, 1.08),
    }
    for zone, row in table.items():
        for life, k1 in zip((5.0, 25.0, 100.0), row, strict=True):
            assert abs(risk_coefficient(zone, life, 0.63) - k1) < 0.0101


def test_indian_floor_forces_add_up_to_the_base_shear():
    floors = [{"weight": f"{900 - 50 * i} kN", "height": f"{3.2 * (i + 1)} m"} for i in range(6)]
    common = dict(zone="V", soil="soft", response_reduction=3.0, frame="rc_moment_frame", floors=floors)
    first = _run("L-8305", floor=1, **common)
    assert abs(first["floor_shear"] - first["base_shear"]) < 1e-9 * first["base_shear"]


def test_electrical_equipment_curve_starts_at_0_40_and_is_continuous():
    from calcbasis_mechanical.loads.l8206_gb_electrical_equipment_seismic import coefficient

    assert abs(coefficient(1e-9, 0.4, 1.0, 0.05) - 0.40) < 1e-6
    for corner in (0.1, 0.4, 2.0):
        assert abs(coefficient(corner - 1e-9, 0.4, 1.0, 0.02) - coefficient(corner + 1e-9, 0.4, 1.0, 0.02)) < 1e-6


def test_spectrum_comparison_agrees_with_the_single_code_calculations():
    r = _run(
        "L-8307",
        period="0.8 s",
        asce_sds=0.6,
        asce_sd1=0.4,
        en_ground_acceleration="1.5 m/s^2",
        en_ground_type="D",
        gb_design_acceleration="0.15g",
        gb_characteristic_period="0.55 s",
    )
    asce = _run("L-6005", period="0.8 s", s_ds=0.6, s_d1=0.4)
    gb = _run("L-8005", period="0.8 s", characteristic_period="0.55 s", alpha_max=0.34)
    assert abs(r["asce_acceleration"] - asce["spectral_acceleration"]) < 1e-12
    assert abs(r["gb_acceleration"] - gb["seismic_coefficient"]) < 1e-12
