import calcbasis_mechanical  # noqa: F401
import pytest
from calcbasis import api
from calcbasis_mechanical.steel import g2202_en_flexural_buckling as en
from calcbasis_mechanical.steel import g2302_gb_axial_stability as gb


def _values(result):
    assert result["status"] == "ok", result
    return {k: v["value"] for k, v in {**result["results"], **result["intermediates"]}.items()}


def _run(calc, **inputs):
    return _values(api.run_calculation(f"mechanical/{calc}", inputs))


def test_square_box_has_equal_properties_about_both_axes_and_rounding_removes_material():
    sharp = _run("G-1202", depth="150 mm", width="150 mm", flange_thickness="6 mm")
    rounded = _run("G-1202", depth="150 mm", width="150 mm", flange_thickness="6 mm", outer_corner_radius="9 mm")
    for box in (sharp, rounded):
        assert box["moment_of_inertia_x"] == pytest.approx(box["moment_of_inertia_y"])
        assert box["plastic_modulus_x"] == pytest.approx(box["plastic_modulus_y"])
        assert box["plastic_modulus_x"] > box["elastic_modulus_x"]
    for key in ("area", "moment_of_inertia_x", "plastic_modulus_x"):
        assert rounded[key] < sharp[key]


def test_box_is_far_stiffer_in_torsion_than_an_i_section_of_the_same_outline():
    i_section = _run("G-1201", depth="300 mm", flange_width="300 mm", flange_thickness="12 mm", web_thickness="12 mm")
    box = _run("G-1202", depth="300 mm", width="300 mm", flange_thickness="12 mm")
    assert box["torsion_constant"] > 100.0 * i_section["torsion_constant"]


def test_i_section_shape_factor_is_in_the_usual_range():
    s = _run("G-1201", depth="400 mm", flange_width="200 mm", flange_thickness="16 mm", web_thickness="10 mm")
    assert 1.08 < s["plastic_modulus_x"] / s["elastic_modulus_x"] < 1.20
    assert 1.5 < s["plastic_modulus_y"] / s["elastic_modulus_y"] < 1.6


def test_column_curves_fall_with_slenderness_and_stay_below_yield_and_euler():
    for curve, alpha in en.IMPERFECTION.items():
        previous = 1.0
        for step in range(1, 61):
            slenderness = 0.05 * step
            _, chi = en.reduction_factor(slenderness, alpha)
            assert chi <= previous + 1e-12, curve
            assert chi <= min(1.0, 1.0 / slenderness**2) + 1e-12
            previous = chi
    for section_class in gb.COEFFICIENTS:
        previous = 1.0
        for step in range(1, 61):
            normalised = 0.05 * step
            phi = gb.stability_factor(normalised, section_class)
            assert phi < previous, section_class
            assert phi <= min(1.0, 1.0 / normalised**2)
            previous = phi


def test_gb_stability_factor_is_continuous_where_the_expressions_change():
    for section_class in gb.COEFFICIENTS:
        for point in (0.215, 1.05):
            below = gb.stability_factor(point, section_class)
            above = gb.stability_factor(point + 1e-9, section_class)
            assert above == pytest.approx(below, rel=2e-3), (section_class, point)


def test_better_curves_and_classes_give_more_resistance():
    chis = [en.reduction_factor(1.2, alpha)[1] for alpha in en.IMPERFECTION.values()]
    assert chis == sorted(chis, reverse=True)
    phis = [gb.stability_factor(1.2, c) for c in "abcd"]
    assert phis == sorted(phis, reverse=True)


def test_three_codes_agree_within_the_spread_of_their_column_curves():
    common = {"radius_of_gyration": "60 mm"}
    aisc = _run(
        "G-2101", yield_strength="355 MPa", effective_length="5 m", gross_area="6000 mm**2", design_basis="LRFD",
        **common,
    )  # fmt: skip
    euro = _run(
        "G-2202", yield_strength="355 MPa", buckling_length="5 m", area="6000 mm**2", buckling_curve="b", **common
    )
    china = _run(
        "G-2302", design_strength="305 MPa", yield_strength="355 MPa", effective_length="5 m", area="6000 mm**2",
        section_class="b", **common,
    )  # fmt: skip
    design = [aisc["available_strength"], euro["buckling_resistance"], china["capacity"]]
    assert max(design) / min(design) < 1.25
    assert aisc["nominal_strength"] < 6000 * 355 / 1000


def test_effective_length_feeds_the_column_check():
    k = _run("G-2501", end_conditions="fixed_pinned", length="6 m")
    assert k["effective_length"] == pytest.approx(4800.0)
    pinned = _run("G-2501", end_conditions="pinned_pinned", length="6 m", elastic_modulus="210 GPa",
                  moment_of_inertia="5000 cm**4")  # fmt: skip
    euro = _run(
        "G-2202", yield_strength="355 MPa", buckling_length="6 m", radius_of_gyration="100 mm", area="5000 mm**2",
        buckling_curve="a",
    )  # fmt: skip
    # I = A i² = 5000 x 100² mm⁴ = 5000 cm⁴, so the Euler load of G-2501 is N_cr of G-2202
    assert euro["critical_force"] == pytest.approx(pinned["euler_load"])


def test_material_constants_match_the_defaults_of_the_column_checks():
    for (
        standard,
        calc,
    ) in (("AISC_360", "G-2101"), ("EN_1993_1_1", "G-2202"), ("GB_50017", "G-2302")):
        modulus = _run("G-1107", standard=standard)["elastic_modulus"]
        described = api.describe_calculation(f"mechanical/{calc}")
        default = next(p for p in described["inputs"] if p["name"] == "elastic_modulus")["default"]
        assert default["value"] == pytest.approx(modulus, rel=1e-6)
