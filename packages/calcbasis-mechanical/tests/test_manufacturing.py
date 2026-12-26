"""Relations between the machining calculations that single verification cases do not show."""

import math

import calcbasis_mechanical  # noqa: F401  (registers the pack)
import pytest
from calcbasis import api


def run(calc_id, **inputs):
    result = api.run_calculation(f"mechanical/{calc_id}", inputs)
    assert "error" not in result, result
    return {name: item["value"] for name, item in result["results"].items()}


def test_forces_from_the_shear_strength_give_back_friction_and_shear_angle():
    for relation in ("merchant", "lee_shaffer"):
        forward = run(
            "Y-1103",
            depth_of_cut="2 mm",
            feed_per_turn="0.25 mm/rev",
            rake_angle="8 deg",
            shear_strength="420 MPa",
            friction_coefficient=0.55,
            relation=relation,
        )
        phi, rake = math.radians(forward["shear_angle"]), math.radians(8)
        back = run(
            "Y-1102",
            cutting_force=f"{forward['cutting_force']!r} N",
            thrust_force=f"{forward['thrust_force']!r} N",
            rake_angle="8 deg",
            compression=math.cos(phi - rake) / math.sin(phi),
            uncut_thickness="0.25 mm",
            cut_width="2 mm",
        )
        assert back["friction_coefficient"] == pytest.approx(0.55, rel=1e-9)
        assert back["shear_angle"] == pytest.approx(forward["shear_angle"], rel=1e-9)
        assert back["shear_stress"] == pytest.approx(420, rel=1e-9)


@pytest.mark.parametrize("surface, radius", [("flat", None), ("convex", "30 mm"), ("concave", "30 mm")])
@pytest.mark.parametrize("height", [1e-4, 0.01, 0.5, 2.5])
def test_step_over_and_scallop_height_are_inverse(surface, radius, height):
    shape = {"corner_radius": "4 mm", "surface": surface, **({"surface_radius": radius} if radius else {})}
    step = run("Y-2107", **shape, scallop_height=f"{height} mm")["step_over"]
    assert run("Y-2107", **shape, step_over=f"{step!r} mm")["scallop_height"] == pytest.approx(height, rel=1e-8)


def test_side_and_centred_milling_agree_in_a_full_slot():
    cut = {"diameter": "20 mm", "width_of_cut": "20 mm", "teeth": 4, "feed_per_tooth": "0.1 mm/tooth"}
    side, centred = (run("Y-2101", **cut, position=p) for p in ("side", "centred"))
    assert side == pytest.approx(centred)


def test_facing_with_an_unlimited_spindle_takes_half_the_time():
    times = run(
        "Y-2003",
        start_diameter="100 mm",
        feed_per_turn="0.2 mm",
        cutting_speed="100 m/min",
        highest_speed="1000000 rpm",
    )
    assert times["saving"] == pytest.approx(0.5, abs=1e-3)


def test_turning_and_milling_use_the_same_removal_rate_as_the_rate_itself():
    mill = run(
        "Y-2103",
        unit_cutting_force="1700 MPa",
        thickness_exponent=0.25,
        diameter="50 mm",
        teeth=5,
        depth_of_cut="4 mm",
        width_of_cut="30 mm",
        position="centred",
        feed_per_tooth="0.15 mm",
        cutting_speed="180 m/min",
    )
    rate = run(
        "Y-1003",
        process="milling",
        depth_of_cut="4 mm",
        width_of_cut="30 mm",
        feed_rate=f"{mill['feed_rate']!r} mm/min",
    )
    power = run(
        "Y-1205",
        removal_rate=f"{rate['removal_rate']!r} cm**3/min",
        specific_force=f"{mill['specific_force']!r} MPa",
        efficiency=1,
    )
    assert power["cutting_power"] == pytest.approx(mill["power"], rel=1e-9)


def test_forming_tap_hole_and_engagement_are_inverse():
    size = {"major_diameter": "10 mm", "pitch": "1.5 mm"}
    hole = run("Y-2302", **size, engagement=0.7)["hole_diameter"]
    assert run("Y-2302", **size, hole_diameter=f"{hole!r} mm")["engagement"] == pytest.approx(0.7, rel=1e-9)


def test_measurement_over_wires_is_inverse_for_any_wire():
    for wire in ("1.35 mm", "1.443375 mm", "1.6 mm"):
        over = run("Y-2310", pitch="2.5 mm", wire_diameter=wire, pitch_diameter="18.376 mm")["measurement"]
        back = run("Y-2310", pitch="2.5 mm", wire_diameter=wire, measurement=f"{over!r} mm")
        assert back["pitch_diameter"] == pytest.approx(18.376, rel=1e-9)


def test_abrasive_jet_starts_from_the_water_jet():
    data = {"pressure": "3000 bar", "orifice_diameter": "0.35 mm"}
    water = run("Y-3303", **data)
    cut = run(
        "Y-3306",
        **data,
        abrasive_flow="0.3 kg/min",
        specific_energy="13.6 J/mm**3",
        kerf_width="1 mm",
        traverse_speed="200 mm/min",
    )
    assert cut["jet_speed"] == pytest.approx(water["jet_speed"], rel=1e-9)
    assert cut["abrasive_speed"] < cut["jet_speed"]


def test_contact_length_is_the_same_in_both_grinding_calculations():
    wheel = run("Y-3005", process="external", wheel_diameter="400 mm", work_diameter="80 mm", depth_of_cut="0.03 mm")
    chip = run(
        "Y-3003",
        wheel_speed="35 m/s",
        work_speed="15 m/min",
        depth_of_cut="0.03 mm",
        equivalent_diameter=f"{wheel['equivalent_diameter']!r} mm",
        grain_density="2 1/mm**2",
        shape_ratio=10,
    )
    assert chip["contact_length"] == pytest.approx(wheel["contact_length"], rel=1e-9)


def test_chuck_speed_is_the_inverse_of_the_chuck_force():
    chuck = {"jaw_moment": "0.6 kg*m", "clamping_safety": 1.6}
    force = run("Y-4201", **chuck, machining_grip="5 kN", speed="1400 rpm", gripping="outside")
    speed = run(
        "Y-4202",
        **chuck,
        standstill_force=f"{force['standstill_force']!r} N",
        working_force=f"{force['working_force']!r} N",
    )
    assert speed["grip_speed"] == pytest.approx(1400, rel=1e-9)


def test_chatter_limit_is_never_below_the_safe_width():
    data = {
        "natural_frequency": "200 Hz",
        "stiffness": "30 N/um",
        "damping_ratio": 0.04,
        "specific_force": "2000 MPa",
    }
    for rpm in range(1300, 9000, 370):
        out = run("Y-4004", **data, spindle_speed=f"{rpm} rpm")
        assert out["limit_width"] >= out["safe_width"] * (1 - 1e-9)


def test_k_factor_of_a_test_bend_gives_back_the_flat_length():
    bend = {"thickness": "2 mm", "inside_radius": "2.5 mm"}
    value = run("Y-5104", **bend, flat_length="96.6 mm", flange_a="60 mm", flange_b="40 mm")["k_factor"]
    flat = run(
        "Y-5105",
        thickness="2 mm",
        flanges=[{"outer_length": "60 mm"}, {"outer_length": "40 mm"}],
        bends=[{"bend_angle": "90 deg", "inside_radius": "2.5 mm"}],
        k_factor=value,
    )
    assert flat["flat_length"] == pytest.approx(96.6, rel=1e-9)


def test_springback_is_undone_by_the_tool_for_the_finished_part():
    sheet = {"thickness": "1.5 mm", "yield_strength": "350 MPa", "elastic_modulus": "205 GPa"}
    for radius in (3, 20, 90):
        tool = run("Y-5108", **sheet, radius_is="finished", bend_radius=f"{radius} mm", bend_angle="75 deg")
        part = run(
            "Y-5108",
            **sheet,
            radius_is="under_load",
            bend_radius=f"{tool['loaded_radius']!r} mm",
            bend_angle=f"{tool['loaded_angle']!r} deg",
        )
        assert part["final_radius"] == pytest.approx(radius, rel=1e-9)
        assert part["final_angle"] == pytest.approx(75, rel=1e-9)


def test_drawn_cup_blank_keeps_the_surface_of_a_sharp_cup():
    out = run("Y-5201", inside_diameter="79 mm", height="50 mm", thickness="1 mm", bottom_radius="0 mm")
    mean = 80.0
    assert out["blank_diameter"] == pytest.approx((mean**2 + 4 * mean * 49.5) ** 0.5, rel=1e-6)


def test_thin_strip_and_disc_without_friction_carry_the_flow_stress():
    data = {"height": "10 mm", "flow_stress": "200 MPa", "friction": 0}
    disc = run("Y-6003", diameter="100 mm", **data)
    strip = run("Y-6002", width="100 mm", length="1 m", **data)
    assert disc["mean_pressure"] == pytest.approx(200, rel=1e-9)
    assert strip["mean_pressure"] == pytest.approx(200 * 2 / 3**0.5, rel=1e-9)


def test_greatest_draft_just_bites():
    pass_ = {"entry_thickness": "20 mm", "roll_radius": "300 mm", "friction": 0.12}
    limit = run("Y-6101", exit_thickness="18 mm", **pass_)["max_draft"]
    out = run("Y-6101", exit_thickness=f"{20 - limit!r} mm", **pass_)
    assert out["needed_friction"] == pytest.approx(0.12, rel=1e-6)


def test_fitted_hardening_curve_gives_back_its_exponent():
    points = [{"strain": f"{100 * x!r} %", "stress": f"{530 * x**0.21!r} MPa"} for x in (0.02, 0.05, 0.1, 0.18)]
    out = run("Y-5404", data_kind="true", points=points)
    assert out["hardening_exponent"] == pytest.approx(0.21, rel=1e-9)
    assert out["strength_coefficient"] == pytest.approx(530, rel=1e-9)


def test_choke_is_the_smallest_area_of_the_gating_system():
    data = {"poured_mass": "30 kg", "pouring_time": "12 s", "metal_density": "7000 kg/m**3", "sprue_head": "250 mm"}
    out = run(
        "Y-7007",
        casting_height="120 mm",
        height_above_gate="60 mm",
        discharge_factor=0.8,
        sprue_ratio=3,
        runner_ratio=2,
        gate_ratio=1,
        **data,
    )
    assert out["choke_area"] == pytest.approx(min(out["sprue_area"], out["runner_area"], out["gate_area"]), rel=1e-12)


def test_wanted_wall_of_a_blown_bottle_comes_back():
    data = {"die_diameter": "20 mm", "diameter_swell": 1.3, "thickness_swell": 1.6, "mold_diameter": "70 mm"}
    gap = run("Y-7304", die_gap="1 mm", wanted_wall="1.2 mm", **data)["needed_gap"]
    assert run("Y-7304", die_gap=f"{gap!r} mm", **data)["wall"] == pytest.approx(1.2, rel=1e-9)


def test_resin_that_gels_at_the_fill_time_just_fills_the_part():
    data = {
        "gate": "point",
        "gate_radius": "5 mm",
        "flow_length": "500 mm",
        "pressure_difference": "90 kPa",
        "viscosity": "200 mPa*s",
        "permeability": "100 um**2",
        "fibre_volume": "50 percent",
    }
    time = run("Y-7308", **data)["fill_time"]
    assert run("Y-7308", gel_time=f"{time!r} min", **data)["reach_at_gel"] == pytest.approx(500, rel=1e-9)


def test_constant_force_ends_at_the_speed_that_needs_this_force():
    data = {"charge_volume": "100 cm**3", "start_height": "20 mm", "final_height": "3 mm", "viscosity": "1e4 Pa*s"}
    speed = run("Y-7305", force="50 kN", **data)["end_speed"]
    assert run("Y-7305", closing_speed=f"{speed!r} mm/s", **data)["end_force"] == pytest.approx(50, rel=1e-9)


def test_bar_at_its_critical_diameter_needs_the_ideal_diameter_it_came_from():
    out = run("Y-8005", ideal_diameter="60 mm", severity="0.7 1/inch")
    back = run("Y-8005", bar_diameter=f"{out['critical_diameter']!r} mm", severity="0.7 1/inch")
    assert back["needed_ideal_diameter"] == pytest.approx(60, rel=1e-6)


def test_diffuse_step_at_the_boost_potential_is_one_long_carburising_step():
    data = {"core_carbon": "0.2 percent", "limit_carbon": "0.35 percent"}
    two = run(
        "Y-8103",
        boost_carbon="1 percent",
        diffuse_carbon="1 percent",
        boost_time="5 hour",
        diffuse_time="3 hour",
        boost_temperature="930 degC",
        **data,
    )
    one = run("Y-8102", carburizing_time="8 hour", surface_carbon="1 percent", temperature="930 degC", **data)
    assert two["effective_depth"] == pytest.approx(one["depth"], rel=1e-6)


def test_waiting_jobs_follow_littles_law():
    out = run("Y-9202", arrival_rate="7 1/hour", process_time="7 min")
    assert out["jobs"] == pytest.approx(7 / 60 * out["lead_time"], rel=1e-9)
    assert out["jobs_waiting"] == pytest.approx(7 / 60 * out["waiting_time"], rel=1e-9)


@pytest.mark.parametrize("shape", ["inner_dovetail", "outer_dovetail"])
def test_dovetail_reading_gives_back_its_width(shape):
    data = {"shape": shape, "pin_diameter": "8 mm", "dovetail_angle": "55 deg"}
    reading = run("Y-9405", corner_width="70 mm", **data)["reading"]
    assert run("Y-9405", pin_reading=f"{reading!r} mm", **data)["width"] == pytest.approx(70, rel=1e-9)


def test_wheel_use_of_a_trial_gives_back_the_same_ratio():
    data = {
        "part_volume": "800 mm**3",
        "wheel_diameter": "350 mm",
        "worn_diameter": "250 mm",
        "wheel_width": "30 mm",
        "wear_limit": "15 um",
        "dressing_depth": "20 um",
    }
    trial = run("Y-3009", trial_parts=25, trial_wear="4 um", **data)
    again = run("Y-3009", grinding_ratio=trial["ratio"], **data)
    assert again["parts_per_wheel"] == trial["parts_per_wheel"]


def test_one_tool_alone_has_the_economic_speed_of_the_single_tool():
    tool = {
        "diameter": "80 mm",
        "taylor_exponent": 0.22,
        "taylor_constant": "320 m/min",
        "change_time": "1.5 min",
        "edge_cost": 2,
    }
    many = run("Y-1405", tools=[tool], machine_rate=0.9)
    one = run(
        "Y-1403",
        taylor_exponent=0.22,
        taylor_constant="320 m/min",
        change_time="1.5 min",
        edge_cost=2,
        machine_rate=0.9,
    )
    assert many["limiting_cut_speed"] == pytest.approx(one["speed_lowest_cost"], rel=1e-9)


def test_feed_for_a_depth_of_marks_gives_back_that_depth():
    data = {"hob_diameter": "90 mm", "module": "4 mm", "gear_teeth": 30, "helix_angle": "20 deg", "gashes": 12}
    feed = run("Y-2505", allowed_depth="8 um", **data)["feed_result"]
    assert run("Y-2505", feed=f"{feed!r} mm", **data)["flank_marks"] == pytest.approx(8, rel=1e-9)


def test_change_gears_never_use_one_gear_twice():
    gears = [{"teeth": z} for z in (20, 40, 80)]
    out = run("Y-2311", wanted_pitch="1 mm", screw_pitch="4 mm", gears=gears)
    assert (out["driver_1"], out["driven_1"]) == (20, 80)


def test_tool_angles_come_back_after_both_conversions():
    there = run("Y-1105", edge_angle="75 deg", side_rake="12 deg", back_rake="-4 deg")
    back = run(
        "Y-1105",
        edge_angle="75 deg",
        orthogonal_rake=f"{there['orthogonal_rake_result']!r} deg",
        inclination=f"{there['inclination_result']!r} deg",
    )
    assert back["side_rake_result"] == pytest.approx(12, rel=1e-9)
    assert back["back_rake_result"] == pytest.approx(-4, rel=1e-9)


def test_part_as_long_as_the_brake_is_the_full_beam_of_the_roll():
    """The press brake and the rolling mill use the same beam under a part load."""
    roll = run(
        "Y-6108",
        rolling_force="1000 kN",
        strip_width="800 mm",
        roll_diameter="400 mm",
        body_length="900 mm",
        bearing_distance="1500 mm",
        elastic_modulus="206 GPa",
    )
    inertia = math.pi * 40**4 / 64
    sag = {"span": "1500 mm", "inertia": f"{inertia!r} cm**4", "shear_area": "1e12 cm**2"}
    brake = run(
        "Y-5111",
        force="1000 kN",
        bend_length="800 mm",
        **{f"{part}_{k}": x for part in ("ram", "bed") for k, x in sag.items()},
    )
    assert brake["ram_deflection"] == pytest.approx(roll["bending_part"], rel=1e-6)


def test_fixed_plug_without_friction_on_it_equals_ironing_with_a_smooth_punch():
    common = {"die_angle": "10 deg", "die_friction": 0.06, "flow_stress": "400 MPa", "end_strength": "500 MPa"}
    tube = run(
        "Y-6209",
        process="fixed_plug",
        start_diameter="52 mm",
        start_thickness="1 mm",
        end_diameter="51.6 mm",
        end_thickness="0.8 mm",
        plug_friction=0,
        **common,
    )
    cup = run(
        "Y-5208", start_thickness="1 mm", end_thickness="0.8 mm", punch_diameter="50 mm", punch_friction=0, **common
    )
    assert tube["largest_reduction"] == pytest.approx(cup["largest_reduction"], rel=1e-9)


def test_oblique_cutting_without_inclination_is_the_circle_of_merchant():
    b = run(
        "Y-1108",
        width="3 mm",
        uncut_thickness="0.2 mm",
        shear_strength="500 MPa",
        shear_angle="28 deg",
        normal_rake="6 deg",
        inclination="0 deg",
        friction_coefficient=0.6,
    )
    assert b["side_force"] == pytest.approx(0, abs=1e-9)
    assert b["thrust_force"] / b["cutting_force"] == pytest.approx(math.tan(math.atan(0.6) - math.radians(6)))


def test_box_with_the_largest_corner_radius_is_a_round_cup():
    box = run("Y-5202", length="80 mm", width="80 mm", height="30 mm", corner_radius="40 mm", bottom_radius="5 mm")
    assert box["box_area"] == pytest.approx(math.pi * box["corner_blank_radius"] ** 2 / 100, rel=1e-9)


def test_every_lobe_that_grows_is_counted():
    machine = {
        "work_diameter": "20 mm",
        "wheel_diameter": "500 mm",
        "regulating_diameter": "250 mm",
        "work_height": "22 mm",
        "blade_angle": "20 deg",
    }
    whole = run("Y-3012", **machine)
    margins = [run("Y-3012", lobes=n, **machine)["margin"] for n in range(2, 31)]
    assert whole["growing_count"] == sum(a < 0 for a in margins)
    assert whole["worst_margin"] == pytest.approx(min(margins))


def test_carbon_potential_instruments_agree():
    gas = {"temperature": "900 degC", "carbon_monoxide": "24 percent", "hydrogen": "30 percent"}
    a = run("Y-8104", **gas, carbon_dioxide="0.2 percent")
    b = run("Y-8104", **gas, dew_point=f"{a['dew_reading']!r} degC")
    c = run("Y-8104", **gas, probe_voltage=f"{a['probe_reading']!r} mV")
    for other in (b, c):
        assert other["carbon_potential"] == pytest.approx(a["carbon_potential"], rel=1e-9)
        assert other["dioxide_reading"] == pytest.approx(0.2, rel=1e-9)


def test_hobbing_feed_for_a_chip_gives_that_chip():
    hob = dict(
        module="3 mm", teeth=31, helix_angle="15 deg", hob_diameter="90 mm", gashes=14, starts=2, depth="6.75 mm"
    )
    feed = run("Y-2503", **hob, axial_feed="1 mm/rev", target_thickness="0.25 mm")["allowed_feed"]
    assert run("Y-2503", **hob, axial_feed=f"{feed!r} mm/rev")["chip_thickness"] == pytest.approx(0.25)


def test_best_extrusion_angle_needs_the_least_force():
    rod = dict(
        billet_diameter="40 mm",
        rod_diameter="25 mm",
        contact_length="50 mm",
        mean_flow_stress="700 MPa",
        initial_flow_stress="350 MPa",
    )
    best = run("Y-6203", **rod, half_angle="30 deg")["best_half_angle"]
    low, mid, high = (run("Y-6203", **rod, half_angle=f"{best + d} deg")["punch_force"] for d in (-1, 0, 1))
    assert mid < low and mid < high


def test_flash_of_the_case_study_weighs_a_ring():
    part = dict(
        part_diameter="183 mm", part_height="48 mm", part_mass="4 kg", shape_complexity=4, billet_diameter="70 mm"
    )
    out = run("Y-6007", **part)
    outer = 183.0 + 2.0 * out["land_width"]
    ring = 3.141592653589793 / 4.0 * (outer**2 - 183.0**2) * out["land_height"]
    assert out["flash_mass"] == pytest.approx(7850.0e-9 * ring)


@pytest.mark.parametrize("steel", ["4140", "4340", "1045"])
def test_thicker_steel_never_soaks_less(steel):
    times = [
        run("Y-8009", steel=steel, treatment="austenitize", thickness=f"{t} mm")["furnace_time"]
        for t in range(5, 204, 6)
    ]
    assert times == sorted(times)


def test_cancelled_military_specifications_are_marked():
    from calcbasis import api

    for number in ("8009", "8011"):
        notice = api.describe_calculation(f"mechanical/Y-{number}")["edition_notice"]
        assert notice["reference_only"] is True
