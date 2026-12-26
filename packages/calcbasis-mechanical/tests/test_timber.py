"""Timber calculations checked against each other and against closed solutions."""

import math

import calcbasis_mechanical  # noqa: F401
import pytest
from calcbasis import api
from calcbasis_mechanical.timber import _common as rules


def _run(calc, **inputs):
    result = api.run_calculation(f"mechanical/{calc}", inputs)
    assert result["status"] == "ok", result
    return {k: v["value"] for k, v in {**result["results"], **result["intermediates"]}.items()}


def test_boards_have_the_same_service_classes_in_both_tables():
    for durations, creep, _ in rules.MATERIALS.values():
        assert set(durations) == set(creep)


def test_modification_factor_grows_with_shorter_loads_and_drier_timber():
    for durations, _, _ in rules.MATERIALS.values():
        rows = [[k for k in row if k is not None] for row in durations.values()]
        assert all(row == sorted(row) for row in rows)
        for dry, wet in zip(list(durations.values()), list(durations.values())[1:], strict=False):
            assert all(b is None or a >= b for a, b in zip(dry, wet, strict=True))


def test_torsion_of_a_rectangle_matches_the_known_coefficients():
    """Square: 0.1406 and 0.2082; twice as long as wide: 0.2287 and 0.2459; very long: one third."""
    for ratio, inertia, modulus in ((1.0, 0.1406, 0.2082), (2.0, 0.2287, 0.2459), (1e4, 1.0 / 3.0, 1.0 / 3.0)):
        assert rules.torsion_inertia(ratio) == pytest.approx(inertia, abs=1e-4)
        assert rules.torsion_modulus(ratio, 1.0) == pytest.approx(modulus, abs=1e-4)


def test_short_formula_for_lateral_buckling_is_near_the_general_one():
    """For softwood the code takes G = E/16, and the ratio of the sides adds a few percent."""
    beam = {
        "moment": "60 kN*m",
        "width": "120 mm",
        "depth": "800 mm",
        "span": "8 m",
        "loading": "simple_uniform",
        "bending_strength": "16 MPa",
        "bending_strength_k": "24 MPa",
        "modulus_5": "9600 MPa",
    }
    short = _run("J-6407", **beam)["critical_stress"]
    general = _run("J-6407", shear_modulus_5="600 MPa", **beam)["critical_stress"]
    assert short == pytest.approx(general, rel=0.06)


@pytest.mark.parametrize("length", [0.1, 1, 2, 4, 8])
def test_column_stays_below_the_euler_load(length):
    column = {
        "timber": "solid",
        "width": "100 mm",
        "depth": "100 mm",
        "buckling_length_strong": f"{length} m",
        "buckling_length_weak": f"{length} m",
        "compressive_strength": "21 MPa",
        "compressive_strength_k": "21 MPa",
        "modulus_5": "7400 MPa",
    }
    capacity = _run("J-6406", axial_force="1 kN", **column)["axial_capacity"]
    euler = math.pi**2 * 7400 * 100**4 / 12 / (1000 * length) ** 2 / 1000
    assert capacity <= min(210.0, euler) * (1.0 + 1e-9)
    assert _run("J-6406", axial_force=f"{capacity} kN", **column)["utilization"] == pytest.approx(1.0, rel=1e-9)


def test_deflection_after_creep_equals_the_one_with_the_final_modulus():
    beam = {"span": "4 m", "width": "80 mm", "depth": "200 mm", "material": "glulam", "service_class": "2"}
    lasting = _run(
        "J-6411", permanent_load="1 kN/m", variable_load="0 kN/m", quasi_permanent=0, mean_modulus="11000 MPa", **beam
    )
    final = _run("J-5103", material="glulam", service_class="2", mean_modulus="11000 MPa")["final_modulus"]
    soft = _run(
        "J-6411",
        permanent_load="1 kN/m",
        variable_load="0 kN/m",
        quasi_permanent=0,
        mean_modulus=f"{final} MPa",
        **beam,
    )
    assert lasting["final"] == pytest.approx(soft["instantaneous"], rel=1e-9)


def test_chinese_stability_factor_matches_the_commentary():
    """GB 50005: the new formulas keep φ = 3000/λ² above 75 and 2800/λ² above 91 of the older standard."""
    for wood, top, limit in (("strong", 3000.0, 75.0), ("other_sawn", 2800.0, 91.0)):
        for slenderness in range(int(limit) + 1, 201, 7):
            factor = rules.gb_column_factor("mechanical/J-6002", {"wood": wood}, slenderness)
            assert factor == pytest.approx(top / slenderness**2, rel=0.005)


def test_chinese_stability_factor_has_no_jump():
    for wood in ("strong", "other_sawn"):
        _, _, c, beta, ratio = rules.GB_COLUMN[wood]
        limit = c * math.sqrt(beta * ratio)
        below, above = (
            rules.gb_column_factor("mechanical/J-6002", {"wood": wood}, limit * x) for x in (1 - 1e-9, 1 + 1e-9)
        )
        assert below == pytest.approx(above, rel=0.02)


def test_chinese_beam_column_without_moment_is_a_column():
    column = {
        "wood": "strong",
        "force": "60 kN",
        "width": "150 mm",
        "depth": "150 mm",
        "effective_length_depth": "3 m",
        "effective_length_width": "3 m",
        "compressive_strength": "12 MPa",
    }
    alone = _run("J-6002", **column)["stability_utilization"]
    both = _run("J-6202", eccentricity="0 mm", bending_strength="15 MPa", **column)
    assert both["utilization"] == pytest.approx(alone, rel=1e-12)
    assert both["bending_factor"] == 1.0


def test_notched_joint_uses_the_same_bearing_strength_as_the_rule():
    for angle in (8, 26, 45):
        rule = _run("J-5003", compressive_strength="10 MPa", bearing_strength="2.9 MPa", angle=f"{angle} deg")
        joint = _run(
            "J-7001",
            force="10 kN",
            angle=f"{angle} deg",
            notch_depth="40 mm",
            width="100 mm",
            depth="150 mm",
            shear_length="300 mm",
            compressive_strength="10 MPa",
            bearing_strength="2.9 MPa",
            shear_strength="1.4 MPa",
        )
        assert joint["inclined_strength"] == pytest.approx(rule["inclined_strength"], rel=1e-12)


def test_single_shear_joint_of_dowels_does_not_depend_on_which_member_is_named_first():
    """With equal safety for both forms of mode III, swapping two members only renames them."""
    base = {"joint": "single", "diameter": "12 mm", "yield_strength": "235 MPa"}
    equal = {"side_embedment": "30 MPa", "main_embedment": "30 MPa"}
    first = _run("J-7004", side_thickness="60 mm", main_thickness="90 mm", **base, **equal)
    second = _run("J-7004", side_thickness="90 mm", main_thickness="60 mm", **base, **equal)
    assert first["plane_capacity"] == pytest.approx(second["plane_capacity"], rel=1e-9)


def test_combined_plate_strength_reaches_pure_shear_and_pure_tension():
    base = {"force": "1 kN", "length_1": "100 mm", "shear_strength_1": "90 N/mm", "tensile_strength_1": "160 N/mm"}
    assert _run("J-7103", angle="0 deg", **base)["capacity"] == pytest.approx(9.0)
    assert _run("J-7103", angle="90 deg", **base)["capacity"] == pytest.approx(16.0)


def test_johansen_modes_do_not_depend_on_which_member_is_named_first():
    base = {"fastener": "bolt", "diameter": "16 mm", "yield_moment": "160000 N*mm", "modification_factor": 0.8}
    base |= {"shear": "single", "axial_capacity": "10 kN"}
    for first, second in ((40, 90), (30, 35), (120, 140)):
        one = _run(
            "J-7201",
            thickness_1=f"{first} mm",
            thickness_2=f"{second} mm",
            embedment_1="24 MPa",
            embedment_2="16 MPa",
            **base,
        )
        two = _run(
            "J-7201",
            thickness_1=f"{second} mm",
            thickness_2=f"{first} mm",
            embedment_1="16 MPa",
            embedment_2="24 MPa",
            **base,
        )
        assert one["characteristic_capacity"] == pytest.approx(two["characteristic_capacity"], rel=1e-9)


def test_dowel_joint_agrees_with_the_general_steel_to_timber_joint():
    group = _run(
        "J-7207",
        layout="plate",
        diameter="12 mm",
        tensile_strength="510 MPa",
        density="385 kg/m**3",
        side_thickness="70 mm",
        rows=2,
        dowels_in_row=4,
        spacing="60 mm",
        angle="30 deg",
        modification_factor=0.8,
    )
    bolt = _run(
        "J-7206",
        diameter="12 mm",
        tensile_strength="510 MPa",
        density="385 kg/m**3",
        bolts_in_row=4,
        spacing="60 mm",
        angle="30 deg",
    )
    general = _run(
        "J-7202",
        layout="inner",
        fastener="dowel",
        diameter="12 mm",
        plate_thickness="8 mm",
        timber_thickness="70 mm",
        embedment=f"{bolt['embedment_strength']!r} MPa",
        yield_moment=f"{bolt['yield_moment']!r} N*mm",
        modification_factor=0.8,
        effective_number=2 * bolt["effective_number"],
    )
    assert group["design_capacity"] == pytest.approx(general["design_capacity"], rel=1e-9)


def test_built_up_beam_upside_down_is_the_same_beam():
    top = {"width": 300, "depth": 40, "modulus": 9000, "spacing": 80, "slip": 1200}
    foot = {"width": 120, "depth": 60, "modulus": 11000, "spacing": 50, "slip": 2500}
    units = {"width": " mm", "depth": " mm", "modulus": " MPa", "spacing": " mm", "slip": " N/mm"}
    web = {"width_2": "90 mm", "depth_2": "220 mm", "modulus_2": "12600 MPa"}
    load = {"span": "5 m", "moment": "12 kN*m", "shear": "10 kN"}

    def beam(first, third):
        parts = {f"{key}_1": f"{value}{units[key]}" for key, value in first.items()}
        parts |= {f"{key}_3": f"{value}{units[key]}" for key, value in third.items()}
        return _run("J-6503", **parts, **web, **load)

    one, two = beam(top, foot), beam(foot, top)
    for name in ("effective_stiffness", "shear_stress", "axial_stress_2"):
        assert one[name] == pytest.approx(two[name], rel=1e-9)
    assert one["fastener_force_1"] == pytest.approx(two["fastener_force_3"], rel=1e-9)
    assert one["axis_shift"] == pytest.approx(-two["axis_shift"], rel=1e-9)


def test_char_behind_a_board_never_passes_that_of_bare_timber_and_never_shrinks():
    wood = {"wood": "glulam", "density": "385 kg/m**3"}
    boards = (
        {"protection": "gypsum_a", "board_thickness": "12.5 mm"},
        {"protection": "gypsum_f", "board_thickness": "15 mm", "failure_time": "45 min"},
        {"protection": "wood_panel", "board_thickness": "22 mm"},
        {
            "protection": "rock_wool",
            "board_thickness": "40 mm",
            "protection_density": "30 kg/m**3",
            "failure_time": "50 min",
        },
    )
    for board in boards:
        last = 0.0
        for minutes in range(5, 125, 5):
            bare = _run("J-9005", time=f"{minutes} min", **wood)["char_depth"]
            depth = _run("J-9005", time=f"{minutes} min", **wood, **board)["char_depth"]
            assert last <= depth <= bare + 1e-9
            last = depth


def test_wall_of_method_b_gains_from_load_and_closer_nails():
    wall = {"length": "2.4 m", "height": "2.4 m", "fastener_capacity": "0.6 kN", "diameter": "3.1 mm"}
    wall |= {"density": "350 kg/m**3"}

    def strength(load, spacing):
        return _run("J-8203", vertical_load=f"{load} kN/m", spacing=f"{spacing} mm", **wall)["design_capacity"]

    loads = [strength(load, 100) for load in (0, 5, 20, 50, 80)]
    assert loads == sorted(loads)
    nails = [strength(5, spacing) for spacing in (150, 100, 75, 50)]
    assert nails == sorted(nails)


def test_clt_with_boards_one_way_is_a_solid_panel():
    layers = [{"thickness": "40 mm", "along": 1, "modulus": "10000 MPa"} for _ in range(3)]
    solid = _run("J-8301", layers=layers, moment="10 kN*m", bending_strength="13 MPa")
    assert solid["stiffness"] == pytest.approx(10000 * 1000 * 120**3 / 12 / 1e9, rel=1e-9)
    crossed = _run(
        "J-8301", layers=[layers[0], layers[1] | {"along": 0}, layers[2]], moment="10 kN*m", bending_strength="13 MPa"
    )
    assert crossed["stiffness"] / solid["stiffness"] == pytest.approx(1 - 1 / 27, rel=1e-9)


def test_forces_of_all_walls_and_storeys_add_up():
    walls = [
        {"length": "3 m", "stiffness": "2.6 kN/mm", "weight": 40},
        {"length": "5 m", "stiffness": "3 kN/mm", "weight": 90},
    ]
    walls.append({"length": "4 m", "stiffness": "4.4 kN/mm", "weight": 60})
    shares = [_run("J-8007", force="50 kN", walls=walls, wall=number) for number in (1, 2, 3)]
    for name in ("force_by_area", "force_by_stiffness"):
        assert sum(share[name] for share in shares) == pytest.approx(50.0, rel=1e-9)
    storeys = [
        {"weight": "250 kN", "height": "2.9 m"},
        {"weight": "230 kN", "height": "5.7 m"},
        {"weight": "90 kN", "height": "8.4 m"},
    ]
    levels = [_run("J-9101", seismic_coefficient=0.16, storeys=storeys, storey=number) for number in (1, 2, 3)]
    assert sum(level["storey_force"] for level in levels) == pytest.approx(levels[0]["base_shear"], rel=1e-9)
    assert levels[0]["storey_shear"] == pytest.approx(levels[0]["base_shear"], rel=1e-9)


def test_vibration_span_grows_with_the_joist_and_glue():
    floor = {"joist_spacing": "406 mm", "joist_width": "38 mm", "joist_modulus": "9700 MPa", "joist_mass": "4 kg/m"}
    floor |= {"panel_thickness": "15.5 mm", "panel_density": "500 kg/m**3", "axial_along": "47 MN/m"}
    floor |= {"bending_along": "0.63 kN*m**2/m", "bending_across": "2 kN*m**2/m"}
    spans = [_run("J-9201", joist_depth=f"{depth} mm", **floor)["longest_span"] for depth in (140, 184, 235, 286)]
    assert spans == sorted(spans)
    assert _run("J-9201", joist_depth="235 mm", glued="yes", **floor)["longest_span"] > spans[2]


def test_fire_on_a_column_is_never_kinder_with_moment_or_length():
    column = {"grading": "glulam", "residual_width": "148 mm", "residual_depth": "148 mm", "compression": "60 kN"}
    column |= {
        "bending_strength_k": "28 MPa",
        "compressive_strength_k": "24 MPa",
        "modulus_k": "7900 MPa",
        "wood": "glulam",
    }
    last = 0.0
    for length in (1, 2, 3, 4, 5):
        use = _run("J-9002", effective_length_depth=f"{length} m", **column)["utilization"]
        assert use >= last
        assert _run("J-9002", effective_length_depth=f"{length} m", moment="2 kN*m", **column)["utilization"] > use
        last = use


def test_indian_columns_never_gain_with_length():
    column = {"least_side": "100 mm", "compressive_strength": "7.8 MPa", "modulus": "9800 MPa", "force": "1 kN"}
    loads = [_run("J-6604", length=f"{length / 10} m", **column)["capacity"] for length in range(5, 50)]
    assert loads == sorted(loads, reverse=True)
    member = {"member_thickness": "50 mm", "member_width": "200 mm"} | {
        k: v for k, v in column.items() if k != "least_side"
    }
    loads = [_run("J-6606", length=f"{length / 10} m", **member)["capacity"] for length in range(5, 40)]
    assert loads == sorted(loads, reverse=True)


def test_indian_box_beam_becomes_a_solid_one():
    beam = {"depth": "400 mm", "width": "150 mm", "span": "6 m", "dead_load": "3 kN", "live_load": "7 kN"}
    beam |= {"bending_strength": "12 MPa", "modulus": "9800 MPa"}
    solid = _run("J-6601", **beam)
    box = _run("J-6601", shape="box", flange_thickness="199.99 mm", web_thickness="75 mm", **beam)
    assert box["inertia"] == pytest.approx(solid["inertia"], rel=1e-6)
    assert box["bending_stress"] == pytest.approx(solid["bending_stress"], rel=1e-6)


def test_indian_bearing_at_an_angle_is_the_hankinson_strength():
    strengths = {"angle": "35 deg"}
    bearing = _run(
        "J-6603",
        force="1 kN",
        width="50 mm",
        length="50 mm",
        bearing_strength="2.5 MPa",
        compressive_strength="7.8 MPa",
        **strengths,
    )
    curve = _run("J-5303", strength_along="7.8 MPa", strength_across="2.5 MPa", **strengths)
    assert bearing["permissible_stress"] == pytest.approx(curve["strength"], rel=1e-12)


def test_nds_stability_factors_stay_between_zero_and_one():
    post = {"depth": "5.5 in", "compressive_strength": "1000 psi", "modulus_min": "470000 psi", "force": "1 kN"}
    factors = [_run("J-6703", length_strong=f"{length} ft", **post)["stability_factor"] for length in range(1, 23)]
    assert factors == sorted(factors, reverse=True)
    assert 0.99 < factors[0] < 1.0
    beam = {"width": "1.5 in", "depth": "11.25 in", "moment": "1 kN*m", "bending_strength": "1000 psi"}
    beam |= {"modulus_min": "580000 psi", "loading": "end_moments"}
    factors = [_run("J-6701", unsupported_length=f"{length} ft", **beam)["stability_factor"] for length in range(1, 23)]
    assert factors == sorted(factors, reverse=True)
    assert factors[0] < 1.0


def test_nds_eccentric_load_without_eccentricity_is_the_plain_interaction():
    member = {
        "action": "compression",
        "depth": "7.5 in",
        "width": "5.5 in",
        "force": "40 kN",
        "axial_strength": "700 psi",
    }
    member |= {"bending_strength_edge": "1300 psi", "bending_strength_flat": "1300 psi", "modulus_min": "470000 psi"}
    member |= {"length_strong": "12 ft", "length_weak": "12 ft", "moment_edge": "1 kN*m"}
    plain = _run("J-6704", **member)["interaction"]
    assert _run("J-6704", eccentricity_edge="0.001 mm", **member)["interaction"] == pytest.approx(plain, rel=1e-4)
    assert _run("J-6704", eccentricity_edge="10 mm", **member)["interaction"] > plain


def test_nds_yield_limit_falls_with_the_angle_and_is_symmetric():
    bolt = {"diameter": "0.75 in", "main_length": "3 in", "side_length": "3 in", "yield_strength": "45000 psi"}
    values = [
        _run("J-7501", main_gravity=0.5, side_angle=f"{a} deg", **bolt)["reference_value"] for a in range(0, 91, 10)
    ]
    assert values == sorted(values, reverse=True)
    one = _run("J-7501", main_gravity=0.5, side_gravity=0.4, **bolt)
    other = _run("J-7501", main_gravity=0.4, side_gravity=0.5, **bolt)
    assert one["reference_value"] == pytest.approx(other["reference_value"], rel=1e-9)
    assert one["mode_3m"] == pytest.approx(other["mode_3s"], rel=1e-9)


def test_nds_group_action_tends_to_one_for_stiff_members():
    row = {"reference_value": "5 kN", "diameter": "20 mm", "in_row": 8, "spacing": "80 mm", "end_distance": "140 mm"}
    row |= {"loading": "tension", "main_modulus": "10 GPa", "side_modulus": "10 GPa"}
    factors = [
        _run("J-7504", main_area=f"{area} mm**2", side_area=f"{area} mm**2", **row)["group_factor"]
        for area in (1e3, 1e4, 1e6, 1e12)
    ]
    assert factors == sorted(factors)
    assert factors[-1] == pytest.approx(1.0, abs=1e-6)


def test_sdpws_deflection_terms_match_beam_theory():
    # A diaphragm is a beam with I = A*W**2/2 and shear stiffness G_a*W.
    w, length, width, area, modulus, stiffness = 3.0, 20.0, 10.0, 6000.0, 11.0, 2.5
    common = {"load": "wind", "nominal_shear": "20 kN/m", "length": f"{length} m", "width": f"{width} m"}
    common |= {"chord_area": f"{area} mm**2", "modulus": f"{modulus} GPa", "stiffness": f"{stiffness} kN/mm"}
    inertia = area * (width * 1e3) ** 2 / 2
    long = length * 1e3
    rigid = modulus * 1e3 * inertia
    span = _run("J-8205", line_load=f"{w} kN/m", **common)
    assert span["bending_part"] == pytest.approx(5 * w * long**4 / (384 * rigid), rel=1e-9)
    assert span["shear_part"] == pytest.approx(w * long**2 / 8 / (stiffness * 1e3 * width * 1e3), rel=1e-9)
    free = _run("J-8205", case="cantilever", line_load=f"{w} kN/m", **common)
    assert free["bending_part"] == pytest.approx(w * long**4 / (8 * rigid), rel=1e-9)
    end = _run("J-8205", case="cantilever_end", end_load="30 kN", **common)
    assert end["bending_part"] == pytest.approx(30e3 * long**3 / (3 * rigid), rel=1e-9)


def test_sdpws_perforated_wall_without_openings_equals_a_plain_wall():
    wall = {"load": "seismic", "nominal_shear": "15 kN/m", "height": "2.5 m", "force": "10 kN"}
    plain = _run("J-8204", length="5 m", **wall)
    holes = _run("J-8206", wall_length="5 m", opening_area="0 m**2", segments=1, segment_length="5 m", **wall)
    assert holes["design_shear"] == pytest.approx(plain["design_shear"], rel=1e-12)


def test_fds_strength_falls_with_time():
    beam = {"width": "200 mm", "depth": "400 mm", "bending_strength": "12 MPa", "beam_length": "6 m"}
    strengths = [
        _run("J-9013", time=f"{t} min", modulus_min="4000 MPa", **beam)["moment_strength"] for t in range(10, 121, 10)
    ]
    assert strengths == sorted(strengths, reverse=True)


def test_nds_i_joist_deflection_matches_shear_flexible_beam():
    # With a very stiff web the joist is a plain beam, and shear adds 8M/K.
    joist = {"span": "5 m", "line_load": "2 kN/m", "moment_resistance": "20 kN*m", "shear_resistance": "20 kN"}
    joist |= {"bending_stiffness": "600 kN*m**2"}
    stiff = _run("J-6708", shear_coefficient="1e12 kN", **joist)
    soft = _run("J-6708", shear_coefficient="3e4 kN", **joist)
    assert stiff["deflection"] == pytest.approx(1e3 * 5 * 2 * 5**4 / (384 * 600), rel=1e-6)
    assert soft["deflection"] - stiff["deflection"] == pytest.approx(1e3 * 8 * soft["moment"] / 3e4, rel=1e-6)


def test_nds_built_up_column_with_braced_faces_equals_solid_column():
    column = {"compressive_strength": "9 MPa", "modulus_min": "3500 MPa"}
    built = _run(
        "J-6707",
        joint="nailed",
        layers=3,
        thickness="38.1 mm",
        width="140 mm",
        length_wide="3 m",
        length_thin="0.1 m",
        **column,
    )
    solid = _run(
        "J-6703", depth="140 mm", width="114.3 mm", length_strong="3 m", length_weak="0.1 m", force="1 kN", **column
    )
    assert built["design_load"] == pytest.approx(solid["design_load"], rel=1e-9)


def test_nds_connector_strength_is_smooth_at_zero_cut_angle():
    ring = {"connector": "split_ring_4", "parallel_value": "23 kN", "cross_value": "16 kN", "species_group": "B"}
    side = _run("J-7505", angle="35 deg", **ring)
    cut = _run("J-7505", angle="35 deg", cut_angle="0.001 deg", **ring)
    assert cut["unit_value"] == pytest.approx(side["unit_value"], rel=1e-6)


def test_is_nailed_joint_needs_match_nails_that_fit():
    joint = _run("J-7401", force="9 kN", nail_strength="1.4 kN")
    layout = _run("J-7402", diameter="4 mm", joint="node", width="100 mm", chord_depth="120 mm", nails=joint["needed"])
    assert layout["fit"] >= joint["needed"] == 7
    assert layout["least_size"] <= 120.0


def test_is_floor_joist_equals_beam_check():
    joist = {"span": "3 m", "width": "60 mm", "depth": "200 mm", "bending_strength": "12 MPa", "modulus": "9800 MPa"}
    floor = _run(
        "J-8504", spacing="400 mm", dead_load="0.5 kN/m**2", live_load="2 kN/m**2", shear_strength="0.64 MPa", **joist
    )
    beam = _run("J-6601", dead_load="0.6 kN", live_load="2.4 kN", **joist)
    assert floor["bending_stress"] == pytest.approx(beam["bending_stress"], rel=1e-9)
    assert floor["deflection"] == pytest.approx(beam["deflection"], rel=1e-9)


def test_is_truss_with_level_chords_is_a_beam():
    truss = _run(
        "J-8113", shape="parallel", span="12 m", height="1.5 m", panels=8, truss_spacing="3 m", roof_load="1 kN/m**2"
    )
    assert truss["top_chord_force"] == pytest.approx(3.0 * 12.0**2 / 8.0 / 1.5, rel=1e-9)


def test_inclined_bearing_ends_at_the_two_strengths():
    shared = dict(force="10 kN", width="100 mm", length="100 mm", bearing_factor=1.5)
    shared |= dict(compressive_strength="13 MPa", bearing_strength_90="1.6 MPa")
    assert _run("J-6402", angle="0 deg", **shared)["strength"] == pytest.approx(13.0, rel=1e-12)
    assert _run("J-6402", angle="90 deg", **shared)["strength"] == pytest.approx(1.5 * 1.6, rel=1e-12)


def test_tapered_beam_with_half_the_depth_at_the_end_is_worst_at_a_quarter():
    out = _run(
        "J-6408",
        shape="double",
        width="190 mm",
        end_depth="600 mm",
        largest_depth="1200 mm",
        span="20 m",
        load="10 kN/m",
        bending_strength="19.2 MPa",
        shear_strength="2.2 MPa",
        bearing_strength_90="1.6 MPa",
    )
    assert out["critical_position"] == pytest.approx(5.0, rel=1e-12)
    assert out["critical_depth"] == pytest.approx(900.0, rel=1e-12)


def test_jointed_column_with_stiff_joints_is_a_solid_section():
    shared = dict(timber="solid", flange_width="100 mm", flange_depth="50 mm", web_width="100 mm", web_depth="100 mm")
    shared |= dict(buckling_length="4 m", modulus="11000 MPa", modulus_5="7400 MPa", compressive_strength="13 MPa")
    shared |= dict(compressive_strength_k="21 MPa", spacing="10 mm")
    stiff = _run("J-6504", slip_modulus="1000000 N/mm", **shared)
    soft = _run("J-6504", slip_modulus="500 N/mm", **shared)
    solid = 100.0 * 200.0**3 / 12.0
    assert solid * 0.99 < stiff["effective_inertia"] < solid
    assert soft["effective_inertia"] < stiff["effective_inertia"]


def test_thick_timber_gives_two_hinges_in_every_shear_plane():
    shared = dict(embedment="28 MPa", diameter="12 mm", yield_moment="69000 N*mm", modification_factor=0.8)
    out = _run("J-7209", plates=3, outer_timber="150 mm", inner_timber="150 mm", **shared)
    assert (out["outer_mode"], out["inner_mode"]) == (8, 11)
    assert out["dowel_capacity"] == pytest.approx(6 * out["outer_capacity"], rel=1e-12)
    assert out["compatible_capacity"] == pytest.approx(out["dowel_capacity"], rel=1e-12)


def test_multiple_shear_repeats_the_joint_with_equal_members():
    shared = dict(diameter="16 mm", yield_strength="235 MPa")
    row = dict(thickness="50 mm", embedment="30 MPa")
    main = dict(side_thickness="50 mm", main_thickness="50 mm", side_embedment="30 MPa", main_embedment="30 MPa")
    three = _run("J-7007", members=[row] * 3, **shared)
    four = _run("J-7007", members=[row] * 4, **shared)
    assert three["capacity"] == pytest.approx(_run("J-7004", joint="double", **main, **shared)["capacity"], rel=1e-12)
    single = _run("J-7004", joint="single", **main, **shared)["capacity"]
    assert four["capacity"] == pytest.approx(3.0 * single, rel=1e-12)


def test_glulam_beam_column_without_a_moment_is_the_square_of_the_column_check():
    shared = dict(force="300 kN", width="200 mm", depth="300 mm", compressive_strength="18 MPa", modulus="9500 MPa")
    shared |= dict(effective_length_depth="4 m", effective_length_width="4 m")
    column = _run("J-6006", **shared)["utilization"]
    both = _run("J-6203", bending_strength="21 MPa", bending_strength_width="19 MPa", **shared)
    assert both["utilization"] == pytest.approx(column**2, rel=1e-12)


def test_equivalent_depth_of_a_tapered_glulam_beam_is_close_to_the_integration():
    shared = dict(width="200 mm", end_depth="600 mm", span="16 m", line_load="8 kN/m", modulus="9500 MPa")
    for shape, largest in (("double", 1200), ("double", 1800), ("single", 1200), ("single", 1800)):
        out = _run("J-6302", shape=shape, largest_depth=f"{largest} mm", **shared)
        assert out["deflection"] == pytest.approx(out["exact_deflection"], rel=0.06)


def test_cross_laminated_wall_loses_little_to_shear_when_it_is_stiff_in_shear():
    wall = dict(height="3 m", effective_stiffness="900 kN*m**2/m", parallel_area="70000 mm**2/m")
    out = _run("J-8304", shear_stiffness="1e9 kN/m", compressive_strength="12 MPa", load="100 kN/m", **wall)
    assert out["apparent_stiffness"] == pytest.approx(900.0, rel=1e-5)


def test_ends_of_a_historic_beam_stack_do_not_change_the_total():
    beams = [{"depth": "300 mm", "width": "200 mm"}, {"depth": "400 mm", "width": "250 mm"}]
    out = _run("J-9302", beams=beams, moment="60 kN*m", bending_strength="11 MPa")
    assert out["critical_share"] + (1.0 - out["lowest_share"]) == pytest.approx(1.0)


def test_prescriptive_walls_ignore_the_order_of_wind_rows_below_the_first():
    house = dict(storeys=2, floor_area="120 m**2", facing_length="12 m", intensity="6")
    calm = _run("J-8001", wind_pressure="0.1 kPa", **house)
    first = _run("J-8001", wind_pressure="0.3 kPa", **house)
    assert calm["wind_length"] == pytest.approx(first["wind_length"])


def test_stiff_base_without_its_own_mass_keeps_the_roof_force():
    out = _run("J-9103", roof_weight="200 kN", wall_weight="1e-6 kN", top_force="80 kN")
    assert out["roof_force"] == pytest.approx(80.0, rel=1e-6)


def test_spaced_column_with_stiff_joints_is_at_least_as_strong():
    column = dict(
        timber="solid", shafts=2, shaft_width="200 mm", shaft_depth="60 mm", clear_distance="60 mm", length="3.6 m",
        pack_spacing="0.9 m", pack_length="150 mm", compressive_strength="13 MPa", compressive_strength_k="21 MPa",
        modulus_5="7400 MPa", axial_force="40 kN",
    )  # fmt: skip
    glued = _run("J-6505", connection="packs_glued", **column)
    nailed = _run("J-6505", connection="packs_nailed", **column)
    assert glued["capacity_z"] > nailed["capacity_z"]


def test_wheel_in_the_middle_of_a_long_span_acts_like_a_point_load():
    out = _run(
        "J-8403", deck="glued_laminated", deck_depth="200 mm", wheel_width="300 mm", wheel_length="200 mm",
        wheel_load="50 kN", span="1000 m",
    )  # fmt: skip
    assert out["moment"] == pytest.approx(50.0 * 1000.0 / 4.0, rel=1e-3)


def test_char_in_a_natural_fire_never_shrinks_and_has_no_jumps():
    fire = dict(
        opening_factor="0.06 m**0.5", absorptivity="1160 J/(m**2*s**0.5*K)", fire_load="100 MJ/m**2",
        width="300 mm", depth="600 mm",
    )  # fmt: skip
    depths = [_run("J-9009", time=f"{t / 2} min", **fire)["char_depth"] for t in range(1, 160)]
    steps = [b - a for a, b in zip(depths, depths[1:], strict=False)]
    assert min(steps) >= 0.0
    assert max(steps) < 0.8


def test_design_forces_of_an_alternating_joint_swap_with_the_loads():
    one = _run("J-7214", tension="12 kN", compression="7 kN")
    two = _run("J-7214", tension="7 kN", compression="12 kN")
    assert one["design_tension"] == two["design_compression"]


def test_test_series_gets_a_lower_factor_with_more_pieces():
    factors = [
        _run("J-5008", strengths=[{"strength": f"{40 + i % 2} MPa"} for i in range(n)])["factor"]
        for n in (10, 20, 100, 300)
    ]
    assert factors == sorted(factors, reverse=True)
    assert factors[-1] > 1.645


def test_dovetail_without_flare_would_hold_nothing():
    tenon = dict(
        shape="dovetail", shear_force="5 kN", neck_width="70 mm", length="80 mm", height="240 mm",
        bending_strength="11 MPa", shear_strength="1.2 MPa", compressive_strength="10 MPa", bearing_strength="2.9 MPa",
    )  # fmt: skip
    small = _run("J-7601", end_width="70.01 mm", **tenon)["pull_capacity"]
    assert small < 0.01 < _run("J-7601", end_width="90 mm", **tenon)["pull_capacity"]


def test_channel_and_beam_share_the_whole_moment():
    out = _run(
        "J-9306", moment_before="3 kN*m", moment_after="9 kN*m", width="150 mm", depth="220 mm",
        wood_modulus="8000 MPa", bending_strength="11 MPa", steel_inertia="900000 mm**4",
        steel_section_modulus="20000 mm**3", steel_width="160 mm", steel_strength="215 MPa",
    )  # fmt: skip
    assert out["wood_moment"] + out["steel_moment"] == pytest.approx(12.0)


def test_weakest_section_of_a_pole_matches_the_rule_of_the_code_for_one_load():
    # a single load at the top of a long taper: the weakest section has 1.5 times the diameter at the load
    out = _run(
        "J-9402", height="10 m", ground_diameter="300 mm", top_diameter="100 mm", wind_pressure="0.000001 kPa",
        wires=[{"height": "10 m", "wind": "5 N/m", "number": 2}], span_left="50 m", span_right="50 m",
        rupture="50 MPa",
    )  # fmt: skip
    assert 0.3 - 0.02 * out["critical_height"] == pytest.approx(0.15, abs=0.001)


def test_sound_post_keeps_its_whole_strength():
    out = _run(
        "J-9305", load="50 kN", diameter="250 mm", effective_length="3.5 m", post_height="3.5 m",
        compressive_strength="10 MPa", wood="strong",
    )  # fmt: skip
    assert out["share_left"] == pytest.approx(1.0)


def test_truss_chord_moment_grows_where_the_heel_joint_gets_longer():
    chord = dict(
        chord="triangular", panels=2, load="1.5 kN/m", panel_length="2.1 m", neighbour_length="2.1 m",
        chord_angle="18 deg", heel_panel="this", bearing="89 mm",
    )  # fmt: skip
    outs = [_run("J-8112", scarf=f"{0.2 + 0.1 * k} m", **chord) for k in range(9)]
    assert [o["mid_moment"] for o in outs] == sorted(o["mid_moment"] for o in outs)
    assert outs[0]["point_moment"] == outs[4]["point_moment"] < outs[-1]["point_moment"]


def test_old_truss_specification_is_marked():
    from calcbasis import api

    for name in ("J-7508", "J-8112"):
        assert "ANSI/TPI 1-2022" in str(api.describe_calculation(f"mechanical/{name}")["edition_notice"])
