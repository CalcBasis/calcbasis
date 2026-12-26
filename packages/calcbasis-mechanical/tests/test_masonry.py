"""Masonry calculations checked against each other and against the formulas behind the tables."""

import math

import calcbasis_mechanical  # noqa: F401
import pytest
from calcbasis import api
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
