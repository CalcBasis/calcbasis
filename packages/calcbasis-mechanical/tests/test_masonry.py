"""Masonry calculations checked against each other and against the formulas behind the tables."""

import math
import re

import calcbasis_mechanical  # noqa: F401
import pytest
from calcbasis import api, default_registry
from calcbasis_mechanical.masonry import _common as rules


def _run(calc, **inputs):
    result = api.run_calculation(f"mechanical/{calc}", inputs)
    assert result["status"] == "ok", result
    return {k: v["value"] for k, v in {**result["results"], **result["intermediates"]}.items()}


def _number(grade):
    return 0.0 if grade == "fresh" else float(grade.lstrip("MU"))


@pytest.mark.parametrize("brick", tuple(rules.BRICKS))
def test_brick_table_follows_the_mean_strength(brick):
    """Appendix B: f_m = 0.78·√f_1·(1 + 0.07·f_2)·k_2 and f = f_m·(1 − 1.645·0.17)/1.6."""
    for unit, row in rules.BRICKS[brick].items():
        for mortar, value in row.items():
            f1, f2 = _number(unit), _number(mortar)
            mean = 0.78 * math.sqrt(f1) * (1.0 + 0.07 * f2) * (0.6 + 0.4 * f2 if f2 < 1.0 else 1.0)
            assert value == pytest.approx(mean * (1.0 - 1.645 * 0.17) / 1.6, abs=0.015), (unit, mortar)


def test_block_table_follows_the_mean_strength():
    """Appendix B: f_m = 0.46·f_1^0.9·(1 + 0.07·f_2)·k_2 with its two factors for strong units and mortar."""
    for unit, row in rules.ALIGNED_BLOCK.items():
        for mortar, value in row.items():
            f1, f2 = _number(unit), _number(mortar)
            mean = 0.46 * f1**0.9 * (1.0 + 0.07 * f2) * (0.8 if f2 == 0.0 else 1.0)
            mean *= (1.1 - 0.01 * f2 if f2 > 10.0 else 1.0) * (0.95 if f1 == 20.0 else 1.0)
            assert value == pytest.approx(mean * (1.0 - 1.645 * 0.17) / 1.6, abs=0.02), (unit, mortar)


def test_joint_table_follows_the_mean_strength():
    """Appendix B: every strength grows with √f_2; spread 0.20, for rubble 0.26."""
    factors = {
        "fired_brick": (0.141, 0.250, 0.125, 0.125),
        "concrete_brick": (0.141, 0.250, 0.125, 0.125),
        "autoclaved_brick": (0.09, 0.18, 0.09, 0.09),
        "block": (0.069, 0.081, 0.056, 0.069),
        "rubble": (0.075, 0.113, None, 0.188),
    }
    for kind, rows in rules.JOINT_STRENGTH.items():
        spread = 0.26 if kind == "rubble" else 0.20
        for mortar, values in rows.items():
            for factor, value in zip(factors[kind], values, strict=True):
                assert (factor is None) == (value is None)
                if value is not None:
                    mean = factor * math.sqrt(_number(mortar))
                    assert value == pytest.approx(mean * (1.0 - 1.645 * spread) / 1.6, abs=0.011), (kind, mortar)


def test_full_width_pier_is_a_rectangle():
    """A T section whose flange is as wide as its web must agree with the rectangle of thickness h_T."""
    common = {"force": "100 kN", "effective_height": "4 m", "strength": "2 MPa", "masonry": "fired_brick"}
    tee = _run(
        "J-2003",
        flange_width="1000 mm",
        wall_thickness="240 mm",
        pilaster_width="1000 mm",
        total_depth="490 mm",
        eccentricity="50 mm",
        **common,
    )
    thick = tee["equivalent_thickness"]
    plain = _run("J-2001", height=f"{thick} mm", width=f"{490000.0 / thick} mm", eccentricity="50 mm", **common)
    assert tee["capacity"] == pytest.approx(plain["capacity"], rel=1e-9)


def test_section_of_a_pilaster_wall_is_the_same_in_both_calculations():
    shape = {"wall_thickness": "240 mm", "pilaster_width": "370 mm", "total_depth": "620 mm"}
    section = _run("J-1305", building="several", pilaster_spacing="4 m", pier_width="1.8 m", **shape)
    check = _run(
        "J-2003",
        force="10 kN",
        flange_width="1800 mm",
        effective_height="4 m",
        strength="2 MPa",
        masonry="fired_brick",
        **shape,
    )
    for name in ("area", "flange_distance", "pilaster_distance", "equivalent_thickness"):
        assert section[name] == pytest.approx(check[name], rel=1e-9)


def test_effective_height_agrees_between_the_calculations():
    for spacing in (2.5, 4.0, 5.5, 7.0, 9.0):
        alone = _run("J-1403", member="wall", height="3.5 m", wall_spacing=f"{spacing} m")["effective_height"]
        wall = _run(
            "J-1402",
            stiffener="tie_column",
            wall_height="3.5 m",
            cross_wall_spacing="12 m",
            stiffener_spacing=f"{spacing} m",
            wall_thickness="240 mm",
            column_width="240 mm",
            mortar="M5",
        )
        assert wall["panel_effective_height"] == pytest.approx(alone, rel=1e-9)


def test_effective_height_has_no_jump():
    for spacing in (3.5, 7.0):
        low, high = (
            _run("J-1403", member="wall", height="3.5 m", wall_spacing=f"{spacing + step} m")["effective_height"]
            for step in (-1e-6, 1e-6)
        )
        assert low == pytest.approx(high, rel=1e-5)


def test_capacity_falls_with_slenderness_and_eccentricity():
    def capacity(height, offset):
        return _run(
            "J-2001",
            force="1 kN",
            height="370 mm",
            width="1000 mm",
            effective_height=f"{height} m",
            eccentricity=f"{offset} mm",
            strength="2 MPa",
            masonry="fired_brick",
        )["capacity"]

    for offset in (0, 40, 110):
        values = [capacity(h, offset) for h in (0.5, 1.0, 1.5, 3.0, 6.0, 9.0)]
        assert values == sorted(values, reverse=True)
    values = [capacity(3.0, offset) for offset in range(0, 111, 10)]
    assert values == sorted(values, reverse=True)


def test_grout_adds_strength_up_to_twice_the_plain_masonry():
    plain = _run("J-1002", block="aligned", block_grade="MU10", mortar="M10")["strength"]
    filled = [
        _run("J-1003", block_grade="MU10", mortar="M10", grout="Cb20", void_ratio=0.46, grouted_share=share)["strength"]
        for share in (0.33, 0.5, 0.75, 1.0)
    ]
    assert plain < filled[0]
    assert filled == sorted(filled)
    assert max(filled) <= 2.0 * plain + 1e-9


def test_lower_of_both_shear_cases():
    wall = {
        "shear_force": "1 kN",
        "area": "1 m**2",
        "shear_strength": "0.1 MPa",
        "strength": "2 MPa",
        "masonry": "block",
    }
    for stress in (0.0, 0.4, 0.9, 1.6):
        a, b, low = (
            _run("J-2203", permanent_stress=f"{stress} MPa", load_factor=case, **wall)["capacity"]
            for case in ("1.2", "1.35", "lower_of_both")
        )
        assert low == pytest.approx(min(a, b), rel=1e-12)


BALCONY = {"projection": "1.4 m", "beam_depth": "350 mm", "line_load": "9 kN/m", "tip_load": "4 kN"}


@pytest.mark.parametrize("tail", [0.7, 0.8, 1.5, 3.0])
@pytest.mark.parametrize("support", ["wall", "post"])
def test_balcony_moment_is_the_same_in_both_checks(tail, support):
    common = {**BALCONY, "embedment": f"{tail} m", "support": support}
    tipping = _run("J-3009", wall_weight="5 kN/m**2", wall_height="2.8 m", **common)
    bearing = _run("J-3010", beam_width="240 mm", strength="1.5 MPa", wall_shape="tee", **common)
    assert tipping["overturning_moment"] == pytest.approx(bearing["maximum_moment"], rel=1e-12)
    assert tipping["tipping_distance"] == pytest.approx(bearing["tipping_distance"], rel=1e-12)


def test_composite_wall_with_rare_columns_nears_the_plain_wall():
    wall = _run(
        "J-3204",
        force="1 kN",
        spacing="60 m",
        column_width="240 mm",
        wall_thickness="240 mm",
        effective_height="3.36 m",
        strength="1.5 MPa",
        concrete="C20",
        bar_area="452 mm**2",
    )
    plain = _run(
        "J-2001",
        force="1 kN",
        height="240 mm",
        width="60000 mm",
        effective_height="3.36 m",
        strength="1.5 MPa",
        masonry="fired_brick",
    )
    assert wall["capacity"] == pytest.approx(plain["capacity"], rel=0.02)


SHEAR_WALL = {
    "wall_length": "3000 mm",
    "wall_thickness": "190 mm",
    "strength": "5.66 MPa",
    "height": "3 m",
    "tension_bars": "942 mm**2",
    "compression_bars": "942 mm**2",
    "distributed_ratio": 0.0015,
}


@pytest.mark.parametrize("force", [150, 600, 1300, 1700, 2200])
def test_shear_wall_is_used_up_at_its_moment_capacity(force):
    capacity = _run("J-3302", force=f"{force} kN", moment="0 kN*m", **SHEAR_WALL)["moment_capacity"]
    if capacity > 0.05 * 3.0 * force:
        full = _run("J-3302", force=f"{force} kN", moment=f"{capacity} kN*m", **SHEAR_WALL)
        assert full["utilization"] == pytest.approx(1.0, rel=1e-9)


def test_shear_wall_passes_through_all_three_modes():
    modes = [
        _run("J-3302", force=f"{force} kN", moment="0 kN*m", **SHEAR_WALL)["mode"] for force in range(100, 2400, 100)
    ]
    assert modes == sorted(modes, key=lambda mode: (2, 1, 3).index(mode))
    assert set(modes) == {1, 2, 3}


# Printed in Annex E of EN 1996-1-1 for h/l = 0.5, 1.0 and 2.0, at an orthogonal ratio of 0.5 or 1.0.
ANNEX_E = [
    ({"top": "free"}, 1.0, (0.045, 0.071, 0.094)),
    ({"top": "free", "left": "continuous"}, 1.0, (0.035, 0.053, 0.068)),
    ({}, 1.0, (0.018, 0.042, 0.071)),
    ({"right": "free", "left": "continuous"}, 1.0, (0.021, 0.056, 0.123)),
    ({"right": "free"}, 0.5, (0.042, 0.113, 0.280)),
]


@pytest.mark.parametrize("edges, ratio, printed", ANNEX_E)
def test_yield_lines_give_the_coefficients_of_annex_e(edges, ratio, printed):
    for height, value in zip((2.0, 4.0, 8.0), printed, strict=True):
        found = _run(
            "J-2404",
            load="0.01 kN/m**2",
            wall_length="4 m",
            height=f"{height} m",
            wall_thickness="200 mm",
            strength_bed=f"{0.4 * ratio} MPa",
            strength_across="0.4 MPa",
            material_factor=2.0,
            **edges,
        )["coefficient_across"]
        assert found == pytest.approx(value, abs=0.0015)


@pytest.mark.parametrize("moment", [0, 200, 400, 480])
@pytest.mark.parametrize("joints", ["filled", "unfilled"])
def test_eurocode_shear_wall_uses_the_strength_of_its_bed_joints(moment, joints):
    wall = _run(
        "J-2403",
        shear_force="1 kN",
        vertical_force="300 kN",
        moment=f"{moment} kN*m",
        wall_length="4 m",
        wall_thickness="200 mm",
        initial_strength="0.2 MPa",
        unit_strength="10 MPa",
        material_factor=2.0,
        perpend_joints=joints,
    )
    strength = _run(
        "J-1103",
        unit_material="clay",
        mortar="general",
        mortar_strength="5 MPa",
        compressive_stress=f"{wall['mean_stress']} MPa",
        unit_strength="10 MPa",
        joints=joints,
    )["shear_strength"]
    assert wall["shear_strength"] == pytest.approx(strength, rel=1e-9)
    assert wall["capacity"] == pytest.approx(strength / 2.0 * 200.0 * wall["compressed_length"], rel=1e-9)
    assert wall["mean_stress"] <= wall["edge_stress"] * (1.0 + 1e-12)


@pytest.mark.parametrize("eccentricity", [0, 5, 20, 30, 50])
def test_indian_wall_uses_the_permissible_stress_of_its_masonry(eccentricity):
    masonry = {"mortar": "M2", "unit_strength": "9 MPa", "unit_shape": 1.0, "slenderness": 13.0}
    wall = _run(
        "J-2501",
        load="50 kN",
        length="700 mm",
        thickness="230 mm",
        eccentricity=f"{eccentricity} mm",
        **masonry,
    )
    stress = _run("J-1108", area="0.161 m**2", eccentricity_ratio=eccentricity / 230.0, **masonry)
    increase = 1.25 if eccentricity > 230 / 24 else 1.0
    assert wall["permissible_stress"] == pytest.approx(increase * stress["permissible_stress"], rel=1e-9)
    assert wall["capacity"] * wall["utilization"] == pytest.approx(50.0, rel=1e-9)


def test_indian_free_standing_wall_uses_the_permissible_tension():
    for mortar in ("H1", "M1", "M2", "M3"):
        wall = _run(
            "J-2503",
            wind_pressure="0.3 kN/m**2",
            height="1 m",
            thickness="230 mm",
            unit_weight="20 kN/m**3",
            mortar=mortar,
        )
        allowed = _run("J-1109", mortar=mortar, unit_strength="10 MPa", dead_load_stress="0 MPa")
        assert wall["permissible_tension"] == allowed["tension_across"]


def test_storey_shear_is_shared_completely():
    rows = [
        {"height": "3 m", "length": "6 m", "thickness": "240 mm", "count": 3, "gravity": 300},
        {"height": "3 m", "length": "2 m", "thickness": "370 mm", "count": 2, "gravity": 100},
        {"height": "3 m", "length": "0.7 m", "thickness": "240 mm", "gravity": 50},
    ]
    for floor in ("rigid", "semi_rigid", "flexible"):
        shares = [_run("J-4003", storey_shear="900 kN", floor=floor, walls=rows, wall=i)["share"] for i in (1, 2, 3)]
        assert 3 * shares[0] + 2 * shares[1] + shares[2] == pytest.approx(1.0, rel=1e-12)


@pytest.mark.parametrize("masonry", ("brick", "block"))
def test_seismic_table_follows_the_commentary(masonry):
    for ratio in (1.0, 3.0, 5.0, 7.0, 10.0, 12.0):
        got = _run("J-4004", masonry=masonry, shear_strength="0.1 MPa", stress=f"{0.1 * ratio} MPa")
        assert got["stress_factor"] == pytest.approx(got["theory_factor"], rel=0.03), ratio


def test_pier_stiffness_agrees_with_the_shares():
    pier = {"height": "3 m", "thickness": "240 mm"}
    stiff = [_run("J-4002", length=f"{b} m", modulus="2000 MPa", **pier)["stiffness"] for b in (5, 2)]
    share = _run("J-4003", storey_shear="1 kN", floor="rigid", walls=[{**pier, "length": f"{b} m"} for b in (5, 2)])
    assert share["share"] == pytest.approx(stiff[0] / sum(stiff), rel=1e-12)


def test_layered_section_obeys_the_second_equation_of_the_code():
    # equation 5.2.2-2, moments about the far bars, was not used in the solution
    data = {
        "force": "100 kN",
        "eccentricity": "300 mm",
        "width": "490 mm",
        "depth": "620 mm",
        "effective_height": "4.2 m",
        "strength": "1.3 MPa",
        "arrangement": "two_faces",
        "layer_thickness": "60 mm",
        "near_bars": "942 mm**2",
        "far_bars": "942 mm**2",
        "concrete": "C20",
    }
    out = _run("J-4401", **data)
    x, depth, useful = out["compressed_depth"], 740.0, 705.0
    masonry = 1.3 * 490.0 * (x - 60.0)
    concrete = 0.9 * 9.6 * 490.0 * 60.0
    moment = masonry * (useful - (60.0 + x) / 2.0) + concrete * (useful - 30.0) + 300.0 * 942.0 * (useful - 35.0)
    arm = 300.0 + out["extra_eccentricity"] + depth / 2.0 - 35.0
    assert 1000.0 * out["eccentric_resistance"] * arm == pytest.approx(moment, rel=1e-9)


def test_pilaster_as_wide_as_the_wall_is_a_thicker_wall():
    thick = _run(
        "J-4409",
        force="100 kN",
        flange_width="1000 mm",
        wall_thickness="240 mm",
        pilaster_width="1000 mm",
        projection="120 mm",
        effective_height="3.6 m",
        strength="1.3 MPa",
        new_strength="1.3 MPa",
        masonry="fired_brick",
    )
    assert thick["equivalent_thickness"] == pytest.approx(3.5 * 360.0 / 12.0**0.5, rel=1e-12)


def test_mean_strength_gives_the_printed_design_tables():
    for unit, mortar, design in ((10, 10, 1.89), (15, 5, 1.83), (30, 15, 3.94), (20, 2.5, 1.84)):
        out = _run("J-1007", masonry="brick", unit_strength=f"{unit} MPa", mortar_strength=f"{mortar} MPa")
        assert out["design"] == pytest.approx(design, abs=0.015)


def test_mesh_factor_follows_the_printed_table():
    # Table D.0.2 for 0.3 % of steel: rows 4 to 16, columns e/h = 0, 0.05, 0.10, 0.15 and 0.17
    table = {
        4: (0.96, 0.87, 0.76, 0.65, 0.61),
        8: (0.84, 0.74, 0.62, 0.53, 0.49),
        12: (0.71, 0.60, 0.51, 0.43, 0.40),
        16: (0.58, 0.49, 0.41, 0.35, 0.32),
    }
    diameter = math.sqrt(4.0 * 0.003 * 50.0 * 200.0 / (2.0 * math.pi))
    for slender, row in table.items():
        for relative, factor in zip((0.0, 0.05, 0.10, 0.15, 0.17), row, strict=True):
            out = _run(
                "J-3201",
                force="1 kN",
                eccentricity=f"{240 * relative} mm",
                height="240 mm",
                width="1000 mm",
                effective_height=f"{0.24 * slender} m",
                strength="1.69 MPa",
                bar_diameter=f"{diameter} mm",
                mesh_a="50 mm",
                mesh_b="50 mm",
                mesh_spacing="200 mm",
            )
            assert out["factor"] == pytest.approx(factor, abs=0.011), (slender, relative)


def test_biaxial_compression_with_one_eccentricity_is_the_plain_check():
    shared = dict(force="100 kN", width="490 mm", height="490 mm", effective_height="4.2 m", strength="1.5 MPa")
    both = _run("J-2002", eccentricity_b="0 mm", eccentricity_h="80 mm", masonry="fired_brick", **shared)
    one = _run("J-2001", eccentricity="80 mm", masonry="fired_brick", **shared)
    assert both["capacity"] == pytest.approx(one["capacity"], rel=1e-12)


def test_composite_section_obeys_the_second_equation_of_the_code():
    # equation 8.2.4-2, moments about the far bars, was not used in the solution
    out = _run(
        "J-3203",
        force="100 kN",
        eccentricity="500 mm",
        width="490 mm",
        depth="620 mm",
        face_thickness="120 mm",
        face_width="250 mm",
        strength="1.69 MPa",
        effective_height="5 m",
        near_bars="763 mm**2",
        far_bars="763 mm**2",
    )
    x, useful = out["compressed_depth"], 585.0
    masonry = 1.69 * (490.0 * x * (useful - x / 2.0) - 250.0 * 120.0 * (useful - 60.0))
    concrete = 9.6 * 250.0 * 120.0 * (useful - 60.0)
    arm = 500.0 + out["extra_eccentricity"] + 310.0 - 35.0
    assert 1000.0 * out["capacity"] * arm == pytest.approx(masonry + concrete + 270.0 * 763.0 * 550.0, rel=1e-9)


def test_simplified_shear_wall_agrees_with_the_general_check():
    shared = dict(
        shear_force="40 kN",
        vertical_force="260 kN",
        wall_length="3.2 m",
        wall_thickness="200 mm",
        initial_strength="0.15 MPa",
        unit_strength="10 MPa",
        material_factor="2.2",
    )
    for moment in ("0 kN*m", "120 kN*m", "300 kN*m"):
        simple = _run("J-2409", moment=moment, strength="2.5 MPa", **shared)
        general = _run("J-2403", moment=moment, **shared)
        assert simple["capacity"] == pytest.approx(general["capacity"], rel=1e-12)


def test_wall_with_wind_and_load_agrees_with_the_wall_under_vertical_load():
    shared = dict(wall_thickness="150 mm", effective_height="2.6 m", strength="3 MPa", creep_coefficient="1.2")
    wind = _run(
        "J-2406",
        vertical_force="60 kN/m",
        wind_load="0.5 kPa",
        height="2.8 m",
        length="3 m",
        bending_coefficient="0.05",
        strength_ratio="0.7",
        **shared,
    )
    plain = _run(
        "J-2401",
        end_force="60 kN/m",
        end_moment="0 kN",
        middle_force="60 kN/m",
        middle_moment=f"{wind['wind_moment']} kN",
        **shared,
    )
    assert wind["capacity"] == pytest.approx(plain["middle_capacity"], rel=1e-12)


def test_flanged_wall_with_a_flange_as_wide_as_the_web_is_the_rectangular_wall():
    shared = dict(
        wall_length="3000 mm",
        wall_thickness="190 mm",
        strength="6 MPa",
        height="3 m",
        tension_bars="603 mm**2",
        compression_bars="603 mm**2",
        distributed_ratio=0.0015,
    )
    for force, moment in ((400, 700), (1200, 900), (2200, 900)):
        loads = dict(force=f"{force} kN", moment=f"{moment} kN*m")
        flanged = _run("J-3303", shape="T", flange_width="190 mm", flange_thickness="190 mm", **loads, **shared)
        plain = _run("J-3302", **loads, **shared)
        assert flanged["mode"] == plain["mode"]
        assert flanged["utilization"] == pytest.approx(plain["utilization"], rel=1e-6)


def test_aerated_concrete_factor_follows_the_printed_table():
    table = {4: (0.98, 0.90, 0.80, 0.58), 10: (0.87, 0.76, 0.65, 0.46), 20: (0.62, 0.53, 0.44, 0.32)}
    for slender, row in table.items():
        for relative, factor in zip((0.0, 0.05, 0.10, 0.20), row, strict=True):
            out = _run(
                "J-2007",
                force="1 kN",
                depth="250 mm",
                width="1000 mm",
                eccentricity=f"{250 * relative} mm",
                effective_height=f"{0.25 * slender} m",
                strength="1 MPa",
                joints="thin",
            )
            assert out["factor"] == pytest.approx(factor, abs=0.006), (slender, relative)


def test_stiffness_of_a_frame_supported_storey_feeds_the_shear():
    pier = dict(length="8 m", height="2.8 m", thickness="240 mm", modulus="2700 MPa", count=4)
    wall = dict(length="3 m", height="4 m", thickness="200 mm", modulus="30000 MPa", count=2)
    storey = _run("J-4101", intensity="6_7", frame_stiffness="150 kN/mm", base_walls=[wall], upper_piers=[pier])
    shear = _run(
        "J-4102",
        storey_shear="1000 kN",
        stiffness_ratio=storey["ratio"],
        intensity="6_7",
        frame_stiffness="150 kN/mm",
        concrete_stiffness=f"{storey['wall_stiffness']} kN/mm",
        one_wall=f"{storey['wall_stiffness'] / 2} kN/mm",
    )
    assert 1.2 <= shear["increase"] <= 1.5
    assert shear["one_wall_shear"] == pytest.approx(shear["design_shear"] / 2)


def test_seismic_index_reference_rate_follows_the_printed_tables():
    printed = {  # GB 50023-2009, Tables B.0.1-1 and B.0.1-2: M0.4, M1, M2.5, M5, M10
        ("partition", 1, 1): (0.0219, 0.0148, 0.0095, 0.0069, 0.0050),
        ("partition", 4, 3): (0.0513, 0.0358, 0.0240, 0.0179, 0.0131),
        ("cross", 1, 1): (0.0258, 0.0179, 0.0118, 0.0088, 0.0064),
        ("cross", 3, 3): (0.0387, 0.0268, 0.0178, 0.0132, 0.0095),
        ("cross", 3, 1): (0.0528, 0.0388, 0.0275, 0.0213, 0.0161),
        ("cross", 6, 2): (0.0790, 0.0592, 0.0435, 0.0347, 0.0270),
        ("long_opening", 5, 4): (0.0519, 0.0379, 0.0270, 0.0209, 0.0159),
    }
    for (walls, storeys, storey), row in printed.items():
        for mortar, rate in zip(("M0.4", "M1", "M2.5", "M5", "M10"), row, strict=True):
            out = _run(
                "J-4502",
                wall_area="10 m**2",
                floor_area="200 m**2",
                intensity="7",
                wall_type=walls,
                mortar=mortar,
                storeys=storeys,
                storey=storey,
            )
            assert out["reference_rate"] == pytest.approx(rate, rel=0.045), (walls, storeys, storey, mortar)


def test_grubbs_limits_follow_the_published_table():
    published = {5: (1.715, 1.764), 10: (2.290, 2.482), 20: (2.709, 3.001)}  # both sides, 0.05 and 0.01
    for n, (detect, reject) in published.items():
        zones = [{"strength": f"{3 + 0.1 * k} MPa"} for k in range(n)]
        out = _run("J-4512", property="compression", zones=zones)
        assert out["grubbs_detect"] == pytest.approx(detect, abs=1.5e-3)
        assert out["grubbs_reject"] == pytest.approx(reject, abs=1.5e-3)


def test_one_storey_gives_the_same_index_in_both_seismic_calculations():
    old = _run(
        "J-4502",
        wall_area="14 m**2",
        floor_area="180 m**2",
        intensity="8",
        reference_rate_given=0.0275,
        system_factor=0.9,
        local_factor=0.8,
    )
    row = dict(original_index=old["mean_index"], system_factor=0.9, local_factor=0.8)
    assert _run("J-4503", storeys=[row])["lowest_index"] == pytest.approx(old["index"])


def test_least_arch_thickness_follows_the_published_limits():
    # Cocchetti and Rizzi (2020), Table 4, Milankovitch solution: half angle and t/R
    for angle, ratio in ((90, 0.107478), (80, 0.0686505), (70, 0.0412613), (60, 0.0228489)):
        a = math.radians(angle)
        out = _run("J-3701", span=f"{2 * math.sin(a)} m", rise=f"{1 - math.cos(a)} m", thickness="0.2 m")
        assert out["least_thickness"] == pytest.approx(ratio, rel=2e-4), angle


def test_parabolic_arch_under_even_load_is_a_funicular():
    for hinges in ("two", "three"):
        out = _run("J-3704", hinges=hinges, span="20 m", rise="4 m", load="10 kN/m", section="7 m")
        assert out["thrust"] == pytest.approx(125.0, rel=1e-9)
        assert out["section_moment"] == pytest.approx(0.0, abs=1e-6)


def test_lintel_point_load_beside_the_triangle_adds_nothing():
    wall = dict(span="1.2 m", masonry_height="2 m", thickness="230 mm", shorter_side="1 m")
    bare = _run("J-3103", **wall)
    far = _run("J-3103", point_load="30 kN", point_height="0.5 m", point_offset="1.2 m", **wall)
    assert far["moment"] == pytest.approx(bare["moment"])


def test_long_infill_wall_bends_like_a_strip_between_the_floors():
    out = _run(
        "J-2301",
        wind_load="1 kPa",
        length="30 m",
        height="3 m",
        thickness="240 mm",
        bed_strength="0.14 MPa",
        toothed_strength="0.28 MPa",
    )
    assert out["upright_moment"] == pytest.approx(out["design_load"] * 3.0**2 / 8.0, rel=2e-3)


def test_wall_building_category_follows_is_4326():
    # Table 2 of IS 4326: category by zone and storeys, here for ordinary buildings
    wall = dict(storey=1, wall_length="5 m", wall_thickness="230 mm")
    for zone, storeys, category in (("II", 1, 2), ("III", 1, 3), ("IV", 2, 4), ("V", 1, 5)):
        assert _run("J-4203", zone=zone, storeys=storeys, **wall)["category"] == category


def test_no_public_text_shows_a_name_from_the_code():
    """A constant that was meant to be replaced by its text must not reach the pages."""
    for calc in default_registry.latest():
        texts = (*calc.limitations, *calc.assumptions, *calc.formulas)
        assert not [t for t in texts if re.fullmatch(r"[A-Z][A-Z0-9]*(_[A-Z0-9]+)+", t)], calc.id


def test_chase_depth_limits_grow_with_the_wall():
    depths = []
    for wall in (150, 200, 250, 350):
        out = _run("J-2412", chase="horizontal", wall_thickness=f"{wall} mm", depth="5 mm", width="30 mm")
        depths.append(out["max_depth"])
    assert depths == [0.0, 10.0, 15.0, 20.0]


def test_stiff_foundation_leaves_only_the_bending_of_the_core():
    out = _run(
        "J-2413",
        moment="1000 kN*m",
        core_load="2000 kN",
        building_load="8000 kN",
        total_height="12 m",
        core_depth="5 m",
        rotation_stiffness="1e12 kN*m/rad",
    )
    assert out["magnification"] == pytest.approx(1.0, abs=1e-6)
    assert out["eccentricity"] == pytest.approx(out["first_order"] + out["additional"], rel=1e-6)


def test_bonded_tendon_gives_no_less_than_an_unbonded_one():
    section = dict(
        moment="10 kN*m",
        width="1000 mm",
        height="300 mm",
        tendon_depth="200 mm",
        tendon_area="300 mm**2",
        prestress="600 MPa",
        tendon_strength="1300 MPa",
        strength="6 MPa",
        unit_group="group_1",
    )
    loose = _run("J-3406", **section)
    grouted = _run("J-3406", bonded="yes", tendon_modulus="195 GPa", **section)
    assert grouted["tendon_stress"] > loose["tendon_stress"]
    assert grouted["moment_resistance"] > loose["moment_resistance"]


def test_fire_section_with_no_heat_is_the_cold_wall():
    out = _run(
        "J-4302",
        exposure="all_round",
        load="100 kN",
        thickness="300 mm",
        width="400 mm",
        depth_dead="0 mm",
        depth_warm="0 mm",
        strength="5 MPa",
        warm_factor=0.5,
        material="clay",
        effective_height="2.7 m",
        expansion="6e-6 1/K",
    )
    assert out["warm_area"] == pytest.approx(0.0, abs=1e-9)
    assert out["cold_area"] == pytest.approx(120000.0)
    assert out["bowing"] == 0.0


def test_mean_of_equal_cubes_is_the_cube():
    row = {"load": "245 kN"}
    out = _run("J-1008", side="70", cubes=[row, row, row])
    assert out["strength"] == pytest.approx(50.0)
    assert out["grade"] == 50


def test_module_section_does_not_jump_where_the_bars_change_their_stress():
    # equation 5.4.6-3 gives the full stress of the bars at the balanced depth
    wall = dict(check="bending", moment="60 kN*m", depth="400 mm", strength="6 MPa", height="3 m")
    wall |= dict(tension_bars="1005 mm**2", bar_distance="90 mm")
    loads = [_run("J-3309", force=f"{n} kN", **wall) for n in range(150, 400, 5)]
    depths = [o["compression_depth"] for o in loads]
    assert all(0.0 <= b - a < 12.0 for a, b in zip(depths, depths[1:], strict=False))


def test_level_bars_of_a_mesh_never_lower_the_shear_strength():
    wall = dict(shear_force="100 kN", length="4000 mm", thickness="240 mm", seismic_strength="0.16 MPa")
    wall |= dict(stress_factor=1.3, face_thickness="35 mm", mortar_strength="10 MPa", bar_diameter="6 mm", duty="tied")
    wide, close = (_run("J-4007", bar_spacing=s, **wall)["capacity"] for s in ("300 mm", "150 mm"))
    assert close > wide


def test_slice_factor_meets_the_values_of_its_table():
    for shear, factor in ((0.15, 0.35), (0.20, 0.75), (0.25, 0.86), (0.30, 1.0)):
        rows = [{"force": f"{shear * 1000 / 0.95} N", "area": "1000 mm**2"}] * 5
        assert _run("J-4509", method="slice", slices=rows)["weak_factor"] == pytest.approx(factor)


def test_after_fire_strengths_start_from_the_design_tables():
    # GB 50003-2011, Table 3.2.1-1: design strength of fired bricks before a fire
    for brick, mortar, value in ((10, 5, 1.50), (10, 7.5, 1.69), (15, 7.5, 2.07), (20, 10, 2.67), (30, 15, 3.94)):
        given = dict(brick_strength=f"{brick} MPa", mortar_strength=f"{mortar} MPa", brick_share=1, mortar_share=1)
        assert _run("J-4305", **given)["strength"] == pytest.approx(value, abs=0.011)


def test_chimney_bars_grow_with_the_moment_and_shrink_with_the_weight():
    base = dict(outer_diameter="3.6 m", wall="370 mm", height_above="25 m", strength="1.69 MPa", bar_strength="300 MPa")

    def steel(moment, weight):
        return _run("J-4603", seismic_moment=f"{moment} kN*m", wind_moment="900 kN*m", weight=f"{weight} kN", **base)[
            "steel_area"
        ]

    by_moment = [steel(m, 1500) for m in range(1600, 2600, 100)]
    assert all(b > a for a, b in zip(by_moment, by_moment[1:], strict=False))
    by_weight = [steel(1500, w) for w in range(400, 1500, 100)]
    assert all(b < a for a, b in zip(by_weight, by_weight[1:], strict=False))


def test_dome_ring_force_passes_zero_at_the_neutral_angle():
    dome = dict(radius="8 m", thickness="370 mm", weight="7 kPa", snow="0.6 kPa", foot_angle="80 deg")
    turn = _run("J-3705", angle="40 deg", **dome)["neutral_angle"]
    assert _run("J-3705", angle=f"{turn} deg", **dome)["hoop_force"] == pytest.approx(0.0, abs=1e-6)


def test_dam_stress_does_not_jump_where_the_joint_begins_to_open():
    dam = dict(top_width="1 m", base_width="3.2 m", height="6 m", density="24 kN/m**3")
    toes = [_run("J-3706", water_depth=f"{4.5 + 0.02 * k} m", **dam)["toe_stress"] for k in range(40)]
    steps = [b - a for a, b in zip(toes, toes[1:], strict=False)]
    assert all(0.0 < s < 0.02 for s in steps)


def test_mortar_two_grades_short_leaves_no_years():
    wall = dict(environment="II-D", unit_grade=20, age="20 yr", damage="none")
    years = [_run("J-4505", mortar_grade=m, **wall)["remaining_life"] for m in (10, 7.5, 5)]
    assert years == [40.0, 40.0, 0.0]


def test_block_wall_method_gives_the_printed_tables():
    # TM 5-809-3 (1992), Tables 5-2 and 5-4: equivalent thickness in inch and moment of inertia in inch^4
    walls = {
        (5.625, 1.0): {16: (3.70, 204), 24: (3.13, 290), 32: (2.85, 377)},
        (7.625, 1.25): {16: (4.90, 496), 24: (4.10, 702), 32: (3.70, 907), 40: (3.46, 1113), 48: (3.30, 1319)},
        (9.625, 1.375): {16: (5.98, 959), 24: (4.91, 1337), 32: (4.37, 1714), 40: (4.05, 2092), 48: (3.83, 2470)},
        (11.625, 1.5): {16: (7.04, 1640), 24: (5.70, 2260), 32: (5.02, 2879), 40: (4.62, 3499), 48: (4.35, 4119)},
    }
    for (thickness, shell), rows in walls.items():
        for spacing, (solid, inertia) in rows.items():
            out = _run(
                "J-1112", thickness=f"{thickness} inch", face_shell=f"{shell} inch", spacing=f"{spacing} inch",
                masonry_strength="1350 psi",
            )  # fmt: skip
            assert out["equivalent_thickness"] / 25.4 == pytest.approx(solid, abs=0.015)
            assert out["inertia"] / 25.4**4 == pytest.approx(inertia, rel=0.004)


def _bolt(strength, diameter, embedment):
    out = _run(
        "J-3606", tension="0 kN", shear="0 kN", diameter=f"{diameter} inch", embedment=f"{embedment} inch",
        edge_distance="20 inch", masonry_strength=f"{strength} psi", yield_strength="36000 psi",
    )  # fmt: skip
    return {k: out[k] / 0.0044482216 for k in ("masonry_tension", "steel_tension", "allowed_shear")}


def test_anchor_bolt_formulas_give_the_printed_tables():
    # TM 5-809-3 (1992), Tables 5-12 to 5-14, in pounds
    depths = (2, 3, 4, 6, 7, 8, 9, 10)
    tension = {
        1350: (230, 520, 920, 2080, 2830, 3690, 4670, 5770),
        1500: (240, 550, 970, 2190, 2980, 3890, 4930, 6080),
        2000: (280, 630, 1120, 2530, 3440, 4500, 5690, 7024),
        2500: (310, 710, 1260, 2830, 3850, 5030, 6360, 7850),
        3000: (340, 770, 1380, 3100, 4220, 5510, 6970, 8600),
    }
    sizes = (0.625, 0.75, 0.875, 1.0, 1.125)
    shear = {
        1350: (1330, 1730, 1870, 2000, 2120),
        1500: (1330, 1780, 1920, 2050, 2180),
        2000: (1330, 1910, 2060, 2200, 2330),
        2500: (1330, 1910, 2180, 2330, 2470),
        3000: (1330, 1910, 2280, 2440, 2580),
    }
    for strength, row in tension.items():
        for depth, value in zip(depths, row, strict=True):
            assert _bolt(strength, 0.5, depth)["masonry_tension"] == pytest.approx(value, abs=11)
    for strength, row in shear.items():
        for size, value in zip(sizes, row, strict=True):
            assert _bolt(strength, size, 10)["allowed_shear"] == pytest.approx(value, abs=11)
    for size, value in zip(sizes, (2210, 3180, 4330, 5650, 7160), strict=True):
        assert _bolt(1350, size, 10)["steel_tension"] == pytest.approx(value, abs=11)


def test_second_order_deflection_does_not_jump_where_the_wall_cracks():
    wall = dict(
        height="18 ft", thickness="7.625 inch", nominal_thickness="8 inch", face_shell="1.25 inch", spacing="32 inch",
        effective_depth="3.81 inch", steel_area="0.31 inch**2", masonry_strength="1350 psi", axial_load="400 lbf/ft",
        eccentricity="2 inch", wall_weight="65 lbf/ft**2", wind_or_earthquake="yes",
    )  # fmt: skip
    bent = [_run("J-3602", lateral_load=f"{8 + 0.25 * k} lbf/ft**2", **wall)["deflection"] for k in range(40)]
    steps = [b - a for a, b in zip(bent, bent[1:], strict=False)]
    assert all(s > 0.0 for s in steps)
    assert max(steps) < 1.5  # mm


def test_american_masonry_manual_is_marked_as_an_old_edition():
    from calcbasis import api

    for name in ("J-1111", "J-1112", "J-1409", "J-3102", "J-3601", "J-3602", "J-3603", "J-3604", "J-3605", "J-3606"):
        assert "TMS 402" in str(api.describe_calculation(f"mechanical/{name}")["edition_notice"])
