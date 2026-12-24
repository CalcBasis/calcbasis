import math

import calcbasis_mechanical  # noqa: F401
import pytest
from calcbasis import api
from calcbasis_mechanical.piping import p101_steel_pipe_dimensions as p101
from calcbasis_mechanical.piping import p102_stainless_pipe_dimensions as p102
from calcbasis_mechanical.piping import p122_water_properties as water


def _values(result):
    assert result["status"] == "ok", result
    return {k: v["value"] for k, v in {**result["results"], **result["intermediates"]}.items()}


@pytest.mark.parametrize("walls", [p101.WALLS, p102.WALLS])
def test_every_table_entry_is_a_known_size_and_leaves_a_bore(walls):
    for nps, row in walls.items():
        od = p101.SIZES[nps][1]
        for schedule, wall in row.items():
            assert 0.0 < 2.0 * wall < od, (nps, schedule)


def test_walls_grow_with_schedule_number_and_weight_class():
    for nps, row in p101.WALLS.items():
        numbered = [row[s] for s in sorted((s for s in row if s.isdigit()), key=int)]
        assert numbered == sorted(numbered), nps
        classes = [row[s] for s in ("STD", "XS", "XXS") if s in row]
        assert classes == sorted(classes), nps
    for nps, row in p102.WALLS.items():
        ordered = [row[s] for s in ("5S", "10S", "40S", "80S") if s in row]
        assert ordered == sorted(ordered), nps


def test_stainless_40s_and_80s_equal_std_and_xs():
    for nps, row in p102.WALLS.items():
        if "40S" in row:
            assert row["40S"] == p101.WALLS[nps]["STD"], nps
        if "80S" in row:
            assert row["80S"] == p101.WALLS[nps]["XS"], nps


def test_dn_and_nps_designations_give_the_same_pipe():
    for nps, (dn, _) in p101.SIZES.items():
        a = _values(api.run_calculation("mechanical/P-101", {"nominal_size": nps, "schedule": "STD"}))
        b = _values(api.run_calculation("mechanical/P-101", {"nominal_size": f"DN{dn}", "schedule": "STD"}))
        assert a == b and a["dn"] == dn


def test_table_mass_agrees_with_section_properties():
    dims = _values(api.run_calculation("mechanical/P-101", {"nominal_size": "10", "schedule": "80"}))
    section = _values(
        api.run_calculation(
            "mechanical/P-105",
            {"outside_diameter": f"{dims['outside_diameter']} mm", "wall_thickness": f"{dims['wall_thickness']} mm"},
        )
    )
    assert section["pipe_mass_per_length"] == pytest.approx(dims["mass_per_length"], rel=1e-12)
    assert section["flow_area"] == pytest.approx(dims["flow_area"], rel=1e-12)
    assert section["section_modulus"] * dims["outside_diameter"] / 2 == pytest.approx(section["moment_of_inertia"])


def test_roughness_has_no_default_material():
    result = api.run_calculation("mechanical/P-106", {"inside_diameter": "100 mm"})
    assert result["status"] == "error" and result["error"]["code"] == "missing_input"


def test_water_properties_are_smooth_and_monotonic_where_they_should_be():
    temps = [i * 0.5 for i in range(0, 301)]
    mu = [water.viscosity(t) for t in temps]
    pv = [water.vapour_pressure(t) for t in temps]
    assert all(a > b for a, b in zip(mu, mu[1:], strict=False))
    assert all(a < b for a, b in zip(pv, pv[1:], strict=False))
    rho = [water.density(t) for t in temps]
    assert temps[rho.index(max(rho))] == 4.0  # density maximum of water
    assert all(a > b for a, b in zip(rho[8:], rho[9:], strict=False))


def test_vapour_pressure_matches_the_if97_verification_values_beyond_the_calculation_range():
    assert water.vapour_pressure(500.0 - 273.15) / 1000 == pytest.approx(0.263889776e1, rel=1e-8)
    assert water.vapour_pressure(600.0 - 273.15) / 1000 == pytest.approx(0.123443146e2, rel=1e-8)
    assert math.isclose(water.vapour_pressure(26.85), 3.53658941, rel_tol=1e-8)


def test_explicit_friction_formulas_stay_close_to_colebrook():
    from calcbasis_mechanical.piping import p303_friction_factor as ff

    limits = {"churchill": 0.035, "swamee_jain": 0.03, "haaland": 0.02, "serghides": 0.001}
    for re in (5.0e3, 1.0e4, 1.0e5, 1.0e6, 1.0e7, 1.0e8):
        for rr in (1.0e-6, 1.0e-5, 1.0e-4, 1.0e-3, 1.0e-2):
            exact = ff.colebrook(re, rr)
            x = exact**-0.5
            assert x == pytest.approx(-2.0 * math.log10(rr / 3.7 + 2.51 * x / re), rel=1e-12)
            for name, limit in limits.items():
                assert ff.TURBULENT[name](re, rr) == pytest.approx(exact, rel=limit), (name, re, rr)


def test_pressure_drop_flow_and_diameter_are_inverses():
    fluid = {"density": "870 kg/m**3", "dynamic_viscosity": "4.2 mPa*s", "roughness": "0.046 mm"}
    for flow, bore in ((3.0, 26.64), (40.0, 77.92), (900.0, 303.2), (0.05, 15.8)):
        line = {"inside_diameter": f"{bore} mm", "length": "250 m"}
        drop = _values(api.run_calculation("mechanical/P-304", {**line, **fluid, "volumetric_flow": f"{flow} m**3/h"}))
        back = _values(
            api.run_calculation(
                "mechanical/P-305", {**line, **fluid, "pressure_drop": f"{drop['pressure_drop']!r} kPa"}
            )
        )
        assert back["volumetric_flow"] == pytest.approx(flow, rel=1e-9)
        size = _values(
            api.run_calculation(
                "mechanical/P-306",
                {
                    "length": "250 m",
                    **fluid,
                    "volumetric_flow": f"{flow} m**3/h",
                    "allowable_pressure_drop": f"{drop['pressure_drop']!r} kPa",
                },
            )
        )
        assert size["inside_diameter"] == pytest.approx(bore, rel=1e-9)


def test_line_pressure_drop_adds_up_and_needs_roughness():
    inputs = {
        "inside_diameter": "52.5 mm",
        "length": "80 m",
        "volumetric_flow": "12 m**3/h",
        "density": "998.2 kg/m**3",
        "dynamic_viscosity": "1.002 mPa*s",
        "roughness": "0.046 mm",
        "fittings_k": 7.5,
        "elevation_change": "-3 m",
    }
    out = _values(api.run_calculation("mechanical/P-320", inputs))
    parts = out["pipe_friction_drop"] + out["fittings_drop"] + out["static_drop"]
    assert out["total_pressure_drop"] == pytest.approx(parts, rel=1e-12)
    straight = {k: v for k, v in inputs.items() if k not in ("fittings_k", "elevation_change")}
    assert _values(api.run_calculation("mechanical/P-304", straight))["pressure_drop"] == pytest.approx(
        out["pipe_friction_drop"], rel=1e-12
    )
    del inputs["roughness"]
    result = api.run_calculation("mechanical/P-320", inputs)
    assert result["status"] == "error" and result["error"]["code"] == "missing_input"


def test_fitting_table_is_complete_and_ordered_sensibly():
    from calcbasis_mechanical.piping import p128_fitting_resistance_data as data

    for name, (crane, hooper, darby) in data.FITTINGS.items():
        assert crane is not None or hooper is not None or darby is not None, name
        if hooper is not None and darby is not None:
            assert hooper[0] == darby[0], name  # both methods share K1
    table = data.FITTINGS
    assert table["globe_valve"][0] > table["angle_valve"][0] > table["gate_valve"][0] > table["ball_valve"][0]
    assert table["elbow_90_threaded"][0] > table["elbow_90_welded_r1d"][0] > table["elbow_90_long_radius_r1_5d"][0]


def test_two_k_and_three_k_agree_roughly_with_crane_in_turbulent_flow():
    for fitting, bore, nps in (("elbow_90_welded_r1d", 102.26, 4), ("gate_valve", 154.05, 6), ("globe_valve", 52.5, 2)):
        crane = _values(api.run_calculation("mechanical/P-309", {"inside_diameter": f"{bore} mm", "fitting": fitting}))
        common = {"reynolds_number": 5.0e5, "fitting": fitting}
        two = _values(
            api.run_calculation("mechanical/P-310", {**common, "method": "hooper_2k", "inside_diameter": f"{bore} mm"})
        )
        three = _values(api.run_calculation("mechanical/P-310", {**common, "method": "darby_3k", "nominal_size": nps}))
        assert 0.4 < two["k"] / crane["k"] < 2.5, fitting
        assert 0.4 < three["k"] / crane["k"] < 2.5, fitting


def test_valve_coefficient_round_trip_and_k_consistency():
    first = _values(api.run_calculation("mechanical/P-314", {"cv": 250, "inside_diameter": "154.05 mm"}))
    back = _values(api.run_calculation("mechanical/P-314", {"k": first["k"], "inside_diameter": "154.05 mm"}))
    assert back["cv"] == pytest.approx(250, rel=1e-12)
    flow = _values(
        api.run_calculation(
            "mechanical/P-314", {"kv": first["kv"], "volumetric_flow": "180 m**3/h", "density": "870 kg/m**3"}
        )
    )
    velocity = 180 / 3600 / (math.pi / 4 * 0.15405**2)
    assert flow["pressure_drop"] * 1e3 == pytest.approx(first["k"] * 870 * velocity**2 / 2, rel=1e-9)


_B313 = {
    "design_pressure": "5 MPa",
    "outside_diameter": "168.3 mm",
    "allowable_stress": "138 MPa",
    "quality_factor": 1.0,
    "allowances": "3 mm",
}


def test_b313_wall_thickness_and_allowable_pressure_are_inverses():
    for pressure in (0.5, 5.0, 20.0):
        need = _values(api.run_calculation("mechanical/P-201", {**_B313, "design_pressure": f"{pressure} MPa"}))
        back = _values(
            api.run_calculation(
                "mechanical/P-202",
                {
                    "outside_diameter": "168.3 mm",
                    "nominal_thickness": f"{need['minimum_nominal_thickness']} mm",
                    "allowable_stress": "138 MPa",
                    "quality_factor": 1.0,
                    "allowances": "3 mm",
                },
            )
        )
        assert back["maximum_allowable_pressure"] == pytest.approx(pressure, rel=1e-9)


def test_b313_selected_schedule_is_the_lightest_adequate_wall():
    out = _values(api.run_calculation("mechanical/P-201", {**_B313, "nominal_size": "6"}))
    walls = sorted(wall * 25.4 for wall in p101.WALLS["6"].values())
    adequate = [wall for wall in walls if wall >= out["minimum_nominal_thickness"]]
    assert out["selected_wall_thickness"] == pytest.approx(adequate[0])


def test_bend_thickness_brackets_straight_pipe_and_grows_as_the_bend_tightens():
    straight = _values(api.run_calculation("mechanical/P-201", _B313))["minimum_required_thickness"]
    previous = straight
    for radius in (840.0, 252.45, 168.3):
        bend = _values(api.run_calculation("mechanical/P-211", {**_B313, "bend_radius": f"{radius} mm"}))
        assert bend["extrados_required_thickness"] < straight < bend["intrados_required_thickness"]
        assert bend["side_required_thickness"] == pytest.approx(straight)
        assert bend["intrados_required_thickness"] > previous
        previous = bend["intrados_required_thickness"]


def test_lame_meets_boundary_conditions_and_barlow_is_conservative_for_thin_walls():
    thick = _values(
        api.run_calculation(
            "mechanical/P-209",
            {
                "outside_diameter": "100 mm",
                "wall_thickness": "20 mm",
                "internal_pressure": "80 MPa",
                "external_pressure": "10 MPa",
            },
        )
    )
    assert thick["radial_stress_inner"] == pytest.approx(-80.0)
    # hoop stress difference between bore and outside equals the pressure difference (Lamé identity)
    assert thick["hoop_stress_inner"] - thick["hoop_stress_outer"] == pytest.approx(70.0)
    thin = {"outside_diameter": "500 mm", "wall_thickness": "5 mm"}
    lame = _values(api.run_calculation("mechanical/P-209", {**thin, "internal_pressure": "2 MPa"}))
    barlow = _values(api.run_calculation("mechanical/P-208", {**thin, "pressure": "2 MPa"}))
    assert lame["hoop_stress_inner"] < barlow["hoop_stress"] < 1.02 * lame["hoop_stress_inner"]


def test_b313_factors_feed_the_thickness_equation():
    factors = _values(
        api.run_calculation(
            "mechanical/P-126",
            {
                "pipe_type": "electric_resistance_welded",
                "material": "austenitic_steel",
                "weld_material_group": "austenitic_stainless_or_nickel",
                "design_temperature": "600 degC",
            },
        )
    )
    out = _values(
        api.run_calculation(
            "mechanical/P-201",
            {
                **_B313,
                "quality_factor": factors["quality_factor"],
                "weld_strength_reduction": factors["weld_strength_reduction"],
                "coefficient_y": factors["coefficient_y"],
            },
        )
    )
    expected = 5 * 168.3 / (2 * (138 * 0.85 * factors["weld_strength_reduction"] + 5 * 0.55))
    assert out["pressure_design_thickness"] == pytest.approx(expected)


def test_hydrotest_pressure_never_below_one_and_a_half_times_design_without_yield_limit():
    for design, test in ((138, 138), (110, 138), (138, 100), (10, 138)):
        out = _values(
            api.run_calculation(
                "mechanical/P-227",
                {
                    "design_pressure": "4 MPa",
                    "allowable_stress_design": f"{design} MPa",
                    "allowable_stress_test": f"{test} MPa",
                },
            )
        )
        assert 6.0 - 1e-12 <= out["hydrostatic_test_pressure"] <= 6.0 * 6.5 + 1e-12
        assert out["pneumatic_test_pressure"] == pytest.approx(4.4)


def test_b311_and_b313_wall_thickness_agree_for_the_same_factors():
    b313 = _values(api.run_calculation("mechanical/P-201", _B313))
    b311 = _values(
        api.run_calculation(
            "mechanical/P-203",
            {
                "design_pressure": "5 MPa",
                "allowable_stress_se": "138 MPa",
                "additional_thickness": "3 mm",
                "outside_diameter": "168.3 mm",
            },
        )
    )
    assert b311["minimum_required_thickness"] == pytest.approx(b313["minimum_required_thickness"])
    bore = 168.3 - 2 * b311["minimum_required_thickness"]
    by_bore = _values(
        api.run_calculation(
            "mechanical/P-203",
            {
                "design_pressure": "5 MPa",
                "allowable_stress_se": "138 MPa",
                "additional_thickness": "3 mm",
                "inside_diameter": f"{bore} mm",
            },
        )
    )
    assert by_bore["minimum_required_thickness"] == pytest.approx(b311["minimum_required_thickness"])
    assert by_bore["outside_diameter"] == pytest.approx(168.3)


def test_pipeline_codes_round_trip_and_gas_factor_falls_with_location_class():
    line = {"outside_diameter": "610 mm", "specified_minimum_yield_strength": "414 MPa", "joint_factor": 1.0}
    liquid = _values(api.run_calculation("mechanical/P-204", {**line, "allowance": "0 mm", "design_pressure": "9 MPa"}))
    back = _values(
        api.run_calculation(
            "mechanical/P-204", {**line, "allowance": "0 mm", "nominal_thickness": f"{liquid['nominal_thickness']} mm"}
        )
    )
    assert back["design_pressure"] == pytest.approx(9.0)
    pressures = []
    for location in ("class_1_division_1", "class_1_division_2", "class_2", "class_3", "class_4"):
        gas = _values(
            api.run_calculation(
                "mechanical/P-205", {**line, "location_class": location, "nominal_thickness": "12.7 mm"}
            )
        )
        pressures.append(gas["design_pressure"])
    assert pressures == sorted(pressures, reverse=True)
    # B31.4 and B31.8 class 1 division 2 share the 0.72 factor
    same = _values(
        api.run_calculation("mechanical/P-204", {**line, "allowance": "0 mm", "nominal_thickness": "12.7 mm"})
    )
    assert same["design_pressure"] == pytest.approx(pressures[1])


def test_npsh_falls_metre_for_metre_with_suction_lift_and_with_friction_head():
    base = {"vapor_pressure": "2.339 kPa", "density": "998.2 kg/m**3", "suction_pressure_drop": "5 kPa"}
    high = _values(api.run_calculation("mechanical/P-337", {**base, "static_height": "2 m"}))
    low = _values(api.run_calculation("mechanical/P-337", {**base, "static_height": "-1.5 m"}))
    assert high["npsh_available"] - low["npsh_available"] == pytest.approx(3.5)
    more_loss = _values(
        api.run_calculation("mechanical/P-337", {**base, "static_height": "2 m", "suction_pressure_drop": "15 kPa"})
    )
    assert high["npsh_available"] - more_loss["npsh_available"] == pytest.approx(10e3 / (998.2 * 9.80665))


def test_pump_power_is_the_same_from_head_or_pressure_and_follows_the_affinity_cube():
    duty = {"volumetric_flow": "120 m**3/h", "density": "880 kg/m**3", "pump_efficiency": 0.72}
    by_head = _values(api.run_calculation("mechanical/P-338", {**duty, "head": "64 m"}))
    by_pressure = _values(
        api.run_calculation(
            "mechanical/P-338", {**duty, "differential_pressure": f"{by_head['differential_pressure']} kPa"}
        )
    )
    assert by_pressure["shaft_power"] == pytest.approx(by_head["shaft_power"])
    assert by_pressure["head"] == pytest.approx(64.0)
    scaled = _values(
        api.run_calculation(
            "mechanical/P-339",
            {
                "volumetric_flow_1": "120 m**3/h",
                "head_1": "64 m",
                "power_1": f"{by_head['shaft_power']} kW",
                "speed_1": "2900 rpm",
                "speed_2": "2320 rpm",
            },
        )
    )
    at_new_speed = _values(
        api.run_calculation(
            "mechanical/P-338",
            {
                **duty,
                "volumetric_flow": f"{scaled['volumetric_flow_2']} m**3/h",
                "head": f"{scaled['head_2']} m",
            },
        )
    )
    assert at_new_speed["shaft_power"] == pytest.approx(scaled["power_2"])


_AIR = {"temperature": "20 degC", "molar_mass": "28.9647 g/mol"}


def test_gas_flow_conversions_conserve_mass_whatever_flow_is_given():
    line = {**_AIR, "pressure": "900 kPa", "reference_conditions": "standard_20C_101.325kPa"}
    first = _values(api.run_calculation("mechanical/P-401", {**line, "standard_flow": "2500 m**3/h"}))
    by_mass = _values(api.run_calculation("mechanical/P-401", {**line, "mass_flow": f"{first['mass_flow']} kg/s"}))
    by_actual = _values(
        api.run_calculation("mechanical/P-401", {**line, "actual_flow": f"{first['actual_flow']} m**3/h"})
    )
    assert by_mass["standard_flow"] == pytest.approx(2500.0)
    assert by_actual["standard_flow"] == pytest.approx(2500.0)
    # same temperature at line and reference: pure pressure ratio
    assert first["actual_flow"] == pytest.approx(2500.0 * 101.325 / 900.0)


def test_isothermal_flow_round_trips_and_exceeds_incompressible_drop():
    pipe = {
        **_AIR,
        "inside_diameter": "77.9 mm",
        "length": "250 m",
        "roughness": "0.046 mm",
        "inlet_pressure": "600 kPa",
        "dynamic_viscosity": "0.0182 mPa*s",
        "fittings_k": 6.0,
    }
    previous = 0.0
    for outlet in (550.0, 400.0, 200.0):
        flow = _values(api.run_calculation("mechanical/P-405", {**pipe, "outlet_pressure": f"{outlet} kPa"}))
        back = _values(api.run_calculation("mechanical/P-405", {**pipe, "mass_flow": f"{flow['mass_flow']} kg/s"}))
        assert back["outlet_pressure"] == pytest.approx(outlet, rel=1e-7)
        assert flow["pressure_drop"] > flow["incompressible_pressure_drop"]
        assert flow["limiting_velocity_ratio"] < 1.0
        assert flow["mass_flow"] > previous
        previous = flow["mass_flow"]


def test_nozzle_flow_is_continuous_at_choking_and_constant_below_it():
    nozzle = {
        **_AIR,
        "throat_diameter": "8 mm",
        "discharge_coefficient": 0.97,
        "upstream_pressure": "1000 kPa",
        "heat_capacity_ratio": 1.4,
    }
    critical = _values(api.run_calculation("mechanical/P-404", {**_AIR, "heat_capacity_ratio": 1.4}))
    ratio = critical["critical_pressure_ratio"]
    flows = [
        _values(api.run_calculation("mechanical/P-408", {**nozzle, "downstream_pressure": f"{1000 * r} kPa"}))[
            "mass_flow"
        ]
        for r in (0.95, 0.8, ratio * 1.0001, ratio * 0.9999, 0.3, 0.1)
    ]
    assert flows[0] < flows[1] < flows[2]
    assert flows[2] == pytest.approx(flows[3], rel=1e-6)
    assert flows[3] == pytest.approx(flows[4]) == pytest.approx(flows[5])
    sonic = _values(api.run_calculation("mechanical/P-408", {**nozzle, "downstream_pressure": "100 kPa"}))
    throat_temp = 293.15 * critical["critical_temperature_ratio"] - 273.15
    at_throat = _values(
        api.run_calculation(
            "mechanical/P-404",
            {"temperature": f"{throat_temp} degC", "molar_mass": "28.9647 g/mol", "heat_capacity_ratio": 1.4},
        )
    )
    assert sonic["throat_velocity"] == pytest.approx(at_throat["speed_of_sound"])


def test_erosional_velocity_si_constant_matches_the_customary_formula():
    for density in (5.0, 80.0, 800.0):
        out = _values(api.run_calculation("mechanical/P-430", {"density": f"{density} kg/m**3", "c_factor": 100}))
        assert out["erosional_velocity"] == pytest.approx(122.0 / math.sqrt(density), rel=2e-3)


def test_wave_speed_orders_by_restraint_and_stays_below_the_liquid_sound_speed():
    pipe = {
        "bulk_modulus": "2.19 GPa",
        "density": "998.2 kg/m**3",
        "inside_diameter": "300 mm",
        "wall_thickness": "8 mm",
        "elastic_modulus": "200 GPa",
    }
    speeds = {
        restraint: _values(api.run_calculation("mechanical/P-501", {**pipe, "restraint": restraint}))
        for restraint in ("anchored_upstream_only", "anchored_throughout", "expansion_joints_throughout")
    }
    assert (
        speeds["expansion_joints_throughout"]["wave_speed"]
        < speeds["anchored_throughout"]["wave_speed"]
        < speeds["anchored_upstream_only"]["wave_speed"]
        < speeds["anchored_upstream_only"]["rigid_pipe_wave_speed"]
    )
    stiff = _values(
        api.run_calculation(
            "mechanical/P-501", {**pipe, "elastic_modulus": "1e9 GPa", "restraint": "anchored_throughout"}
        )
    )
    assert stiff["wave_speed"] == pytest.approx(stiff["rigid_pipe_wave_speed"], rel=1e-6)


def test_joukowsky_is_linear_and_slow_closure_estimate_is_continuous_at_the_pipe_period():
    base = {"density": "850 kg/m**3", "wave_speed": "1050 m/s", "length": "2100 m"}
    one = _values(api.run_calculation("mechanical/P-502", {**base, "velocity_change": "1 m/s"}))
    three = _values(api.run_calculation("mechanical/P-502", {**base, "velocity_change": "3 m/s"}))
    assert three["surge_pressure"] == pytest.approx(3 * one["surge_pressure"])
    assert one["pipe_period"] == pytest.approx(4.0)
    just_slow = _values(
        api.run_calculation("mechanical/P-502", {**base, "velocity_change": "1 m/s", "closure_time": "4.0001 s"})
    )
    assert just_slow["slow_closure_surge_pressure"] == pytest.approx(one["surge_pressure"], rel=1e-4)


def test_thermal_expansion_is_linear_in_length_and_reverses_sign_when_cooling():
    base = {"mean_expansion_coefficient": "12e-6 1/K", "installation_temperature": "20 degC"}
    hot = _values(
        api.run_calculation("mechanical/P-601", {**base, "length": "50 m", "operating_temperature": "200 degC"})
    )
    double = _values(
        api.run_calculation("mechanical/P-601", {**base, "length": "100 m", "operating_temperature": "200 degC"})
    )
    cold = _values(
        api.run_calculation("mechanical/P-601", {**base, "length": "50 m", "operating_temperature": "-160 degC"})
    )
    assert double["expansion"] == pytest.approx(2 * hot["expansion"])
    assert double["unit_expansion"] == pytest.approx(hot["unit_expansion"])
    assert cold["expansion"] == pytest.approx(-hot["expansion"])


def test_restrained_thermal_stress_does_not_depend_on_the_pipe_size():
    base = {
        "elastic_modulus": "200 GPa",
        "mean_expansion_coefficient": "12e-6 1/K",
        "operating_temperature": "120 degC",
        "installation_temperature": "20 degC",
    }
    small = _values(
        api.run_calculation("mechanical/P-602", {**base, "outside_diameter": "60.3 mm", "wall_thickness": "3.91 mm"})
    )
    large = _values(
        api.run_calculation("mechanical/P-602", {**base, "outside_diameter": "168.3 mm", "wall_thickness": "7.11 mm"})
    )
    assert abs(small["thermal_stress"]) == pytest.approx(240.0, rel=1e-9)
    assert small["thermal_stress"] == pytest.approx(large["thermal_stress"])
    assert abs(large["anchor_force"]) > abs(small["anchor_force"])


def test_stress_range_factor_never_rises_with_the_number_of_cycles():
    base = {"allowable_stress_cold": "138 MPa", "allowable_stress_hot": "130 MPa"}
    previous = None
    for cycles in (1000, 7000, 20000, 100000, 1000000):
        out = _values(api.run_calculation("mechanical/P-604", {**base, "equivalent_cycles": cycles}))
        if previous is not None:
            assert out["stress_range_factor"] <= previous["stress_range_factor"] + 1e-12
            assert out["allowable_displacement_stress_range"] <= previous["allowable_displacement_stress_range"] + 1e-9
        previous = out


def test_guided_cantilever_leg_reproduces_its_own_allowable_stress():
    base = {
        "outside_diameter": "168.3 mm",
        "displacement": "50 mm",
        "elastic_modulus": "200 GPa",
        "allowable_stress_range": "200 MPa",
        "wall_thickness": "7.11 mm",
    }
    sized = _values(api.run_calculation("mechanical/P-613", base))
    checked = _values(
        api.run_calculation("mechanical/P-613", {**base, "leg_length": f"{sized['required_leg_length']} m"})
    )
    assert checked["bending_stress"] == pytest.approx(200.0, rel=1e-6)
    assert checked["stress_ratio"] == pytest.approx(1.0, rel=1e-6)


def test_elbow_flexibility_factor_and_sif_grow_as_the_wall_gets_thinner():
    base = {"component": "elbow_or_bend", "outside_diameter": "168.3 mm", "bend_radius": "228.6 mm"}
    thick = _values(api.run_calculation("mechanical/P-607", {**base, "nominal_thickness": "10.97 mm"}))
    thin = _values(api.run_calculation("mechanical/P-607", {**base, "nominal_thickness": "3.4 mm"}))
    assert thin["flexibility_characteristic"] < thick["flexibility_characteristic"]
    assert thin["flexibility_factor"] > thick["flexibility_factor"]
    assert thin["in_plane_sif"] > thick["in_plane_sif"] >= 1.0
    assert thin["in_plane_sif"] >= thin["out_plane_sif"]


def test_span_orders_by_end_condition_and_shortens_with_weight():
    base = {
        "outside_diameter": "168.3 mm",
        "wall_thickness": "7.11 mm",
        "weight_per_length": "460 N/m",
        "elastic_modulus": "200 GPa",
        "allowable_bending_stress": "30 MPa",
        "allowable_deflection": "2.5 mm",
    }
    spans = {
        end: _values(api.run_calculation("mechanical/P-701", {**base, "end_condition": end}))
        for end in ("simply_supported", "continuous_typical", "fixed_ends")
    }
    for name in ("span_by_stress", "span_by_deflection", "allowable_span"):
        assert spans["simply_supported"][name] < spans["continuous_typical"][name] < spans["fixed_ends"][name]
    heavier = _values(api.run_calculation("mechanical/P-701", {**base, "weight_per_length": "920 N/m"}))
    default = spans["continuous_typical"]
    assert heavier["span_by_stress"] == pytest.approx(default["span_by_stress"] / math.sqrt(2.0))
    assert heavier["span_by_deflection"] == pytest.approx(default["span_by_deflection"] / 2.0**0.25)


def test_bare_pipe_loss_rises_with_wind_and_emissivity_and_vanishes_without_a_temperature_difference():
    base = {"outside_diameter": "114.3 mm", "surface_temperature": "120 degC", "ambient_temperature": "20 degC"}
    dull = _values(api.run_calculation("mechanical/P-801", {**base, "emissivity": 0.9}))
    bright = _values(api.run_calculation("mechanical/P-801", {**base, "emissivity": 0.1}))
    windy = _values(api.run_calculation("mechanical/P-801", {**base, "emissivity": 0.9, "wind_speed": "8 m/s"}))
    assert bright["heat_loss_per_length"] < dull["heat_loss_per_length"] < windy["heat_loss_per_length"]
    assert bright["convection_coefficient"] == pytest.approx(dull["convection_coefficient"])
    assert windy["radiation_coefficient"] == pytest.approx(dull["radiation_coefficient"])
    level = _values(
        api.run_calculation("mechanical/P-801", {**base, "surface_temperature": "20 degC", "emissivity": 0.9})
    )
    assert level["heat_loss_per_length"] == pytest.approx(0.0, abs=1e-9)


def test_insulation_cuts_the_loss_and_more_insulation_cools_the_surface():
    base = {
        "outside_diameter": "114.3 mm",
        "pipe_temperature": "200 degC",
        "insulation_conductivity": "0.05 W/(m*K)",
        "ambient_temperature": "20 degC",
        "emissivity": 0.3,
    }
    bare = _values(
        api.run_calculation(
            "mechanical/P-801",
            {
                "outside_diameter": "114.3 mm",
                "surface_temperature": "200 degC",
                "ambient_temperature": "20 degC",
                "emissivity": 0.3,
            },
        )
    )
    previous = None
    for thickness in (25, 50, 100, 200):
        out = _values(api.run_calculation("mechanical/P-802", {**base, "insulation_thickness": f"{thickness} mm"}))
        assert 20.0 < out["surface_temperature"] < 200.0
        assert out["heat_loss_per_length"] < bare["heat_loss_per_length"]
        if previous is not None:
            assert out["surface_temperature"] < previous["surface_temperature"]
            assert out["heat_loss_per_length"] < previous["heat_loss_per_length"]
        previous = out


def test_two_equal_layers_match_one_layer_of_the_combined_thickness():
    base = {
        "outside_diameter": "219.1 mm",
        "pipe_temperature": "300 degC",
        "insulation_conductivity": "0.06 W/(m*K)",
        "ambient_temperature": "25 degC",
        "emissivity": 0.2,
    }
    single = _values(api.run_calculation("mechanical/P-802", {**base, "insulation_thickness": "80 mm"}))
    double = _values(
        api.run_calculation(
            "mechanical/P-802",
            {
                **base,
                "insulation_thickness": "50 mm",
                "outer_layer_thickness": "30 mm",
                "outer_layer_conductivity": "0.06 W/(m*K)",
            },
        )
    )
    assert double["heat_loss_per_length"] == pytest.approx(single["heat_loss_per_length"], rel=1e-9)
    assert double["surface_temperature"] == pytest.approx(single["surface_temperature"], abs=1e-6)
    assert single["surface_temperature"] < double["interface_temperature"] < 300.0


def test_personnel_protection_thickness_reproduces_the_limit_in_the_heat_loss_calculation():
    base = {
        "outside_diameter": "88.9 mm",
        "pipe_temperature": "320 degC",
        "insulation_conductivity": "0.07 W/(m*K)",
        "ambient_temperature": "35 degC",
        "emissivity": 0.15,
    }
    sized = _values(api.run_calculation("mechanical/P-803", base))
    checked = _values(
        api.run_calculation("mechanical/P-802", {**base, "insulation_thickness": f"{sized['required_thickness']} mm"})
    )
    assert checked["surface_temperature"] == pytest.approx(60.0, abs=1e-4)
    assert checked["heat_loss_per_length"] == pytest.approx(sized["heat_loss_per_length"], rel=1e-6)
    windy = _values(api.run_calculation("mechanical/P-803", {**base, "wind_speed": "5 m/s"}))
    assert windy["required_thickness"] < sized["required_thickness"]


def test_gas_relief_area_is_continuous_across_the_critical_pressure_ratio():
    base = {
        "mass_flow": "5000 kg/h",
        "relieving_pressure": "1201.3 kPa",
        "temperature": "50 degC",
        "molar_mass": "28.96 g/mol",
        "heat_capacity_ratio": 1.4,
    }
    choked = _values(api.run_calculation("mechanical/P-901", base))
    limit = choked["critical_flow_pressure"]
    below = _values(api.run_calculation("mechanical/P-901", {**base, "back_pressure": f"{limit * 0.999} kPa"}))
    above = _values(api.run_calculation("mechanical/P-901", {**base, "back_pressure": f"{limit * 1.001} kPa"}))
    assert below["flow_is_critical"] == 1.0 and above["flow_is_critical"] == 0.0
    assert below["required_area"] == pytest.approx(choked["required_area"])
    assert above["required_area"] == pytest.approx(choked["required_area"], rel=1e-4)
    high = _values(api.run_calculation("mechanical/P-901", {**base, "back_pressure": "1100 kPa"}))
    assert high["required_area"] > above["required_area"]


def test_gas_relief_agrees_with_the_nozzle_flow_calculation():
    sized = _values(
        api.run_calculation(
            "mechanical/P-901",
            {
                "mass_flow": "5000 kg/h",
                "relieving_pressure": "1201.3 kPa",
                "temperature": "50 degC",
                "molar_mass": "28.96 g/mol",
                "heat_capacity_ratio": 1.4,
                "discharge_coefficient": 1.0,
            },
        )
    )
    assert sized["mass_flux"] * sized["required_area"] * 1e-6 * 3600 == pytest.approx(5000.0)


def test_steam_relief_area_scales_with_flow_and_napier_correction_starts_near_one():
    low = _values(
        api.run_calculation("mechanical/P-902", {"mass_flow": "10000 kg/h", "relieving_pressure": "10339 kPa"})
    )
    just_above = _values(
        api.run_calculation("mechanical/P-902", {"mass_flow": "10000 kg/h", "relieving_pressure": "10340 kPa"})
    )
    assert low["napier_correction"] == 1.0
    assert just_above["napier_correction"] == pytest.approx(0.9957, abs=1e-4)  # the published form steps here
    double = _values(
        api.run_calculation("mechanical/P-902", {"mass_flow": "20000 kg/h", "relieving_pressure": "10339 kPa"})
    )
    assert double["required_area"] == pytest.approx(2 * low["required_area"])


def test_liquid_relief_viscosity_correction_tends_to_one_for_thin_liquids():
    base = {"volume_flow": "50 m**3/h", "density": "850 kg/m**3", "relieving_pressure": "1500 kPa"}
    plain = _values(api.run_calculation("mechanical/P-903", base))
    thin = _values(api.run_calculation("mechanical/P-903", {**base, "viscosity": "0.5 mPa*s"}))
    thick = _values(api.run_calculation("mechanical/P-903", {**base, "viscosity": "2000 mPa*s"}))
    assert thin["viscosity_correction"] == pytest.approx(1.0, abs=1e-3)
    assert thin["required_area"] == pytest.approx(plain["required_area"], rel=1e-3)
    assert thick["viscosity_correction"] < thin["viscosity_correction"]
    assert thick["required_area"] == pytest.approx(plain["required_area"] / thick["viscosity_correction"], rel=1e-9)


def test_every_orifice_letter_is_selected_for_its_own_area_and_the_next_for_slightly_more():
    from calcbasis_mechanical.piping.p905_relief_orifice_selection import INCH2_MM2, ORIFICES

    areas = [inch2 * INCH2_MM2 for _, inch2 in ORIFICES]
    assert areas == sorted(areas) and len(areas) == 14
    for index, area in enumerate(areas):
        exact = _values(api.run_calculation("mechanical/P-905", {"required_area": f"{area} mm**2"}))
        assert exact["orifice_area"] == pytest.approx(area)
        if index + 1 < len(areas):
            more = _values(api.run_calculation("mechanical/P-905", {"required_area": f"{area * 1.0001} mm**2"}))
            assert more["orifice_area"] == pytest.approx(areas[index + 1])


def test_fire_heat_input_follows_the_area_exponent_and_thermal_relief_is_linear_in_heat():
    small = _values(
        api.run_calculation("mechanical/P-909", {"wetted_area": "10 m**2", "drainage_and_firefighting": "adequate"})
    )
    large = _values(
        api.run_calculation("mechanical/P-909", {"wetted_area": "100 m**2", "drainage_and_firefighting": "adequate"})
    )
    poor = _values(
        api.run_calculation("mechanical/P-909", {"wetted_area": "100 m**2", "drainage_and_firefighting": "inadequate"})
    )
    assert large["heat_input"] == pytest.approx(small["heat_input"] * 10**0.82)
    assert poor["heat_input"] == pytest.approx(large["heat_input"] * 70900 / 43200)
    base = {"cubic_expansion_coefficient": "0.001 1/K", "density": "800 kg/m**3", "specific_heat": "2.1 kJ/(kg*K)"}
    one = _values(api.run_calculation("mechanical/P-911", {**base, "heat_input": "10 kW"}))
    ten = _values(api.run_calculation("mechanical/P-911", {**base, "heat_input": "100 kW"}))
    assert ten["relief_rate"] == pytest.approx(10 * one["relief_rate"])


def test_modulus_table_is_complete_and_falls_with_temperature():
    from calcbasis_mechanical.piping.p110_elastic_modulus_temperature import MODULUS_MSI, TEMPERATURES_F, points_f

    assert list(TEMPERATURES_F) == sorted(TEMPERATURES_F)
    for material, row in MODULUS_MSI.items():
        assert len(row) == len(TEMPERATURES_F), material
        values = [e for _, e in points_f(material)]
        assert len(values) >= 7, material
        assert values == sorted(values, reverse=True), material
    hot = _values(
        api.run_calculation("mechanical/P-110", {"material": "cr_mo_steel_2_25_to_3_cr", "temperature": "550 degC"})
    )
    assert hot["elastic_modulus"] < hot["ambient_modulus"]
    assert hot["modulus_ratio"] == pytest.approx(hot["elastic_modulus"] / hot["ambient_modulus"])


def test_expansion_data_is_monotonic_additive_and_feeds_the_expansion_formula():
    from calcbasis_mechanical.piping.p111_thermal_expansion_data import EXPANSION_IN_PER_100FT

    for material, points in EXPANSION_IN_PER_100FT.items():
        temps = [t for t, _ in points]
        values = [e for _, e in points]
        assert temps == sorted(temps) and values == sorted(values), material
        assert (0, 0.0) in points, material
    whole = _values(
        api.run_calculation(
            "mechanical/P-111",
            {
                "material": "austenitic_stainless_steel",
                "installation_temperature": "-50 degC",
                "operating_temperature": "400 degC",
            },
        )
    )
    first = _values(
        api.run_calculation(
            "mechanical/P-111",
            {
                "material": "austenitic_stainless_steel",
                "installation_temperature": "-50 degC",
                "operating_temperature": "150 degC",
            },
        )
    )
    second = _values(
        api.run_calculation(
            "mechanical/P-111",
            {
                "material": "austenitic_stainless_steel",
                "installation_temperature": "150 degC",
                "operating_temperature": "400 degC",
            },
        )
    )
    assert whole["unit_expansion"] == pytest.approx(first["unit_expansion"] + second["unit_expansion"])
    run = _values(
        api.run_calculation(
            "mechanical/P-601",
            {
                "length": "40 m",
                "mean_expansion_coefficient": f"{whole['mean_expansion_coefficient']} 1/K",
                "installation_temperature": "-50 degC",
                "operating_temperature": "400 degC",
            },
        )
    )
    assert run["expansion"] == pytest.approx(whole["unit_expansion"] * 40.0)


def test_flange_ratings_fall_with_temperature_and_rise_with_class():
    from calcbasis_mechanical.piping.p113_flange_ratings import CLASSES, RATINGS_BAR, TEMPERATURES_C

    table = RATINGS_BAR["1.1"]
    for name in CLASSES:
        row = table[name]
        assert len(row) == len(TEMPERATURES_C)
        assert list(row) == sorted(row, reverse=True), name
    for lower, higher in zip(CLASSES, CLASSES[1:], strict=False):
        assert all(a < b for a, b in zip(table[lower], table[higher], strict=True))
    # Above Class 150 the ratings scale with the class number within rounding.
    for name in CLASSES[2:]:
        for base, value in zip(table["300"], table[name], strict=True):
            assert value == pytest.approx(base * int(name) / 300, abs=0.05 * int(name) / 300 + 0.051)
    only_pressure = _values(
        api.run_calculation("mechanical/P-113", {"temperature": "350 degC", "design_pressure": "100 bar"})
    )
    assert only_pressure["lowest_adequate_class"] == 900.0


def test_support_spacing_grows_with_size_and_gas_lines_span_further_than_water_lines():
    from calcbasis_mechanical.piping.p702_support_spacing_table import SPANS_FT

    previous = None
    for size, (liquid, vapour, copper) in SPANS_FT.items():
        assert vapour > liquid, size
        if copper is not None:
            assert copper < liquid, size
        if previous is not None:
            assert liquid >= previous[0] and vapour >= previous[1], size
        previous = (liquid, vapour)
    exact = _values(
        api.run_calculation(
            "mechanical/P-702", {"nominal_size": "2", "service": "steel_pipe_water", "run_length": "30 ft"}
        )
    )
    assert exact["number_of_spans"] == 3.0
    assert exact["actual_span"] == pytest.approx(10 * 0.3048)


def test_allowable_stress_basis_matches_known_room_temperature_values_and_steps_down():
    from calcbasis_mechanical.piping.p107_allowable_stress import GRADE_B_STRESS_KSI, KSI_TO_MPA, MATERIALS

    # Room-temperature allowable stresses in ksi that the one-third / two-thirds basis must reproduce.
    expected = {"a106_grade_a": 16.0, "a106_grade_b": 20.0, "api_5l_x52": 22.0, "a312_tp304": 20.0, "a335_p91": 85 / 3}
    for material, ksi in expected.items():
        got = _values(api.run_calculation("mechanical/P-107", {"material": material}))
        assert got["allowable_stress"] == pytest.approx(ksi * KSI_TO_MPA), material
    for tensile, yield_, _ in MATERIALS.values():
        assert yield_ < tensile
    stresses = [s for _, s in GRADE_B_STRESS_KSI]
    assert stresses == sorted(stresses, reverse=True)
    previous = None
    for celsius in (20, 204, 205, 300, 350, 380, 420, 450):
        got = _values(
            api.run_calculation("mechanical/P-107", {"material": "api_5l_grade_b", "temperature": f"{celsius} degC"})
        )
        assert previous is None or got["allowable_stress"] <= previous
        previous = got["allowable_stress"]
    result = api.run_calculation("mechanical/P-107", {"material": "a106_grade_b", "yield_strength": "300 MPa"})
    assert result["status"] == "error" and result["error"]["code"] == "invalid_value"


def test_manning_part_full_ratios_peak_near_the_known_depths():
    base = {"inside_diameter": "500 mm", "slope": "0.004", "manning_n": "0.012"}
    ratios = {}
    for depth in (0.2, 0.5, 0.81, 0.938, 1.0):
        got = _values(api.run_calculation("mechanical/P-308", {**base, "depth_ratio": str(depth)}))
        ratios[depth] = (got["flow_ratio"], got["velocity_ratio"])
    assert ratios[1.0] == pytest.approx((1.0, 1.0))
    # Classic results: maximum velocity about 1.14 at y/d = 0.81, maximum flow about 1.076 at y/d = 0.938.
    assert ratios[0.81][1] == pytest.approx(1.140, abs=2e-3)
    assert ratios[0.938][0] == pytest.approx(1.076, abs=2e-3)
    assert ratios[0.2][0] < ratios[0.5][0] < ratios[0.938][0]


def test_hydraulic_diameter_of_square_and_thin_annulus():
    square = _values(
        api.run_calculation("mechanical/P-324", {"shape": "rectangle", "width": "80 mm", "height": "80 mm"})
    )
    assert square["hydraulic_diameter"] == pytest.approx(80.0)
    annulus = _values(
        api.run_calculation(
            "mechanical/P-324", {"shape": "annulus", "outer_diameter": "100 mm", "inner_diameter": "90 mm"}
        )
    )
    assert annulus["hydraulic_diameter"] == pytest.approx(10.0)
    mixed = api.run_calculation(
        "mechanical/P-324", {"shape": "rectangle", "width": "80 mm", "outer_diameter": "100 mm"}
    )
    assert mixed["status"] == "error"


def test_liquid_leak_scales_with_area_and_root_of_pressure():
    base = {"hole_diameter": "10 mm", "density": "900 kg/m**3", "pressure_difference": "400 kPa"}
    one = _values(api.run_calculation("mechanical/P-335", base))
    bigger = _values(api.run_calculation("mechanical/P-335", {**base, "hole_diameter": "20 mm"}))
    higher = _values(api.run_calculation("mechanical/P-335", {**base, "pressure_difference": "1600 kPa"}))
    assert bigger["volumetric_flow"] == pytest.approx(4 * one["volumetric_flow"])
    assert higher["volumetric_flow"] == pytest.approx(2 * one["volumetric_flow"])
    assert one["mass_flow"] == pytest.approx(one["volumetric_flow"] / 3600 * 900)


def test_specific_speed_is_unchanged_by_the_affinity_laws_and_system_curve_is_quadratic():
    duty = {"speed": "1480 rpm", "volumetric_flow": "200 m**3/h", "head": "50 m"}
    scaled = {"speed": "2960 rpm", "volumetric_flow": "400 m**3/h", "head": "200 m"}
    first = _values(api.run_calculation("mechanical/P-340", duty))
    second = _values(api.run_calculation("mechanical/P-340", scaled))
    assert second["specific_speed_metric"] == pytest.approx(first["specific_speed_metric"])
    assert first["specific_speed_us"] / first["specific_speed_metric"] == pytest.approx(51.65, rel=1e-3)
    assert first["specific_speed_us"] / first["specific_speed_dimensionless"] == pytest.approx(2733, rel=1e-3)
    base = {"static_lift": "10 m", "reference_flow": "100 m**3/h", "reference_friction_head": "8 m"}
    heads = [
        _values(api.run_calculation("mechanical/P-322", {**base, "volumetric_flow": f"{q} m**3/h"}))["system_head"]
        for q in (50, 100, 200)
    ]
    assert heads == pytest.approx([12.0, 18.0, 42.0])


def _characteristics_peak_rise(length, wave, velocity, head, closure_time, reaches=120):
    """Frictionless method of characteristics: reservoir, pipe, valve whose opening closes linearly."""
    g = 9.80665
    dt = length / reaches / wave
    b = wave / g
    heads = [head] * (reaches + 1)
    vels = [velocity] * (reaches + 1)
    peak, t = head, 0.0
    while t < closure_time + 4 * length / wave:
        t += dt
        new_h, new_v = heads[:], vels[:]
        for i in range(1, reaches):
            cp = heads[i - 1] + b * vels[i - 1]
            cm = heads[i + 1] - b * vels[i + 1]
            new_h[i], new_v[i] = (cp + cm) / 2, (cp - cm) / (2 * b)
        new_v[0] = (head - (heads[1] - b * vels[1])) / b
        cp = heads[-2] + b * vels[-2]
        k = (max(0.0, 1 - t / closure_time) * velocity) ** 2 / head
        new_v[-1] = (-b * k + math.sqrt((b * k) ** 2 + 4 * k * cp)) / 2 if k > 0 else 0.0
        new_h[-1] = cp - b * new_v[-1]
        heads, vels = new_h, new_v
        peak = max(peak, heads[-1])
    return peak - head


@pytest.mark.parametrize(
    ("length", "wave", "velocity", "head", "closure_time"),
    [(1000, 1000, 2.0, 100, 10), (500, 1200, 3.0, 60, 8), (2000, 1000, 1.5, 150, 20), (1000, 1000, 2.0, 100, 40)],
)
def test_slow_closure_surge_agrees_with_a_characteristics_model(length, wave, velocity, head, closure_time):
    got = _values(
        api.run_calculation(
            "mechanical/P-503",
            {
                "density": "1000 kg/m**3",
                "wave_speed": f"{wave} m/s",
                "length": f"{length} m",
                "velocity": f"{velocity} m/s",
                "closure_time": f"{closure_time} s",
                "static_head": f"{head} m",
            },
        )
    )
    model = _characteristics_peak_rise(length, wave, velocity, head, closure_time)
    assert got["allievi_surge_head"] == pytest.approx(model, rel=0.05)
    assert got["rigid_column_surge_head"] < got["allievi_surge_head"] < got["michaud_surge_head"]


def test_closure_time_inverts_the_slow_closure_surge_and_force_scales_with_area():
    line = {"density": "1000 kg/m**3", "wave_speed": "1100 m/s", "length": "800 m", "velocity": "2.5 m/s"}
    need = _values(
        api.run_calculation("mechanical/P-504", {**line, "allowable_surge_pressure": "600 kPa", "static_head": "80 m"})
    )
    for key, out in (
        ("closure_time_michaud", "michaud_surge_pressure"),
        ("closure_time_allievi", "allievi_surge_pressure"),
    ):
        back = _values(
            api.run_calculation("mechanical/P-503", {**line, "closure_time": f"{need[key]} s", "static_head": "80 m"})
        )
        assert back[out] == pytest.approx(600.0, rel=1e-6)
    assert need["pipe_period"] < need["closure_time_allievi"] < need["closure_time_michaud"]
    small = _values(
        api.run_calculation("mechanical/P-505", {"surge_pressure": "1000 kPa", "inside_diameter": "100 mm"})
    )
    large = _values(
        api.run_calculation("mechanical/P-505", {"surge_pressure": "1000 kPa", "inside_diameter": "200 mm"})
    )
    assert large["unbalanced_force"] == pytest.approx(4 * small["unbalanced_force"])


def test_fanno_flow_conserves_energy_and_the_two_modes_agree():
    from calcbasis_mechanical.piping.p406_adiabatic_gas_flow import fanno_parameter

    assert fanno_parameter(0.5, 1.4) == pytest.approx(1.0691, abs=1e-4)
    assert fanno_parameter(0.2, 1.4) == pytest.approx(14.533, abs=1e-3)
    assert fanno_parameter(1.0, 1.4) == pytest.approx(0.0, abs=1e-12)
    line = {
        "inside_diameter": "80 mm",
        "length": "60 m",
        "roughness": "0.046 mm",
        "inlet_pressure": "1200 kPa",
        "temperature": "40 degC",
        "molar_mass": "16.04 g/mol",
        "heat_capacity_ratio": "1.31",
        "dynamic_viscosity": "0.0115 mPa*s",
    }
    forward = _values(api.run_calculation("mechanical/P-406", {**line, "mass_flow": "2.5 kg/s"}))
    k, t1 = 1.31, 313.15
    stagnation_in = t1 * (1 + (k - 1) / 2 * forward["inlet_mach"] ** 2)
    stagnation_out = (forward["outlet_temperature"] + 273.15) * (1 + (k - 1) / 2 * forward["outlet_mach"] ** 2)
    assert stagnation_out == pytest.approx(stagnation_in, rel=1e-9)
    # continuity: rho*v is the same at both ends
    density_ratio = (forward["outlet_pressure"] / 1200) / ((forward["outlet_temperature"] + 273.15) / t1)
    assert density_ratio * forward["outlet_velocity"] == pytest.approx(forward["inlet_velocity"], rel=1e-9)
    back = _values(
        api.run_calculation("mechanical/P-406", {**line, "outlet_pressure": f"{forward['outlet_pressure']} kPa"})
    )
    assert back["mass_flow"] == pytest.approx(2.5, rel=1e-6)
    choked = _values(api.run_calculation("mechanical/P-406", {**line, "outlet_pressure": "101.325 kPa"}))
    assert choked["choked"] == 1.0 and choked["mass_flow"] > 2.5
    assert choked["outlet_pressure"] > 101.325


def test_p409_gas_transmission_equations():
    from calcbasis_mechanical.piping.p409_gas_transmission_flow import GENERAL_C

    assert GENERAL_C == pytest.approx(13.3068, rel=1e-5)
    line = {
        "inside_diameter": "340 mm",
        "length": "160 km",
        "inlet_pressure": "9000 kPa",
        "reference_conditions": "standard_60F_14.696psia",
        "specific_gravity": "0.693",
        "temperature": "4 degC",
        "efficiency": "0.92",
    }
    # values of fluids.compressible (MIT) evaluated at Ts = 288.70556 K, m³/h
    expected = {"weymouth": 115480.46820133866, "panhandle_a": 153222.13462919678, "panhandle_b": 152476.1751856582}
    for equation, flow in expected.items():
        forward = _values(
            api.run_calculation("mechanical/P-409", {**line, "equation": equation, "outlet_pressure": "2000 kPa"})
        )
        assert forward["standard_flow"] == pytest.approx(flow, rel=1e-12)
        back = _values(
            api.run_calculation("mechanical/P-409", {**line, "equation": equation, "standard_flow": f"{flow} m**3/h"})
        )
        assert back["outlet_pressure"] == pytest.approx(2000.0, rel=1e-9)
        assert "reynolds_number" not in back
    general = {**line, "equation": "general", "roughness": "0.02 mm", "dynamic_viscosity": "0.011 mPa*s"}
    forward = _values(api.run_calculation("mechanical/P-409", {**general, "outlet_pressure": "2000 kPa"}))
    back = _values(
        api.run_calculation("mechanical/P-409", {**general, "standard_flow": f"{forward['standard_flow']} m**3/h"})
    )
    assert back["outlet_pressure"] == pytest.approx(2000.0, rel=1e-9)
    assert back["friction_factor"] == pytest.approx(forward["friction_factor"], rel=1e-9)
    # Weymouth is the general equation with f = 0.032/d^(1/3), d in inches (to the precision of its constant)
    weymouth = _values(
        api.run_calculation(
            "mechanical/P-409", {**line, "equation": "weymouth", "outlet_pressure": "2000 kPa", "efficiency": "1"}
        )
    )
    assert weymouth["friction_factor"] == pytest.approx(0.032 / (340 / 25.4) ** (1 / 3), rel=3e-3)
    both = api.run_calculation(
        "mechanical/P-409",
        {**line, "equation": "weymouth", "outlet_pressure": "2000 kPa", "standard_flow": "1000 m**3/h"},
    )
    assert both["status"] == "error" and both["error"]["code"] == "invalid_value"


def test_p423_p424_two_phase():
    from calcbasis_mechanical.piping.p423_homogeneous_two_phase import mixture_viscosity
    from calcbasis_mechanical.piping.p424_lockhart_martinelli import chisholm_b

    for model in ("mcadams", "cicchitti", "dukler"):
        assert mixture_viscosity(model, 0.0, 900.0, 3.0, 2e-4, 1e-5) == pytest.approx(2e-4)
        assert mixture_viscosity(model, 1.0, 900.0, 3.0, 2e-4, 1e-5) == pytest.approx(1e-5)
    assert chisholm_b(5.0, 400.0) == 4.8
    assert chisholm_b(5.0, 1000.0) == pytest.approx(2.4)
    assert chisholm_b(5.0, 2500.0) == pytest.approx(1.1)
    assert chisholm_b(20.0, 400.0) == pytest.approx(1.3)
    assert chisholm_b(20.0, 700.0) == pytest.approx(1.05)
    assert chisholm_b(50.0, 900.0) == pytest.approx(0.2)
    mix = {
        "inside_diameter": "50 mm",
        "length": "10 m",
        "roughness": "0.046 mm",
        "mass_flow": "0.6 kg/s",
        "quality": "0.1",
        "liquid_density": "915 kg/m**3",
        "gas_density": "2.67 kg/m**3",
        "liquid_viscosity": "0.18 mPa*s",
        "gas_viscosity": "0.0137 mPa*s",
    }
    # fluids.two_phase.Chisholm (MIT) for the same inputs: 15648.56746028984 Pa
    chisholm = _values(api.run_calculation("mechanical/P-424", {**mix, "correlation": "chisholm_b"}))
    assert chisholm["pressure_drop"] == pytest.approx(15.64856746028984, rel=1e-9)
    martinelli = _values(api.run_calculation("mechanical/P-424", mix))
    x_tt = martinelli["martinelli_parameter"]
    assert martinelli["multiplier"] == pytest.approx(1 + 20 / x_tt + 1 / x_tt**2)
    assert x_tt**2 == pytest.approx(martinelli["liquid_pressure_drop"] / martinelli["gas_pressure_drop"])
    homogeneous = _values(api.run_calculation("mechanical/P-423", mix))
    # the three methods bracket each other within the usual scatter of two-phase correlations
    assert homogeneous["pressure_drop"] < martinelli["pressure_drop"] < chisholm["pressure_drop"]
    riser = _values(api.run_calculation("mechanical/P-423", {**mix, "elevation_change": "10 m"}))
    assert riser["static_pressure_change"] == pytest.approx(homogeneous["mixture_density"] * 9.80665 * 10 / 1e3)
    assert riser["friction_pressure_drop"] == pytest.approx(homogeneous["pressure_drop"])


def test_p220_external_pressure_buckling():
    from calcbasis_mechanical.piping.p220_external_pressure_buckling import long_tube, von_mises

    e_mod, nu = 200e3, 0.3
    # a very long cylinder buckles in two lobes at the long-tube pressure
    p, lobes = von_mises(e_mod, nu, 10.0, 495.0, 1.0e6)
    assert lobes == 2
    assert p == pytest.approx(long_tube(e_mod, nu, 10.0, 495.0), rel=1e-3)
    # Windenburg-Trilling approximation (U.S. Experimental Model Basin, 1934) for short cylinders
    for d_out, t, length in (
        (1000.0, 10.0, 2000.0),
        (500.0, 5.0, 500.0),
        (1000.0, 5.0, 5000.0),
        (2000.0, 10.0, 1000.0),
    ):
        radius = (d_out - t) / 2
        d_mean = 2 * radius
        approx = (
            2.42 * e_mod * (t / d_mean) ** 2.5 / ((1 - nu**2) ** 0.75 * (length / d_mean - 0.45 * (t / d_mean) ** 0.5))
        )
        assert von_mises(e_mod, nu, t, radius, length)[0] == pytest.approx(approx, rel=0.04)
    pipe = {"outside_diameter": "1016 mm", "wall_thickness": "6.35 mm", "elastic_modulus": "200 GPa"}
    plain = _values(api.run_calculation("mechanical/P-220", pipe))
    assert plain["critical_pressure"] == pytest.approx(2 * 200e6 / 0.91 * (6.35 / (1016 - 6.35)) ** 3, rel=1e-12)
    assert "yield_onset_pressure" not in plain and "allowable_external_pressure" not in plain
    # a perfectly round tube first yields at the lower of the yield and buckling pressures
    round_tube = _values(api.run_calculation("mechanical/P-220", {**pipe, "yield_strength": "240 MPa", "ovality": "0"}))
    assert round_tube["yield_onset_pressure"] == pytest.approx(plain["critical_pressure"], rel=1e-9)
    oval = _values(api.run_calculation("mechanical/P-220", {**pipe, "yield_strength": "240 MPa", "ovality": "0.02"}))
    assert oval["yield_onset_pressure"] < round_tube["yield_onset_pressure"]
    alone = api.run_calculation("mechanical/P-220", {**pipe, "ovality": "0.01"})
    assert alone["status"] == "error" and alone["error"]["code"] == "missing_input"
    solid = api.run_calculation("mechanical/P-220", {**pipe, "wall_thickness": "600 mm"})
    assert solid["status"] == "error" and solid["error"]["code"] == "invalid_value"


def test_p231_p232_liquid_filled_line():
    line = {
        "inside_diameter": "202.7 mm",
        "wall_thickness": "8.18 mm",
        "bulk_modulus": "2.2 GPa",
        "elastic_modulus": "200 GPa",
        "restraint": "hoop_only",
    }
    fill = _values(api.run_calculation("mechanical/P-231", {**line, "length": "1000 m", "pressure_rise": "3000 kPa"}))
    assert fill["pressurizing_volume"] == pytest.approx(
        fill["liquid_compression_volume"] + fill["pipe_expansion_volume"]
    )
    assert fill["volume_per_pressure"] * 30 == pytest.approx(fill["pressurizing_volume"])
    # consistency with the wave speed of P-501: 1/(ρ·a²) is the same compliance 1/K + d/(E·e)
    wave = _values(
        api.run_calculation(
            "mechanical/P-501",
            {
                "bulk_modulus": "2.2 GPa",
                "density": "998.2 kg/m**3",
                "inside_diameter": "202.7 mm",
                "wall_thickness": "8.18 mm",
                "elastic_modulus": "200 GPa",
                "restraint": "expansion_joints_throughout",
            },
        )
    )
    compliance = 1 / (998.2 * wave["wave_speed"] ** 2)
    assert fill["pressurizing_volume"] / 1e3 == pytest.approx(fill["fill_volume"] * 3e6 * compliance, rel=1e-9)
    heat = {
        "temperature_rise": "30 K",
        "liquid_expansion_coefficient": "3.0e-4 1/K",
        "pipe_expansion_coefficient": "1.2e-5 1/K",
    }
    warm = _values(api.run_calculation("mechanical/P-232", {**line, **heat}))
    # relieving the excess volume through the P-231 compliance brings the pressure back
    per_bar = fill["volume_per_pressure"] / (fill["fill_volume"] * 1e3)  # volume fraction per bar
    assert warm["relief_volume_fraction"] / per_bar == pytest.approx(warm["pressure_rise"] * 10, rel=1e-9)
    rigid = _values(api.run_calculation("mechanical/P-232", {**line, **heat, "elastic_modulus": "1e9 GPa"}))
    assert rigid["pressure_rise"] == pytest.approx(2.64e-4 * 30 * 2.2e3, rel=1e-6)


def test_p341_p342_pump_operating_points():
    from calcbasis_mechanical.piping.p341_pump_operating_point import intersect

    points = [(0.0, 60.0), (40.0, 56.8), (80.0, 47.2), (120.0, 31.2), (160.0, 8.8)]
    crossings, first, last = intersect(points, 20.0, 15.0, 100.0, 2.0)
    assert len(crossings) == 1 and first == pytest.approx(40.0) and last == pytest.approx(8.8 - 58.4)
    # a crossing exactly at a curve point is found once
    exact, _, _ = intersect(points, 47.2 - 15.0 * 0.64, 15.0, 100.0, 2.0)
    assert [round(q, 9) for q, _ in exact] == [80.0]
    curve = [{"flow": f"{q} m**3/h", "head": f"{h} m"} for q, h in points]
    system = {"static_head": "20 m", "reference_flow": "100 m**3/h", "reference_friction_head": "15 m"}
    one = _values(api.run_calculation("mechanical/P-341", {"pump_curve": curve, **system}))
    # the operating point lies on both curves
    assert one["operating_head"] == pytest.approx(20 + 15 * (one["operating_flow"] / 100) ** 2)
    assert one["operating_head"] == pytest.approx(47.2 - 0.4 * (one["operating_flow"] - 80))
    assert "hydraulic_power" not in one
    # row order does not matter
    shuffled = _values(api.run_calculation("mechanical/P-341", {"pump_curve": curve[::-1], **system}))
    assert shuffled["operating_flow"] == pytest.approx(one["operating_flow"], rel=1e-12)
    # with no static head, speed scales the operating point by the affinity laws exactly
    loop = {**system, "static_head": "0 m", "reference_friction_head": "40 m"}
    full = _values(api.run_calculation("mechanical/P-341", {"pump_curve": curve, **loop}))
    slow = _values(api.run_calculation("mechanical/P-341", {"pump_curve": curve, **loop, "speed_ratio": "0.7"}))
    assert slow["operating_flow"] == pytest.approx(0.7 * full["operating_flow"], rel=1e-9)
    assert slow["operating_head"] == pytest.approx(0.49 * full["operating_head"], rel=1e-9)
    repeated = api.run_calculation("mechanical/P-341", {"pump_curve": [*curve, curve[2]], **system})
    assert repeated["status"] == "error" and repeated["error"]["code"] == "invalid_value"
    for arrangement in ("parallel", "series"):
        pair = _values(
            api.run_calculation(
                "mechanical/P-342",
                {"pump_curve": curve, **system, "number_of_pumps": "2", "arrangement": arrangement},
            )
        )
        assert pair["single_pump_flow"] == pytest.approx(one["operating_flow"], rel=1e-12)
        assert 1.0 < pair["flow_gain"] < 2.0
        assert pair["operating_head"] == pytest.approx(20 + 15 * (pair["operating_flow"] / 100) ** 2)
    runout = api.run_calculation(
        "mechanical/P-342",
        {
            "pump_curve": curve,
            "static_head": "0 m",
            "reference_flow": "100 m**3/h",
            "reference_friction_head": "1 m",
            "number_of_pumps": "2",
            "arrangement": "parallel",
        },
    )
    assert runout["status"] == "ok"
    assert [w["code"] for w in runout["warnings"]] == ["single_pump_beyond_curve"]


def test_p321_series_parallel_pipes():
    pipes = [
        {"inside_diameter": "102.3 mm", "length": "200 m", "friction_factor": "0.018", "fittings_k": "2"},
        {"inside_diameter": "77.9 mm", "length": "150 m", "friction_factor": "0.019", "fittings_k": "0"},
        {"inside_diameter": "52.5 mm", "length": "80 m", "friction_factor": "0.021", "fittings_k": "5"},
    ]
    flow = {"volumetric_flow": "60 m**3/h"}
    series = _values(api.run_calculation("mechanical/P-321", {"pipes": pipes, "arrangement": "series", **flow}))
    parts = [
        _values(api.run_calculation("mechanical/P-321", {"pipes": [p, p], "arrangement": "series", **flow}))[
            "head_loss"
        ]
        / 2
        for p in pipes
    ]
    assert series["head_loss"] == pytest.approx(sum(parts))
    assert "largest_branch_share" not in series and "pressure_drop" not in series
    parallel = _values(api.run_calculation("mechanical/P-321", {"pipes": pipes, "arrangement": "parallel", **flow}))
    assert parallel["head_loss"] < min(parts)
    # the first branch alone, at its share of the flow, has the common head loss
    share = parallel["first_pipe_flow"]
    alone = _values(
        api.run_calculation(
            "mechanical/P-321",
            {"pipes": [pipes[0], pipes[0]], "arrangement": "series", "volumetric_flow": f"{share} m**3/h"},
        )
    )
    assert alone["head_loss"] / 2 == pytest.approx(parallel["head_loss"], rel=1e-9)


def test_p316_bore_and_drop_are_inverse():
    base = {"inside_diameter": "77.9 mm", "volumetric_flow": "40 m**3/h", "density": "998.2 kg/m**3"}
    drop = _values(api.run_calculation("mechanical/P-316", {**base, "orifice_diameter": "35 mm"}))["pressure_drop"]
    bore = _values(api.run_calculation("mechanical/P-316", {**base, "pressure_drop": f"{drop} kPa"}))[
        "orifice_diameter"
    ]
    assert bore == pytest.approx(35.0, rel=1e-8)


def test_p316_drop_scales_with_flow_squared():
    base = {"inside_diameter": "77.9 mm", "density": "998.2 kg/m**3", "orifice_diameter": "35 mm"}
    one = _values(api.run_calculation("mechanical/P-316", {**base, "volumetric_flow": "20 m**3/h"}))["pressure_drop"]
    two = _values(api.run_calculation("mechanical/P-316", {**base, "volumetric_flow": "40 m**3/h"}))["pressure_drop"]
    assert two == pytest.approx(4 * one, rel=1e-10)


def test_p316_needs_exactly_one_of_bore_and_drop():
    base = {"inside_diameter": "77.9 mm", "volumetric_flow": "40 m**3/h", "density": "998.2 kg/m**3"}
    assert api.run_calculation("mechanical/P-316", base)["status"] == "error"
    both = {**base, "orifice_diameter": "35 mm", "pressure_drop": "100 kPa"}
    assert api.run_calculation("mechanical/P-316", both)["status"] == "error"


def test_p330_line_at_minimum_diameter_sits_on_the_limit():
    d_min = _values(api.run_calculation("mechanical/P-330", {"volumetric_flow": "20 m**3/h"}))["minimum_diameter"]
    out = _values(
        api.run_calculation("mechanical/P-330", {"volumetric_flow": "20 m**3/h", "inside_diameter": f"{d_min} mm"})
    )
    assert out["froude_number"] == pytest.approx(0.3, rel=1e-9)
    assert out["maximum_self_venting_flow"] == pytest.approx(20.0, rel=1e-9)


def test_p228_energy_is_proportional_to_volume():
    one = _values(api.run_calculation("mechanical/P-228", {"test_pressure": "1100 kPa", "volume": "1 m**3"}))
    ten = _values(api.run_calculation("mechanical/P-228", {"test_pressure": "1100 kPa", "volume": "10 m**3"}))
    assert ten["stored_energy"] == pytest.approx(10 * one["stored_energy"], rel=1e-12)
    assert ten["safe_distance"] == pytest.approx(one["safe_distance"] * 10 ** (1 / 3), rel=1e-12)


def test_p228_approaches_isothermal_limit_from_below():
    inputs = {"test_pressure": "1100 kPa", "volume": "10 m**3", "heat_capacity_ratio": "1.001"}
    out = _values(api.run_calculation("mechanical/P-228", inputs))
    isothermal = 1201.325e3 * 10 * math.log(1201.325 / 101.325) / 1e6
    assert out["stored_energy"] < isothermal


_ORIFICE_WATER = {
    "inside_diameter": "102.26 mm",
    "orifice_diameter": "60 mm",
    "density": "998.2 kg/m**3",
    "dynamic_viscosity": "1.002 mPa*s",
    "tappings": "flange",
}


def test_p317_flow_scales_close_to_root_of_differential():
    one = _values(api.run_calculation("mechanical/P-317", {**_ORIFICE_WATER, "differential_pressure": "10 kPa"}))
    four = _values(api.run_calculation("mechanical/P-317", {**_ORIFICE_WATER, "differential_pressure": "40 kPa"}))
    assert four["mass_flow"] / one["mass_flow"] == pytest.approx(2.0, rel=5e-3)
    assert four["discharge_coefficient"] < one["discharge_coefficient"]


def test_p317_reynolds_is_consistent_with_flow():
    out = _values(api.run_calculation("mechanical/P-317", {**_ORIFICE_WATER, "differential_pressure": "25 kPa"}))
    assert out["reynolds_number"] == pytest.approx(4 * out["mass_flow"] / (math.pi * 0.10226 * 1.002e-3), rel=1e-12)


def test_p413_tends_to_liquid_result_at_small_differential():
    gas = {
        "inside_diameter": "102.26 mm",
        "orifice_diameter": "60 mm",
        "upstream_pressure": "600 kPa",
        "differential_pressure": "0.06 kPa",
        "temperature": "20 degC",
        "molar_mass": "28.96 g/mol",
        "heat_capacity_ratio": "1.4",
        "dynamic_viscosity": "0.0182 mPa*s",
        "tappings": "flange",
    }
    out = _values(api.run_calculation("mechanical/P-413", gas))
    assert out["expansibility_factor"] == pytest.approx(1.0, abs=1e-4)
    liquid = {
        "inside_diameter": "102.26 mm",
        "orifice_diameter": "60 mm",
        "differential_pressure": "0.06 kPa",
        "density": f"{out['upstream_density']} kg/m**3",
        "dynamic_viscosity": "0.0182 mPa*s",
        "tappings": "flange",
    }
    same = _values(api.run_calculation("mechanical/P-317", liquid))
    assert out["mass_flow"] == pytest.approx(same["mass_flow"], rel=1e-4)


_VALVE = {
    "volumetric_flow": "360 m**3/h",
    "inlet_pressure": "680 kPa",
    "density": "965.4 kg/m**3",
    "vapour_pressure": "70.1 kPa",
    "critical_pressure": "22120 kPa",
    "pressure_recovery_factor": "0.9",
}


def test_p315_kv_is_continuous_across_the_choking_point():
    choked_drop = _values(api.run_calculation("mechanical/P-315", {**_VALVE, "outlet_pressure": "220 kPa"}))[
        "choked_pressure_drop"
    ]
    below = _values(
        api.run_calculation("mechanical/P-315", {**_VALVE, "outlet_pressure": f"{680 - choked_drop + 0.01} kPa"})
    )
    above = _values(
        api.run_calculation("mechanical/P-315", {**_VALVE, "outlet_pressure": f"{680 - choked_drop - 0.01} kPa"})
    )
    assert below["kv"] == pytest.approx(above["kv"], rel=1e-4)
    lower = _values(api.run_calculation("mechanical/P-315", {**_VALVE, "outlet_pressure": "100 kPa"}))
    assert lower["kv"] == pytest.approx(above["kv"], rel=1e-12)


def test_p315_line_size_valve_has_no_piping_correction():
    sizes = {"valve_size": "150 mm", "inlet_pipe_diameter": "150 mm", "outlet_pipe_diameter": "150 mm"}
    plain = _values(api.run_calculation("mechanical/P-315", {**_VALVE, "outlet_pressure": "220 kPa"}))
    sized = _values(api.run_calculation("mechanical/P-315", {**_VALVE, **sizes, "outlet_pressure": "220 kPa"}))
    assert sized["kv"] == pytest.approx(plain["kv"], rel=1e-12)
    assert sized["piping_geometry_factor"] == pytest.approx(1.0, abs=1e-12)


def test_p315_fittings_solution_satisfies_the_implicit_equation():
    sizes = {"valve_size": "100 mm", "inlet_pipe_diameter": "150 mm", "outlet_pipe_diameter": "200 mm"}
    plain = _values(api.run_calculation("mechanical/P-315", {**_VALVE, "outlet_pressure": "220 kPa"}))
    sized = _values(api.run_calculation("mechanical/P-315", {**_VALVE, **sizes, "outlet_pressure": "220 kPa"}))
    assert sized["kv"] * sized["piping_geometry_factor"] == pytest.approx(plain["kv"], rel=1e-12)


_GAS_VALVE = {
    "mass_flow": "2.0725923 kg/s",
    "inlet_pressure": "680 kPa",
    "temperature": "159.85 degC",
    "molar_mass": "44.01 g/mol",
    "compressibility_factor": "0.988",
    "heat_capacity_ratio": "1.3",
    "pressure_differential_ratio_factor": "0.6",
}


def test_p412_kv_stops_changing_once_choked():
    first = _values(api.run_calculation("mechanical/P-412", {**_GAS_VALVE, "outlet_pressure": "250 kPa"}))
    second = _values(api.run_calculation("mechanical/P-412", {**_GAS_VALVE, "outlet_pressure": "50 kPa"}))
    assert first["kv"] == pytest.approx(second["kv"], rel=1e-12)
    assert first["expansion_factor"] == pytest.approx(2 / 3, rel=1e-12)


def test_p412_kv_is_continuous_across_the_choking_point():
    limit = 680 * (1 - 0.6 * 1.3 / 1.4)
    below = _values(api.run_calculation("mechanical/P-412", {**_GAS_VALVE, "outlet_pressure": f"{limit + 0.01} kPa"}))
    above = _values(api.run_calculation("mechanical/P-412", {**_GAS_VALVE, "outlet_pressure": f"{limit - 0.01} kPa"}))
    assert below["kv"] == pytest.approx(above["kv"], rel=1e-6)


def test_p412_line_size_valve_has_no_piping_correction():
    sizes = {"valve_size": "80 mm", "inlet_pipe_diameter": "80 mm", "outlet_pipe_diameter": "80 mm"}
    plain = _values(api.run_calculation("mechanical/P-412", {**_GAS_VALVE, "outlet_pressure": "310 kPa"}))
    sized = _values(api.run_calculation("mechanical/P-412", {**_GAS_VALVE, **sizes, "outlet_pressure": "310 kPa"}))
    assert sized["kv"] == pytest.approx(plain["kv"], rel=1e-10)


def test_p412_reducers_always_raise_the_required_kv():
    sizes = {"valve_size": "65 mm", "inlet_pipe_diameter": "100 mm", "outlet_pipe_diameter": "100 mm"}
    for outlet in ("500 kPa", "310 kPa", "100 kPa"):
        plain = _values(api.run_calculation("mechanical/P-412", {**_GAS_VALVE, "outlet_pressure": outlet}))
        sized = _values(api.run_calculation("mechanical/P-412", {**_GAS_VALVE, **sizes, "outlet_pressure": outlet}))
        assert sized["kv"] > plain["kv"]


_SPAN = {
    "outside_diameter": "168.3 mm",
    "wall_thickness": "7.11 mm",
    "weight_per_length": "460 N/m",
    "elastic_modulus": "200 GPa",
}


def test_p703_agrees_with_p701_at_its_allowable_span():
    limits = {"allowable_bending_stress": "20 MPa", "allowable_deflection": "5 mm"}
    for end in ("simply_supported", "continuous_typical", "fixed_ends"):
        span = _values(api.run_calculation("mechanical/P-701", {**_SPAN, **limits, "end_condition": end}))
        back = _values(
            api.run_calculation(
                "mechanical/P-703", {**_SPAN, "span": f"{span['allowable_span']} m", "end_condition": end}
            )
        )
        assert back["deflection"] == pytest.approx(span["deflection"], rel=1e-9)
        assert back["bending_stress"] == pytest.approx(span["bending_stress"], rel=1e-9)


def test_p703_fixed_end_slope_ratio_is_the_peak_of_the_curve():
    from calcbasis_mechanical.piping.p703_span_deflection_slope import SLOPE_RATIO

    peak = max(2 * x * (1 - x) * (1 - 2 * x) / 24 for x in (i / 20000 for i in range(10001)))
    assert SLOPE_RATIO["fixed_ends"] == pytest.approx(384 * peak, rel=1e-7)


def test_p628_frequency_scales_with_inverse_span_squared():
    short = _values(api.run_calculation("mechanical/P-628", {**_SPAN, "span": "4 m"}))
    long = _values(api.run_calculation("mechanical/P-628", {**_SPAN, "span": "8 m"}))
    assert short["natural_frequency"] == pytest.approx(4 * long["natural_frequency"], rel=1e-12)


def test_p628_matches_static_sag_relation():
    sag = _values(
        api.run_calculation("mechanical/P-703", {**_SPAN, "span": "6 m", "end_condition": "simply_supported"})
    )
    freq = _values(api.run_calculation("mechanical/P-628", {**_SPAN, "span": "6 m"}))
    expected = math.pi / 2 * math.sqrt(5 * 9.80665 / (384 * sag["deflection"] * 1e-3))
    assert freq["natural_frequency"] == pytest.approx(expected, rel=1e-9)


def test_p719_minimum_cover_gives_exactly_the_required_factor():
    base = {
        "outside_diameter": "610 mm",
        "pipe_weight_per_length": "1400 N/m",
        "submerged_soil_unit_weight": "9 kN/m**3",
        "required_safety_factor": "1.3",
    }
    cover = _values(api.run_calculation("mechanical/P-719", {**base, "cover_depth": "2 m"}))["minimum_cover"]
    at = _values(api.run_calculation("mechanical/P-719", {**base, "cover_depth": f"{cover} m"}))
    assert at["safety_factor"] == pytest.approx(1.3, rel=1e-9)


def test_p719_heavy_pipe_needs_no_cover():
    heavy = {
        "outside_diameter": "610 mm",
        "pipe_weight_per_length": "5000 N/m",
        "cover_depth": "0 m",
        "submerged_soil_unit_weight": "9 kN/m**3",
        "required_safety_factor": "1.2",
    }
    out = _values(api.run_calculation("mechanical/P-719", heavy))
    assert out["minimum_cover"] == 0.0
    assert out["safety_factor"] > 1.2


_COLD_LINE = {
    "outside_diameter": "60.3 mm",
    "pipe_temperature": "6 degC",
    "insulation_conductivity": "0.036 W/(m*K)",
    "ambient_temperature": "30 degC",
    "emissivity": "0.9",
}


def test_p804_thickness_reproduces_the_target_in_p802():
    out = _values(api.run_calculation("mechanical/P-804", {**_COLD_LINE, "relative_humidity": "80 percent"}))
    check = _values(
        api.run_calculation(
            "mechanical/P-802", {**_COLD_LINE, "insulation_thickness": f"{out['required_thickness']} mm"}
        )
    )
    assert check["surface_temperature"] == pytest.approx(out["dew_point"] + 1.0, abs=1e-6)
    assert check["heat_loss_per_length"] == pytest.approx(-out["heat_gain_per_length"], rel=1e-9)


def test_p804_more_humidity_needs_more_insulation():
    thicknesses = [
        _values(api.run_calculation("mechanical/P-804", {**_COLD_LINE, "relative_humidity": f"{rh} percent"}))[
            "required_thickness"
        ]
        for rh in (50, 60, 70, 80, 90)
    ]
    assert thicknesses == sorted(thicknesses)
    assert thicknesses[0] > 0.0


_TRANSFER_LINE = {
    "outside_diameter": "114.3 mm",
    "insulation_thickness": "50 mm",
    "insulation_conductivity": "0.045 W/(m*K)",
    "inlet_temperature": "150 degC",
    "ambient_temperature": "10 degC",
    "mass_flow": "2 kg/s",
    "specific_heat": "2200 J/(kg*K)",
    "emissivity": "0.2",
}


def test_p808_two_half_lengths_equal_one_full_length_closely():
    full = _values(api.run_calculation("mechanical/P-808", {**_TRANSFER_LINE, "length": "1000 m"}))
    first = _values(api.run_calculation("mechanical/P-808", {**_TRANSFER_LINE, "length": "500 m"}))
    second = _values(
        api.run_calculation(
            "mechanical/P-808",
            {**_TRANSFER_LINE, "length": "500 m", "inlet_temperature": f"{first['outlet_temperature']} degC"},
        )
    )
    assert second["outlet_temperature"] == pytest.approx(full["outlet_temperature"], abs=0.01)


def test_p808_short_line_loss_matches_p802_inlet_loss():
    out = _values(api.run_calculation("mechanical/P-808", {**_TRANSFER_LINE, "length": "1 m"}))
    assert out["heat_loss"] * 1e3 == pytest.approx(out["inlet_heat_loss_per_length"], rel=1e-3)


def test_p813_gnielinski_is_continuous_in_reynolds_above_transition():
    base = {
        "inside_diameter": "52.5 mm",
        "density": "998.2 kg/m**3",
        "dynamic_viscosity": "1.002 mPa*s",
        "specific_heat": "4182 J/(kg*K)",
        "thermal_conductivity": "0.598 W/(m*K)",
        "fluid_is": "heated",
    }
    values = [
        _values(api.run_calculation("mechanical/P-813", {**base, "volumetric_flow": f"{q} m**3/h"}))[
            "heat_transfer_coefficient"
        ]
        for q in (0.5, 1, 2, 5, 10, 20)
    ]
    assert values == sorted(values)


_MAIN = {"outside_diameter": "630 mm", "pressure": "1500 kPa", "allowable_bearing_pressure": "100 kPa"}


def test_p711_bend_thrust_is_the_vector_sum_of_two_end_thrusts():
    end = _values(api.run_calculation("mechanical/P-711", {**_MAIN, "fitting": "tee_or_dead_end"}))["thrust_force"]
    for angle in (11.25, 22.5, 45.0, 90.0):
        bend = _values(
            api.run_calculation("mechanical/P-711", {**_MAIN, "fitting": "bend", "bend_angle": f"{angle} deg"})
        )["thrust_force"]
        a = math.radians(angle)
        resultant = math.hypot(end - end * math.cos(a), end * math.sin(a))
        assert bend == pytest.approx(resultant, rel=1e-12)


def test_p711_area_scales_with_safety_factor_and_bearing_pressure():
    base = _values(api.run_calculation("mechanical/P-711", {**_MAIN, "fitting": "tee_or_dead_end"}))
    other = _values(
        api.run_calculation(
            "mechanical/P-711",
            {**_MAIN, "fitting": "tee_or_dead_end", "safety_factor": "3", "allowable_bearing_pressure": "200 kPa"},
        )
    )
    assert other["bearing_area"] == pytest.approx(base["bearing_area"], rel=1e-12)


_FILL = {"outside_diameter": "610 mm", "cover_depth": "2.4 m", "soil_unit_weight": "19 kN/m**3"}


def test_p713_shallow_trench_load_tends_to_the_fill_weight():
    out = _values(
        api.run_calculation(
            "mechanical/P-713", {**_FILL, "cover_depth": "0.01 m", "trench_width": "1.2 m", "friction_product": "0.15"}
        )
    )
    assert out["trench_load_rigid"] == pytest.approx(19 * 0.01 * 1.2, rel=2e-3)
    assert out["trench_load_flexible"] == pytest.approx(out["prism_load"], rel=2e-3)


def test_p713_less_wall_friction_gives_more_load():
    loads = [
        _values(
            api.run_calculation("mechanical/P-713", {**_FILL, "trench_width": "1.2 m", "friction_product": str(k)})
        )["trench_load_rigid"]
        for k in (0.1924, 0.165, 0.15, 0.13, 0.11)
    ]
    assert loads == sorted(loads)


_RING = {
    "outside_diameter": "1016 mm",
    "wall_thickness": "8 mm",
    "elastic_modulus": "207 GPa",
    "soil_pressure": "45.6 kPa",
    "soil_reaction_modulus": "7 MPa",
    "deflection_lag_factor": "1.0",
}


def test_p715_deflection_is_linear_in_load_and_lag_applies_to_soil_only():
    base = _values(api.run_calculation("mechanical/P-715", _RING))["deflection"]
    lag = _values(api.run_calculation("mechanical/P-715", {**_RING, "deflection_lag_factor": "1.5"}))["deflection"]
    live = _values(api.run_calculation("mechanical/P-715", {**_RING, "live_load_pressure": "45.6 kPa"}))["deflection"]
    assert lag == pytest.approx(1.5 * base, rel=1e-12)
    assert live == pytest.approx(2.0 * base, rel=1e-12)


def test_p715_stiffer_soil_or_wall_reduces_deflection():
    base = _values(api.run_calculation("mechanical/P-715", _RING))["deflection"]
    soil = _values(api.run_calculation("mechanical/P-715", {**_RING, "soil_reaction_modulus": "14 MPa"}))
    wall = _values(api.run_calculation("mechanical/P-715", {**_RING, "wall_thickness": "12 mm"}))
    assert soil["deflection"] < base and wall["deflection"] < base
    assert soil["deflection"] > base / 2.0


def test_p715_thick_pipe_is_flagged():
    result = api.run_calculation("mechanical/P-715", {**_RING, "wall_thickness": "60 mm"})
    assert "thick_wall_pipe" in {w["code"] for w in result["warnings"]}


def test_p704_two_supports_share_a_span_completely():
    span = {"weight_per_length": "1200 N/m", "concentrated_load_right": "5000 N"}
    left = _values(
        api.run_calculation(
            "mechanical/P-704", {**span, "span_left": "0 m", "span_right": "6 m", "distance_right": "2 m"}
        )
    )
    right = _values(
        api.run_calculation(
            "mechanical/P-704",
            {
                "weight_per_length": "1200 N/m",
                "span_left": "6 m",
                "span_right": "0 m",
                "concentrated_load_left": "5000 N",
                "distance_left": "4 m",
            },
        )
    )
    assert left["support_load"] + right["support_load"] == pytest.approx((1200 * 6 + 5000) / 1e3, rel=1e-12)


def test_p704_no_pipe_on_either_side_is_rejected():
    result = api.run_calculation(
        "mechanical/P-704", {"weight_per_length": "1200 N/m", "span_left": "0 m", "span_right": "0 m"}
    )
    assert result["status"] == "error" and result["error"]["code"] == "invalid_value"


def test_p714_pressure_integrates_to_the_surface_load():
    # Boussinesq stresses on a horizontal plane must add up to the applied load.
    total, dr = 0.0, 0.05
    for i in range(2000):
        r = (i + 0.5) * dr
        p = _values(
            api.run_calculation(
                "mechanical/P-714",
                {"surface_load": "72 kN", "cover_depth": "1 m", "impact_factor": "1", "horizontal_offset": f"{r} m"},
            )
        )["live_load_pressure"]
        total += p * 2.0 * math.pi * r * dr
    assert total == pytest.approx(72.0, rel=1e-3)


def test_p714_pressure_falls_with_the_square_of_depth():
    base = {"surface_load": "72 kN", "impact_factor": "1"}
    one = _values(api.run_calculation("mechanical/P-714", {**base, "cover_depth": "1 m"}))["live_load_pressure"]
    two = _values(api.run_calculation("mechanical/P-714", {**base, "cover_depth": "2 m"}))["live_load_pressure"]
    assert one == pytest.approx(4.0 * two, rel=1e-12)


_BURIED_LINE = {
    "outside_diameter": "323.9 mm",
    "wall_thickness": "9.5 mm",
    "elastic_modulus": "203 GPa",
    "mean_expansion_coefficient": "12e-6 1/K",
    "operating_temperature": "80 degC",
    "pressure": "0 kPa",
    "cover_depth": "1.2 m",
    "soil_unit_weight": "18 kN/m**3",
    "pipe_weight": "1400 N/m",
    "friction_coefficient": "0.4",
}


def test_p717_force_without_pressure_matches_the_restrained_anchor_force_of_p602():
    out = _values(api.run_calculation("mechanical/P-717", _BURIED_LINE))
    p602 = _values(
        api.run_calculation(
            "mechanical/P-602",
            {
                k: _BURIED_LINE[k]
                for k in (
                    "outside_diameter",
                    "wall_thickness",
                    "elastic_modulus",
                    "mean_expansion_coefficient",
                    "operating_temperature",
                )
            },
        )
    )
    assert out["restraint_force"] == pytest.approx(abs(p602["anchor_force"]), rel=1e-3)


def test_p717_end_movement_is_half_the_free_expansion_of_the_active_length():
    out = _values(api.run_calculation("mechanical/P-717", _BURIED_LINE))
    free = 12e-6 * 60 * out["virtual_anchor_length"] * 1e3
    assert out["end_movement"] == pytest.approx(free / 2.0, rel=1e-9)


def test_p717_doubling_friction_halves_length_and_movement():
    one = _values(api.run_calculation("mechanical/P-717", _BURIED_LINE))
    two = _values(api.run_calculation("mechanical/P-717", {**_BURIED_LINE, "friction_coefficient": "0.8"}))
    assert two["virtual_anchor_length"] == pytest.approx(one["virtual_anchor_length"] / 2.0, rel=1e-12)
    assert two["end_movement"] == pytest.approx(one["end_movement"] / 2.0, rel=1e-12)


_HOT_LINE = {
    "outside_diameter": "114.3 mm",
    "pipe_temperature": "150 degC",
    "insulation_conductivity": "0.045 W/(m*K)",
    "ambient_temperature": "10 degC",
    "emissivity": "0.2",
}


@pytest.mark.parametrize("limit", ["allowable_loss_per_length", "allowable_surface_flux"])
def test_p805_thickness_reproduces_the_limit_in_p802(limit):
    unit = "W/m" if limit.endswith("length") else "W/m**2"
    out = _values(api.run_calculation("mechanical/P-805", {**_HOT_LINE, limit: f"80 {unit}"}))
    check = _values(
        api.run_calculation(
            "mechanical/P-802", {**_HOT_LINE, "insulation_thickness": f"{out['required_thickness']} mm"}
        )
    )
    key = "heat_loss_per_length" if limit.endswith("length") else "heat_flux"
    assert check[key] == pytest.approx(80.0, rel=1e-9)
    assert check["surface_temperature"] == pytest.approx(out["surface_temperature"], abs=1e-9)


def test_p805_cold_line_uses_the_magnitude_of_the_gain():
    cold = {**_HOT_LINE, "pipe_temperature": "-40 degC", "ambient_temperature": "30 degC", "emissivity": "0.9"}
    out = _values(api.run_calculation("mechanical/P-805", {**cold, "allowable_loss_per_length": "15 W/m"}))
    assert out["heat_loss_per_length"] == pytest.approx(-15.0, rel=1e-9)
    assert out["required_thickness"] > 0.0


_SHUT_IN = {
    "outside_diameter": "60.3 mm",
    "wall_thickness": "3.91 mm",
    "insulation_thickness": "25 mm",
    "insulation_conductivity": "0.04 W/(m*K)",
    "initial_temperature": "10 degC",
    "final_temperature": "0 degC",
    "ambient_temperature": "-20 degC",
    "emissivity": "0.9",
    "liquid_density": "1000 kg/m**3",
    "specific_heat": "4200 J/(kg*K)",
    "wind_speed": "5 m/s",
}


def test_p809_freezing_time_is_proportional_to_the_fraction():
    quarter = _values(
        api.run_calculation(
            "mechanical/P-809", {**_SHUT_IN, "latent_heat": "334 kJ/kg", "frozen_fraction": "25 percent"}
        )
    )
    full = _values(
        api.run_calculation(
            "mechanical/P-809", {**_SHUT_IN, "latent_heat": "334 kJ/kg", "frozen_fraction": "100 percent"}
        )
    )
    assert full["freezing_time"] == pytest.approx(4.0 * quarter["freezing_time"], rel=1e-12)
    assert quarter["total_time"] == pytest.approx(quarter["cooling_time"] + quarter["freezing_time"], rel=1e-12)
    assert 1.0 < quarter["freezing_time"] < 24.0


def test_p809_more_insulation_and_a_bigger_pipe_last_longer():
    base = _values(api.run_calculation("mechanical/P-809", _SHUT_IN))["cooling_time"]
    thick = _values(api.run_calculation("mechanical/P-809", {**_SHUT_IN, "insulation_thickness": "50 mm"}))
    big = _values(
        api.run_calculation(
            "mechanical/P-809", {**_SHUT_IN, "outside_diameter": "168.3 mm", "wall_thickness": "7.11 mm"}
        )
    )
    bare = _values(api.run_calculation("mechanical/P-809", {**_SHUT_IN, "insulation_thickness": "0 mm"}))
    assert thick["cooling_time"] > base and big["cooling_time"] > base
    assert bare["cooling_time"] < base


def test_p809_warming_line_works_but_cannot_freeze():
    warm = {
        **_SHUT_IN,
        "initial_temperature": "5 degC",
        "final_temperature": "15 degC",
        "ambient_temperature": "30 degC",
    }
    assert _values(api.run_calculation("mechanical/P-809", warm))["cooling_time"] > 0.0
    result = api.run_calculation(
        "mechanical/P-809", {**warm, "latent_heat": "334 kJ/kg", "frozen_fraction": "25 percent"}
    )
    assert result["status"] == "error" and result["error"]["code"] == "invalid_value"


_TRACED = {
    "outside_diameter": "60.3 mm",
    "maintain_temperature": "5 degC",
    "insulation_thickness": "25 mm",
    "insulation_conductivity": "0.04 W/(m*K)",
    "ambient_temperature": "-20 degC",
    "emissivity": "0.9",
    "wind_speed": "5 m/s",
    "safety_factor": "1.2",
}


def test_p810_loss_equals_p802_and_passes_cover_the_design_power():
    out = _values(api.run_calculation("mechanical/P-810", {**_TRACED, "heater_output": "5 W/m"}))
    p802 = _values(
        api.run_calculation(
            "mechanical/P-802",
            {
                **{k: v for k, v in _TRACED.items() if k not in ("maintain_temperature", "safety_factor")},
                "pipe_temperature": "5 degC",
            },
        )
    )
    assert out["heat_loss_per_length"] == pytest.approx(p802["heat_loss_per_length"], rel=1e-12)
    assert out["tracer_passes"] == 3.0
    assert out["installed_power_per_length"] >= out["design_power_per_length"]


def test_p810_exact_multiple_does_not_add_a_pass():
    loss = _values(api.run_calculation("mechanical/P-810", _TRACED))["design_power_per_length"]
    out = _values(api.run_calculation("mechanical/P-810", {**_TRACED, "heater_output": f"{loss / 2} W/m"}))
    assert out["tracer_passes"] == 2.0


def test_p810_still_air_is_flagged():
    result = api.run_calculation("mechanical/P-810", {**_TRACED, "wind_speed": "0 m/s"})
    assert "still_air_assumed" in {w["code"] for w in result["warnings"]}


_INLET = {
    "set_pressure": "1000 kPa",
    "rated_mass_flow": "20000 kg/h",
    "density": "12 kg/m**3",
    "inside_diameter": "77.9 mm",
    "resistance_coefficient": "0.5",
}


def test_p913_maximum_k_sits_exactly_on_the_limit():
    out = _values(api.run_calculation("mechanical/P-913", _INLET))
    at = api.run_calculation(
        "mechanical/P-913", {**_INLET, "resistance_coefficient": str(out["maximum_resistance_coefficient"])}
    )
    assert _values(at)["loss_percent"] == pytest.approx(3.0, rel=1e-12)


def test_p913_loss_scales_with_the_fourth_power_of_diameter():
    base = _values(api.run_calculation("mechanical/P-913", _INLET))["inlet_pressure_loss"]
    double = _values(api.run_calculation("mechanical/P-913", {**_INLET, "inside_diameter": "155.8 mm"}))
    assert double["inlet_pressure_loss"] == pytest.approx(base / 16.0, rel=1e-12)


_DISCHARGE = {
    "mass_flow": "20000 kg/h",
    "relieving_temperature": "200 degC",
    "molar_mass": "28.96 g/mol",
    "heat_capacity_ratio": "1.4",
    "exit_diameter": "102.3 mm",
}


def test_p915_sonic_case_matches_the_api_520_si_formula():
    out = _values(api.run_calculation("mechanical/P-915", _DISCHARGE))
    w, t, k, m = 20000 / 3600, 473.15, 1.4, 28.96
    area_mm2 = math.pi / 4 * 102.3**2
    api_force = 129 * w * math.sqrt(k * t / ((k + 1) * m)) + 0.1 * area_mm2 * out["exit_pressure"] / 100.0
    assert out["reaction_force"] * 1e3 == pytest.approx(api_force, rel=5e-4)


def test_p915_force_is_continuous_where_the_exit_turns_subsonic():
    # find the diameter at which the sonic exit pressure equals atmospheric
    w, t0, k, rs = 20000 / 3600, 473.15, 1.4, 8.314462618 / 0.02896
    area = w * math.sqrt(rs * 2 * t0 / (k + 1) / k) / 101325.0
    d = math.sqrt(4 * area / math.pi) * 1e3
    below = _values(api.run_calculation("mechanical/P-915", {**_DISCHARGE, "exit_diameter": f"{d * 0.9999} mm"}))
    above = _values(api.run_calculation("mechanical/P-915", {**_DISCHARGE, "exit_diameter": f"{d * 1.0001} mm"}))
    assert below["exit_mach_number"] == 1.0 and above["exit_mach_number"] < 1.0
    assert above["reaction_force"] == pytest.approx(below["reaction_force"], rel=1e-3)
    assert above["exit_mach_number"] == pytest.approx(1.0, abs=1e-3)


def test_p239_given_rate_governs_when_highest():
    out = _values(
        api.run_calculation(
            "mechanical/P-239",
            {
                "actual_thickness": "6.8 mm",
                "required_thickness": "4.5 mm",
                "initial_thickness": "8.2 mm",
                "years_since_initial": "14 year",
                "corrosion_rate": "0.23 mm/year",
            },
        )
    )
    assert out["governing_rate"] == pytest.approx(0.23)
    assert out["remaining_life"] == pytest.approx(10.0, rel=1e-12)


def test_p239_no_metal_loss_returns_no_life():
    result = api.run_calculation(
        "mechanical/P-239",
        {
            "actual_thickness": "6.8 mm",
            "required_thickness": "4.5 mm",
            "previous_thickness": "6.7 mm",
            "years_since_previous": "4 year",
        },
    )
    codes = {w["code"] for w in result["warnings"]}
    assert {"thickness_increased", "no_measurable_corrosion"} <= codes
    assert "remaining_life" not in _values(result)


def test_p239_half_given_pair_is_rejected():
    result = api.run_calculation(
        "mechanical/P-239", {"actual_thickness": "6.8 mm", "required_thickness": "4.5 mm", "previous_thickness": "7 mm"}
    )
    assert result["status"] == "error" and result["error"]["code"] == "missing_input"


def test_p617_area_and_diameter_routes_agree():
    by_d = _values(api.run_calculation("mechanical/P-617", {"pressure": "1000 kPa", "mean_diameter": "330 mm"}))
    area = math.pi / 4 * 33.0**2
    by_a = _values(api.run_calculation("mechanical/P-617", {"pressure": "1000 kPa", "effective_area": f"{area} cm**2"}))
    assert by_d["pressure_thrust"] == pytest.approx(by_a["pressure_thrust"], rel=1e-12)


def test_p617_both_area_inputs_are_rejected():
    result = api.run_calculation(
        "mechanical/P-617", {"pressure": "1000 kPa", "mean_diameter": "330 mm", "effective_area": "855 cm**2"}
    )
    assert result["status"] == "error" and result["error"]["code"] == "invalid_value"


def test_p619_row_order_does_not_matter_and_feeds_p604():
    rows = [
        {"stress_range": "70 MPa", "cycles": "200000"},
        {"stress_range": "140 MPa", "cycles": "1000"},
        {"stress_range": "105 MPa", "cycles": "20000"},
    ]
    a = _values(api.run_calculation("mechanical/P-619", {"stress_cycles": rows}))
    b = _values(api.run_calculation("mechanical/P-619", {"stress_cycles": rows[::-1]}))
    assert a["equivalent_cycles"] == pytest.approx(b["equivalent_cycles"], rel=1e-12)
    p604 = _values(
        api.run_calculation(
            "mechanical/P-604",
            {
                "allowable_stress_cold": "138 MPa",
                "allowable_stress_hot": "130 MPa",
                "equivalent_cycles": str(a["equivalent_cycles"]),
            },
        )
    )
    assert p604["stress_range_factor"] == pytest.approx(a["stress_range_factor"], rel=1e-12)


def test_p619_small_cycles_count_for_little():
    one = _values(
        api.run_calculation("mechanical/P-619", {"stress_cycles": [{"stress_range": "140 MPa", "cycles": "1000"}]})
    )
    more = _values(
        api.run_calculation(
            "mechanical/P-619",
            {
                "stress_cycles": [
                    {"stress_range": "140 MPa", "cycles": "1000"},
                    {"stress_range": "14 MPa", "cycles": "1000000"},
                ]
            },
        )
    )
    assert more["equivalent_cycles"] == pytest.approx(one["equivalent_cycles"] + 10.0, rel=1e-9)


def test_p626_load_scales_with_speed_squared_and_diameter():
    base = {"design_wind_speed": "30 m/s", "outside_diameter": "300 mm", "force_coefficient": "0.7"}
    one = _values(api.run_calculation("mechanical/P-626", base))["wind_load_per_length"]
    fast = _values(api.run_calculation("mechanical/P-626", {**base, "design_wind_speed": "60 m/s"}))
    wide = _values(api.run_calculation("mechanical/P-626", {**base, "outside_diameter": "600 mm"}))
    assert fast["wind_load_per_length"] == pytest.approx(4.0 * one, rel=1e-12)
    assert wide["wind_load_per_length"] == pytest.approx(2.0 * one, rel=1e-12)


def test_p213_small_angle_approaches_straight_pipe_and_radius_warns():
    common = {
        "outside_diameter": "610 mm",
        "wall_thickness": "9.53 mm",
        "allowances": "1.5 mm",
        "allowable_stress": "138 MPa",
        "quality_factor": "1.0",
    }
    shallow = api.run_calculation("mechanical/P-213", {**common, "miter_type": "single", "miter_angle": "0.001 deg"})
    straight = 138.0 * 8.03 / 300.235
    assert _values(shallow)["maximum_allowable_pressure"] == pytest.approx(straight, rel=1e-3)
    tight = api.run_calculation(
        "mechanical/P-213",
        {**common, "miter_type": "multiple", "miter_angle": "22.5 deg", "effective_radius": "320 mm"},
    )
    assert "effective_radius_below_minimum" in {w["code"] for w in tight["warnings"]}
    assert _values(tight)["maximum_allowable_pressure"] == pytest.approx(_values(tight)["pressure_torus"])
    missing = api.run_calculation("mechanical/P-213", {**common, "miter_type": "multiple", "miter_angle": "15 deg"})
    assert missing["status"] == "error" and missing["error"]["code"] == "missing_input"


def test_p705_maximum_rate_gives_the_allowed_variability():
    base = {"hot_load": "9000 N", "vertical_movement": "32 mm", "movement_direction": "down"}
    k_max = _values(api.run_calculation("mechanical/P-705", {**base, "allowable_variability": "10 percent"}))[
        "maximum_spring_rate"
    ]
    out = _values(
        api.run_calculation(
            "mechanical/P-705", {**base, "allowable_variability": "10 percent", "spring_rate": f"{k_max} N/mm"}
        )
    )
    assert out["variability"] == pytest.approx(10.0, rel=1e-12)
    assert out["cold_load"] == pytest.approx(8100.0, rel=1e-12)


def test_p708_spacing_scales_with_force_and_safety_factor():
    base = {
        "pressure": "1000 kPa",
        "effective_area": "855 cm**2",
        "outside_diameter": "323.9 mm",
        "wall_thickness": "9.53 mm",
        "elastic_modulus": "200 GPa",
        "movement": "compression",
    }
    a = _values(api.run_calculation("mechanical/P-708", base))["maximum_guide_spacing"]
    b = _values(api.run_calculation("mechanical/P-708", {**base, "pressure": "4000 kPa"}))["maximum_guide_spacing"]
    c = _values(api.run_calculation("mechanical/P-708", {**base, "safety_factor": "1"}))["maximum_guide_spacing"]
    assert a / b == pytest.approx(2.0, rel=1e-12)
    assert c / a == pytest.approx(2.0, rel=1e-12)
    ext = {**base, "movement": "extension", "axial_spring_rate": "250 N/mm", "axial_movement": "40 mm"}
    assert _values(api.run_calculation("mechanical/P-708", ext))["axial_force"] == pytest.approx(75.5, rel=1e-12)


def test_p908_gas_matches_p901_scaled_by_discharge_coefficient():
    stream = {
        "mass_flow": "24270 kg/h",
        "relieving_pressure": "670 kPa",
        "temperature": "348 K",
        "molar_mass": "51 g/mol",
        "heat_capacity_ratio": "1.11",
        "compressibility_factor": "0.90",
    }
    for back in ("101.325 kPa", "532 kPa"):
        valve = _values(api.run_calculation("mechanical/P-901", {**stream, "back_pressure": back}))
        disk = _values(api.run_calculation("mechanical/P-908", {**stream, "service": "gas", "back_pressure": back}))
        assert disk["required_area"] == pytest.approx(valve["required_area"] * 0.975 / 0.62, rel=1e-12)
    liquid = api.run_calculation("mechanical/P-908", {"service": "liquid", "relieving_pressure": "670 kPa"})
    assert liquid["status"] == "error" and liquid["error"]["code"] == "missing_input"


def test_p910_load_scales_with_area_and_falls_as_gas_heats():
    base = {
        "exposed_area": "50 m**2",
        "relieving_pressure": "1201.325 kPa",
        "normal_pressure": "801.325 kPa",
        "normal_temperature": "25 degC",
        "molar_mass": "28.01 g/mol",
    }
    one = _values(api.run_calculation("mechanical/P-910", base))["relief_load"]
    two = _values(api.run_calculation("mechanical/P-910", {**base, "exposed_area": "100 m**2"}))["relief_load"]
    hot = _values(api.run_calculation("mechanical/P-910", {**base, "normal_temperature": "80 degC"}))["relief_load"]
    assert two == pytest.approx(2.0 * one, rel=1e-12)
    assert hot < one


def test_p914_agrees_with_p405_run_forwards():
    back = _values(
        api.run_calculation(
            "mechanical/P-914",
            {
                "mass_flow": "20000 kg/h",
                "inside_diameter": "154.1 mm",
                "length": "30 m",
                "friction_factor": "0.015",
                "fittings_k": "1.5",
                "outlet_pressure": "101.325 kPa",
                "temperature": "80 degC",
                "molar_mass": "28.96 g/mol",
                "heat_capacity_ratio": "1.4",
            },
        )
    )
    p1, p2 = back["valve_outlet_pressure"] * 1e3, back["exit_pressure"] * 1e3
    flux = 20000.0 / 3600.0 / (math.pi / 4 * 0.1541**2)
    a = 8.314462618 * 353.15 / 0.02896
    assert p1**2 - p2**2 == pytest.approx(flux**2 * a * (0.015 * 30 / 0.1541 + 1.5 + 2 * math.log(p1 / p2)), rel=1e-9)
    assert back["built_up_back_pressure"] == pytest.approx((p1 - 101325.0) / 1e3, rel=1e-12)


def test_p214_design_thickness_matches_p201_and_weaker_pad_counts_less():
    base = {
        "design_pressure": "6 MPa",
        "header_outside_diameter": "323.9 mm",
        "header_thickness": "9.53 mm",
        "branch_outside_diameter": "168.3 mm",
        "branch_thickness": "7.11 mm",
        "allowable_stress": "138 MPa",
        "header_quality_factor": "1.0",
        "branch_quality_factor": "1.0",
        "allowances": "1.5 mm",
        "pad_thickness": "9.53 mm",
        "pad_outside_diameter": "300 mm",
    }
    out = _values(api.run_calculation("mechanical/P-214", base))
    p201 = _values(
        api.run_calculation(
            "mechanical/P-201",
            {
                "design_pressure": "6 MPa",
                "outside_diameter": "323.9 mm",
                "allowable_stress": "138 MPa",
                "quality_factor": "1.0",
                "allowances": "1.5 mm",
            },
        )
    )
    assert out["header_design_thickness"] == pytest.approx(p201["pressure_design_thickness"], rel=1e-12)
    weak = _values(api.run_calculation("mechanical/P-214", {**base, "pad_allowable_stress": "69 MPa"}))
    assert weak["pad_weld_area"] == pytest.approx(out["pad_weld_area"] / 2.0, rel=1e-12)
    wide = api.run_calculation("mechanical/P-214", {**base, "pad_outside_diameter": "400 mm"})
    assert "pad_wider_than_zone" in {w["code"] for w in wide["warnings"]}
    assert _values(wide)["pad_weld_area"] == pytest.approx((2 * out["zone_half_width"] - 168.3) * 9.53, rel=1e-12)


def test_p609_index_floor_and_overstress_warning():
    base = {
        "pressure": "4 MPa",
        "outside_diameter": "273.1 mm",
        "nominal_thickness": "9.27 mm",
        "allowable_stress_hot": "120 MPa",
        "sustained_moment": "8000 N*m",
    }
    straight = _values(api.run_calculation("mechanical/P-609", base))
    low_sif = _values(api.run_calculation("mechanical/P-609", {**base, "stress_intensification_factor": "1.2"}))
    assert straight["sustained_stress"] == pytest.approx(low_sif["sustained_stress"], rel=1e-12)
    heavy = api.run_calculation("mechanical/P-609", {**base, "sustained_moment": "60000 N*m"})
    assert "sustained_exceeds_allowable" in {w["code"] for w in heavy["warnings"]}


def test_p610_restrained_matches_p602_thermal_stress_and_overrides_limit():
    base = {
        "pressure": "0 MPa",
        "outside_diameter": "610 mm",
        "wall_thickness": "12.7 mm",
        "restraint": "restrained",
        "specified_minimum_yield": "448 MPa",
        "hoop_design_factor": "0.72",
        "elastic_modulus": "207 GPa",
        "mean_expansion_coefficient": "11.7e-6 1/K",
        "operating_temperature": "60 degC",
        "installation_temperature": "10 degC",
    }
    out = _values(api.run_calculation("mechanical/P-610", base))
    assert out["longitudinal_stress"] == pytest.approx(-207e3 * 11.7e-6 * 50, rel=1e-12)
    half = _values(api.run_calculation("mechanical/P-610", {**base, "longitudinal_limit_factor": "0.45"}))
    assert half["longitudinal_ratio"] == pytest.approx(2.0 * out["longitudinal_ratio"], rel=1e-12)


def test_p125_round_trips_between_forms():
    first = _values(
        api.run_calculation("mechanical/P-125", {"dynamic_viscosity": "46 mPa*s", "specific_gravity": "0.88"})
    )
    back = _values(
        api.run_calculation(
            "mechanical/P-125",
            {
                "saybolt_universal_seconds": f"{first['saybolt_universal_seconds']} s",
                "api_gravity": str(first["api_gravity"]),
            },
        )
    )
    assert back["dynamic_viscosity"] == pytest.approx(46.0, rel=1e-9)
    assert back["specific_gravity"] == pytest.approx(0.88, rel=1e-12)
    short = api.run_calculation("mechanical/P-125", {"saybolt_universal_seconds": "20 s", "density": "850 kg/m**3"})
    assert short["status"] == "error" and short["error"]["code"] == "out_of_scope"
    none = api.run_calculation("mechanical/P-125", {"kinematic_viscosity": "32 mm**2/s"})
    assert none["status"] == "error" and none["error"]["code"] == "missing_input"


def test_p222_scales_with_gasket_diameter():
    base = {"design_pressure": "0 MPa", "bending_moment": "20000 N*m", "axial_force": "50000 N"}
    a = _values(api.run_calculation("mechanical/P-222", {**base, "gasket_diameter": "220 mm"}))
    b = _values(api.run_calculation("mechanical/P-222", {**base, "gasket_diameter": "440 mm"}))
    assert a["moment_pressure"] / b["moment_pressure"] == pytest.approx(8.0, rel=1e-12)
    assert a["force_pressure"] / b["force_pressure"] == pytest.approx(4.0, rel=1e-12)


def test_p236_short_defect_approaches_flow_stress_and_warnings():
    base = {
        "outside_diameter": "610 mm",
        "wall_thickness": "9.53 mm",
        "defect_depth": "3.8 mm",
        "specified_minimum_yield": "359 MPa",
    }
    for method, flow in (("original", 1.1 * 359.0), ("modified", 359.0 + 69.0)):
        tiny = _values(api.run_calculation("mechanical/P-236", {**base, "defect_length": "0.01 mm", "method": method}))
        assert tiny["failure_stress"] == pytest.approx(flow, rel=1e-6)
    over = api.run_calculation(
        "mechanical/P-236", {**base, "defect_length": "200 mm", "method": "original", "operating_pressure": "9 MPa"}
    )
    assert "operating_pressure_above_safe_pressure" in {w["code"] for w in over["warnings"]}
    shallow = api.run_calculation(
        "mechanical/P-236", {**base, "defect_depth": "0.5 mm", "defect_length": "200 mm", "method": "modified"}
    )
    assert "shallow_defect" in {w["code"] for w in shallow["warnings"]}


def test_p123_saturation_is_consistent_between_pressure_and_temperature():
    by_p = _values(api.run_calculation("mechanical/P-123", {"pressure": "1000 kPa"}))
    by_t = _values(api.run_calculation("mechanical/P-123", {"temperature": f"{by_p['saturation_temperature']} degC"}))
    assert by_t["saturation_pressure"] == pytest.approx(1000.0, rel=1e-7)
    assert by_t["evaporation_enthalpy"] == pytest.approx(by_p["evaporation_enthalpy"], rel=1e-7)
    # the vapour pressure agrees with P-122, which uses the same region 4 equation
    p122 = _values(api.run_calculation("mechanical/P-122", {"temperature": "100 degC"}))
    p123 = _values(api.run_calculation("mechanical/P-123", {"temperature": "100 degC"}))
    assert p123["saturation_pressure"] == pytest.approx(p122["vapour_pressure"], rel=1e-12)


def test_p123_phase_selection_and_limits():
    liquid = _values(api.run_calculation("mechanical/P-123", {"pressure": "1000 kPa", "temperature": "100 degC"}))
    assert liquid["phase_is_vapour"] == 0.0 and liquid["superheat"] < 0.0
    assert liquid["enthalpy"] == pytest.approx(419.774152, rel=1e-7)
    steam = _values(api.run_calculation("mechanical/P-123", {"pressure": "1000 kPa", "temperature": "200 degC"}))
    assert steam["phase_is_vapour"] == 1.0 and steam["superheat"] > 0.0
    for bad in (
        {"pressure": "20000 kPa"},
        {"temperature": "360 degC"},
        {"pressure": "1000 kPa", "temperature": "900 degC"},
    ):
        result = api.run_calculation("mechanical/P-123", bad)
        assert result["status"] == "error" and result["error"]["code"] == "out_of_scope"
    both = api.run_calculation(
        "mechanical/P-123", {"pressure": "1000 kPa", "temperature": "200 degC", "quality": "0.5"}
    )
    assert both["status"] == "error" and both["error"]["code"] == "invalid_value"


def test_p415_matches_p123_enthalpies():
    flash = _values(
        api.run_calculation("mechanical/P-415", {"upstream_pressure": "1101.325 kPa", "flash_pressure": "151.325 kPa"})
    )
    up = _values(api.run_calculation("mechanical/P-123", {"pressure": "1101.325 kPa"}))
    down = _values(api.run_calculation("mechanical/P-123", {"pressure": "151.325 kPa"}))
    x = (up["liquid_enthalpy"] - down["liquid_enthalpy"]) / down["evaporation_enthalpy"]
    assert flash["flash_fraction"] == pytest.approx(100.0 * x, rel=1e-12)


def test_p414_friction_override_and_large_drop_warning():
    base = {
        "mass_flow": "5000 kg/h",
        "pressure": "1101.325 kPa",
        "inside_diameter": "102.3 mm",
        "length": "100 m",
        "roughness": "0.046 mm",
        "fittings_k": "0",
    }
    rough = _values(api.run_calculation("mechanical/P-414", base))
    doubled = _values(
        api.run_calculation("mechanical/P-414", {**base, "friction_factor": str(2 * rough["friction_factor_used"])})
    )
    assert doubled["pressure_drop"] == pytest.approx(2.0 * rough["pressure_drop"], rel=1e-12)
    long = api.run_calculation("mechanical/P-414", {**base, "length": "400 m"})
    assert "large_pressure_drop" in {w["code"] for w in long["warnings"]}
    steam = _values(api.run_calculation("mechanical/P-123", {"pressure": "1101.325 kPa"}))
    assert rough["density"] == pytest.approx(1.0 / steam["vapour_specific_volume"], rel=1e-12)


def test_p402_tends_to_ideal_gas_and_matches_gravity_route():
    low = _values(
        api.run_calculation(
            "mechanical/P-402",
            {
                "pressure": "1 kPa",
                "temperature": "20 degC",
                "pseudo_critical_pressure": "4599.2 kPa",
                "pseudo_critical_temperature": "190.564 K",
            },
        )
    )
    assert low["compressibility_factor"] == pytest.approx(1.0, abs=1e-4)
    by_gravity = _values(
        api.run_calculation(
            "mechanical/P-402", {"pressure": "8000 kPa", "temperature": "40 degC", "specific_gravity": "0.7"}
        )
    )
    direct = _values(
        api.run_calculation(
            "mechanical/P-402",
            {
                "pressure": "8000 kPa",
                "temperature": "40 degC",
                "pseudo_critical_pressure": f"{by_gravity['pseudo_critical_pressure_used']!r} kPa",
                "pseudo_critical_temperature": f"{by_gravity['pseudo_critical_temperature_used']!r} K",
            },
        )
    )
    assert direct["compressibility_factor"] == pytest.approx(by_gravity["compressibility_factor"], rel=1e-12)
    both = api.run_calculation(
        "mechanical/P-402",
        {
            "pressure": "8000 kPa",
            "temperature": "40 degC",
            "specific_gravity": "0.7",
            "pseudo_critical_pressure": "4600 kPa",
        },
    )
    assert both["error"]["code"] == "invalid_value"


def test_p402_dak_satisfies_its_own_equation():
    from calcbasis_mechanical.piping.p402_gas_compressibility_factor import DAK, dak_z

    a1, a2, a3, a4, a5, a6, a7, a8, a9, a10, a11 = DAK
    for t_pr in (1.0, 1.05, 1.3, 2.0, 3.0):
        for p_pr in (0.2, 1.0, 3.0, 10.0, 30.0):
            z = dak_z(p_pr, t_pr)
            rho = 0.27 * p_pr / (z * t_pr)
            rhs = (
                1.0
                + (a1 + a2 / t_pr + a3 / t_pr**3 + a4 / t_pr**4 + a5 / t_pr**5) * rho
                + (a6 + a7 / t_pr + a8 / t_pr**2) * rho**2
                - a9 * (a7 / t_pr + a8 / t_pr**2) * rho**5
                + a10 * (1.0 + a11 * rho**2) * rho**2 / t_pr**3 * math.exp(-a11 * rho**2)
            )
            assert z == pytest.approx(rhs, rel=1e-9)


def test_p403_sutherland_reference_point_and_kinematic():
    base = {
        "method": "sutherland",
        "reference_viscosity": "0.017894 mPa*s",
        "reference_temperature": "15 degC",
        "sutherland_constant": "110.4 K",
    }
    at_ref = _values(
        api.run_calculation("mechanical/P-403", {**base, "temperature": "15 degC", "density": "1.225 kg/m**3"})
    )
    assert at_ref["dynamic_viscosity"] == pytest.approx(0.017894, rel=1e-12)
    assert at_ref["kinematic_viscosity"] == pytest.approx(14.607, rel=1e-4)
    hot = api.run_calculation("mechanical/P-403", {**base, "temperature": "700 degC"})
    assert "far_from_reference" in {w["code"] for w in hot["warnings"]}
    missing = api.run_calculation("mechanical/P-403", {"method": "lee_gonzalez_eakin", "temperature": "60 degC"})
    assert missing["error"]["code"] == "missing_input"


def test_p407_agrees_with_fanno_and_flow_stops_rising_when_choked():
    base = {
        "inlet_pressure": "1000 kPa",
        "resistance_coefficient": "10",
        "inside_diameter": "52.5 mm",
        "temperature": "20 degC",
        "molar_mass": "28.9647 g/mol",
        "heat_capacity_ratio": "1.4",
    }
    flows = [
        _values(api.run_calculation("mechanical/P-407", {**base, "outlet_pressure": f"{p} kPa"}))["mass_flow"]
        for p in (900, 700, 500, 300, 214.6, 100, 0)
    ]
    assert all(b >= a for a, b in zip(flows, flows[1:], strict=False))
    assert flows[-1] == pytest.approx(flows[-2], rel=1e-12)
    assert flows[-3] == pytest.approx(flows[-1], rel=1e-3)
    # the same line in P-406 with a fixed resistance: K as fittings, a negligible length of smooth pipe
    fanno = _values(
        api.run_calculation(
            "mechanical/P-406",
            {
                "inside_diameter": "52.5 mm",
                "length": "0.000001 m",
                "roughness": "0 mm",
                "fittings_k": "10",
                "inlet_pressure": "1000 kPa",
                "outlet_pressure": "700 kPa",
                "temperature": "20 degC",
                "molar_mass": "28.9647 g/mol",
                "heat_capacity_ratio": "1.4",
                "dynamic_viscosity": "0.0182 mPa*s",
            },
        )
    )
    assert flows[1] == pytest.approx(fanno["mass_flow"], rel=1e-6)


def test_p312_tabulated_points_and_p128_consistency():
    from calcbasis_mechanical.piping import p312_bend_resistance as p312

    for ratio, multiple in zip(p312.RADIUS_RATIOS, p312.BEND_MULTIPLES, strict=True):
        assert p312.bend_multiple(ratio, 90.0) == pytest.approx(multiple, rel=1e-12)
    for angle, multiple in zip(p312.MITRE_ANGLES, p312.MITRE_MULTIPLES, strict=True):
        assert p312.mitre_multiple(angle) == pytest.approx(multiple, rel=1e-12)
    # a coil turn of 360° is the 90° bend plus three increments
    one = p312.bend_multiple(4.0, 90.0)
    assert p312.bend_multiple(4.0, 360.0) == pytest.approx(one + 3.0 * (0.25 * math.pi * 4.0 + 0.5 * one), rel=1e-12)
    bad = api.run_calculation(
        "mechanical/P-312",
        {"inside_diameter": "100 mm", "bend_type": "mitre", "angle": "45 degree", "radius_ratio": "3"},
    )
    assert bad["error"]["code"] == "invalid_value"
    missing = api.run_calculation(
        "mechanical/P-312", {"inside_diameter": "100 mm", "bend_type": "smooth_bend", "angle": "90 degree"}
    )
    assert missing["error"]["code"] == "missing_input"


def test_p313_limits_and_scaling():
    from calcbasis_mechanical.piping import p313_tee_resistance as p313

    # converging equal tee: nearly all flow from the branch
    k_branch, k_run = p313.converging(0.999999, 1.0, 90.0)
    assert k_branch == pytest.approx(0.55 * 2.0, rel=1e-5)
    assert k_run == pytest.approx(0.55, rel=1e-5)
    # diverging: no branch flow, no run loss
    assert p313.diverging(1e-9, 1.0, 90.0)[1] == pytest.approx(0.0, abs=1e-15)
    base = {
        "flow_pattern": "diverging",
        "run_diameter": "100 mm",
        "branch_diameter": "80 mm",
        "run_flow": "50 m**3/h",
        "branch_flow": "30 m**3/h",
        "density": "1000 kg/m**3",
    }
    one = _values(api.run_calculation("mechanical/P-313", base))
    two = _values(
        api.run_calculation("mechanical/P-313", {**base, "run_flow": "100 m**3/h", "branch_flow": "60 m**3/h"})
    )
    assert two["branch_loss_coefficient"] == pytest.approx(one["branch_loss_coefficient"], rel=1e-12)
    assert two["branch_pressure_loss"] == pytest.approx(4.0 * one["branch_pressure_loss"], rel=1e-12)
    # beta² = 0.64 ≤ 2/3 at 90°: G = 1, H = 1
    q = 30.0 / 80.0
    assert one["branch_loss_coefficient"] == pytest.approx(1.0 + (q / 0.64) ** 2, rel=1e-12)


def test_p206_thick_wall_branch_is_continuous_enough_and_never_thinner():
    from calcbasis_mechanical.piping.p206_en13480_wall_thickness import required_thickness

    for p in (1.0, 20.0, 60.0, 75.0, 85.0, 120.0):
        e, ratio, thick = required_thickness(p, 60.3, 150.0)
        thin = p * 60.3 / (300.0 + p)
        assert e >= thin - 1e-12
        assert thick == (60.3 / (60.3 - 2.0 * thin) > 1.7)
        assert ratio == pytest.approx(60.3 / (60.3 - 2.0 * e), rel=1e-12)


def test_p207_matches_p201():
    gb = _values(
        api.run_calculation(
            "mechanical/P-207",
            {
                "design_pressure": "6.3 MPa",
                "outside_diameter": "273 mm",
                "allowable_stress": "125 MPa",
                "weld_joint_factor": "0.85",
                "allowances": "2 mm",
                "negative_tolerance": "0.125",
            },
        )
    )
    asme = _values(
        api.run_calculation(
            "mechanical/P-201",
            {
                "design_pressure": "6.3 MPa",
                "outside_diameter": "273 mm",
                "allowable_stress": "125 MPa",
                "quality_factor": "0.85",
                "allowances": "2 mm",
            },
        )
    )
    assert gb["calculated_thickness"] == pytest.approx(asme["pressure_design_thickness"], rel=1e-12)
    assert gb["minimum_nominal_thickness"] == pytest.approx(asme["minimum_nominal_thickness"], rel=1e-12)


def test_p233_bases_and_mixed_inputs():
    mixed = api.run_calculation(
        "mechanical/P-233",
        {
            "strength_basis": "mrs",
            "sdr": "11",
            "minimum_required_strength": "10 MPa",
            "design_coefficient": "1.25",
            "design_factor": "0.5",
        },
    )
    assert mixed["error"]["code"] == "invalid_value"
    a = _values(
        api.run_calculation(
            "mechanical/P-233",
            {"strength_basis": "mrs", "sdr": "21", "minimum_required_strength": "8 MPa", "design_coefficient": "1.6"},
        )
    )
    b = _values(
        api.run_calculation(
            "mechanical/P-233",
            {"strength_basis": "hdb", "sdr": "21", "hydrostatic_design_basis": "10 MPa", "design_factor": "0.5"},
        )
    )
    assert a["pressure_rating"] == pytest.approx(b["pressure_rating"], rel=1e-12)
    assert a["pressure_rating"] == pytest.approx(0.5, rel=1e-12)


def test_p108_rules_and_swapped_inputs():
    a30 = _values(
        api.run_calculation(
            "mechanical/P-108",
            {"material_class": "austenitic_a30_to_35", "proof_strength": "200 MPa", "tensile_strength": "500 MPa"},
        )
    )
    assert a30["design_stress"] == pytest.approx(200.0 / 1.5, rel=1e-12)
    low = _values(
        api.run_calculation(
            "mechanical/P-108",
            {
                "material_class": "austenitic_a35_or_more",
                "proof_strength": "200 MPa",
                "tensile_strength_at_temperature": "390 MPa",
            },
        )
    )
    # min(200/1.2, 390/3) = 130 < 200/1.5: the alternative does not govern
    assert low["design_stress"] == pytest.approx(200.0 / 1.5, rel=1e-12)
    swapped = api.run_calculation(
        "mechanical/P-108",
        {"material_class": "non_austenitic", "proof_strength": "500 MPa", "tensile_strength": "300 MPa"},
    )
    assert swapped["error"]["code"] == "invalid_value"


def test_p124_every_gas_and_consistency_with_p401_p404():
    from calcbasis_mechanical.piping.p124_gas_properties import GASES

    for gas, (molar, k, mu0, t0, _s) in GASES.items():
        out = _values(
            api.run_calculation(
                "mechanical/P-124", {"gas": gas, "pressure": "250 kPa", "temperature": f"{t0 - 273.15} degC"}
            )
        )
        assert out["dynamic_viscosity"] == pytest.approx(mu0 * 1e3, rel=1e-9)
        rho = _values(
            api.run_calculation(
                "mechanical/P-401",
                {"pressure": "250 kPa", "temperature": f"{t0 - 273.15} degC", "molar_mass": f"{molar} g/mol"},
            )
        )["density"]
        assert out["density"] == pytest.approx(rho, rel=1e-12)
        sound = _values(
            api.run_calculation(
                "mechanical/P-404",
                {"temperature": f"{t0 - 273.15} degC", "molar_mass": f"{molar} g/mol", "heat_capacity_ratio": str(k)},
            )
        )["speed_of_sound"]
        assert out["speed_of_sound"] == pytest.approx(sound, rel=1e-12)


def test_p229_factor_rules():
    b311 = _values(api.run_calculation("mechanical/P-229", {"code": "asme_b31_1", "design_pressure": "8 MPa"}))
    assert b311["test_pressure"] == pytest.approx(12.0, rel=1e-12)
    bad = api.run_calculation(
        "mechanical/P-229", {"code": "asme_b31_1", "design_pressure": "8 MPa", "test_factor": "1.3"}
    )
    assert bad["error"]["code"] == "invalid_value"
    own = _values(
        api.run_calculation(
            "mechanical/P-229", {"code": "own_factor", "design_pressure": "8 MPa", "test_factor": "1.1"}
        )
    )
    assert own["test_pressure"] == pytest.approx(8.8, rel=1e-12)
    half = api.run_calculation(
        "mechanical/P-229", {"code": "asme_b31_4", "design_pressure": "8 MPa", "outside_diameter": "219 mm"}
    )
    assert half["error"]["code"] == "missing_input"


def test_p112_tables_are_consistent():
    from calcbasis_mechanical.piping import p112_line_pipe_grades as m

    for grade, (iso, smys, smts) in m.PSL1.items():
        assert iso == f"L{smys:.0f}"
        assert smys < smts
        if grade in m.PSL2:
            assert m.PSL2[grade][1] == smys and m.PSL2[grade][3] == smts
    previous = 0.0
    for iso, smys, ymax, smts, tmax, ratio in m.PSL2.values():
        assert iso == f"L{smys:.0f}"
        assert previous < smys < ymax and smys < smts < tmax
        assert ratio is None or smys / smts <= ratio
        previous = smys
    assert set(m.PSL1) | set(m.PSL2) == set(m.GRADES)


def test_p225_area_basis_and_proportionality():
    base = {
        "bolt_diameter": "1.25 in",
        "thread_pitch": "0.125 in",
        "thread_form": "unified",
        "target_bolt_stress": "345 MPa",
        "nut_factor": "0.16",
    }
    root = _values(api.run_calculation("mechanical/P-225", base))
    stress = _values(api.run_calculation("mechanical/P-225", {**base, "area_basis": "tensile_stress"}))
    assert root["bolt_area"] == pytest.approx(0.929 * 645.16, rel=2e-3)  # 0.929 in² root area of 1-1/4 in 8UN
    assert stress["bolt_area"] == pytest.approx(1.0 * 645.16, rel=2e-3)  # 1.000 in² tensile stress area
    assert stress["target_torque"] / root["target_torque"] == pytest.approx(
        stress["bolt_area"] / root["bolt_area"], rel=1e-12
    )
    double = _values(api.run_calculation("mechanical/P-225", {**base, "nut_factor": "0.32"}))
    assert double["target_torque"] == pytest.approx(2.0 * root["target_torque"], rel=1e-12)
    assert double["bolt_load"] == pytest.approx(root["bolt_load"], rel=1e-12)
    bad = api.run_calculation("mechanical/P-225", {**base, "bolt_count": "7.5"})
    assert bad["error"]["code"] == "invalid_value"


def test_p906_matches_api_form_and_is_continuous():
    gas = {
        "medium": "gas",
        "mass_flow": "10000 kg/h",
        "relieving_pressure": "1201.3 kPa",
        "derated_discharge_coefficient": "0.8",
        "heat_capacity_ratio": "1.3",
        "molar_mass": "44.01 g/mol",
        "temperature": "80 degC",
        "compressibility_factor": "0.95",
    }
    iso = _values(api.run_calculation("mechanical/P-906", gas))
    api520 = _values(
        api.run_calculation(
            "mechanical/P-901",
            {
                "mass_flow": "10000 kg/h",
                "relieving_pressure": "1201.3 kPa",
                "discharge_coefficient": "0.8",
                "heat_capacity_ratio": "1.3",
                "molar_mass": "44.01 g/mol",
                "temperature": "80 degC",
                "compressibility_factor": "0.95",
            },
        )
    )
    assert iso["required_area"] == pytest.approx(api520["required_area"], rel=1e-9)
    # same state given as a specific volume
    v = 0.95 * 8.314462618 * 353.15 / (44.01e-3 * 1201.3e3)
    vapour = {k: gas[k] for k in ("mass_flow", "relieving_pressure", "derated_discharge_coefficient")}
    vapour.update(medium="vapour_by_specific_volume", heat_capacity_ratio="1.3", specific_volume=f"{v!r} m**3/kg")
    assert _values(api.run_calculation("mechanical/P-906", vapour))["required_area"] == pytest.approx(
        iso["required_area"], rel=1e-6
    )
    # K_b tends to 1 at the critical ratio and the area grows steadily beyond it
    critical = (2.0 / 2.3) ** (1.3 / 0.3)
    previous = iso["required_area"]
    for ratio in (critical * 1.0001, 0.7, 0.9, 0.99):
        out = _values(api.run_calculation("mechanical/P-906", {**gas, "back_pressure": f"{1201.3 * ratio!r} kPa"}))
        assert out["required_area"] >= previous * (1.0 - 1e-9)
        previous = out["required_area"]
    near = _values(
        api.run_calculation("mechanical/P-906", {**gas, "back_pressure": f"{1201.3 * critical * 1.0001!r} kPa"})
    )
    assert near["subcritical_factor"] == pytest.approx(1.0, abs=1e-6)
    extra = api.run_calculation("mechanical/P-906", {**gas, "density": "900 kg/m**3"})
    assert extra["error"]["code"] == "invalid_value"


def test_p127_tables_and_interpolation():
    from calcbasis_mechanical.piping import p127_insulation_conductivity as m

    for name, (_, use, points) in m.MATERIALS.items():
        temps = [t for t, _ in points]
        values = [k for _, k in points]
        assert temps == sorted(temps) and len(set(temps)) == len(temps), name
        assert values == sorted(values), name  # conductivity rises with temperature
        assert all(0.01 < k < 0.12 for k in values), name
        assert use[0] <= temps[0] + 1e-9 or name in ("calcium_silicate", "expanded_perlite")
        assert temps[-1] <= use[1] + 1e-9
        for t, k in points:
            assert m.conductivity(name, t) == pytest.approx(k, rel=1e-12)
        mid = 0.5 * (temps[0] + temps[1])
        assert m.conductivity(name, mid) == pytest.approx(0.5 * (values[0] + values[1]), rel=1e-12)
    both = api.run_calculation(
        "mechanical/P-127", {"material": "aerogel_pipe", "mean_temperature": "100 degC", "hot_temperature": "150 degC"}
    )
    assert both["error"]["code"] == "invalid_value"


def test_p328_ranges_and_diameters():
    from calcbasis_mechanical.piping import p328_recommended_velocity as m

    for name, (low, high) in m.SERVICES.items():
        assert high > 0 and (low is None or 0 < low < high), name
    out = _values(
        api.run_calculation(
            "mechanical/P-328", {"service": "cooling_water", "volume_flow": "250 m**3/h", "inside_diameter": "200 mm"}
        )
    )
    q = 250.0 / 3600.0
    assert out["diameter_min"] == pytest.approx(math.sqrt(4 * q / (math.pi * 2.5)) * 1e3, rel=1e-12)
    assert out["diameter_max"] == pytest.approx(math.sqrt(4 * q / (math.pi * 1.5)) * 1e3, rel=1e-12)
    assert out["velocity"] == pytest.approx(q / (math.pi / 4 * 0.2**2), rel=1e-12)
    assert out["diameter_min"] < 200.0 < out["diameter_max"]
    alone = api.run_calculation("mechanical/P-328", {"service": "cooling_water", "inside_diameter": "200 mm"})
    assert "velocity" not in _values(alone)


def test_p907_agrees_with_iso_and_api_forms():
    gas = {
        "mass_flow": "10000 kg/h",
        "relieving_pressure": "1201.3 kPa",
        "heat_capacity_ratio": "1.3",
        "molar_mass": "44.01 g/mol",
        "temperature": "80 degC",
        "compressibility_factor": "0.95",
    }
    for back in ("101.325 kPa", "900 kPa", "1150 kPa"):
        gb = _values(
            api.run_calculation(
                "mechanical/P-907", {**gas, "medium": "gas", "discharge_coefficient": "0.8", "back_pressure": back}
            )
        )
        iso = _values(
            api.run_calculation(
                "mechanical/P-906",
                {**gas, "medium": "gas", "derated_discharge_coefficient": "0.8", "back_pressure": back},
            )
        )
        assert gb["required_area"] == pytest.approx(iso["required_area"], rel=3e-3)
    liquid = {"mass_flow": "30000 kg/h", "relieving_pressure": "2000 kPa", "density": "850 kg/m**3"}
    gb = _values(
        api.run_calculation("mechanical/P-907", {**liquid, "medium": "liquid", "discharge_coefficient": "0.6"})
    )
    iso = _values(
        api.run_calculation("mechanical/P-906", {**liquid, "medium": "liquid", "derated_discharge_coefficient": "0.6"})
    )
    assert gb["required_area"] == pytest.approx(iso["required_area"], rel=3e-3)
    for pressure in ("1.2013 MPa", "15 MPa"):
        steam = {"mass_flow": "50000 kg/h", "relieving_pressure": pressure, "discharge_coefficient": "0.7"}
        gb = _values(api.run_calculation("mechanical/P-907", {**steam, "medium": "saturated_steam"}))
        api520 = _values(api.run_calculation("mechanical/P-902", steam))
        # GB/T 150.1-2024 prints 0.19 where API 520 has 1/5.25 = 0.1905
        assert gb["required_area"] == pytest.approx(api520["required_area"], rel=3e-3)
    # the steam factor is continuous at 10.34 MPa to within the rounding of the printed constants
    from calcbasis_mechanical.piping.p907_gb_safety_valve import steam_pressure_factor

    assert steam_pressure_factor(10.34) == 1.0
    assert steam_pressure_factor(10.3401) == pytest.approx(1.0, abs=7e-3)
    extra = api.run_calculation(
        "mechanical/P-907",
        {
            "medium": "saturated_steam",
            "mass_flow": "1 kg/h",
            "relieving_pressure": "1 MPa",
            "discharge_coefficient": "0.7",
            "density": "900 kg/m**3",
        },
    )
    assert extra["error"]["code"] == "invalid_value"


def test_p916_factors_and_fire_steps():
    from calcbasis_mechanical.piping import p916_tank_venting as m

    for band in m.LATITUDES:
        low, high, other = m.C_FACTOR[band]
        assert low < high == other
        assert m.c_factor(band, "hexane_like", 24.9) == low
        assert m.c_factor(band, "hexane_like", 25.0) == high
        assert m.c_factor(band, "higher_or_unknown", 0.0) == other
    assert m.Y_FACTOR["below_42"] > m.Y_FACTOR["42_to_58"] > m.Y_FACTOR["above_58"]
    # the heat input steps join within 1 % at 18.6, 93 and 260 m²
    for edge in (18.6, 93.0, 260.0):
        below = m.fire_heat_input(edge * (1 - 1e-9), 10.0)
        above = m.fire_heat_input(edge, 10.0)
        assert above == pytest.approx(below, rel=1e-2)
    assert m.fire_heat_input(260.0, 5.0) == pytest.approx(m.fire_heat_input(260.0, 10.0), rel=1e-3)
    # SI constants against the Btu/h and ft² forms of the 5th edition
    btu_h, ft2 = 0.29307107, 0.09290304
    for area in (10.0, 50.0, 150.0, 500.0):
        a_ft2 = area / ft2
        if a_ft2 < 200:
            english = 20000.0 * a_ft2
        elif a_ft2 < 1000:
            english = 199300.0 * a_ft2**0.566
        elif a_ft2 < 2800:
            english = 963400.0 * a_ft2**0.338
        else:
            english = 21000.0 * a_ft2**0.82
        assert m.fire_heat_input(area, 10.0) == pytest.approx(english * btu_h, rel=2e-3)
    base = {
        "tank_volume": "500 m**3",
        "latitude_band": "above_58",
        "vapour_pressure_class": "hexane_like",
        "storage_temperature": "10 degC",
    }
    bare = _values(api.run_calculation("mechanical/P-916", base))
    insulated = _values(api.run_calculation("mechanical/P-916", {**base, "insulation_factor": "0.25"}))
    assert insulated["inbreathing_thermal"] == pytest.approx(0.25 * bare["inbreathing_thermal"], rel=1e-12)
    assert bare["outbreathing_liquid"] == 0.0 and bare["inbreathing_liquid"] == 0.0
    stray = api.run_calculation("mechanical/P-916", {**base, "latent_heat": "300 kJ/kg"})
    assert stray["error"]["code"] == "invalid_value"


def test_p622_equivalent_diameter_and_linearity():
    from calcbasis_mechanical.piping.p622_nozzle_load_check import equivalent_diameter

    assert equivalent_diameter(8.0, 8.0) == 8.0
    assert equivalent_diameter(8.0001, 8.0) == pytest.approx(8.0, rel=1e-4)  # continuous at the knee
    assert equivalent_diameter(24.0, 8.0) == pytest.approx(40.0 / 3.0)
    assert equivalent_diameter(30.0, 9.0) == pytest.approx(16.0)
    base = {"nozzle_diameter": "10 in", "resultant_force": "4000 N", "resultant_moment": "2500 N*m"}
    nema = _values(api.run_calculation("mechanical/P-622", {**base, "standard": "nema_sm23"}))
    api617 = _values(api.run_calculation("mechanical/P-622", {**base, "standard": "api_617"}))
    assert nema["utilisation"] == pytest.approx(1.85 * api617["utilisation"], rel=1e-12)
    # at the allowable moment the utilisation is exactly 1
    at_limit = _values(
        api.run_calculation(
            "mechanical/P-622",
            {**base, "standard": "api_617", "resultant_moment": f"{api617['allowable_moment']!r} N*m"},
        )
    )
    assert at_limit["utilisation"] == pytest.approx(1.0, rel=1e-9)


def test_p103_p104_size_lists():
    from calcbasis_mechanical.piping import p101_steel_pipe_dimensions as asme
    from calcbasis_mechanical.piping import p103_en_pipe_dimensions as en
    from calcbasis_mechanical.piping import p104_gb_pipe_dimensions as gb

    assert list(en.WALLS) == sorted(set(en.WALLS))
    previous = 0.0
    for name, (od, thinnest, thickest) in en.SIZES.items():
        assert od > previous and thinnest < thickest < od / 2, name
        assert thinnest in en.WALLS and thickest in en.WALLS, name
        previous = od
    # the EN diameters are the ASME B36.10 diameters to within 0.3 mm where both exist, except DN 65 and DN 125
    for dn_name, nps in asme.DN_TO_NPS.items():
        if dn_name in en.NPS_DIFFERENCE:
            assert en.NPS_DIFFERENCE[dn_name] == pytest.approx(asme.SIZES[nps][1] * 25.4, abs=0.05), dn_name
            assert abs(en.SIZES[dn_name][0] - en.NPS_DIFFERENCE[dn_name]) > 1.0
        elif dn_name in en.SIZES:
            assert en.SIZES[dn_name][0] == pytest.approx(asme.SIZES[nps][1] * 25.4, abs=0.5), dn_name
    odd = api.run_calculation("mechanical/P-103", {"nominal_size": "DN65", "wall_thickness": "2.9 mm"})
    assert "differs_from_nps_pipe" in [w["code"] for w in odd["warnings"]]
    # the GB whole-millimetre diameters follow the EN ones to within 1.2 mm, with the same DN
    by_dn = {int(name[2:]): od for name, (od, _, _) in en.SIZES.items()}
    for text, dn in gb.SIZES.items():
        assert float(text) == pytest.approx(by_dn[dn], abs=1.2), text
    mass = _values(
        api.run_calculation("mechanical/P-104", {"outside_diameter_series": "325", "wall_thickness": "8 mm"})
    )
    assert mass["mass_per_length"] == pytest.approx(0.0246615 * (325 - 8) * 8, rel=1e-5)


def test_p325_newtonian_laminar_matches_hagen_poiseuille():
    out = _values(
        api.run_calculation(
            "mechanical/P-325",
            {
                "volumetric_flow": "1 m**3/h",
                "inside_diameter": "52.5 mm",
                "length": "100 m",
                "density": "900 kg/m**3",
                "consistency_index": "0.1 Pa*s",
                "flow_behaviour_index": "1",
            },
        )
    )
    d = 0.0525
    q = 1 / 3600
    assert out["pressure_drop"] == pytest.approx(128 * 0.1 * 100 * q / (math.pi * d**4) / 1e3, rel=1e-9)
    assert out["apparent_viscosity"] == pytest.approx(100.0, rel=1e-9)


def test_p325_transitional_flow_warns():
    result = api.run_calculation(
        "mechanical/P-325",
        {
            "volumetric_flow": "6 m**3/h",
            "inside_diameter": "52.5 mm",
            "length": "100 m",
            "density": "1000 kg/m**3",
            "consistency_index": "0.05 Pa*s",
            "flow_behaviour_index": "0.7",
        },
    )
    codes = {w["code"] for w in result["warnings"]}
    assert {"transitional_flow", "smooth_pipe_only"} <= codes
    out = _values(result)
    assert out["critical_reynolds_number"] < out["generalized_reynolds_number"] < 4000


def test_p331_time_is_additive_over_level_steps():
    base = {"tank_diameter": "3 m", "inside_diameter": "52.5 mm", "resistance_coefficient": "3.5", "outlet_drop": "1 m"}

    def time(h1, h2):
        return _values(
            api.run_calculation("mechanical/P-331", {**base, "initial_level": f"{h1} m", "final_level": f"{h2} m"})
        )["drain_time"]

    assert time(4, 2) + time(2, 0.5) == pytest.approx(time(4, 0.5), rel=1e-12)


def test_p807_break_even_radius_restores_bare_resistance():
    out = _values(
        api.run_calculation(
            "mechanical/P-807",
            {
                "insulation_conductivity": "0.04 W/(m*K)",
                "surface_coefficient": "8 W/(m**2*K)",
                "outside_diameter": "6 mm",
            },
        )
    )
    r0, k, h = 0.003, 0.04, 8.0
    r = r0 + out["break_even_thickness"] / 1e3
    assert math.log(r / r0) / k + 1 / (r * h) == pytest.approx(1 / (r0 * h), rel=1e-9)


def test_p344_rise_vanishes_at_full_efficiency():
    out = _values(
        api.run_calculation("mechanical/P-344", {"specific_heat": "4180 J/(kg*K)", "head": "100 m", "efficiency": "1"})
    )
    assert out["temperature_rise"] == pytest.approx(0.0, abs=1e-12)


def test_p345_head_scales_with_pump_constant():
    base = {"length": "8 m", "velocity": "0.5 m/s", "speed": "200 rpm", "liquid_factor": "1.5"}
    heads = {
        kind: _values(api.run_calculation("mechanical/P-345", {**base, "pump_type": kind}))["acceleration_head"]
        for kind in ("simplex_single_acting", "duplex_single_acting", "triplex", "septuplex")
    }
    assert heads["simplex_single_acting"] == pytest.approx(2 * heads["duplex_single_acting"], rel=1e-12)
    assert heads["triplex"] / heads["septuplex"] == pytest.approx(0.066 / 0.028, rel=1e-12)


def test_p506_velocity_at_establishment_time_matches_tanh():
    out = _values(
        api.run_calculation(
            "mechanical/P-506",
            {"length": "400 m", "driving_head": "12 m", "final_velocity": "1.8 m/s", "velocity_fraction": "0.95"},
        )
    )
    assert math.tanh(out["establishment_time"] / out["time_constant"]) == pytest.approx(0.95, rel=1e-12)


def test_p506_inertia_head_without_wave_speed_warns():
    result = api.run_calculation(
        "mechanical/P-506", {"length": "400 m", "velocity_change": "1 m/s", "change_time": "20 s"}
    )
    assert {w["code"] for w in result["warnings"]} == {"check_wave_time"}


def test_p420_average_pressure_matches_numerical_average():
    from calcbasis_mechanical.piping.p420_line_pack import average_pressure

    p1, p2, n = 9000.0, 3000.0, 20000
    numeric = sum(math.sqrt(p1**2 - (p1**2 - p2**2) * (i + 0.5) / n) for i in range(n)) / n
    assert average_pressure(p1, p2) == pytest.approx(numeric, rel=1e-7)


def test_p420_mass_agrees_with_p401_density():
    common = {"temperature": "15 degC", "compressibility_factor": "0.9", "molar_mass": "17.5 g/mol"}
    pack = _values(
        api.run_calculation(
            "mechanical/P-420",
            {
                **common,
                "inside_diameter": "500 mm",
                "length": "10 km",
                "inlet_pressure": "6000 kPa",
                "reference_conditions": "standard_15C_101.325kPa",
            },
        )
    )
    density = _values(api.run_calculation("mechanical/P-401", {**common, "pressure": "6000 kPa"}))["density"]
    assert pack["gas_mass"] == pytest.approx(density * pack["geometric_volume"], rel=1e-9)


def test_p616_full_cold_spring_leaves_one_third_hot():
    out = _values(
        api.run_calculation(
            "mechanical/P-616",
            {
                "reaction_range": "30 kN",
                "cold_spring_factor": "1",
                "modulus_installation": "200 GPa",
                "modulus_operating": "200 GPa",
                "hot_allowable_stress": "100 MPa",
                "displacement_stress_range": "150 MPa",
            },
        )
    )
    assert out["operating_reaction"] == pytest.approx(10.0, rel=1e-12)
    assert out["installation_reaction"] == pytest.approx(30.0, rel=1e-12)


def test_p629_critical_velocity_gives_unit_frequency_ratio():
    base = {"outside_diameter": "168.3 mm", "natural_frequency": "7.5 Hz", "strouhal_number": "0.22"}
    v_c = _values(api.run_calculation("mechanical/P-629", {**base, "velocity": "1 m/s"}))["critical_velocity"]
    out = _values(api.run_calculation("mechanical/P-629", {**base, "velocity": f"{v_c} m/s"}))
    assert out["frequency_ratio"] == pytest.approx(1.0, rel=1e-12)


def test_p326_laminar_factor_satisfies_published_implicit_form():
    out = _values(
        api.run_calculation(
            "mechanical/P-326",
            {
                "volumetric_flow": "150 m**3/h",
                "inside_diameter": "154.1 mm",
                "length": "500 m",
                "density": "1250 kg/m**3",
                "plastic_viscosity": "15 mPa*s",
                "yield_stress": "5 Pa",
            },
        )
    )
    re, he, f = out["reynolds_number"], out["hedstrom_number"], out["laminar_friction_factor"]
    assert f == pytest.approx(64 / re * (1 + he / (6 * re) - 64 / 3 * he**4 / (f**3 * re**7)), rel=1e-9)


def test_p326_pressure_drop_exceeds_start_up_pressure():
    for flow in ("0.01", "1", "50"):
        out = _values(
            api.run_calculation(
                "mechanical/P-326",
                {
                    "volumetric_flow": f"{flow} m**3/h",
                    "inside_diameter": "77.9 mm",
                    "length": "200 m",
                    "density": "1350 kg/m**3",
                    "plastic_viscosity": "25 mPa*s",
                    "yield_stress": "15 Pa",
                },
            )
        )
        assert out["pressure_drop"] > out["start_up_pressure"]


def test_p230_rate_matches_p232_for_warming():
    common = {
        "inside_diameter": "303.2 mm",
        "wall_thickness": "10.3 mm",
        "liquid_expansion_coefficient": "2.1e-4 1/K",
        "pipe_expansion_coefficient": "1.2e-5 1/K",
        "bulk_modulus": "2.2 GPa",
        "elastic_modulus": "200 GPa",
        "restraint": "hoop_only",
    }
    test = _values(api.run_calculation("mechanical/P-230", {**common, "temperature_change": "3 K"}))
    trapped = _values(api.run_calculation("mechanical/P-232", {**common, "temperature_rise": "3 K"}))
    assert test["pressure_change_per_kelvin"] == pytest.approx(trapped["pressure_rise_per_kelvin"], rel=1e-12)
    assert test["expected_pressure_change"] == pytest.approx(trapped["pressure_rise"] * 1e3, rel=1e-12)


def test_p419_subcritical_quadrature_matches_stepwise_integration():
    from calcbasis_mechanical.piping.p419_vessel_blowdown_time import flow_function

    inputs = {
        "vessel_volume": "2 m**3",
        "orifice_diameter": "10 mm",
        "discharge_coefficient": "0.62",
        "initial_pressure": "180 kPa",
        "final_pressure": "110 kPa",
        "temperature": "25 degC",
        "molar_mass": "28.96 g/mol",
        "heat_capacity_ratio": "1.4",
        "process": "isothermal",
    }
    out = _values(api.run_calculation("mechanical/P-419", inputs))
    c = math.sqrt(8.314462618 * 298.15 / 0.02896)
    rate = 0.62 * math.pi / 4 * 0.010**2 * c / 2.0
    p, t, dt = 180.0, 0.0, 0.001
    while p > 110.0:
        p -= rate * p * flow_function(1.4, 101.325 / p) * dt
        t += dt
    assert out["blowdown_time"] == pytest.approx(t, rel=1e-4)


def test_p419_isothermal_takes_longer_than_adiabatic():
    base = {
        "vessel_volume": "5 m**3",
        "orifice_diameter": "15 mm",
        "discharge_coefficient": "0.8",
        "initial_pressure": "3000 kPa",
        "final_pressure": "500 kPa",
        "temperature": "20 degC",
        "molar_mass": "28.01 g/mol",
        "heat_capacity_ratio": "1.4",
    }
    iso = _values(api.run_calculation("mechanical/P-419", {**base, "process": "isothermal"}))
    adi = _values(api.run_calculation("mechanical/P-419", {**base, "process": "adiabatic"}))
    assert iso["blowdown_time"] > adi["blowdown_time"]
    assert iso["final_temperature"] == pytest.approx(20.0)
    assert adi["final_temperature"] < 20.0


def test_p815_balance_agrees_with_p801_heat_loss():
    common = {"outside_diameter": "168.3 mm", "emissivity": "0.9", "ambient_temperature": "35 degC"}
    sun = _values(
        api.run_calculation(
            "mechanical/P-815", {**common, "solar_irradiance": "1000 W/m**2", "solar_absorptivity": "0.9"}
        )
    )
    bare = _values(
        api.run_calculation("mechanical/P-801", {**common, "surface_temperature": f"{sun['surface_temperature']} degC"})
    )
    assert bare["heat_loss_per_length"] == pytest.approx(sun["absorbed_heat_per_length"], rel=1e-9)


def test_p431_resultant_follows_bend_angle():
    base = {"liquid_density": "900 kg/m**3", "inside_diameter": "150 mm", "slug_velocity": "10 m/s"}
    r90 = _values(api.run_calculation("mechanical/P-431", base))
    r180 = _values(api.run_calculation("mechanical/P-431", {**base, "bend_angle": "180 deg"}))
    r60 = _values(api.run_calculation("mechanical/P-431", {**base, "bend_angle": "60 deg"}))
    assert r90["design_force"] == pytest.approx(math.sqrt(2.0) * r90["leg_force"])
    assert r180["design_force"] == pytest.approx(2.0 * r180["leg_force"])
    # A 60 degree turn gives a resultant equal to the momentum flow.
    assert r60["design_force"] == pytest.approx(r60["leg_force"])


def test_p709_single_support_carries_everything():
    base = {"weight_per_length": "500 N/m", "height": "20 m", "concentrated_weight": "2 kN"}
    one = _values(api.run_calculation("mechanical/P-709", base))
    four = _values(api.run_calculation("mechanical/P-709", {**base, "support_count": "4"}))
    assert one["load_per_support"] == pytest.approx(12.0)
    assert four["load_per_support"] == pytest.approx(3.0)
    assert four["total_weight"] == pytest.approx(one["total_weight"])


def test_p812_insulation_and_depth_reduce_heat_loss():
    base = {
        "outside_diameter": "273 mm",
        "pipe_temperature": "90 degC",
        "ground_surface_temperature": "8 degC",
        "burial_depth": "1 m",
        "soil_conductivity": "1.2 W/(m*K)",
    }
    bare = _values(api.run_calculation("mechanical/P-812", base))
    deep = _values(api.run_calculation("mechanical/P-812", {**base, "burial_depth": "2 m"}))
    film = _values(api.run_calculation("mechanical/P-812", {**base, "surface_coefficient": "15 W/(m**2*K)"}))
    ins = _values(
        api.run_calculation(
            "mechanical/P-812",
            {**base, "insulation_thickness": "60 mm", "insulation_conductivity": "0.035 W/(m*K)"},
        )
    )
    assert deep["heat_loss_per_length"] < bare["heat_loss_per_length"]
    assert film["heat_loss_per_length"] < bare["heat_loss_per_length"]
    assert ins["heat_loss_per_length"] < 0.3 * bare["heat_loss_per_length"]
    assert 8.0 < ins["outer_surface_temperature"] < 90.0
    # Deep-burial limit: arccosh(x) tends to ln(2x).
    far = _values(api.run_calculation("mechanical/P-812", {**base, "burial_depth": "15 m"}))
    approx = (90.0 - 8.0) * 2.0 * math.pi * 1.2 / math.log(4.0 * 15.0 / 0.273)
    assert far["heat_loss_per_length"] == pytest.approx(approx, rel=1e-3)


def test_p429_models_are_ordered_and_bounded():
    base = {"quality": "0.2", "liquid_density": "900 kg/m**3", "gas_density": "10 kg/m**3"}
    alpha = {
        m: _values(api.run_calculation("mechanical/P-429", {**base, "method": m}))
        for m in ("homogeneous", "zivi", "chisholm", "smith")
    }
    for m, r in alpha.items():
        assert 0.0 < r["void_fraction"] < 1.0
        assert r["void_fraction"] + r["liquid_holdup"] == pytest.approx(1.0)
        assert r["homogeneous_void_fraction"] == pytest.approx(alpha["homogeneous"]["void_fraction"])
        if m != "homogeneous":
            # Slip lowers the void fraction and raises the in-situ density.
            assert r["void_fraction"] < alpha["homogeneous"]["void_fraction"]
            assert r["mixture_density"] > r["homogeneous_density"]
    # Slip ratio recovered from the void fraction definition.
    z = alpha["zivi"]
    recovered = (0.2 / 0.8) * (900.0 / 10.0) * z["liquid_holdup"] / z["void_fraction"]
    assert recovered == pytest.approx(z["slip_ratio"], rel=1e-9)


def test_p707_components_combine_to_the_friction_force():
    r = _values(
        api.run_calculation(
            "mechanical/P-707",
            {
                "normal_load": "18 kN",
                "friction_coefficient": "0.35",
                "axial_movement": "42 mm",
                "lateral_movement": "-17 mm",
            },
        )
    )
    assert r["friction_force"] == pytest.approx(6.3)
    assert math.hypot(r["axial_friction_force"], r["lateral_friction_force"]) == pytest.approx(6.3)
    assert "support_moment" not in r


def test_p425_msh_approaches_single_phase_limits():
    base = {
        "correlation": "muller_steinhagen_heck",
        "inside_diameter": "100 mm",
        "length": "10 m",
        "roughness": "0.046 mm",
        "mass_flow": "5 kg/s",
        "liquid_density": "950 kg/m**3",
        "gas_density": "5 kg/m**3",
        "liquid_viscosity": "0.3 mPa*s",
        "gas_viscosity": "0.013 mPa*s",
    }
    low = _values(api.run_calculation("mechanical/P-425", {**base, "quality": "1e-9"}))
    high = _values(api.run_calculation("mechanical/P-425", {**base, "quality": "0.999999999"}))
    assert low["pressure_drop"] == pytest.approx(low["liquid_only_pressure_drop"], rel=1e-6)
    # The (1 − x)^(1/3) term dies out slowly: 1e-3 of about twice the gas drop is left at x = 1 − 1e-9.
    assert high["pressure_drop"] == pytest.approx(high["gas_only_pressure_drop"], rel=5e-3)
    mid = _values(api.run_calculation("mechanical/P-425", {**base, "quality": "0.3"}))
    assert low["pressure_drop"] < mid["pressure_drop"]


def test_p425_friedel_multiplier_tends_to_one_at_low_quality():
    r = _values(
        api.run_calculation(
            "mechanical/P-425",
            {
                "correlation": "friedel",
                "inside_diameter": "100 mm",
                "length": "10 m",
                "roughness": "0.046 mm",
                "mass_flow": "5 kg/s",
                "quality": "1e-9",
                "liquid_density": "950 kg/m**3",
                "gas_density": "5 kg/m**3",
                "liquid_viscosity": "0.3 mPa*s",
                "gas_viscosity": "0.013 mPa*s",
                "surface_tension": "60 mN/m",
            },
        )
    )
    assert r["multiplier"] == pytest.approx(1.0, abs=1e-4)


def test_p332_gentle_curvature_tends_to_straight_pipe():
    base = {
        "inside_diameter": "25 mm",
        "length": "20 m",
        "volumetric_flow": "3 m**3/h",
        "density": "1000 kg/m**3",
        "dynamic_viscosity": "1 mPa*s",
        "roughness": "0.0015 mm",
    }
    coil = _values(api.run_calculation("mechanical/P-332", {**base, "coil_diameter": "1e7 mm"}))
    straight = _values(api.run_calculation("mechanical/P-304", base))
    assert coil["pressure_drop"] == pytest.approx(straight["pressure_drop"], rel=2e-3)
    tight = _values(api.run_calculation("mechanical/P-332", {**base, "coil_diameter": "300 mm"}))
    assert tight["pressure_drop"] > coil["pressure_drop"]
    assert tight["dean_number"] == pytest.approx(tight["reynolds_number"] * math.sqrt(25.0 / 300.0))


def test_p318_flow_scales_with_root_of_differential():
    base = {
        "inside_diameter": "154 mm",
        "throat_diameter": "80 mm",
        "density": "1000 kg/m**3",
        "dynamic_viscosity": "1 mPa*s",
        "meter_type": "venturi_tube_as_cast",
    }
    one = _values(api.run_calculation("mechanical/P-318", {**base, "differential_pressure": "10 kPa"}))
    four = _values(api.run_calculation("mechanical/P-318", {**base, "differential_pressure": "40 kPa"}))
    assert four["mass_flow"] == pytest.approx(2.0 * one["mass_flow"], rel=1e-12)
    nozzle = _values(
        api.run_calculation(
            "mechanical/P-318", {**base, "meter_type": "isa_1932_nozzle", "differential_pressure": "10 kPa"}
        )
    )
    # A nozzle loses more of its differential than it recovers; a venturi tube recovers most of it.
    assert 0.0 < nozzle["permanent_pressure_loss"] < 10.0
    assert "permanent_pressure_loss" not in one


def test_p417_condensate_scales_with_temperature_rise_and_time():
    base = {
        "pipe_mass_per_length": "20 kg/m",
        "length": "50 m",
        "initial_temperature": "10 degC",
        "steam_temperature": "160 degC",
        "latent_heat": "2080 kJ/kg",
        "warm_up_time": "30 min",
        "heat_loss_per_length": "100 W/m",
    }
    a = _values(api.run_calculation("mechanical/P-417", base))
    b = _values(api.run_calculation("mechanical/P-417", {**base, "warm_up_time": "60 min"}))
    assert b["warm_up_condensate"] == pytest.approx(a["warm_up_condensate"])
    assert b["warm_up_condensate_rate"] == pytest.approx(a["warm_up_condensate_rate"] / 2)
    assert a["running_condensate_rate"] == pytest.approx(100 * 50 * 3.6 / 2080)
    # Energy check: condensate x latent heat equals the heat stored in the metal.
    assert a["warm_up_condensate"] * 2080 == pytest.approx(20 * 50 * 0.49 * 150)


def test_p334_flow_and_pressure_modes_are_inverse():
    k = "115 L/min/bar**0.5"
    q = _values(api.run_calculation("mechanical/P-334", {"k_factor": k, "pressure": "2.3 bar"}))["flow"]
    p = _values(api.run_calculation("mechanical/P-334", {"k_factor": k, "flow": f"{q} L/min"}))["pressure"]
    assert q == pytest.approx(115 * math.sqrt(2.3))
    assert p == pytest.approx(2.3)


def test_p334_density_needs_area():
    out = api.run_calculation("mechanical/P-334", {"k_factor": "80 L/min/bar**0.5", "design_density": "5 mm/min"})
    assert out["status"] == "error"
    assert out["error"]["code"] == "missing_input"


def test_p126_weld_reduction_groups():
    def w(group, temp):
        out = api.run_calculation(
            "mechanical/P-126",
            {
                "pipe_type": "seamless",
                "material": "ferritic_steel",
                "weld_material_group": group,
                "design_temperature": temp,
            },
        )
        return _values(out)["weld_strength_reduction"]

    assert w("carbon_steel", "500 degC") == 1.0
    assert w("cr_mo", "427 degC") == 1.0
    assert w("cr_mo", "538 degC") == pytest.approx(0.82)
    assert w("csef_normalized_tempered", "510 degC") == 1.0
    assert w("csef_subcritical_pwht", "538 degC") == pytest.approx(0.5)
    assert w("autogenous_austenitic_or_nickel", "800 degC") == 1.0
    # The austenitic row is the general straight line to within the table's rounding.
    for t in (538, 593, 649, 704, 760, 816):
        line = 1 - 0.5 * (t - 510) / (815 - 510)
        assert w("austenitic_stainless_or_nickel", f"{t} degC") == pytest.approx(line, abs=0.006)


@pytest.mark.parametrize("equation", ["spitzglass_low", "igt"])
def test_p410_flow_and_outlet_pressure_modes_are_inverse(equation):
    base = {
        "equation": equation,
        "inside_diameter": "80 mm",
        "length": "120 m",
        "inlet_pressure": "104 kPa",
        "reference_conditions": "normal_0C_101.325kPa",
        "specific_gravity": 0.62,
        "temperature": "10 degC",
        "dynamic_viscosity": "0.011 mPa*s",
    }
    q = _values(api.run_calculation("mechanical/P-410", {**base, "outlet_pressure": "103.6 kPa"}))["standard_flow"]
    back = _values(api.run_calculation("mechanical/P-410", {**base, "standard_flow": f"{q} m**3/h"}))
    assert back["outlet_pressure"] == pytest.approx(103.6, rel=1e-9)


def test_p411_sizing_inverts_the_pressure_drop():
    base = {"free_air_delivery": "55 L/s", "length": "150 m", "inlet_pressure": "7.5 bar"}
    d = _values(api.run_calculation("mechanical/P-411", {**base, "allowable_pressure_drop": "0.08 bar"}))
    dp = _values(api.run_calculation("mechanical/P-411", {**base, "inside_diameter": f"{d['minimum_diameter']} mm"}))
    assert dp["pressure_drop"] == pytest.approx(0.08)


def test_p427_reference_fluids_sit_at_the_map_origin_and_boundaries_scale():
    from calcbasis_mechanical.piping.p427_horizontal_flow_regime import regime

    # Air-water reference properties give X = Y = 1 to within the constants' rounding.
    _, x1, y1 = regime(0.1, 1.0, 999.552, 1.294292, 1e-3, 1.8e-5, 0.0724)
    assert x1 == pytest.approx(1.0)
    assert y1 == pytest.approx(1.0)
    ft = 0.3048
    air_water = (999.552, 1.294292, 1e-3, 1.8e-5, 0.0724)
    # At 1 ft/s liquid the slug band runs from 10.5·5^-0.816 = 2.82 ft/s to 50 ft/s of gas.
    assert regime(1.0 * ft, 2.7 * ft, *air_water)[0] == "elongated bubble"
    assert regime(1.0 * ft, 2.9 * ft, *air_water)[0] == "slug"
    assert regime(1.0 * ft, 49.0 * ft, *air_water)[0] == "slug"
    assert regime(1.0 * ft, 51.0 * ft, *air_water)[0] == "annular mist"
    # Below 0.3 ft/s liquid the middle band is wave, not slug; below 0.5 ft/s the low-gas regime is stratified.
    assert regime(0.29 * ft, 30.0 * ft, *air_water)[0] == "wave"
    assert regime(0.31 * ft, 30.0 * ft, *air_water)[0] == "slug"
    assert regime(0.49 * ft, 1.0 * ft, *air_water)[0] == "stratified"
    assert regime(0.51 * ft, 1.0 * ft, *air_water)[0] == "elongated bubble"
    # Above 14 ft/s liquid: dispersed bubble up to 230 ft/s of gas.
    assert regime(14.5 * ft, 200.0 * ft, *air_water)[0] == "dispersed bubble"
    assert regime(14.5 * ft, 240.0 * ft, *air_water)[0] == "annular mist"


def test_p427_every_regime_has_a_code_and_a_note():
    base = {
        "inside_diameter": "50 mm",
        "liquid_density": "998.2 kg/m**3",
        "gas_density": "1.204 kg/m**3",
        "liquid_viscosity": "1.002 mPa*s",
        "gas_viscosity": "0.0182 mPa*s",
        "surface_tension": "72.8 mN/m",
    }
    seen = set()
    for m, x in ((0.06, 0.06), (0.08, 0.27), (0.6, 0.006), (0.8, 0.27), (12, 0.0003)):
        result = api.run_calculation("mechanical/P-427", {**base, "mass_flow": f"{m} kg/s", "quality": x})
        assert any(w["code"] == "flow_regime" for w in result["warnings"])
        seen.add(_values(result)["regime_code"])
    assert seen == {1.0, 2.0, 4.0, 5.0, 6.0}


@pytest.mark.parametrize(("sdr", "pn"), [(7.4, 25.0), (11, 16.0), (17, 10.0), (26, 6.4), (41, 4.0)])
def test_p121_pe100_water_classes(sdr, pn):
    result = api.run_calculation(
        "mechanical/P-121",
        {"outside_diameter": "110 mm", "sdr": sdr, "minimum_required_strength": "10 MPa", "design_coefficient": 1.25},
    )
    values = _values(result)
    assert values["pressure_rating"] == pytest.approx(pn, rel=1e-9)
    # Hoop stress at the mean diameter under PN equals the design stress.
    wall = values["wall_thickness"]
    assert values["pressure_rating"] / 10 * (110 - wall) / (2 * wall) == pytest.approx(8.0)


def test_p212_allowance_table_and_geometry():
    from calcbasis_mechanical.piping.p212_bend_thinning_ovality import allowance_factor

    assert allowance_factor(2.99) is None
    assert [allowance_factor(r) for r in (3, 4, 5, 6, 10)] == pytest.approx([1.25, 1.14, 1.08, 1.06, 1.06])
    assert allowance_factor(3.5) == pytest.approx(1.195)
    assert allowance_factor(5.5) == pytest.approx(1.07)
    base = {"outside_diameter": "168.3 mm", "wall_thickness": "7.11 mm", "bend_radius": "841.5 mm"}
    values = _values(api.run_calculation("mechanical/P-212", base))
    # Extrados and intrados change in inverse proportion to their arc lengths.
    assert values["extrados_thickness"] * (841.5 + 84.15) == pytest.approx(7.11 * 841.5)
    assert values["intrados_thickness"] * (841.5 - 84.15) == pytest.approx(7.11 * 841.5)
    # Starting from T_geo leaves exactly the required thickness.
    required = 5.0
    geo = _values(api.run_calculation("mechanical/P-212", {**base, "required_thickness": f"{required} mm"}))
    again = _values(
        api.run_calculation("mechanical/P-212", {**base, "wall_thickness": f"{geo['starting_thickness_geometric']} mm"})
    )
    assert again["extrados_thickness"] == pytest.approx(required)


def test_p218_blank_formula_is_the_c_3_over_16_case():
    common = {"design_pressure": "1.6 MPa", "allowable_stress": "120 MPa", "quality_factor": 1, "allowances": "0 mm"}
    cover = _values(
        api.run_calculation("mechanical/P-218", {**common, "cover_diameter": "300 mm", "attachment_factor": 3 / 16})
    )
    blank = _values(api.run_calculation("mechanical/P-217", {**common, "gasket_diameter": "300 mm"}))
    assert cover["pressure_design_thickness"] == pytest.approx(blank["pressure_design_thickness"])
    # A bolt load with no moment arm changes nothing.
    bolted = _values(
        api.run_calculation(
            "mechanical/P-218",
            {
                **common,
                "cover_diameter": "300 mm",
                "attachment_factor": 3 / 16,
                "bolt_load": "1e5 N",
                "gasket_moment_arm": "0 mm",
            },
        )
    )
    assert bolted["pressure_design_thickness"] == pytest.approx(cover["pressure_design_thickness"])


def test_p219_shapes_order_and_limits():
    common = {
        "design_pressure": "1 MPa",
        "inside_diameter": "600 mm",
        "allowable_stress": "130 MPa",
        "quality_factor": 1,
        "allowances": "0 mm",
    }

    def t(shape, **extra):
        return _values(api.run_calculation("mechanical/P-219", {**common, "shape": shape, **extra}))

    hemi, ell = t("hemispherical"), t("ellipsoidal_2to1")
    assert ell["pressure_design_thickness"] == pytest.approx(2 * hemi["pressure_design_thickness"])
    # A torispherical head whose knuckle equals its crown is a sphere of that radius: M = 1.
    sphere = t("torispherical", crown_radius="300 mm", knuckle_radius="300 mm")
    assert sphere["stress_factor"] == pytest.approx(1.0)
    assert sphere["pressure_design_thickness"] == pytest.approx(hemi["pressure_design_thickness"])
    # A cone of zero angle is the cylinder.
    cone = t("conical", half_apex_angle="0 deg")
    assert cone["pressure_design_thickness"] == pytest.approx(cone["cylinder_thickness"])


def test_p241_tiers():
    from calcbasis_mechanical.piping.p241_pressure_variation_allowance import permitted_percent

    assert permitted_percent("owner_approved", 10, 100) == 33.0
    assert permitted_percent("owner_approved", 10.5, 100) == 20.0
    assert permitted_percent("owner_approved", 10, 101) == 20.0
    assert permitted_percent("self_limiting", 1, 1) == 20.0
    assert permitted_percent("self_limiting", 50, 500) == 20.0
    assert permitted_percent("self_limiting", 51, 500) == 0.0
    assert permitted_percent("owner_approved", 50, 501) == 0.0


def test_p806_minimum_and_price_trends():
    base = {
        "outside_diameter": "168.3 mm",
        "pipe_temperature": "200 degC",
        "insulation_conductivity": "0.05 W/(m*K)",
        "ambient_temperature": "15 degC",
        "emissivity": 0.3,
        "operating_hours": "6000 h",
        "energy_price": "0.05 1/(kW*h)",
        "insulation_price": "350 1/m**3",
        "cladding_price": "30 1/m**2",
        "annual_charge_rate": 0.12,
    }
    best = _values(api.run_calculation("mechanical/P-806", base))
    assert best["total_annual_cost"] == pytest.approx(best["annual_energy_cost"] + best["annual_insulation_cost"])

    def total_at(thickness_mm: float) -> float:
        loss = _values(
            api.run_calculation(
                "mechanical/P-802",
                {
                    "outside_diameter": "168.3 mm",
                    "pipe_temperature": "200 degC",
                    "insulation_thickness": f"{thickness_mm} mm",
                    "insulation_conductivity": "0.05 W/(m*K)",
                    "ambient_temperature": "15 degC",
                    "emissivity": 0.3,
                },
            )
        )["heat_loss_per_length"]
        outer = 0.1683 + 2 * thickness_mm / 1e3
        invest = 350 * math.pi / 4 * (outer**2 - 0.1683**2) + 30 * math.pi * outer
        return loss * 6000 * 0.05 / 1000 + 0.12 * invest

    s = best["economic_thickness"]
    assert total_at(s) == pytest.approx(best["total_annual_cost"], rel=1e-6)
    assert total_at(0.9 * s) > best["total_annual_cost"]
    assert total_at(1.1 * s) > best["total_annual_cost"]
    # Dearer energy thickens the insulation; dearer insulation thins it.
    dear_energy = _values(api.run_calculation("mechanical/P-806", {**base, "energy_price": "0.10 1/(kW*h)"}))
    dear_insulation = _values(api.run_calculation("mechanical/P-806", {**base, "insulation_price": "700 1/m**3"}))
    assert dear_energy["economic_thickness"] > s > dear_insulation["economic_thickness"]


def test_p329_matches_closed_form_for_smooth_blasius_like_case():
    # With a fixed friction factor f the optimum is d = (5·A/(n·B))^(1/(5+n)); check with the returned f.
    inputs = {
        "volumetric_flow": "250 m**3/h",
        "density": "850 kg/m**3",
        "dynamic_viscosity": "3 mPa*s",
        "roughness": "0.05 mm",
        "operating_hours": "7000 h",
        "energy_price": "0.08 1/(kW*h)",
        "pump_efficiency": 0.65,
        "reference_diameter": "150 mm",
        "reference_pipe_cost": "220 1/m",
        "cost_exponent": 1.2,
        "annual_charge_rate": 0.14,
    }
    out = _values(api.run_calculation("mechanical/P-329", inputs))
    q = 250 / 3600
    a = out["friction_factor"] * 8 * 850 * q**3 / math.pi**2 * 7000 * 0.08 / 1000 / 0.65
    b = 0.14 * 220 / 0.15**1.2
    closed = (5 * a / (1.2 * b)) ** (1 / 6.2)
    # f still falls slightly with d, so the true optimum sits a little above the constant-f one.
    assert out["economic_diameter"] / 1e3 == pytest.approx(closed, rel=0.02)
    assert out["annual_pumping_cost"] == pytest.approx(a * (out["economic_diameter"] / 1e3) ** -5, rel=1e-9)
    assert out["annual_pipe_cost"] == pytest.approx(b * (out["economic_diameter"] / 1e3) ** 1.2, rel=1e-9)
    # At the optimum the two cost slopes balance: 5·K_E ≈ n·K_P.
    assert 5 * out["annual_pumping_cost"] == pytest.approx(1.2 * out["annual_pipe_cost"], rel=0.05)


def test_p706_root_areas_match_published_tables():
    from calcbasis_mechanical.piping.p706_hanger_rod_capacity import root_area

    # Engineering ToolBox root areas (in²), two significant figures.
    listed = {"3/8": 0.07, "1/2": 0.13, "5/8": 0.20, "3/4": 0.30, "7/8": 0.42, "1": 0.55, "1 1/8": 0.69}
    listed |= {"1 1/4": 0.89, "1 1/2": 1.29, "1 3/4": 1.74, "2": 2.30, "2 1/4": 3.02, "2 1/2": 3.72}
    for size, area in listed.items():
        assert root_area(size) / 25.4**2 == pytest.approx(area, abs=0.006), size
    # Manufacturer's 650 °F loads (lb) are 10.7 ksi on the root area; 1 1/8 in is left out because the
    # listed 6230 lb does not follow the pattern of the other sizes.
    loads = {"3/8": 730, "1/2": 1350, "5/8": 2160, "3/4": 3230, "7/8": 4480, "1": 5900, "1 1/4": 9500}
    loads |= {"1 1/2": 13800, "1 3/4": 18600, "2": 24600, "2 1/4": 32300, "2 1/2": 39800}
    for size, load in loads.items():
        assert root_area(size) / 25.4**2 * 10700 == pytest.approx(load, rel=0.01), size


def _p918_sections():
    return [
        {
            "inside_diameter": "590.6 mm",
            "length": "200 m",
            "mass_flow": "150000 kg/h",
            "friction_factor": "0.012",
            "fittings_k": "1.5",
        },
        {
            "inside_diameter": "387.4 mm",
            "length": "120 m",
            "mass_flow": "90000 kg/h",
            "friction_factor": "0.013",
            "fittings_k": "1.0",
        },
    ]


def test_p918_chains_p914_section_by_section():
    gas = {"temperature": "120 degC", "molar_mass": "44 g/mol", "heat_capacity_ratio": "1.2"}
    header = _values(
        api.run_calculation("mechanical/P-918", {**gas, "outlet_pressure": "130 kPa", "sections": _p918_sections()})
    )
    pressure = 130.0
    for row in _p918_sections():
        pressure = _values(
            api.run_calculation("mechanical/P-914", {**gas, **row, "outlet_pressure": f"{pressure!r} kPa"})
        )["valve_outlet_pressure"]
    assert header["upstream_pressure"] == pytest.approx(pressure, rel=1e-10)


def test_p918_mach_number_matches_the_api_521_form():
    gas = {"temperature": "120 degC", "molar_mass": "44 g/mol", "heat_capacity_ratio": "1.2"}
    header = _values(
        api.run_calculation("mechanical/P-918", {**gas, "outlet_pressure": "130 kPa", "sections": _p918_sections()[:1]})
    )
    api_form = 3.23e-5 * 150000.0 / (130.0 * 0.5906**2) * math.sqrt(393.15 / (1.2 * 44.0))
    assert header["max_mach_number"] == pytest.approx(api_form, rel=2e-3)


def test_p918_larger_header_lowers_the_back_pressure():
    gas = {"temperature": "120 degC", "molar_mass": "44 g/mol", "heat_capacity_ratio": "1.2"}
    small = _p918_sections()
    large = [{**row, "inside_diameter": "700 mm"} for row in small]
    p_small = _values(
        api.run_calculation("mechanical/P-918", {**gas, "outlet_pressure": "130 kPa", "sections": small})
    )["upstream_pressure"]
    p_large = _values(
        api.run_calculation("mechanical/P-918", {**gas, "outlet_pressure": "130 kPa", "sections": large})
    )["upstream_pressure"]
    assert p_large < p_small


def _p919_base():
    return {
        "mass_flow": "45360 kg/h",
        "lower_heating_value": "50 MJ/kg",
        "radiant_fraction": "0.3",
        "transmissivity": "0.85",
        "flame_centre_horizontal_offset": "10 m",
        "flame_centre_vertical_offset": "20 m",
        "distance": "40 m",
        "receiver_elevation": "2 m",
    }


def test_p919_stack_height_and_radiation_are_inverse():
    height = _values(api.run_calculation("mechanical/P-919", {**_p919_base(), "allowable_radiation": "4.73 kW/m**2"}))[
        "stack_height"
    ]
    back = _values(api.run_calculation("mechanical/P-919", {**_p919_base(), "stack_height": f"{height!r} m"}))
    assert back["radiation"] == pytest.approx(4.73, rel=1e-10)
    assert back["radiation_below_flame"] > back["radiation"]


def test_p919_needs_exactly_one_of_radiation_and_height():
    neither = api.run_calculation("mechanical/P-919", _p919_base())
    assert neither["status"] == "error" and neither["error"]["code"] == "missing_input"


def test_p919_radiation_scales_with_flow_and_inverse_square():
    near = _values(
        api.run_calculation("mechanical/P-919", {**_p919_base(), "distance": "10 m", "stack_height": "38 m"})
    )
    far = _values(
        api.run_calculation(
            "mechanical/P-919", {**_p919_base(), "distance": "10 m", "stack_height": "94 m", "mass_flow": "90720 kg/h"}
        )
    )
    assert near["flame_centre_distance"] == pytest.approx(56.0, rel=1e-12)
    assert far["radiation"] == pytest.approx(near["radiation"] * 2.0 / 4.0, rel=1e-12)


def test_p346_submergence_tends_to_one_diameter_and_grows_with_flow():
    low = _values(
        api.run_calculation("mechanical/P-346", {"volumetric_flow": "100 m**3/h", "inlet_diameter": "600 mm"})
    )
    high = _values(
        api.run_calculation("mechanical/P-346", {"volumetric_flow": "2000 m**3/h", "inlet_diameter": "600 mm"})
    )
    assert 0.6 < low["minimum_submergence"] < high["minimum_submergence"]
    assert high["froude_number"] == pytest.approx(20.0 * low["froude_number"], rel=1e-12)
    assert high["minimum_submergence"] == pytest.approx(0.6 * (1.0 + 2.3 * high["froude_number"]), rel=1e-12)


def _p917_base():
    return {
        "volume": "50 m**3",
        "initial_pressure": "10000 kPa",
        "final_pressure": "5000 kPa",
        "depressuring_time": "15 min",
        "temperature": "40 degC",
        "molar_mass": "20 g/mol",
        "compressibility_factor": "0.85",
        "heat_capacity_ratio": "1.3",
        "discharge_coefficient": "0.85",
        "back_pressure": "300 kPa",
    }


def test_p917_area_reproduces_the_pressure_decay_step_by_step():
    out = _values(api.run_calculation("mechanical/P-917", _p917_base()))
    a = 0.85 * 8.314462618 * 313.15 / 0.020
    gamma = (2.0 / 2.3) ** (2.3 / 0.6)
    area = out["orifice_area"] * 1e-6
    mass, steps = 1.0e7 * 50.0 / a, 200000
    dt = 900.0 / steps
    for _ in range(steps):
        mass -= 0.85 * area * (mass * a / 50.0) * gamma * math.sqrt(1.3 / a) * dt
    assert mass * a / 50.0 == pytest.approx(5.0e6, rel=1e-4)
    assert out["initial_inventory"] / (out["peak_mass_flow"] / 3600.0) == pytest.approx(out["time_constant"], rel=1e-10)


def test_p917_area_scales_with_volume_and_inverse_time():
    one = _values(api.run_calculation("mechanical/P-917", _p917_base()))["orifice_area"]
    two = _values(
        api.run_calculation("mechanical/P-917", {**_p917_base(), "volume": "100 m**3", "depressuring_time": "30 min"})
    )["orifice_area"]
    assert two == pytest.approx(one, rel=1e-12)


def test_p242_rules_nearly_meet_at_54_inches_and_grow_with_diameter():
    below = _values(api.run_calculation("mechanical/P-242", {"inside_diameter": "1371.6 mm"}))["minimum_thickness"]
    above = _values(api.run_calculation("mechanical/P-242", {"inside_diameter": "1371.7 mm"}))["minimum_thickness"]
    large = _values(api.run_calculation("mechanical/P-242", {"inside_diameter": "3000 mm"}))["minimum_thickness"]
    assert above == pytest.approx(below, rel=0.02)
    assert large == pytest.approx((3000.0 + 508.0) / 400.0, rel=1e-12)


def _p716_base():
    return {
        "outside_diameter": "1219.2 mm",
        "wall_thickness": "6.35 mm",
        "elastic_modulus": "207 GPa",
        "soil_modulus": "6895 kPa",
        "cover_depth": "1.8288 m",
        "water_height": "0.9144 m",
        "soil_load": "40 kN/m",
        "internal_vacuum": "20 kPa",
        "safety_factor": "3",
    }


def test_p716_matches_the_us_unit_form():
    out = _values(api.run_calculation("mechanical/P-716", _p716_base()))
    b_us = 1.0 / (1.0 + 4.0 * math.exp(-0.065 * 6.0))
    qa_psi = math.sqrt(32.0 * 0.835 * b_us * 1000.0 * 30.0e6 * 0.25**3 / 12.0 / 48.0**3) / 3.0
    assert out["allowable_buckling_pressure"] == pytest.approx(qa_psi * 6.894757, rel=2e-3)


def test_p716_scaling_with_wall_soil_and_safety_factor():
    base = _values(api.run_calculation("mechanical/P-716", _p716_base()))["allowable_buckling_pressure"]
    thick = _values(api.run_calculation("mechanical/P-716", {**_p716_base(), "wall_thickness": "12.7 mm"}))
    stiff = _values(api.run_calculation("mechanical/P-716", {**_p716_base(), "soil_modulus": "27580 kPa"}))
    low = api.run_calculation("mechanical/P-716", {**_p716_base(), "safety_factor": "2.5"})
    assert thick["allowable_buckling_pressure"] == pytest.approx(base * 8.0**0.5, rel=1e-12)
    assert stiff["allowable_buckling_pressure"] == pytest.approx(base * 2.0, rel=1e-12)
    assert _values(low)["allowable_buckling_pressure"] == pytest.approx(base * 3.0 / 2.5, rel=1e-12)
    assert "shallow_cover_safety_factor" in {w["code"] for w in low["warnings"]}


def _p811_base():
    return {
        "heat_loss": "140 W/m",
        "maintain_temperature": "60 degC",
        "ambient_temperature": "-10 degC",
        "steam_temperature": "150 degC",
        "tracer_conductance": "1.2 W/(m*K)",
        "length": "100 m",
        "latent_heat": "2114 kJ/kg",
    }


def test_p811_heat_balance_closes_and_more_tracers_run_hotter():
    temps = []
    for n in (1, 2, 3):
        out = _values(api.run_calculation("mechanical/P-811", {**_p811_base(), "number_of_tracers": str(n)}))
        t_p = out["pipe_temperature"]
        assert n * 1.2 * (150.0 - t_p) == pytest.approx(out["heat_input"], rel=1e-10)
        temps.append(t_p)
    assert temps[0] < 60.0 < temps[1] < temps[2] < 150.0


def test_p811_rejects_a_fractional_number_of_tracers():
    bad = api.run_calculation("mechanical/P-811", {**_p811_base(), "number_of_tracers": "1.5"})
    assert bad["status"] == "error" and bad["error"]["code"] == "invalid_value"


def test_p416_agrees_with_p415_and_diameter_meets_the_limit():
    base = {"condensate_flow": "1000 kg/h", "upstream_pressure": "1000 kPa", "line_pressure": "100 kPa"}
    sized = _values(api.run_calculation("mechanical/P-416", {**base, "velocity_limit": "20 m/s"}))
    flash = _values(
        api.run_calculation(
            "mechanical/P-415",
            {"condensate_flow": "1000 kg/h", "upstream_pressure": "1000 kPa", "flash_pressure": "100 kPa"},
        )
    )
    assert sized["flash_fraction"] == pytest.approx(flash["flash_fraction"], rel=1e-12)
    assert sized["mixture_volume_flow"] > flash["flash_steam_volume_flow"]
    check = _values(
        api.run_calculation("mechanical/P-416", {**base, "inside_diameter": f"{sized['required_diameter']!r} mm"})
    )
    assert check["mixture_velocity"] == pytest.approx(20.0, rel=1e-10)


def test_p416_needs_a_diameter_or_a_velocity_limit():
    bad = api.run_calculation(
        "mechanical/P-416",
        {"condensate_flow": "1000 kg/h", "upstream_pressure": "1000 kPa", "line_pressure": "100 kPa"},
    )
    assert bad["status"] == "error" and bad["error"]["code"] == "missing_input"


def test_p712_length_scales_with_pressure_and_inverse_friction():
    base = {
        "fitting": "bend",
        "bend_angle": "45 deg",
        "internal_pressure": "1000 kPa",
        "outside_diameter": "609.6 mm",
        "cover_depth": "1.5 m",
        "soil_unit_weight": "18 kN/m**3",
        "pipe_weight": "1.5 kN/m",
        "contents_weight": "2.68 kN/m",
        "friction_coefficient": "0.3",
    }
    one = _values(api.run_calculation("mechanical/P-712", base))
    two = _values(
        api.run_calculation(
            "mechanical/P-712", {**base, "internal_pressure": "2000 kPa", "friction_coefficient": "0.6"}
        )
    )
    small = _values(api.run_calculation("mechanical/P-712", {**base, "bend_angle": "11.25 deg"}))
    assert two["restrained_length"] == pytest.approx(one["restrained_length"], rel=1e-12)
    assert small["restrained_length"] < one["restrained_length"]
    assert one["thrust_along_leg"] == pytest.approx(one["resultant_thrust"] * math.sin(math.radians(22.5)), rel=1e-12)


def test_p319_stage_drops_sum_to_the_total_and_references_agree():
    base = {"inlet_pressure": "10000 kPa", "outlet_pressure": "500 kPa", "vapor_pressure": "20 kPa"}
    up = api.run_calculation("mechanical/P-319", {**base, "sigma_reference": "upstream", "allowable_sigma": "2"})
    down = _values(
        api.run_calculation("mechanical/P-319", {**base, "sigma_reference": "downstream", "allowable_sigma": "1"})
    )
    one = _values(up)
    n, r = int(one["stages_used"]), one["stage_pressure_ratio"]
    total = sum(9980.0 * r**i * (1.0 - r) for i in range(n))
    assert total == pytest.approx(9500.0, rel=1e-12)
    assert one["stage_sigma"] >= 2.0
    assert down["required_stages"] == one["required_stages"]
    assert down["stage_sigma"] == pytest.approx(one["stage_sigma"] - 1.0, rel=1e-12)
    fewer = api.run_calculation(
        "mechanical/P-319", {**base, "sigma_reference": "upstream", "allowable_sigma": "2", "stages": "3"}
    )
    assert "stages_below_required" in [w["code"] for w in fewer["warnings"]]
    assert _values(fewer)["stage_sigma"] < 2.0


def test_p333_thick_plate_is_below_thin_plate_and_blockage_raises_the_drop():
    base = {"free_area_ratio": "0.4", "approach_velocity": "1 m/s", "density": "1000 kg/m**3"}
    thin = _values(api.run_calculation("mechanical/P-333", {**base, "element": "thin_perforated_plate"}))
    thick = _values(api.run_calculation("mechanical/P-333", {**base, "element": "thick_perforated_plate"}))
    screen = _values(api.run_calculation("mechanical/P-333", {**base, "element": "wire_screen"}))
    clogged = _values(
        api.run_calculation("mechanical/P-333", {**base, "element": "thin_perforated_plate", "blockage": "0.5"})
    )
    assert screen["loss_coefficient"] < thick["loss_coefficient"] < thin["loss_coefficient"]
    assert clogged["pressure_drop"] > 4.0 * thin["pressure_drop"]
    assert thin["pressure_drop"] == pytest.approx(thin["loss_coefficient"] * 0.5, rel=1e-12)


def test_p627_force_is_linear_in_sds_and_weight():
    base = {
        "sds": "0.8",
        "amplification_factor": "2.5",
        "response_factor": "6",
        "importance_factor": "1.5",
        "height_ratio": "0.5",
        "weight": "10 kN",
    }
    one = _values(api.run_calculation("mechanical/P-627", base))
    two = _values(api.run_calculation("mechanical/P-627", {**base, "sds": "1.6", "weight": "20 kN"}))
    assert one["horizontal_coefficient"] == pytest.approx(0.4 * 2.5 * 0.8 * 2.0 / 4.0, rel=1e-12)
    assert two["horizontal_force"] == pytest.approx(4.0 * one["horizontal_force"], rel=1e-12)
    assert two["vertical_force"] == pytest.approx(0.2 * 1.6 * 20.0, rel=1e-12)


def test_p336_capacity_scales_with_orifice_area_and_required_diameter_closes():
    base = {
        "duty": "draining",
        "orifice_diameter": "100 mm",
        "discharge_coefficient": "0.6",
        "differential_pressure": "20 kPa",
    }
    one = _values(api.run_calculation("mechanical/P-336", base))
    two = _values(api.run_calculation("mechanical/P-336", {**base, "orifice_diameter": "200 mm"}))
    assert two["water_flow_capacity"] == pytest.approx(4.0 * one["water_flow_capacity"], rel=1e-12)
    sized = _values(api.run_calculation("mechanical/P-336", {**base, "water_flow": "5000 m**3/h"}))
    check = _values(
        api.run_calculation(
            "mechanical/P-336", {**base, "orifice_diameter": f"{sized['required_orifice_diameter']} mm"}
        )
    )
    assert check["water_flow_capacity"] == pytest.approx(5000.0, rel=1e-9)
    filling = _values(api.run_calculation("mechanical/P-336", {**base, "duty": "filling"}))
    assert filling["water_flow_capacity"] < one["water_flow_capacity"]


def test_p814_support_factor_and_fittings_multiply():
    base = {"heat_loss_per_length": "50 W/m", "length": "200 m", "support_factor": "0.25"}
    one = _values(api.run_calculation("mechanical/P-814", base))
    assert one["total_heat_loss"] == pytest.approx(12.5, rel=1e-12)
    two = _values(
        api.run_calculation("mechanical/P-814", {**base, "valve_count": "10", "valve_equivalent_length": "5 m"})
    )
    assert two["total_heat_loss"] == pytest.approx(12.5 * 250.0 / 200.0, rel=1e-12)
    assert two["bridge_share"] == pytest.approx(1.0 - 10.0 / two["total_heat_loss"], rel=1e-12)


def test_p226_wide_and_narrow_rules_meet_at_the_limit():
    base = {
        "gasket_contact_outside_diameter": "330 mm",
        "gasket_contact_inside_diameter": "290 mm",
        "gasket_factor": "3",
        "seating_stress": "69 MPa",
        "design_pressure": "2 MPa",
        "bolt_stress_operating": "172 MPa",
        "bolt_stress_ambient": "172 MPa",
    }
    below = _values(api.run_calculation("mechanical/P-226", {**base, "basic_seating_width": "6.35 mm"}))
    above = _values(api.run_calculation("mechanical/P-226", {**base, "basic_seating_width": "6.36 mm"}))
    assert above["effective_width"] == pytest.approx(below["effective_width"], rel=1e-3)
    no_pressure = _values(
        api.run_calculation("mechanical/P-226", {**base, "basic_seating_width": "10 mm", "design_pressure": "0 MPa"})
    )
    assert no_pressure["operating_bolt_load"] == 0.0
    assert no_pressure["required_bolt_area"] == pytest.approx(no_pressure["seating_bolt_load"] * 1e3 / 172.0)


def test_p507_factor_matches_the_time_history():
    for ratio in (0.1, 0.4, 0.75, 1.3, 2.5):
        period, rise = 0.2, 0.2 * ratio
        omega = 2.0 * math.pi / period
        peak = 0.0
        for i in range(40001):
            t = rise + 3.0 * period * i / 40000.0
            peak = max(peak, 1.0 + (math.sin(omega * (t - rise)) - math.sin(omega * t)) / (omega * rise))
        got = _values(
            api.run_calculation("mechanical/P-507", {"rise_time": f"{rise} s", "natural_period": f"{period} s"})
        )
        assert got["dynamic_load_factor"] == pytest.approx(peak, rel=1e-6)
        assert got["envelope_factor"] >= got["dynamic_load_factor"] - 1e-12


def test_p912_gas_flow_stops_rising_below_the_critical_ratio():
    base = {
        "fluid": "gas",
        "tube_inside_diameter": "20 mm",
        "high_side_pressure": "3000 kPa",
        "discharge_coefficient": "0.6",
        "molar_mass": "28.01 g/mol",
        "temperature": "50 degC",
        "heat_capacity_ratio": "1.4",
    }
    a = _values(api.run_calculation("mechanical/P-912", {**base, "low_side_relieving_pressure": "1000 kPa"}))
    b = _values(api.run_calculation("mechanical/P-912", {**base, "low_side_relieving_pressure": "500 kPa"}))
    c = _values(api.run_calculation("mechanical/P-912", {**base, "low_side_relieving_pressure": "2500 kPa"}))
    assert a["mass_flow"] == pytest.approx(b["mass_flow"], rel=1e-12)
    assert c["mass_flow"] < a["mass_flow"]
    liquid = api.run_calculation(
        "mechanical/P-912",
        {
            "fluid": "liquid",
            "tube_inside_diameter": "20 mm",
            "high_side_pressure": "3000 kPa",
            "low_side_relieving_pressure": "1000 kPa",
            "discharge_coefficient": "0.6",
        },
    )
    assert liquid["status"] == "error" and liquid["error"]["code"] == "missing_input"


def test_p630_doubling_flow_adds_six_decibels():
    base = {
        "upstream_pressure": "5000 kPa",
        "downstream_pressure": "500 kPa",
        "mass_flow": "10 kg/s",
        "upstream_temperature": "40 degC",
        "molar_mass": "20 g/mol",
        "flow_regime": "subsonic",
    }
    one = _values(api.run_calculation("mechanical/P-630", base))
    two = _values(api.run_calculation("mechanical/P-630", {**base, "mass_flow": "20 kg/s"}))
    sonic = _values(api.run_calculation("mechanical/P-630", {**base, "flow_regime": "sonic"}))
    assert two["source_power_level"] - one["source_power_level"] == pytest.approx(20.0 * math.log10(2.0), rel=1e-9)
    assert sonic["source_power_level"] - one["source_power_level"] == pytest.approx(6.0, rel=1e-12)
    far = _values(
        api.run_calculation(
            "mechanical/P-630",
            {**base, "distance": "50 m", "pipe_inside_diameter": "200 mm", "decay_per_50_diameters": "3 dB"},
        )
    )
    assert far["power_level_at_distance"] == pytest.approx(one["source_power_level"] - 15.0, rel=1e-12)


def test_p920_curve_is_continuous_and_distance_follows_inverse_square():
    base = {"mass_flow": "10 kg/s", "speed_of_sound": "350 m/s", "distance": "30 m"}
    below = _values(api.run_calculation("mechanical/P-920", {**base, "upstream_pressure": "297.4 kPa"}))
    above = _values(api.run_calculation("mechanical/P-920", {**base, "upstream_pressure": "297.5 kPa"}))
    assert abs(above["curve_level"] - below["curve_level"]) < 0.02
    far = _values(
        api.run_calculation("mechanical/P-920", {**base, "upstream_pressure": "400 kPa", "distance": "300 m"})
    )
    near = _values(api.run_calculation("mechanical/P-920", {**base, "upstream_pressure": "400 kPa"}))
    assert near["sound_pressure_level"] - far["sound_pressure_level"] == pytest.approx(20.0, rel=1e-12)
    double = _values(
        api.run_calculation("mechanical/P-920", {**base, "upstream_pressure": "400 kPa", "mass_flow": "20 kg/s"})
    )
    assert double["sound_pressure_level"] - near["sound_pressure_level"] == pytest.approx(10.0 * math.log10(2.0))


def test_copper_tube_table_is_consistent_and_monotonic():
    from calcbasis_mechanical.piping import p120_copper_tube_gauges as p120

    for size, od in p120.OUTSIDE_IN.items():
        k, lgt, m = (p120.WALL_IN[s][p120.SIZES.index(size)] for s in ("type_k", "type_l", "type_m"))
        assert k > lgt and (m is None or lgt > m), size
        assert od > 2.0 * k
    for system, values in p120.GAUGE_IN.items():
        assert len(values) == 36, system
        assert all(a > b for a, b in zip(values, values[1:], strict=False)), system
    out = _values(api.run_calculation("mechanical/P-120", {"series": "type_m", "nominal_size": "1"}))
    assert out["inside_diameter"] == pytest.approx(1.055 * 25.4)


def test_copper_tube_rating_follows_the_allowable_stress_table():
    base = {
        "outside_diameter": "2.125 inch",
        "wall_thickness": "0.083 inch",
        "wall_tolerance": "0.008 inch",
        "diameter_tolerance": "0.002 inch",
        "joint": "soldered_or_mechanical",
    }
    cold = _values(api.run_calculation("mechanical/P-235", {**base, "temper": "drawn", "temperature": "20 degC"}))
    at_100f = _values(api.run_calculation("mechanical/P-235", {**base, "temper": "drawn", "temperature": "100 degF"}))
    assert cold["rated_pressure"] == pytest.approx(at_100f["rated_pressure"])
    assert at_100f["rated_pressure"] / 0.006894757293168361 == pytest.approx(747, rel=1e-3)  # CDA Table 14.3a
    annealed = _values(
        api.run_calculation("mechanical/P-235", {**base, "temper": "annealed", "temperature": "100 degF"})
    )
    assert annealed["rated_pressure"] / cold["rated_pressure"] == pytest.approx(6000 / 10300)
    own = _values(
        api.run_calculation(
            "mechanical/P-235", {**base, "temper": "drawn", "temperature": "300 degC", "allowable_stress": "30 MPa"}
        )
    )
    assert own["allowable_stress_used"] == pytest.approx(30.0)


def test_pe_pipe_rating_derates_with_temperature_and_fluid():
    base = {"outside_diameter": "110 mm", "wall_thickness": "10 mm", "material": "pe4710", "environment_factor": 1.0}
    cold = _values(api.run_calculation("mechanical/P-234", {**base, "temperature": "10 degC"}))
    warm = _values(api.run_calculation("mechanical/P-234", {**base, "temperature": "100 degF"}))
    assert warm["pressure_rating"] / cold["pressure_rating"] == pytest.approx(0.78)
    oil = _values(
        api.run_calculation("mechanical/P-234", {**base, "temperature": "10 degC", "environment_factor": 0.5})
    )
    assert oil["pressure_rating"] == pytest.approx(cold["pressure_rating"] / 2.0)
    m55 = _values(api.run_calculation("mechanical/P-234", {**base, "temperature_factor": 0.8}))
    assert m55["pressure_rating"] == pytest.approx(0.8 * cold["pressure_rating"])
    same = _values(
        api.run_calculation(
            "mechanical/P-233",
            {
                "strength_basis": "hdb",
                "sdr": 11,
                "hydrostatic_design_basis": "1600 psi",
                "design_factor": 0.625,
            },
        )
    )
    assert "pressure_rating" in same


def test_p117_valve_ratings_table_shape():
    from calcbasis_mechanical.piping import p117_valve_ratings as p117

    for material, table in p117.RATINGS_BAR.items():
        temps = table["temperatures"]
        assert list(temps) == sorted(set(temps))
        for cls in p117.CLASSES:
            values = table[cls]
            assert len(values) == len(temps), (material, cls)
            # ratings never rise with temperature
            assert all(a >= b for a, b in zip(values, values[1:], strict=False)), (material, cls)
        # classes 300 and above scale with the class number (Class 150 follows its own rule)
        for i, _ in enumerate(temps):
            base = table["300"][i] / 300.0
            for cls in ("600", "900", "1500", "2500", "4500"):
                # the Class 300 value is rounded to 0.1 bar; that rounding scales with the class
                slack = 0.05 * float(cls) / 300.0 + 0.06
                assert table[cls][i] == pytest.approx(base * float(cls), rel=0.006, abs=slack), (material, cls, i)
    r = _values(
        api.run_calculation(
            "mechanical/P-117", {"material": "cf8m", "temperature": "275 degC", "pressure_class": "600"}
        )
    )
    assert r["rated_pressure"] == pytest.approx(64.8)


def test_p119_flange_dimensions_table_shape():
    from calcbasis_mechanical.piping import p119_flange_dimensions as p119

    for cls, rows in p119.FLANGES_IN.items():
        previous = None
        for size, (od, count, bolt, circle) in rows.items():
            assert count % 4 == 0, (cls, size)
            # the bolt circle leaves room for the nut inside the flange edge
            assert circle + bolt < od, (cls, size)
            if previous is not None:
                # Class 900 NPS 3 is genuinely smaller than NPS 2-1/2, which takes Class 1500 dimensions
                assert od >= previous[0] or (cls, size) == ("900", "3"), (cls, size)
                assert circle >= previous[3], (cls, size)
            previous = (od, count, bolt, circle)
    # heavier classes are never smaller
    order = list(p119.FLANGES_IN)
    for lo, hi in zip(order, order[1:], strict=False):
        for size, row in p119.FLANGES_IN[hi].items():
            if size in p119.FLANGES_IN[lo]:
                assert row[0] >= p119.FLANGES_IN[lo][size][0], (hi, size)
    r = _values(api.run_calculation("mechanical/P-119", {"pressure_class": "300", "nominal_size": "8"}))
    assert r["bolt_hole_diameter"] == pytest.approx(25.4)
    assert r["number_of_bolts"] == 12


def test_p115_en_flange_ratings_table_shape():
    from calcbasis_mechanical.piping import p115_en_flange_ratings as p115

    for group, table in p115.RATINGS_BAR.items():
        temps = table["temperatures"]
        pns = [k for k in table if k != "temperatures"]
        top = pns[-1]
        for pn in pns:
            values = table[pn]
            assert len(values) == len(temps), (group, pn)
            assert values[0] == float(pn)
            assert all(a >= b for a, b in zip(values, values[1:], strict=False)), (group, pn)
            # every PN row is the top row scaled by PN; the tabulation rounds down to 0.1 bar
            scale = float(pn) / float(top)
            for i, x in enumerate(values):
                expected = table[top][i] * scale
                assert expected - 0.1 - 0.1 * scale - 1e-9 <= x <= expected + 0.05 + 1e-9, (group, pn, temps[i])
    r = _values(
        api.run_calculation("mechanical/P-115", {"material_group": "3e0", "temperature": "175 degC", "pn": "16"})
    )
    assert r["rated_pressure"] == pytest.approx(13.65)


def test_p118_buttweld_fittings_table_shape():
    from calcbasis_mechanical.piping import p118_buttweld_fittings as p118

    nominal = [0.5, 0.75, 1, 1.25, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10, 12, 14, 16, 18, 20, 24]
    assert len(nominal) == len(p118.SIZES)
    for fitting, row in p118.DIMENSIONS_IN.items():
        assert len(row) == len(p118.SIZES), fitting
        values = [x for x in row if x is not None]
        assert values == sorted(values), fitting
    for i, nps in enumerate(nominal):
        long_radius = p118.DIMENSIONS_IN["elbow_90_long_radius"][i]
        short_radius = p118.DIMENSIONS_IN["elbow_90_short_radius"][i]
        if nps >= 1:
            # long radius is 1.5 × NPS and short radius 1 × NPS, to the two decimals of the tables
            assert long_radius == pytest.approx(1.5 * nps, abs=0.006)
            assert short_radius == pytest.approx(nps, abs=0.006)
        if nps >= 4:
            # from NPS 4 up the 45° elbow is 5/8 of the nominal size
            b = p118.DIMENSIONS_IN["elbow_45_long_radius"][i]
            assert b == pytest.approx(0.625 * nps, abs=0.006)
    r = _values(api.run_calculation("mechanical/P-118", {"fitting": "reducer", "nominal_size": "14"}))
    assert r["end_to_end_length"] == pytest.approx(330.2)
    assert "centre_to_end" not in r


def test_p210_high_pressure_thickness_round_trip():
    from calcbasis_mechanical.piping import p210_b313_high_pressure_thickness as p210

    for factor in (1.0, 1.155):
        for p, s, d, co, ci in (
            (100.0, 250.0, 60.3, 0.0, 1.0),
            (350.0, 400.0, 14.3, 0.2, 0.0),
            (20.0, 138.0, 168.3, 1.5, 1.5),
        ):
            t = p210.design_thickness(p, s, d, co, factor)
            # a wall of exactly t + c_i + c_o carries exactly the design pressure
            assert p210.allowable_pressure(s, d, co, ci, t + ci + co, factor) == pytest.approx(p, rel=1e-12)
    # at low pressure the rule approaches the thin-wall form P·D/(2·S)
    thin = p210.design_thickness(1.0, 200.0, 100.0, 0.0, 1.0)
    assert thin == pytest.approx(1.0 * 100.0 / (2 * 200.0), rel=0.003)
    base = {
        "design_pressure": "100 MPa", "outside_diameter": "60.3 mm", "allowable_stress": "250 MPa",
        "external_allowance": "0 mm", "internal_allowance": "0 mm",
    }  # fmt: skip
    general = _values(api.run_calculation("mechanical/P-210", {**base, "material_class": "general"}))
    austenitic = _values(api.run_calculation("mechanical/P-210", {**base, "material_class": "austenitic_or_nickel"}))
    assert austenitic["pressure_design_thickness"] > general["pressure_design_thickness"]
