import math

import calcbasis_mechanical  # noqa: F401
import pytest
from calcbasis import api
from calcbasis_mechanical.steel import g2202_en_flexural_buckling as en
from calcbasis_mechanical.steel import g2302_gb_axial_stability as gb
from calcbasis_mechanical.steel import g3510_i_section_warping_torsion as g3510
from calcbasis_mechanical.steel import g3603_continuous_beam_three_moment as g3603
from calcbasis_mechanical.steel import g5401_plate_girder_initial_sizing as g5401
from calcbasis_mechanical.steel import g6506_beam_line_connection as g6506
from calcbasis_mechanical.steel import g7301_purlin_biaxial_bending as g7301
from calcbasis_mechanical.steel import g8215_stepped_column_bent as g8215
from calcbasis_mechanical.steel import g9006_vierendeel_girder_approximate as g9006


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


W18X50 = {
    "yield_strength": "50 ksi",
    "plastic_modulus": "101 in**3",
    "elastic_section_modulus": "88.9 in**3",
    "radius_of_gyration_y": "1.65 in",
    "rts": "1.98 in",
    "torsion_constant": "1.24 in**4",
    "flange_centre_distance": "17.4 in",
    "design_basis": "LRFD",
}


def test_beam_strength_falls_with_unbraced_length_and_is_continuous_at_lp_and_lr():
    base = _run("G-3001", unbraced_length="0 mm", **W18X50)
    lp, lr = base["limiting_length_lp"], base["limiting_length_lr"]
    previous = base["nominal_strength"]
    for length in range(500, 12001, 500):
        strength = _run("G-3001", unbraced_length=f"{length} mm", **W18X50)["nominal_strength"]
        assert strength <= previous + 1e-9
        previous = strength
    for point in (lp, lr):
        below = _run("G-3001", unbraced_length=f"{point - 0.01} mm", **W18X50)["nominal_strength"]
        above = _run("G-3001", unbraced_length=f"{point + 0.01} mm", **W18X50)["nominal_strength"]
        # The rounded coefficients of F2 (1.95, 0.078, 6.76) leave a step of about 0.1 % at L_r.
        assert above == pytest.approx(below, rel=2e-3)


def test_cb_raises_buckling_strength_but_never_above_the_plastic_moment():
    plain = _run("G-3001", unbraced_length="20 ft", **W18X50)
    cb = _run(
        "G-3013", moment_max="100 kN*m", moment_quarter="75 kN*m", moment_centre="100 kN*m",
        moment_three_quarter="75 kN*m",
    )["cb"]  # fmt: skip
    raised = _run("G-3001", unbraced_length="20 ft", cb=cb, **W18X50)
    assert raised["nominal_strength"] == pytest.approx(cb * plain["nominal_strength"])
    capped = _run("G-3001", unbraced_length="20 ft", cb=4.0, **W18X50)
    assert capped["nominal_strength"] == pytest.approx(capped["plastic_moment"])


def test_tube_matches_a_square_box_rounded_into_a_circle():
    tube = _run("G-1203", outside_diameter="200 mm", wall_thickness="8 mm")
    box = _run(
        "G-1202", depth="200 mm", width="200 mm", flange_thickness="8 mm", outer_corner_radius="100 mm",
        inner_corner_radius="92 mm",
    )  # fmt: skip
    for tube_key, box_key in (
        ("area", "area"),
        ("moment_of_inertia", "moment_of_inertia_x"),
        ("plastic_modulus", "plastic_modulus_x"),
    ):
        assert box[box_key] == pytest.approx(tube[tube_key], rel=1e-9)
    assert box["torsion_constant"] == pytest.approx(tube["torsion_constant"], rel=2e-3)


def test_section_class_gets_worse_with_slenderness_and_with_stronger_steel():
    classes = [_run("G-1403", part="internal_compression", width_to_thickness=r, yield_strength="235 MPa")
               ["section_class"] for r in (20, 33, 36, 40, 45)]  # fmt: skip
    assert classes == [1, 1, 2, 3, 4]
    mild = _run("G-1403", part="outstand_compression", width_to_thickness=9, yield_strength="235 MPa")
    strong = _run("G-1403", part="outstand_compression", width_to_thickness=9, yield_strength="460 MPa")
    assert mild["section_class"] == 1 and strong["section_class"] == 3


def test_tension_checks_of_the_two_codes_on_the_same_member():
    euro = _run("G-2002", area="2000 mm**2", yield_strength="235 MPa", net_area="1700 mm**2",
                ultimate_strength="360 MPa")  # fmt: skip
    china = _run("G-2003", area="2000 mm**2", design_strength="215 MPa", net_area="1700 mm**2",
                 ultimate_strength="370 MPa")  # fmt: skip
    assert euro["tension_resistance"] == min(euro["plastic_resistance"], euro["ultimate_resistance"])
    assert china["capacity"] == min(china["gross_capacity"], china["net_capacity"])
    assert 0.8 < china["capacity"] / euro["tension_resistance"] < 1.2


def test_squash_load_bounds_the_buckling_resistance():
    squash = _run("G-2201", area="6000 mm**2", yield_strength="355 MPa")["compression_resistance"]
    for length in (500, 2000, 6000):
        buckling = _run(
            "G-2202", yield_strength="355 MPa", buckling_length=f"{length} mm", radius_of_gyration="60 mm",
            area="6000 mm**2", buckling_curve="b",
        )["buckling_resistance"]  # fmt: skip
        assert buckling <= squash + 1e-9


def test_en_rolled_section_method_is_never_below_the_general_case():
    base = {"section_modulus": "1307000 mm**3", "yield_strength": "355 MPa"}
    for mcr in (60, 120, 250, 464, 900, 2500, 12000):
        general = _run("G-3104", critical_moment=f"{mcr} kN*m", buckling_curve="b", **base)
        rolled = _run("G-3105", critical_moment=f"{mcr} kN*m", buckling_curve="b", **base)
        assert rolled["buckling_resistance"] >= general["buckling_resistance"] - 1e-9
        assert rolled["reduction_factor"] <= min(1.0, 1.0 / rolled["slenderness"] ** 2) + 1e-12
        with_kc = _run("G-3105", critical_moment=f"{mcr} kN*m", buckling_curve="b", kc=0.75, **base)
        assert with_kc["buckling_resistance"] >= rolled["buckling_resistance"] - 1e-9
        assert with_kc["reduction_factor_modified"] <= 1.0


def test_en_ltb_resistance_never_exceeds_the_section_resistance():
    section = _run("G-3101", section_class=1, yield_strength="355 MPa", plastic_modulus="1307000 mm**3")
    for calc in ("G-3104", "G-3105"):
        stocky = _run(
            calc,
            section_modulus="1307000 mm**3",
            yield_strength="355 MPa",
            critical_moment="1e6 kN*m",
            buckling_curve="c",
        )
        assert stocky["buckling_resistance"] == pytest.approx(section["bending_resistance"])


def test_gb_beam_stability_factor_falls_with_slenderness_and_is_continuous_at_0_6():
    beam = {
        "beta_b": 1.0,
        "area": "10000 mm**2",
        "depth": "600 mm",
        "section_modulus_x": "2000000 mm**3",
        "flange_thickness": "16 mm",
        "yield_strength": "235 MPa",
    }
    previous = 1.0
    for lam in range(40, 301, 10):
        r = _run("G-3205", slenderness_y=lam, **beam)
        assert r["stability_factor"] <= previous + 1e-12
        assert r["stability_factor"] <= r["stability_factor_elastic"] + 1e-12 or r["stability_factor_elastic"] <= 0.6
        previous = r["stability_factor"]
    # 1.07 - 0.282/0.6 = 0.6: the inelastic correction joins the elastic formula without a step
    assert 1.07 - 0.282 / 0.6 == pytest.approx(0.6)


def test_gb_grades_and_aisc_classes_get_worse_as_the_plate_gets_thinner():
    grades = [_grade(ratio) for ratio in (6, 8, 10, 12, 14, 18)]
    assert grades == sorted(grades) and grades[0] == 1 and grades[-1] == 5
    classes = []
    for ratio in (5, 9, 15, 30):
        r = api.run_calculation(
            "mechanical/G-1402", {"element": "rolled_flange", "width_to_thickness": ratio, "yield_strength": "50 ksi"}
        )
        classes.append(r["results"]["element_class"]["value"])
    assert classes == [0, 0, 1, 2]


def _grade(ratio):
    r = api.run_calculation(
        "mechanical/G-1405", {"part": "h_flange", "width_to_thickness": ratio, "yield_strength": "355 MPa"}
    )
    return r["results"]["grade"]["value"]


def test_en_curve_selection_feeds_the_column_check():
    picked = _run(
        "G-2203",
        section_type="rolled_i",
        steel_grade="S235_to_S420",
        axis="z",
        depth_to_width=1.0,
        flange_thickness="19 mm",
    )
    assert picked["imperfection_factor"] == en.IMPERFECTION["c"]


def test_aisc_interaction_equations_meet_at_one_fifth_and_grow_with_each_term():
    def value(axial, moment):
        r = _run(
            "G-4001",
            required_axial=f"{axial} kN",
            available_axial="1000 kN",
            required_moment_x=f"{moment} kN*m",
            available_moment_x="100 kN*m",
        )
        return r["interaction"]

    # 0.2 + (8/9)·m = 0.1 + m at m = 0.9: the two equations meet where the interaction value is 1.0
    assert value(199.999, 90) == pytest.approx(value(200.001, 90), abs=1e-5)
    assert value(0, 50) == pytest.approx(0.5)
    assert value(600, 0) == pytest.approx(0.6)
    assert value(300, 50) < value(400, 50) < value(400, 60)


def test_en_shear_reduction_starts_at_half_the_shear_resistance_and_is_continuous():
    section = {
        "shear_resistance": "875 kN",
        "plastic_modulus": "1307000 mm**3",
        "web_depth": "373 mm",
        "web_thickness": "8.6 mm",
        "yield_strength": "355 MPa",
    }
    previous = None
    for shear in (0, 200, 437.5, 438, 500, 650, 800, 875):
        r = _run("G-3103", design_shear=f"{shear} kN", **section)
        if shear <= 437.5:
            assert r["bending_resistance"] == pytest.approx(r["unreduced_resistance"])
        if previous is not None:
            assert r["bending_resistance"] <= previous + 1e-9
        previous = r["bending_resistance"]
    just_above = _run("G-3103", design_shear="438 kN", **section)
    assert just_above["bending_resistance"] == pytest.approx(just_above["unreduced_resistance"], rel=1e-5)


def test_gb_and_en_equivalent_stress_agree_on_the_von_mises_value():
    gb = _run(
        "G-3203", normal_stress="150 MPa", shear_stress="50 MPa", design_strength="215 MPa", local_stress="-80 MPa"
    )
    eu = _run(
        "G-4111",
        longitudinal_stress="150 MPa",
        yield_strength="355 MPa",
        transverse_stress="-80 MPa",
        shear_stress="50 MPa",
    )
    assert gb["equivalent_stress"] == pytest.approx(eu["equivalent_stress"])


def test_gb_beam_column_reduces_to_the_column_and_beam_checks():
    base = {
        "area": "8000 mm**2",
        "stability_factor_x": 0.8,
        "slenderness_x": 60,
        "section_modulus_1x": "1100000 mm**3",
        "design_strength": "215 MPa",
    }
    small_axial = _run("G-4202", axial_force="0.001 kN", moment_x="100 kN*m", **base)
    beam = _run("G-3201", moment_x="100 kN*m", net_section_modulus_x="1100000 mm**3", design_strength="215 MPa")
    assert small_axial["utilization"] == pytest.approx(beam["utilization"], rel=1e-5)
    low = _run("G-4202", axial_force="300 kN", moment_x="100 kN*m", **base)
    high = _run("G-4202", axial_force="600 kN", moment_x="100 kN*m", **base)
    assert high["bending_term"] > low["bending_term"]


def test_aisc_web_shear_coefficient_falls_with_slenderness():
    previous = 1.0
    for ratio in (40, 60, 80, 120, 200):
        r = _run(
            "G-3401",
            section="other",
            yield_strength="50 ksi",
            depth="1000 mm",
            web_thickness="10 mm",
            web_slenderness=ratio,
            design_basis="LRFD",
        )
        assert r["cv1"] <= previous
        previous = r["cv1"]
    assert previous < 0.5


def test_en_reduced_moment_is_continuous_and_falls_to_zero_at_the_plastic_force():
    from calcbasis_mechanical.steel.g4101_en_reduced_moment_resistance import reduced_moments

    # I section: at n = a the z-z rule switches without a step, and n -> 1 leaves no moment.
    a = 0.3
    at, above = (reduced_moments("i_section", n, a, 0.0, 100.0, 50.0, False, False) for n in (a, a + 1e-9))
    assert at[1] == pytest.approx(above[1], rel=1e-6) == 50.0
    assert reduced_moments("i_section", 1.0 - 1e-12, a, 0.0, 100.0, 50.0, False, False)[0] == pytest.approx(
        0.0, abs=1e-6
    )
    # Hollow section: no reduction until n exceeds half the web area ratio.
    assert reduced_moments("rectangular_hollow", 0.2, 0.4, 0.4, 100.0, 100.0, False, False) == (100.0, 100.0)


def test_en_interaction_factors_stay_within_the_bounds_of_annex_b():
    from calcbasis_mechanical.steel.g4107_en_interaction_factors import factors

    for lam in (0.1, 0.5, 1.0, 3.0):
        kyy, kyz, kzy, kzz = factors("i_section", True, True, 0.4, 0.6, lam, lam, 0.9, 0.9, 0.9)
        assert 0.9 * (1 - 0.2 * 0.4) <= kyy <= 0.9 * (1 + 0.8 * 0.4) + 1e-12
        assert kzz <= 0.9 * (1 + 1.4 * 0.6) + 1e-12
        if lam >= 0.4:
            assert 1 - 0.1 * 0.6 / 0.65 - 1e-12 <= kzy <= 1.0
        else:
            assert kzy == pytest.approx(0.6 + lam)
        assert kyz == pytest.approx(0.6 * kzz)


def test_en_and_gb_moment_factors_agree_for_end_moments():
    from calcbasis_mechanical.steel.g4108_en_equivalent_moment_factor import moment_factor

    for psi in (1.0, 0.5, 0.0, -0.5):
        c_m = _run("G-4108", loading="end_moments", end_moment_ratio=psi)["c_m"]
        beta_mx = _run("G-4204", loading="end_moments", end_moment_ratio=psi)["beta_mx"]
        assert c_m == pytest.approx(max(beta_mx, 0.4))
    # The two branches of table B.3 meet where |M_s| = |M_h| with the same sign.
    assert moment_factor("uniform_load", 1.0, 100.0, 100.0)[0] == pytest.approx(1.0)
    assert moment_factor("concentrated_load", 1.0, 100.0, 100.0 + 1e-9)[0] == pytest.approx(1.0)


def test_critical_moment_reduces_to_the_classic_closed_form():
    import math

    from calcbasis_mechanical.steel.g3301_elastic_critical_moment import critical_moment

    e, g, iz, it, iw, length = 210000.0, 80770.0, 6.04e6, 2.01e5, 1.259e11, 5000.0
    classic = math.pi / length * math.sqrt(e * iz * g * it) * math.sqrt(1 + math.pi**2 * e * iw / (length**2 * g * it))
    assert critical_moment(e, g, iz, it, iw, length, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 1.0) == pytest.approx(classic)
    # A load above the shear centre lowers M_cr; one below raises it.
    top = critical_moment(e, g, iz, it, iw, length, 1.13, 0.45, 150.0, 0.0, 0.0, 1.0, 1.0)
    bottom = critical_moment(e, g, iz, it, iw, length, 1.13, 0.45, -150.0, 0.0, 0.0, 1.0, 1.0)
    assert top < 1.13 * classic < bottom


def test_aisc_hss_shear_coefficient_is_continuous_and_round_flexure_has_no_step():
    import math

    from calcbasis_mechanical.steel.g3404_aisc_hss_shear import web_coefficient

    e, fy = 199947.96, 345.0
    root = math.sqrt(5.0 * e / fy)
    assert web_coefficient(1.10 * root + 1e-9, e, fy) == pytest.approx(1.0)
    # The standard's own rounded constants leave a step of well under 1 % at 1.37·√(k_v·E/F_y).
    assert web_coefficient(1.37 * root + 1e-9, e, fy) == pytest.approx(web_coefficient(1.37 * root, e, fy), rel=5e-3)
    # Round HSS at the slender limit D/t = 0.31·E/F_y: both formulae give about the same moment.
    d = 1000.0
    t = d / (0.31 * e / 355.0)
    base = {"yield_strength": "355 MPa", "outside_diameter": f"{d} mm", "design_basis": "LRFD"}
    below = _run("G-3007", wall_thickness=f"{t * 1.0001} mm", **base)["nominal_strength"]
    above = _run("G-3007", wall_thickness=f"{t * 0.9999} mm", **base)["nominal_strength"]
    assert below == pytest.approx(above, rel=0.02)


def test_aisc_flexural_torsional_stress_lies_below_both_uncoupled_stresses():
    from calcbasis_mechanical.steel.g2102_aisc_torsional_buckling import flexural_torsional_stress

    for h in (0.5, 0.85, 0.99):
        coupled = flexural_torsional_stress(300.0, 500.0, h)
        assert coupled < 300.0
        # The coupled stress is a root of H·F² − (F_ey + F_ez)·F + F_ey·F_ez = 0.
        assert h * coupled**2 - 800.0 * coupled + 150000.0 == pytest.approx(0.0, abs=1e-6)
    assert flexural_torsional_stress(300.0, 500.0, 1.0) == pytest.approx(300.0)


def test_aisc_single_angle_slenderness_is_continuous_and_never_below_the_plain_ratio():
    from calcbasis_mechanical.steel.g2103_aisc_single_angle_compression import effective_slenderness

    assert effective_slenderness("planar", 80.0, None, None) == pytest.approx(
        effective_slenderness("planar", 80.0001, None, None), rel=1e-5
    )
    assert effective_slenderness("space", 75.0, None, None) == pytest.approx(
        effective_slenderness("space", 75.0001, None, None), rel=1e-5
    )
    for ratio in (20.0, 60.0, 100.0, 150.0):
        assert effective_slenderness("planar", ratio, None, None) > ratio
        assert effective_slenderness("space", ratio, None, None) > ratio
    # The floor on the minor-axis slenderness governs for a slender short-leg-connected angle.
    assert effective_slenderness("planar", 40.0, 1.2, 200.0) == pytest.approx(190.0)


def test_aisc_flange_buckling_and_tension_field_are_continuous_at_their_limits():
    base = {
        "yield_strength": "345 MPa",
        "plastic_modulus_x": "2.0e6 mm**3",
        "section_modulus_x": "1.8e6 mm**3",
        "web_slenderness": 50,
        "design_basis": "LRFD",
    }
    for fabrication, step in (("rolled", 1e-3), ("built_up", 0.03)):
        limits = _run("G-3002", fabrication=fabrication, flange_slenderness=5, **base)
        for key, tol in (("compact_limit", 1e-3), ("noncompact_limit", step)):
            lam = limits[key]
            below = _run("G-3002", fabrication=fabrication, flange_slenderness=lam * 0.9999, **base)
            above = _run("G-3002", fabrication=fabrication, flange_slenderness=lam * 1.0001, **base)
            if fabrication == "rolled" and key == "noncompact_limit":
                # Rolled shapes: 0.9·E·k_c/λ_rf² is not 0.7·F_y, so the standard itself has a step here.
                assert above["nominal_strength"] < below["nominal_strength"] * 1.5
            else:
                assert below["nominal_strength"] == pytest.approx(above["nominal_strength"], rel=tol)
    # Tension field: more stiffeners never lower the strength, and it never exceeds shear yielding.
    web = {
        "yield_strength": "345 MPa",
        "depth": "1500 mm",
        "web_thickness": "10 mm",
        "web_slenderness": 150,
        "flange_proportions": "within_limits",
        "design_basis": "LRFD",
    }
    strengths = [_run("G-3402", stiffener_spacing_ratio=a, **web)["nominal_strength"] for a in (3.0, 2.0, 1.0, 0.5)]
    assert strengths == sorted(strengths)
    assert strengths[-1] <= 0.6 * 345 * 15000 / 1000 + 1e-9
    assert all(_run("G-3402", stiffener_spacing_ratio=1.0, **web)[k] > 0 for k in ("cv2", "buckling_strength"))


def test_gb_approximate_stability_factor_stays_in_the_inelastic_range_and_c1_is_one_for_uniform_moment():
    for lam in (60.0, 90.0, 120.0):
        approx = _run("G-3208", section="doubly_symmetric", slenderness_y=lam, yield_strength="235 MPa")[
            "stability_factor"
        ]
        assert 0.6 < approx <= 1.0
    assert _run("G-3302", loading="end_moments", end_moment_ratio=1.0)["c1"] == pytest.approx(1.0)


def test_hss_torsion_critical_stress_is_continuous_and_closed_section_matches_thin_tube():
    base = {
        "shape": "rectangular",
        "yield_strength": "345 MPa",
        "thickness": "6 mm",
        "width": "150 mm",
        "height": "250 mm",
        "design_basis": "LRFD",
    }
    root = math.sqrt(199947.96 / 345.0)
    for factor in (2.45, 3.07):
        below = _run("G-3501", wall_slenderness=factor * root * 0.9999, **base)["critical_stress"]
        above = _run("G-3501", wall_slenderness=factor * root * 1.0001, **base)["critical_stress"]
        assert below == pytest.approx(above, rel=2e-3)
    # Bredt on a circle is the exact thin-tube torsion constant 2·π·r³·t.
    r, t = 150.0, 6.0
    tube = _run(
        "G-3509",
        torque="50 kN*m",
        enclosed_area=f"{math.pi * r**2} mm**2",
        thickness=f"{t} mm",
        perimeter=f"{2 * math.pi * r} mm",
    )
    assert tube["torsion_constant"] == pytest.approx(2.0 * math.pi * r**3 * t)
    assert tube["shear_stress"] == pytest.approx(50.0e6 / (2.0 * math.pi * r**2 * t))
    # The round HSS constant C of AISC is the same shear flow relation: T = τ·C with C = 2·A_m·t.
    hss = _run(
        "G-3501",
        shape="round",
        yield_strength="290 MPa",
        thickness=f"{t} mm",
        diameter=f"{2 * r + t} mm",
        length="3000 mm",
        design_basis="LRFD",
    )
    assert hss["torsional_constant"] == pytest.approx(2.0 * math.pi * r**2 * t)


def test_shear_flow_agrees_with_the_elastic_shear_stress_and_buckling_stress_with_flexural_buckling():
    q = _run("G-3409", shear="500 kN", first_moment="2.0e6 mm**3", inertia="1.5e9 mm**4")["shear_flow"]
    tau = _run(
        "G-3407",
        design_shear="500 kN",
        first_moment="2.0e6 mm**3",
        inertia="1.5e9 mm**4",
        thickness="12 mm",
        yield_strength="355 MPa",
    )["shear_stress"]
    assert q == pytest.approx(tau * 12.0)
    # F_e from a buckling load P_e = π²·E·A/(L_c/r)² gives the same critical stress as the slenderness itself.
    area, lam = 8000.0, 85.0
    pe = math.pi**2 * 199947.96 * area / lam**2 / 1000.0
    direct = _run("G-2108", yield_strength="345 MPa", slenderness=lam)
    via_load = _run("G-2108", yield_strength="345 MPa", buckling_load=f"{pe} kN", area=f"{area} mm**2")
    assert via_load["critical_stress"] == pytest.approx(direct["critical_stress"])
    assert via_load["equivalent_slenderness"] == pytest.approx(lam)


def test_biaxial_bending_and_linear_interaction_reduce_to_one_axis_and_weak_axis_shear_counts_flanges():
    one = _run(
        "G-3606",
        moment_x="40 kN*m",
        moment_y="0 kN*m",
        section_modulus_x="4.0e5 mm**3",
        section_modulus_y="6.0e4 mm**3",
        inertia_x="6.0e7 mm**4",
        inertia_y="5.0e6 mm**4",
    )
    assert one["max_stress"] == pytest.approx(100.0)
    assert one["neutral_axis_angle"] == pytest.approx(0.0, abs=1e-12)
    # Equal stiffness about both axes: the neutral axis is perpendicular to the load plane, no swing.
    square = _run(
        "G-3606",
        moment_x="30 kN*m",
        moment_y="10 kN*m",
        section_modulus_x="2.0e5 mm**3",
        section_modulus_y="2.0e5 mm**3",
        inertia_x="2.0e7 mm**4",
        inertia_y="2.0e7 mm**4",
    )
    assert square["neutral_axis_angle"] == pytest.approx(square["load_angle"])
    linear = _run(
        "G-4104",
        design_axial="0 kN",
        design_moment_y="120 kN*m",
        axial_resistance="2000 kN",
        moment_resistance_y="240 kN*m",
    )
    assert linear["utilization"] == pytest.approx(0.5)
    flange = {"yield_strength": "345 MPa", "flange_width": "300 mm", "flange_thickness": "20 mm", "design_basis": "ASD"}
    assert _run("G-3405", shape="i_shape", **flange)["nominal_strength"] == pytest.approx(
        2.0 * _run("G-3405", shape="tee", **flange)["nominal_strength"]
    )
    assert _run("G-3408", rule="gb_unstiffened_web", yield_strength="235 MPa")["slenderness_limit"] == pytest.approx(
        80.0
    )


def test_beam_formulae_satisfy_statics_and_superposition():
    from calcbasis_mechanical.steel.g3601_single_span_beam_formulas import beam_case

    span, w, p = 5000.0, 12.0, 40000.0
    # Fixed and propped beams: support moment plus the span moment at midspan equals the simple-span moment.
    assert beam_case("fixed_uniform", span, w=w)["support"] + beam_case("fixed_uniform", span, w=w)[
        "span"
    ] == pytest.approx(beam_case("simple_uniform", span, w=w)["span"])
    fixed_point = beam_case("fixed_point_midspan", span, p=p)
    assert fixed_point["support"] + fixed_point["span"] == pytest.approx(p * span / 4)
    propped = beam_case("propped_point_midspan", span, p=p)
    assert propped["span"] + propped["support"] / 2 == pytest.approx(p * span / 4)
    # Propped cantilever under uniform load: numerical integration of the deflection curve finds the same maximum.
    best = max(w * x * (span**3 - 3 * span * x**2 + 2 * x**3) / 48 for x in (span * i / 20000 for i in range(20001)))
    assert beam_case("propped_uniform", span, w=w)["defl_ei"] == pytest.approx(best, rel=1e-6)
    # A point load anywhere: the deflection is symmetric in a and L − a and peaks for the load at midspan.
    left = beam_case("simple_point_anywhere", span, p=p, a=1500.0)
    right = beam_case("simple_point_anywhere", span, p=p, a=3500.0)
    assert left["defl_ei"] == pytest.approx(right["defl_ei"])
    assert left["defl_ei"] < beam_case("simple_point_midspan", span, p=p)["defl_ei"]


def test_bar_flexure_never_exceeds_the_plastic_moment_and_falls_with_unbraced_length():
    base = {
        "shape": "rectangular_major_axis",
        "yield_strength": "250 MPa",
        "depth": "150 mm",
        "thickness": "12 mm",
        "design_basis": "LRFD",
    }
    strengths = [
        _run("G-3010", unbraced_length=f"{length} mm", **base)["nominal_strength"]
        for length in (50, 200, 600, 1500, 3000, 6000)
    ]
    assert strengths == sorted(strengths, reverse=True)
    plastic = 250.0 * 12.0 * 150.0**2 / 4.0 / 1.0e6
    assert strengths[0] == pytest.approx(plastic)
    boosted = _run("G-3010", unbraced_length="600 mm", moment_gradient_factor=2.5, **base)["nominal_strength"]
    assert boosted == pytest.approx(plastic)


def test_built_up_slenderness_biaxial_exponents_and_rod_strength_bounds():
    from calcbasis_mechanical.steel.g2104_aisc_built_up_slenderness import modified_slenderness
    from calcbasis_mechanical.steel.g3109_en_biaxial_bending import exponents

    for shape in ("angles_back_to_back", "channels_back_to_back", "other"):
        welded = modified_slenderness(90.0, 55.0, "welded_or_pretensioned", shape)
        snug = modified_slenderness(90.0, 55.0, "snug_tight_bolts", shape)
        assert 90.0 < welded < snug
    assert exponents("i_or_h", 0.1) == (2.0, 1.0)
    assert exponents("i_or_h", 0.6) == (2.0, 3.0)
    alpha, beta = exponents("rectangular_hollow", 0.0)
    assert alpha == beta == pytest.approx(1.66)
    rod = {"diameter": "24 mm", "yield_strength": "250 MPa", "tensile_strength": "400 MPa", "design_basis": "LRFD"}
    threaded = _run("G-2005", threaded="threaded", **rod)
    plain = _run("G-2005", threaded="plain_or_upset", **rod)
    assert threaded["available_strength"] <= plain["available_strength"]
    assert plain["available_strength"] == pytest.approx(0.9 * 250.0 * math.pi * 24.0**2 / 4.0 / 1000.0)
    combined = _run(
        "G-3502",
        required_torsion="0 kN*m",
        available_torsion="20 kN*m",
        required_shear="0 kN",
        available_shear="300 kN",
        required_moment="40 kN*m",
        available_moment="80 kN*m",
    )
    assert combined["utilization"] == pytest.approx(0.5)


def test_continuous_beam_equilibrium_and_handbook_coefficients():
    from calcbasis_mechanical.steel.g3603_continuous_beam_three_moment import analyse

    lengths = [4000.0, 7000.0, 5500.0, 3000.0]
    loads = [12.0, 5.0, 20.0, 8.0]
    r = analyse(lengths, loads)
    assert sum(r["reactions"]) == pytest.approx(sum(w * length for w, length in zip(loads, lengths, strict=True)))
    assert r["moments"][0] == r["moments"][-1] == 0.0
    # moment equilibrium of the whole beam about the left end
    xs = [0.0]
    for length in lengths:
        xs.append(xs[-1] + length)
    load_moment = sum(w * length * (x + length / 2.0) for w, length, x in zip(loads, lengths, xs, strict=False))
    assert sum(rx * x for rx, x in zip(r["reactions"], xs, strict=True)) == pytest.approx(load_moment)
    for count, support, span in (
        (2, 0.125, 0.0703125),
        (3, 0.100, 0.080),
        (4, 3.0 / 28.0, 0.0771684),
        (5, 0.105263, 0.0779086),
    ):
        full = _run("G-3602", span_count=str(count), span="5 m", dead_load="8 kN/m")
        assert full["support_coefficient"] == pytest.approx(support, rel=1e-5)
        assert full["span_coefficient"] == pytest.approx(span, rel=1e-5)
        same = _run("G-3603", spans=[{"length": "5 m", "load": "8 kN/m"}] * count)
        assert same["max_support_moment"] == pytest.approx(full["max_support_moment"])
        assert same["max_reaction"] == pytest.approx(full["max_reaction"])
    dead = _run("G-3602", span_count="3", span="5 m", dead_load="8 kN/m")
    live = _run("G-3602", span_count="3", span="5 m", dead_load="0 kN/m", live_load="8 kN/m")
    assert live["max_support_moment"] > dead["max_support_moment"]
    assert live["max_span_moment"] > dead["max_span_moment"]


def test_moving_load_matches_a_brute_force_scan():
    from calcbasis_mechanical.steel.g3604_moving_load_maximum_moment import maximum_moment

    loads = [40.0e3, 160.0e3, 160.0e3, 90.0e3]
    positions = [0.0, 4300.0, 5500.0, 9800.0]
    span = 15000.0
    best = 0.0
    for step in range(-9800 * 2, 15000 * 2 + 1):
        origin = step / 2.0
        on = [(p, origin + x) for p, x in zip(loads, positions, strict=True) if 0.0 <= origin + x <= span]
        left = sum(p * (span - x) / span for p, x in on)
        for _, xw in on:
            moment = left * xw - sum(p * (xw - x) for p, x in on if x < xw)
            best = max(best, moment)
    exact, _, on_span = maximum_moment(loads, positions, span)
    assert exact == pytest.approx(best, rel=1e-6)
    assert exact >= best - 1e-6
    assert on_span >= 3


def test_torsion_shear_reduction_flange_analogy_and_shear_interaction():
    from calcbasis_mechanical.steel.g3504_en_torsion_shear import reduction_factor
    from calcbasis_mechanical.steel.g4103_en_bending_shear_axial import shear_reduction

    tau_y = 355.0 / math.sqrt(3.0)
    previous = 1.0
    for tau in (10.0, 50.0, 100.0, 150.0, 200.0):
        open_section = reduction_factor("i_section", tau, 0.0, tau_y)
        hollow = reduction_factor("hollow", tau, 0.0, tau_y)
        assert hollow < open_section < previous
        assert reduction_factor("channel", tau, 15.0, tau_y) == pytest.approx(open_section - 15.0 / tau_y)
        previous = open_section
    assert shear_reduction(0.5) == 0.0
    assert shear_reduction(0.75) == pytest.approx(0.25)
    assert shear_reduction(1.0) == pytest.approx(1.0)
    flange = {
        "torque": "6 kN*m",
        "span": "4 m",
        "depth": "300 mm",
        "flange_width": "150 mm",
        "flange_thickness": "10 mm",
    }
    midspan = _run("G-3507", load_case="midspan_torque", **flange)
    uniform = _run("G-3507", load_case="uniform_torque", **flange)
    cantilever = _run("G-3507", load_case="cantilever_end_torque", **flange)
    assert uniform["warping_stress"] == pytest.approx(midspan["warping_stress"] / 2.0)
    assert cantilever["warping_stress"] == pytest.approx(midspan["warping_stress"] * 4.0)
    assert midspan["warping_stress"] == pytest.approx(6.0e6 / 290.0 * 4000.0 / 4.0 / (10.0 * 150.0**2 / 6.0))
    shear = _run("G-3608", max_moment="80 kN*m", shear_area="2500 mm**2", shear_modulus="80000 MPa")
    assert shear["shear_deflection"] == pytest.approx(80.0e6 / (80000.0 * 2500.0))
    box = _run("G-3210", depth="500 mm", web_spacing="250 mm", yield_strength="235 MPa")
    assert box["max_unbraced_length"] == pytest.approx(95.0 * 0.25)


def test_second_order_amplifiers_agree_and_imperfections_are_bounded():
    from calcbasis_mechanical.steel.g4303_aisc_direct_analysis import tau_b
    from calcbasis_mechanical.steel.g4306_en_sway_amplification import amplification
    from calcbasis_mechanical.steel.g4307_en_sway_imperfection import sway_imperfection
    from calcbasis_mechanical.steel.g4308_en_bow_imperfection import BOW

    # AISC B2 for a braced frame and the Eurocode amplifier are the same expression:
    # alpha_cr = H·h/(V·δ) = P_e,story/P_story.
    story = {"story_load": "9000 kN", "story_shear": "300 kN", "story_height": "3.6 m", "story_drift": "12 mm"}
    b2 = _run("G-4302", design_basis="LRFD", **story)["b2"]
    alpha = _run(
        "G-4305",
        horizontal_load="300 kN",
        vertical_load="9000 kN",
        storey_height="3.6 m",
        storey_drift="12 mm",
        analysis="elastic",
    )["alpha_cr"]
    assert alpha == pytest.approx(300.0 * 3600.0 / (9000.0 * 12.0))
    assert b2 == pytest.approx(amplification(alpha))
    assert tau_b(0.5) == 1.0
    assert tau_b(0.5 + 1e-9) == pytest.approx(1.0)
    values = [tau_b(x / 100.0) for x in range(50, 100)]
    assert values == sorted(values, reverse=True)
    for height in (1.0, 4.0, 6.5, 9.0, 50.0):
        for columns in (1, 2, 10, 1000):
            phi, alpha_h, alpha_m = sway_imperfection(height, columns)
            assert 2.0 / 3.0 <= alpha_h <= 1.0
            assert math.sqrt(0.5) < alpha_m <= 1.0
            assert 1.0 / 200.0 * 2.0 / 3.0 * math.sqrt(0.5) < phi <= 1.0 / 200.0
    order = [BOW[c] for c in ("a0", "a", "b", "c", "d")]
    assert order == sorted(order, reverse=True)
    assert all(elastic > plastic for elastic, plastic in order)


def test_bracing_requirements_scale_as_the_formulae_say():
    column = {"required_axial": "1500 kN", "unbraced_length": "5 m"}
    point = _run("G-4401", bracing_type="point", design_basis="LRFD", **column)
    panel = _run("G-4401", bracing_type="panel", design_basis="LRFD", **column)
    assert point["required_strength"] == pytest.approx(2.0 * panel["required_strength"])
    assert point["required_stiffness"] == pytest.approx(4.0 * panel["required_stiffness"])
    asd = _run("G-4401", bracing_type="point", design_basis="ASD", **column)
    assert asd["required_stiffness"] == pytest.approx(point["required_stiffness"] * 2.0 * 0.75)
    beam = {"required_moment": "300 kN*m", "flange_centroid_distance": "400 mm", "unbraced_length": "2.5 m"}
    b_point = _run("G-4402", bracing_type="point", design_basis="LRFD", **beam)
    b_panel = _run("G-4402", bracing_type="panel", design_basis="LRFD", **beam)
    assert b_point["required_strength"] == pytest.approx(0.02 * 750.0)
    assert b_point["required_stiffness"] == pytest.approx(2.5 * b_panel["required_stiffness"])
    one = _run("G-4405", span="20 m", total_axial_force="1000 kN")
    many = _run("G-4405", span="20 m", members=100, total_axial_force="1000 kN")
    assert one["stabilizing_load"] == pytest.approx(1000.0 * 8.0 * 0.04 / 400.0)
    assert many["stabilizing_load"] < one["stabilizing_load"]
    bow = _run("G-4308", buckling_curve="c", analysis="plastic", length="6 m", axial_force="500 kN")
    assert bow["bow_imperfection"] == pytest.approx(40.0)
    assert bow["equivalent_load"] * 6.0 / 2.0 == pytest.approx(bow["end_force"])
    b1 = _run(
        "G-4301",
        required_axial="900 kN",
        euler_load="4500 kN",
        transverse_load="none",
        end_moment_ratio=0.0,
        design_basis="LRFD",
    )
    assert b1["moment_factor"] == pytest.approx(0.6)
    assert b1["b1"] == 1.0


def test_frame_column_effective_lengths_limits_and_trends():
    from calcbasis_mechanical.steel.g2502_alignment_chart_k_factor import k_factor
    from calcbasis_mechanical.steel.g2504_en_wood_effective_length import length_ratio

    # classical limits of the chart equations
    assert k_factor("sway_inhibited", 1.0e6, 1.0e6) == pytest.approx(1.0, rel=1e-4)
    assert k_factor("sway_inhibited", 0.0, 1.0e6) == pytest.approx(0.6992, rel=1e-3)
    assert k_factor("sway_uninhibited", 0.0, 1.0e6) == pytest.approx(2.0, rel=1e-4)
    previous_braced, previous_sway = 0.5, 1.0
    for g in (0.1, 0.5, 1.0, 3.0, 10.0, 50.0):
        braced = k_factor("sway_inhibited", g, g)
        sway = k_factor("sway_uninhibited", g, g)
        assert previous_braced < braced < 1.0
        assert sway > previous_sway
        assert k_factor("sway_inhibited", g, 2.0 * g) == pytest.approx(k_factor("sway_inhibited", 2.0 * g, g))
        previous_braced, previous_sway = braced, sway
        # the solution satisfies the sway equation
        x = math.pi / sway
        assert (g * g * x * x - 36.0) / (12.0 * g) == pytest.approx(x / math.tan(x), abs=1e-7)
    for eta in (0.0, 0.2, 0.5, 0.8):
        assert 0.5 <= length_ratio("non_sway", eta, eta) <= 1.0
        assert length_ratio("sway", eta, eta) >= 1.0
    assert length_ratio("sway", 0.0, 1.0) == pytest.approx(2.0)
    assert length_ratio("non_sway", 0.0, 1.0) == pytest.approx(0.695)


def test_stepped_beam_deflection_matches_an_independent_integration_and_collapse_loads():
    from calcbasis_mechanical.steel.g3607_stepped_beam_deflection import deflection_ei
    from calcbasis_mechanical.steel.g4501_plastic_collapse_load import collapse_coefficients

    lengths, inertias = [1500.0, 2500.0, 3000.0, 2000.0], [0.8e8, 2.4e8, 1.6e8, 0.9e8]
    span, w, p = 9000.0, 18.0, 40.0e3
    for a in (2000.0, 4500.0, 6300.0):
        n, total = 90000, 0.0
        dx = span / n
        for k in range(n):
            x = (k + 0.5) * dx
            inertia = (
                inertias[0] if x < 1500.0 else inertias[1] if x < 4000.0 else inertias[2] if x < 7000.0 else inertias[3]
            )
            moment = w * x * (span - x) / 2.0 + (p * x / 2.0 if x <= span / 2.0 else p * (span - x) / 2.0)
            unit = x * (span - a) / span if x <= a else a * (span - x) / span
            total += moment * unit / inertia * dx
        assert deflection_ei(lengths, inertias, w, p, a) == pytest.approx(total, rel=1e-6)
    # upper-bound check of the propped span: minimise over the hinge position
    best = min(
        2.0 * (span_l + x) / (x * span_l * (span_l - x))
        for span_l in (1.0,)
        for x in (i / 10000.0 for i in range(1, 10000))
    )
    assert collapse_coefficients("one_end_continuous")[0] == pytest.approx(best, rel=1e-6)
    assert collapse_coefficients("both_ends_continuous") == (16.0, 8.0, 3)
    theta = _run(
        "G-4312",
        vertical_load="12000 kN",
        design_drift="40 mm",
        story_shear="900 kN",
        story_height="3.5 m",
        deflection_amplification=4,
    )
    assert theta["stability_coefficient"] == pytest.approx(12000.0 * 40.0 / (900.0 * 3500.0 * 4.0))
    assert theta["limit"] == pytest.approx(0.125)


def test_aisc_shear_of_angles_stress_checks_and_stability_method_limits():
    from calcbasis_mechanical.steel.g4002_aisc_in_plane_out_of_plane import in_plane
    from calcbasis_mechanical.steel.g4403_aisc_torsional_bracing import system_stiffness, web_stiffness

    # G3: C_v2 is continuous across both slenderness limits and never above 1
    previous = 1.0
    for width in range(100, 400, 2):
        shear = _run("G-3403", leg_width=f"{width} mm", thickness="5 mm", yield_strength="345 MPa", design_basis="LRFD")
        assert shear["cv2"] <= previous + 1e-12
        assert previous - shear["cv2"] < 0.05
        assert shear["available_strength"] == pytest.approx(0.9 * shear["nominal_strength"])
        previous = shear["cv2"]
    # H1-1a and H1-1b meet at P_r/P_c = 0.2
    assert in_plane(0.2 - 1e-12, 0.9) == pytest.approx(in_plane(0.2, 0.9), abs=1e-9)
    # H1.3 out-of-plane equals 1.0 on the curve M = C_b·M_cx·sqrt(1 − p·(1.5 − 0.5·p))
    for p in (0.1, 0.4, 0.7, 0.95):
        moment = 1.2 * 350.0 * (1.0 - p * (1.5 - 0.5 * p)) ** 0.5
        check = _run(
            "G-4002",
            required_axial=f"{p * 1600.0} kN",
            required_moment=f"{moment} kN*m",
            available_axial_in_plane="1.0e6 kN",
            available_axial_out_of_plane="1600 kN",
            available_moment_in_plane="1.0e6 kN*m",
            available_moment_ltb="350 kN*m",
            cb=1.2,
        )
        assert check["out_of_plane_interaction"] == pytest.approx(1.0)
    # H2: reversing every sign leaves the result unchanged
    one = _run(
        "G-4003",
        required_axial_stress="-60 MPa",
        available_axial_stress="150 MPa",
        required_major_stress="90 MPa",
        available_major_stress="220 MPa",
        required_minor_stress="-30 MPa",
        available_minor_stress="250 MPa",
    )
    other = _run(
        "G-4003",
        required_axial_stress="60 MPa",
        available_axial_stress="150 MPa",
        required_major_stress="-90 MPa",
        available_major_stress="220 MPa",
        required_minor_stress="30 MPa",
        available_minor_stress="250 MPa",
    )
    assert one["interaction"] == pytest.approx(other["interaction"])
    assert one["interaction"] == pytest.approx(abs(-60 / 150 + 90 / 220 - 30 / 250))
    # torsional bracing: ASD at M/1.5 needs the same system stiffness as LRFD at M
    lrfd = system_stiffness(6.0e8, 12000.0, 3, 200000.0, 2.0e7, 1.0, "LRFD")
    asd = system_stiffness(4.0e8, 12000.0, 3, 200000.0, 2.0e7, 1.0, "ASD")
    assert lrfd == pytest.approx(asd)
    # appendix 6 of AISC 360-22: (1/0.75)·3.6·L/(n·E·I_yeff)·M_r²
    assert lrfd == pytest.approx(3.6 * 12000.0 / (0.75 * 3 * 200000.0 * 2.0e7) * 6.0e8**2)
    assert web_stiffness(200000.0, 500.0, 10.0, 0.0, 0.0) == pytest.approx(3.3 * 200000.0 / 500.0 * 62500.0)
    limits = _run("G-4304", drift_ratio=1.5000001, design_basis="LRFD", required_axial="10 kN", yield_axial="100 kN")
    assert limits["effective_length_method_permitted"] == 0.0
    assert limits["first_order_method_permitted"] == 0.0


def test_influence_lines_reciprocity_portal_mechanisms_and_single_angle_branches():
    from calcbasis_mechanical.steel.g3009_aisc_single_angle_flexure import (
        local_buckling_stress_factor,
        ltb_strength,
    )
    from calcbasis_mechanical.steel.g3603_continuous_beam_three_moment import analyse
    from calcbasis_mechanical.steel.g3605_beam_influence_lines import ordinate, scan
    from calcbasis_mechanical.steel.g4502_portal_frame_collapse import load_factors

    # areas of the influence lines reproduce the uniform-load analysis of G-3603 (lengths in mm there)
    lengths = [5.0, 7.0, 4.0]
    full = analyse([x * 1000.0 for x in lengths], [1.0, 1.0, 1.0])
    for support in range(4):
        found = scan(lengths, "reaction", support)
        assert found["positive"] + found["negative"] == pytest.approx(full["reactions"][support] / 1000.0, rel=1e-5)
    over_b = scan(lengths, "moment", (0, 5.0))
    assert over_b["positive"] + over_b["negative"] == pytest.approx(full["moments"][1] / 1.0e6, rel=1e-5)
    # the reactions for any load position add up to the unit load, and their moments balance
    for span, a in ((0, 1.3), (1, 6.1), (2, 0.4)):
        values = [ordinate(lengths, "reaction", k, span, a) for k in range(4)]
        assert sum(values) == pytest.approx(1.0)
        at = sum(lengths[:span]) + a
        assert values[1] * 5.0 + values[2] * 12.0 + values[3] * 16.0 == pytest.approx(at)
    # Müller-Breslau: the moment line is continuous at the section and the shear line jumps by one
    assert ordinate(lengths, "shear", (1, 3.0), 1, 3.0 - 1e-9) - ordinate(
        lengths, "shear", (1, 3.0), 1, 3.0
    ) == pytest.approx(-1.0, abs=1e-6)
    # portal frame: the combined mechanism governs only between the pure beam and sway cases
    assert load_factors("fixed", 100.0, 0.0, 8.0, 4.0, 200.0) == (2.0, None, None)
    beam, sway, combined = load_factors("fixed", 100.0, 100.0, 8.0, 4.0, 200.0)
    assert combined < min(beam, sway)
    beam, sway, combined = load_factors("pinned", 300.0, 10.0, 8.0, 4.0, 200.0)
    assert combined < beam < sway
    # single angles: both strength curves are continuous at their limits
    assert ltb_strength(1.0, 1.0) == pytest.approx(0.75)
    assert ltb_strength(1.0, 1.0 - 1e-12) == pytest.approx(0.75)
    root = (200000.0 / 345.0) ** 0.5
    assert local_buckling_stress_factor(0.54 * root + 1e-9, 200000.0, 345.0)[0] == pytest.approx(1.5, abs=2e-3)
    assert local_buckling_stress_factor(0.91 * root + 1e-9, 200000.0, 345.0)[0] == pytest.approx(
        2.43 - 1.72 * 0.91, abs=1e-2
    )


def test_section_properties_from_plates_and_polygons_agree_with_closed_forms():
    from calcbasis_mechanical.steel.g1201_i_section_properties import properties
    from calcbasis_mechanical.steel.g1206_built_up_section_properties import elastic_properties, overlap_area
    from calcbasis_mechanical.steel.g1207_polygon_section_properties import polygon_properties
    from calcbasis_mechanical.steel.g1208_plastic_modulus_plates import plastic_properties
    from calcbasis_mechanical.steel.g1214_principal_axes import principal

    for h, b, tf, tw in ((400.0, 200.0, 16.0, 10.0), (900.0, 350.0, 30.0, 14.0), (150.0, 150.0, 10.0, 7.0)):
        plates = [(b, tf, 0.0, tf / 2.0), (tw, h - 2.0 * tf, 0.0, h / 2.0), (b, tf, 0.0, h - tf / 2.0)]
        closed = properties(h, b, tf, tw)
        elastic, plastic = elastic_properties(plates), plastic_properties(plates)
        assert elastic["ix"] == pytest.approx(closed["moment_of_inertia_x"])
        assert elastic["iy"] == pytest.approx(closed["moment_of_inertia_y"])
        assert plastic["zx"] == pytest.approx(closed["plastic_modulus_x"])
        assert plastic["zy"] == pytest.approx(closed["plastic_modulus_y"])
        assert overlap_area(plates) == 0.0
        # the same I section as a 12-corner outline
        outline = [
            (-b / 2, 0.0),
            (b / 2, 0.0),
            (b / 2, tf),
            (tw / 2, tf),
            (tw / 2, h - tf),
            (b / 2, h - tf),
            (b / 2, h),
            (-b / 2, h),
            (-b / 2, h - tf),
            (-tw / 2, h - tf),
            (-tw / 2, tf),
            (-b / 2, tf),
        ]
        poly = polygon_properties(outline)
        assert poly["area"] == pytest.approx(closed["area"])
        assert poly["ix"] == pytest.approx(closed["moment_of_inertia_x"])
        assert poly["iy"] == pytest.approx(closed["moment_of_inertia_y"])
        assert poly["ixy"] == pytest.approx(0.0, abs=1e-6 * closed["moment_of_inertia_y"])
    # moving the datum changes nothing but the centroid coordinates
    angle = [(100.0, 10.0, 50.0, 5.0), (10.0, 90.0, 5.0, 55.0)]
    moved = [(w, h, x + 37.0, y - 12.0) for w, h, x, y in angle]
    first, second = elastic_properties(angle), elastic_properties(moved)
    for key in ("ix", "iy", "ixy", "area"):
        assert first[key] == pytest.approx(second[key])
    # rotating the axes by the principal angle removes the product of inertia and keeps the trace
    ix, iy, ixy = first["ix"] * 1.3, first["iy"], first["ixy"]
    major, minor, degrees = principal(ix, iy, ixy)
    assert major + minor == pytest.approx(ix + iy)
    assert major * minor == pytest.approx(ix * iy - ixy**2)
    alpha = math.radians(degrees)
    rotated = (ix - iy) / 2.0 * math.sin(2.0 * alpha) + ixy * math.cos(2.0 * alpha)
    assert rotated == pytest.approx(0.0, abs=1e-9 * major)
    assert (ix + iy) / 2.0 + (ix - iy) / 2.0 * math.cos(2.0 * alpha) - ixy * math.sin(2.0 * alpha) == pytest.approx(
        major
    )
    solid = _run("G-1209", shape="solid_circle", yield_strength="235 MPa", diameter="80 mm")
    assert solid["shape_factor"] == pytest.approx(16.0 / (3.0 * math.pi))


def test_thin_walled_section_constants_agree_with_sectorial_integration():
    def warping(nodes, thicknesses, pole):
        """Warping constant of an unbranched thin-walled section about a pole, by sectorial coordinates."""
        omega = [0.0]
        for (x1, y1), (x2, y2) in zip(nodes, nodes[1:], strict=False):
            omega.append(omega[-1] + (x1 - pole[0]) * (y2 - pole[1]) - (x2 - pole[0]) * (y1 - pole[1]))
        area = first = second = 0.0
        for i, t in enumerate(thicknesses):
            length = math.dist(nodes[i], nodes[i + 1])
            w1, w2 = omega[i], omega[i + 1]
            area += t * length
            first += t * length * (w1 + w2) / 2.0
            second += t * length * (w1**2 + w1 * w2 + w2**2) / 3.0
        return second - first**2 / area

    h, b, tf, tw = 200.0, 75.0, 12.0, 8.0
    b0, h0 = b - tw / 2.0, h - tf
    dims = {"depth": f"{h} mm", "width": f"{b} mm", "flange_thickness": f"{tf} mm", "web_thickness": f"{tw} mm"}
    # channel: the shear centre is the pole that makes the warping constant smallest
    nodes = [(b0, h0 / 2.0), (0.0, h0 / 2.0), (0.0, -h0 / 2.0), (b0, -h0 / 2.0)]
    f0, f1, f2 = (warping(nodes, [tf, tw, tf], (-e, 0.0)) for e in (0.0, 20.0, 40.0))
    best = 20.0 * (3.0 * f0 - 4.0 * f1 + f2) / (2.0 * (f0 - 2.0 * f1 + f2))
    channel = _run("G-1211", shape="channel", **dims)
    assert channel["shear_centre_offset"] == pytest.approx(best)
    assert channel["warping_constant"] == pytest.approx(warping(nodes, [tf, tw, tf], (-best, 0.0)))
    same = _run(
        "G-1204", shape="channel", depth=f"{h} mm", width=f"{b} mm", thickness=f"{tw} mm", flange_thickness=f"{tf} mm"
    )
    assert same["warping_constant"] == pytest.approx(channel["warping_constant"])
    assert same["torsion_constant"] == pytest.approx(channel["torsion_constant"])
    # Z section: the shear centre is at the centroid by point symmetry
    nodes = [(-b0, h0 / 2.0), (0.0, h0 / 2.0), (0.0, -h0 / 2.0), (b0, -h0 / 2.0)]
    z = _run("G-1211", shape="z_section", **dims)
    assert z["warping_constant"] == pytest.approx(warping(nodes, [tf, tw, tf], (0.0, 0.0)))
    # doubly symmetric I agrees with G-1201
    i_dims = {"depth": "400 mm", "width": "200 mm", "flange_thickness": "16 mm", "web_thickness": "10 mm"}
    assert _run("G-1211", shape="i_section", **i_dims)["warping_constant"] == pytest.approx(
        _run("G-1201", depth="400 mm", flange_width="200 mm", flange_thickness="16 mm", web_thickness="10 mm")[
            "warping_constant"
        ]
    )
    # monosymmetry: the exact integral is close to the Kitipornchai-Trahair approximation and flips with the section
    mono = {"depth": "400 mm", "web_thickness": "8 mm"}
    top = {"top_flange_width": "250 mm", "top_flange_thickness": "16 mm"}
    bottom = {"bottom_flange_width": "150 mm", "bottom_flange_thickness": "12 mm"}
    flipped = {
        "top_flange_width": "150 mm",
        "top_flange_thickness": "12 mm",
        "bottom_flange_width": "250 mm",
        "bottom_flange_thickness": "16 mm",
    }
    up, down = _run("G-1213", **mono, **top, **bottom), _run("G-1213", **mono, **flipped)
    assert up["monosymmetry_parameter"] > 0.0
    assert up["monosymmetry_parameter"] == pytest.approx(up["approximate_parameter"], rel=0.03)
    assert down["monosymmetry_parameter"] == pytest.approx(-up["monosymmetry_parameter"])
    assert down["polar_radius_shear_centre"] == pytest.approx(up["polar_radius_shear_centre"])
    # a tee gives the same shear centre distance and polar radius in G-1205 and G-1213
    tee = _run("G-1205", shape="tee", depth="200 mm", width="200 mm", thickness="10 mm", flange_thickness="16 mm")
    as_mono = _run(
        "G-1213", depth="200 mm", top_flange_width="200 mm", top_flange_thickness="16 mm", web_thickness="10 mm"
    )
    assert as_mono["shear_centre_y0"] == pytest.approx(tee["shear_centre_y0"])
    assert as_mono["polar_radius_shear_centre"] == pytest.approx(tee["polar_radius_shear_centre"])
    # two angles back to back have twice the I_x of one angle
    one = _run("G-1204", shape="angle", depth="100 mm", width="75 mm", thickness="8 mm")
    pair = _run("G-1205", shape="double_angle", depth="100 mm", width="75 mm", thickness="8 mm", gap="10 mm")
    assert pair["moment_of_inertia_x"] == pytest.approx(2.0 * one["moment_of_inertia_x"])
    # Bredt for a thin circular tube equals 2·π·r³·t
    r, t = 95.0, 10.0
    half = f"{math.pi * r} mm"
    tube = _run(
        "G-1210",
        section_type="closed",
        walls=[{"length": half, "thickness": f"{t} mm"}] * 2,
        enclosed_area=f"{math.pi * r**2} mm**2",
    )
    assert tube["torsion_constant"] == pytest.approx(2.0 * math.pi * r**3 * t)


def test_general_open_section_spring_column_semi_rigid_beam_and_winkler_beam():
    def points(*rows):
        return [{"x": f"{x} mm", "y": f"{y} mm", "thickness": f"{t} mm"} for x, y, t in rows]

    # the general sectorial routine reproduces the closed-form channel and Z results
    dims = {"depth": "200 mm", "width": "75 mm", "flange_thickness": "12 mm", "web_thickness": "8 mm"}
    channel = _run("G-1212", points=points((71, 188, 0), (0, 188, 12), (0, 0, 8), (71, 0, 12)))
    closed = _run("G-1211", shape="channel", **dims)
    assert channel["warping_constant"] == pytest.approx(closed["warping_constant"])
    assert -channel["shear_centre_x"] == pytest.approx(closed["shear_centre_offset"])
    z = _run("G-1212", points=points((-71, 188, 0), (0, 188, 12), (0, 0, 8), (71, 0, 12)))
    assert z["warping_constant"] == pytest.approx(_run("G-1211", shape="z_section", **dims)["warping_constant"])
    assert z["shear_centre_x0"] == 0.0 and z["shear_centre_y0"] == 0.0
    # rotating and shifting the section does not change the warping constant or the shear centre offset
    lipped = [(48, 15, 0), (48, 0, 2), (0, 0, 2), (0, 98, 2), (48, 98, 2), (48, 83, 2)]
    turned = [(-y + 30.0, x - 7.0, t) for x, y, t in lipped]
    first, second = _run("G-1212", points=points(*lipped)), _run("G-1212", points=points(*turned))
    assert second["warping_constant"] == pytest.approx(first["warping_constant"])
    assert math.hypot(second["shear_centre_x0"], second["shear_centre_y0"]) == pytest.approx(
        math.hypot(first["shear_centre_x0"], first["shear_centre_y0"])
    )
    # cover plates on both flanges: parallel-axis theorem by hand
    plated = _run(
        "G-1217",
        depth="400 mm",
        flange_width="200 mm",
        flange_thickness="16 mm",
        web_thickness="10 mm",
        top_plate_width="180 mm",
        top_plate_thickness="12 mm",
        bottom_plate_width="180 mm",
        bottom_plate_thickness="12 mm",
    )
    bare = (200.0 * 400.0**3 - 190.0 * 368.0**3) / 12.0
    assert plated["moment_of_inertia_x"] == pytest.approx(bare + 2.0 * (180.0 * 12.0**3 / 12.0 + 2160.0 * 206.0**2))
    # spring-braced column: the critical load satisfies the buckling determinant of the two half-columns
    e, inertia, length = 210000.0, 2.0e7, 6000.0
    for k in (100.0, 500.0, 2000.0):
        col = _run(
            "G-2511",
            elastic_modulus=f"{e} MPa",
            moment_of_inertia=f"{inertia} mm**4",
            length="6 m",
            spring_stiffness=f"{k} N/mm",
        )
        p = col["critical_load"] * 1.0e3
        alpha = math.sqrt(p / (e * inertia))
        # midspan deflection under a unit lateral load at midspan of a beam-column, times k, equals one at buckling
        u = alpha * length / 2.0
        flexibility = (math.tan(u) - u) / (2.0 * p * alpha)
        assert k * flexibility == pytest.approx(-1.0, rel=1e-6)
        assert 1.0 < col["load_ratio"] < 4.0
        assert col["critical_load"] >= col["approximate_load"]
    # semi-rigid beam: the spring moment and the end rotation of the beam are compatible
    beam = _run(
        "G-3609",
        span="6 m",
        elastic_modulus="210000 MPa",
        moment_of_inertia="8.0e7 mm**4",
        connection_stiffness="20000 kN*m",
        uniform_load="20 kN/m",
        point_load="80 kN",
    )
    ei, span = 210000.0 * 8.0e7, 6000.0
    free = 20.0 * span**3 / (24.0 * ei) + 80.0e3 * span**2 / (16.0 * ei)
    rotation = free - beam["end_moment"] * 1.0e6 * span / (2.0 * ei)
    assert math.radians(beam["end_rotation"]) == pytest.approx(rotation)
    assert beam["end_moment"] * 1.0e6 == pytest.approx(20000.0e6 * rotation)
    # Winkler beam: the foundation reaction under an interior load integrates to the load
    common = {
        "load": "100 kN",
        "elastic_modulus": "210000 MPa",
        "moment_of_inertia": "5.0e7 mm**4",
        "subgrade_modulus": "50 MPa/m",
        "width": "300 mm",
        "length": "60 m",
    }
    step, total = 0.02, 0.0
    for i in range(1500):
        here = _run("G-3610", load_position="interior", distance=f"{(i + 0.5) * step} m", **common)
        total += 2.0 * here["pressure"] * 300.0 * step * 1.0e3
    assert total == pytest.approx(100.0e3, rel=1e-3)
    end = _run("G-3610", load_position="end", **common)
    inside = _run("G-3610", load_position="interior", **common)
    assert end["max_deflection"] == pytest.approx(4.0 * inside["max_deflection"])
    assert end["shear"] == pytest.approx(-100.0)


def test_tapered_member_rod_sag_and_column_with_distributed_axial_load():
    # tapered member: the equivalent inertia matches a direct numerical double integration of M/EI
    length, h1, h2, b, tf, tw = 12000.0, 300.0, 700.0, 200.0, 12.0, 8.0
    tapered = _run(
        "G-1218",
        length="12 m",
        depth_start=f"{h1} mm",
        depth_end=f"{h2} mm",
        flange_width=f"{b} mm",
        flange_thickness=f"{tf} mm",
        web_thickness=f"{tw} mm",
    )
    n, total = 4000, 0.0
    for k in range(n):
        x = (k + 0.5) * length / n
        h = h1 + (h2 - h1) * x / length
        inertia = (b * h**3 - (b - tw) * (h - 2.0 * tf) ** 3) / 12.0
        moment = x * (length - x) / 2.0  # unit uniform load
        unit = x / 2.0 if x <= length / 2.0 else (length - x) / 2.0
        total += moment * unit / inertia * length / n
    assert tapered["equivalent_inertia"] == pytest.approx(5.0 * length**4 / 384.0 / total, rel=2e-3)
    assert tapered["inertia_start"] < tapered["equivalent_inertia"] < tapered["inertia_end"]
    # rod sag: the parabola of that sag has the stated extra length, and the Ernst modulus tends to E
    rod = {"diameter": "20 mm", "length": "12 m", "elastic_modulus": "210000 MPa"}
    slack = _run("G-2006", tension="10 kN", **rod)
    f, chord = slack["sag"], 12000.0
    arc = sum(math.hypot(chord / 2000.0, 4.0 * f * (1.0 - 2.0 * (i + 0.5) / 2000.0) / 2000.0) for i in range(2000))
    assert arc - chord == pytest.approx(slack["slack"], rel=1e-3)
    assert _run("G-2006", tension="80 kN", **rod)["modulus_ratio"] == pytest.approx(1.0, abs=2e-3)
    again = _run("G-2006", tension="10 kN", target_span_over_sag=slack["span_over_sag"], **rod)
    assert again["required_tension"] == pytest.approx(10.0)
    # column: Timoshenko's coefficients, Euler limits, and loading along the height is more favourable
    col = {"length": "10 m", "elastic_modulus": "210000 MPa", "moment_of_inertia": "1.0e8 mm**4"}
    unit = 210000.0 * 1.0e8 / 10000.0**2 / 1.0e3
    own = _run("G-2510", end_conditions="cantilever", distributed_load="10 kN/m", **col)
    assert own["critical_distributed_total"] / unit == pytest.approx(7.837, rel=1e-4)
    pinned = _run("G-2510", end_conditions="pinned", distributed_load="10 kN/m", **col)
    assert pinned["critical_distributed_total"] / unit == pytest.approx(18.57, rel=1e-3)
    top = _run("G-2510", end_conditions="pinned", top_load="100 kN", **col)
    assert top["critical_top_load"] / unit == pytest.approx(math.pi**2, rel=1e-6)
    both = _run("G-2510", end_conditions="pinned", top_load="100 kN", distributed_load="20 kN/m", **col)
    assert top["critical_base_force"] < both["critical_base_force"] < pinned["critical_base_force"]
    # approximate rule P + q·L/2 = P_E for the pin-ended column
    assert both["load_factor"] * (100.0 + 0.5 * 200.0) == pytest.approx(math.pi**2 * unit, rel=0.03)


def test_truss_work_energy_and_lifting_point_equilibrium():
    def node(x, y, py=0.0, rx=0, ry=0):
        return {"x": f"{x} m", "y": f"{y} m", "load_y": f"{py} kN", "restraint_x": rx, "restraint_y": ry}

    nodes = [
        node(0, 0, rx=1, ry=1),
        node(3, 0, py=-20),
        node(6, 0, py=-35),
        node(9, 0, py=-10),
        node(12, 0, ry=1),
        node(3, 4),
        node(6, 4),
        node(9, 4),
    ]
    pairs = [(1, 2), (2, 3), (3, 4), (4, 5), (6, 7), (7, 8), (1, 6), (5, 8), (2, 6), (3, 7), (4, 8), (6, 3), (8, 3)]
    members = [{"start": a, "end": b, "area": f"{1500 + 100 * i} mm**2"} for i, (a, b) in enumerate(pairs)]
    # Clapeyron: the work of the loads, half of sum P x deflection, equals the strain energy of the members.
    work = 0.0
    for joint, load in ((2, 20.0), (3, 35.0), (4, 10.0)):
        out = _run("G-9003", nodes=nodes, members=members, elastic_modulus="205000 MPa", joint=joint)
        work += 0.5 * load * -out["deflection_y"]
    assert work == pytest.approx(out["strain_energy"], rel=1e-9)
    # Section through the second panel: the diagonal carries the panel shear.
    forces = _run("G-9001", nodes=nodes, members=[{"start": a, "end": b} for a, b in pairs], report_member=12)
    left_reaction = (20 * 9 + 35 * 6 + 10 * 3) / 12
    assert forces["member_force"] == pytest.approx((left_reaction - 20) * 5 / 4, rel=1e-9)

    points = [(0, 0), (5000, 400), (4200, 2600), (-300, 2100), (2500, 3300)]
    cg, weight = (2300.0, 1500.0), 180.0
    loads = [
        _run(
            "G-9307",
            load=f"{weight} kN",
            points=[{"x": f"{x} mm", "y": f"{y} mm"} for x, y in points],
            cg_x=f"{cg[0]} mm",
            cg_y=f"{cg[1]} mm",
            report_point=i,
        )["point_load"]
        for i in range(1, 6)
    ]
    assert sum(loads) == pytest.approx(weight, rel=1e-9)
    assert sum(r * x for r, (x, _) in zip(loads, points, strict=True)) == pytest.approx(weight * cg[0], rel=1e-9)
    assert sum(r * y for r, (_, y) in zip(loads, points, strict=True)) == pytest.approx(weight * cg[1], rel=1e-9)


def test_portal_frame_statics_and_agreement_with_bent_and_portal_method():
    frame = {
        "span": "9 m",
        "height": "5 m",
        "column_inertia": "1.5e8 mm**4",
        "beam_inertia": "3.2e8 mm**4",
        "elastic_modulus": "210000 MPa",
    }
    for base in ("pinned", "fixed"):
        out = _run("G-9101", base=base, beam_load="12 kN/m", eaves_load="25 kN", column_load="4 kN/m", **frame)
        # horizontal, vertical and moment equilibrium of the whole frame
        assert out["horizontal_reaction_left"] + out["horizontal_reaction_right"] == pytest.approx(-(25 + 4 * 5))
        assert out["vertical_reaction_left"] + out["vertical_reaction_right"] == pytest.approx(12 * 9)
        about_left = 12 * 9 * 4.5 + 25 * 5 + 4 * 5 * 2.5 + out["base_moment_left"] + out["base_moment_right"]
        assert out["vertical_reaction_right"] * 9 == pytest.approx(about_left)
        # each column as a free body: eaves moment from the base reactions
        right = -out["horizontal_reaction_right"] * 5 + out["base_moment_right"]
        assert out["eaves_moment_right"] == pytest.approx(right)
    # with a very stiff beam the frame is a bent with tops held against rotation (fixed bases) and, turned
    # upside down, a bent with pinned tops (pinned bases)
    stiff = dict(frame, beam_inertia="3.2e13 mm**4")
    columns = [{"height": "5 m", "moment_of_inertia": "1.5e8 mm**4"}] * 2
    for base, top in (("fixed", "rigid"), ("pinned", "pinned")):
        sway = _run("G-9101", base=base, eaves_load="25 kN", **stiff)["sway"]
        bent = _run("G-9104", columns=columns, load="25 kN", elastic_modulus="210000 MPa", top_connection=top)
        assert sway == pytest.approx(bent["displacement"], rel=1e-4)
    # portal method: column axial forces balance the overturning moment at every storey
    storeys = [{"height": f"{h} m", "load": f"{f} kN"} for h, f in ((3.2, 18), (3.2, 31), (3.6, 27), (4.4, 22))]
    for level in range(1, 5):
        out = _run("G-9103", storeys=storeys, bays=4, bay_width="7.5 m", report_storey=level)
        assert out["exterior_column_axial"] * 4 * 7.5 == pytest.approx(out["overturning_moment"])
        columns_total = 2 * out["exterior_column_shear"] + 3 * out["interior_column_shear"]
        assert columns_total == pytest.approx(out["storey_shear"])


def test_cable_profiles_state_change_and_storey_drift():
    # catenary: the sag found from H returns the same H; a shallow catenary tends to the parabola
    cable = {"span": "80 m", "load": "1.5 kN/m"}
    hung = _run("G-9502", profile="catenary", horizontal_tension="120 kN", **cable)
    back = _run("G-9502", profile="catenary", sag=f"{hung['sag']} mm", **cable)
    assert back["horizontal_tension"] == pytest.approx(120.0, rel=1e-9)
    assert back["cable_length"] == pytest.approx(hung["cable_length"], rel=1e-9)
    flat_c = _run("G-9502", profile="catenary", sag="0.8 m", **cable)
    flat_p = _run("G-9502", profile="parabola", sag="0.8 m", **cable)
    assert flat_c["horizontal_tension"] == pytest.approx(flat_p["horizontal_tension"], rel=1e-3)
    # parabola length by numerical integration
    n, f, span = 4000, flat_p["sag"] / 1e3, 80.0
    arc = sum(math.hypot(span / n, 4 * f * (1 - 2 * (i + 0.5) / n) / n) for i in range(n))
    assert arc == pytest.approx(flat_p["cable_length"], rel=1e-9)

    # change of state: the unstressed length, computed with exact parabola lengths, is conserved
    area, modulus, alpha, span_mm = 800.0, 165000.0, 1.2e-5, 90000.0
    start = {"span": "90 m", "area": "800 mm**2", "elastic_modulus": "165000 MPa", "initial_tension": "180 kN"}
    end = _run(
        "G-9504",
        initial_load="0.08 kN/m",
        final_load="0.25 kN/m",
        temperature_change="-25 delta_degC",
        span_change="12 mm",
        **start,
    )

    def unstressed(span, load, tension_kn, warming):
        length = _run(
            "G-9502",
            profile="parabola",
            span=f"{span} mm",
            load=f"{load} kN/m",
            sag=f"{load * span**2 / (8e3 * tension_kn)} mm",
        )
        strain = tension_kn * 1e3 / (modulus * area) + alpha * warming
        return length["cable_length"] * 1e3 - strain * span

    before = unstressed(span_mm, 0.08, 180.0, 0.0)
    after = unstressed(span_mm + 12.0, 0.25, end["final_tension"], -25.0)
    assert after - before == pytest.approx(0.0, abs=0.05)

    # storey drift with rigid beams equals the bent with tops held against rotation
    drift = _run(
        "G-9105",
        storey_shear="120 kN",
        storey_height="4 m",
        column_inertia_sum="6e8 mm**4",
        beam_inertia_sum="1e16 mm**4",
        beam_span="6 m",
        elastic_modulus="210000 MPa",
    )
    bent = _run(
        "G-9104",
        columns=[{"height": "4 m", "moment_of_inertia": "2e8 mm**4"}] * 3,
        load="120 kN",
        elastic_modulus="210000 MPa",
        top_connection="rigid",
    )
    assert drift["storey_drift"] == pytest.approx(bent["displacement"], rel=1e-6)


def test_plate_buckling_factors_and_interaction():
    plate = {"width": "800 mm", "thickness": "8 mm", "elastic_modulus": "200000 MPa", "edges": "simply_supported"}
    # the garland curve: k never falls below 4 and returns to 4 at whole aspect ratios
    for ratio in (0.6, 1.0, 1.4142, 2.0, 2.4495, 3.0, 5.5):
        k = _run("G-5001", length=f"{800 * ratio} mm", **plate)["buckling_factor"]
        assert k >= 4.0 - 1e-12
        if float(ratio).is_integer():
            assert k == pytest.approx(4.0)
    # transition between one and two half-waves at a/b = sqrt(2): k = 4.5
    assert _run("G-5001", length=f"{800 * math.sqrt(2)} mm", **plate)["buckling_factor"] == pytest.approx(4.5)

    # the stress-gradient expressions join up at psi = 1, 0 and -1
    def k_at(psi):
        return _run("G-5001", stress_ratio=psi, **plate)["buckling_factor"]

    assert k_at(0.9999) == pytest.approx(4.0, rel=1e-3)
    assert k_at(1e-6) == pytest.approx(k_at(0.0), rel=1e-4)
    assert k_at(-0.9999) == pytest.approx(k_at(-1.0), rel=3e-3)
    # shear: the two aspect-ratio branches are the same panel turned through 90 degrees
    web = {"thickness": "8 mm", "elastic_modulus": "200000 MPa", "edges": "simply_supported"}
    tall = _run("G-5002", depth="1500 mm", length="600 mm", **web)["critical_shear_stress"]
    wide = _run("G-5002", depth="600 mm", length="1500 mm", **web)["critical_shear_stress"]
    assert tall == pytest.approx(wide)
    # interaction: scaling every stress by the load factor lands on the curve
    stresses = {"compression": 22.0, "bending": 140.0, "shear": 35.0}
    critical = {"critical_compression": "70 MPa", "critical_bending": "420 MPa", "critical_shear": "95 MPa"}
    first = _run("G-5003", **{k: f"{x} MPa" for k, x in stresses.items()}, **critical)
    scaled = {k: f"{x * first['load_factor']} MPa" for k, x in stresses.items()}
    assert _run("G-5003", **scaled, **critical)["interaction"] == pytest.approx(1.0)


def test_beam_line_deflection_check_and_paint_quantity():
    beam = {
        "span": "6 m",
        "elastic_modulus": "200000 MPa",
        "moment_of_inertia": "1.0e8 mm**4",
        "uniform_load": "20 kN/m",
    }
    # a connection far below its ultimate moment is the linear spring of G-3609
    linear = _run("G-3609", connection_stiffness="20000 kN*m", **beam)
    strong = _run("G-6506", initial_stiffness="20000 kN*m", ultimate_moment="1e6 kN*m", shape_parameter=2, **beam)
    assert strong["end_moment"] == pytest.approx(linear["end_moment"], rel=1e-6)
    # the working point lies on both the beam line and the connection curve, and softens with a rounder knee
    previous = linear["end_moment"]
    for shape in (8.0, 3.0, 1.5, 0.8):
        r = _run("G-6506", initial_stiffness="20000 kN*m", ultimate_moment="60 kN*m", shape_parameter=shape, **beam)
        theta = math.radians(r["end_rotation"])
        assert r["end_moment"] == pytest.approx(60.0 - 2.0 * 200000 * 1.0e8 / 6000 * theta / 1e6, rel=1e-9)
        assert r["end_moment"] == pytest.approx(g6506.connection_moment(theta, 20000.0, 60.0, shape), rel=1e-9)
        assert r["end_moment"] < previous
        assert r["end_moment"] + r["midspan_moment"] == pytest.approx(90.0)
        previous = r["end_moment"]
    # deflection check: the required inertia, put back in, sits exactly on the limit; and G-3601 agrees
    case = {"support": "simply_supported", "span": "7 m", "elastic_modulus": "210000 MPa", "limit_ratio": 300}
    first = _run("G-8006", moment_of_inertia="9.0e7 mm**4", uniform_load="14 kN/m", point_load="25 kN", **case)
    again = _run(
        "G-8006",
        moment_of_inertia=f"{first['required_inertia']} mm**4",
        uniform_load="14 kN/m",
        point_load="25 kN",
        **case,
    )
    assert again["utilisation"] == pytest.approx(1.0)
    assert first["deflection"] == pytest.approx(first["deflection_uniform"] + first["deflection_point"])
    # paint: volume scales with coats and inversely with (1 - loss); wet film times solids is the dry film
    paint = {
        "painted_perimeter": "1353 mm",
        "mass_per_length": "57.1 kg/m",
        "total_length": "120 m",
        "dry_film_thickness": "80 um",
        "volume_solids": 0.6,
    }
    one = _run("G-8605", loss_fraction=0.25, **paint)
    three = _run("G-8605", loss_fraction=0.25, coats=3, **paint)
    assert three["paint_volume"] == pytest.approx(3.0 * one["paint_volume"])
    assert one["paint_volume"] * 0.75 * 0.6 * 1e-3 == pytest.approx(one["total_area"] * 80e-6)
    assert one["wet_film_thickness"] * 0.6 == pytest.approx(80.0)
    assert one["surface_per_tonne"] * one["total_mass"] / 1000.0 == pytest.approx(one["total_area"])


def test_purlin_sag_rods_crane_girder_and_weight_summary():
    # weak-axis purlin moments agree with the three-moment solution of the continuous beam over the rods
    for rods, spans in (("one_at_midspan", 2), ("two_at_third_points", 3)):
        length = 6.0 / spans
        inner = g3603.support_moments([length] * spans, [1.0] * spans)[1]
        at_rod, between, rod = g7301.minor_axis(rods, 1.0, 6.0)
        assert at_rod == pytest.approx(-inner)
        assert between == pytest.approx((length / 2.0 - at_rod / length) ** 2 / 2.0)
        assert rod == pytest.approx(length + 2.0 * at_rod / length if spans == 2 else length + at_rod / length)
    purlin = {"span": "6 m", "vertical_load": "2 kN/m", "roof_slope": "15 deg"}
    moduli = {"section_modulus_major": "6.0e4 mm**3", "section_modulus_minor": "1.2e4 mm**3"}
    stresses = [
        _run("G-7301", sag_rods=rods, **purlin, **moduli)["max_stress"]
        for rods in ("none", "one_at_midspan", "two_at_third_points")
    ]
    assert stresses[0] > stresses[1] > stresses[2]
    # crane girder: the wheel effects equal the moving-load calculation, and the column reaction is found by
    # brute force over train positions
    wheels = [
        {"load": "140 kN", "spacing": "0 m"},
        {"load": "140 kN", "spacing": "3.6 m"},
        {"load": "90 kN", "spacing": "1.2 m"},
        {"load": "90 kN", "spacing": "3.2 m"},
    ]
    crane = _run("G-8205", span="7.5 m", wheels=wheels, dynamic_factor=1.25, lateral_fraction=0.08)
    moving = _run("G-3604", span="7.5 m", wheels=wheels)
    assert crane["wheel_moment"] == pytest.approx(moving["max_moment"])
    assert crane["max_moment"] == pytest.approx(1.25 * moving["max_moment"])
    assert crane["lateral_moment"] == pytest.approx(0.08 * moving["max_moment"])
    loads, xs = [140.0, 140.0, 90.0, 90.0], [0.0, 3.6, 4.8, 8.0]
    brute = max(
        sum(p * max(0.0, 1.0 - abs(x - 0.001 * k) / 7.5) for p, x in zip(loads, xs, strict=True)) for k in range(8001)
    )
    assert crane["wheel_column_reaction"] == pytest.approx(brute)
    assert crane["wheel_column_reaction"] >= crane["wheel_shear"]
    # weight summary: doubling every quantity doubles the mass and leaves the heaviest piece alone
    rows = [
        {"mass_per_length": "42.2 kg/m", "length": "7.5 m", "quantity": 4},
        {"mass_per_length": "66.3 kg/m", "length": "5 m", "quantity": 3},
    ]
    once = _run("G-9601", members=rows, connection_allowance=0.1)
    twice = _run("G-9601", members=[{**r, "quantity": 2 * r["quantity"]} for r in rows], connection_allowance=0.1)
    assert twice["total_mass"] == pytest.approx(2.0 * once["total_mass"])
    assert twice["heaviest_piece"] == pytest.approx(once["heaviest_piece"]) == pytest.approx(331.5)
    assert once["total_mass"] == pytest.approx(1.1 * (42.2 * 7.5 * 4 + 66.3 * 5 * 3))


def test_parallel_chord_truss_vierendeel_and_plate_girder_sizing():
    # truss: the solver's largest forces equal the method of sections for every layout and size
    for panels in (2, 4, 8, 12, 18):
        for kind in ("pratt", "howe", "warren"):
            r = _run(
                "G-9002",
                truss_type=kind,
                panels=panels,
                panel_length="2.5 m",
                depth="2 m",
                panel_load="10 kN",
                loaded_chord="top",
            )
            half = panels // 2
            moments = [10.0 * 2.5 * j * (panels - j) / 2.0 for j in range(panels + 1)]
            chords = sorted([moments[half] / 2.0, moments[half - 1] / 2.0])
            assert sorted([r["top_chord_force"], r["bottom_chord_force"]]) == pytest.approx(chords, abs=1e-9)
            end_diagonal = (panels - 1) * 10.0 / 2.0 * math.hypot(2.5, 2.0) / 2.0
            assert max(r["diagonal_tension"], r["diagonal_compression"]) == pytest.approx(end_diagonal)
            if kind == "pratt":
                assert r["diagonal_compression"] == 0.0
                assert r["top_chord_force"] >= r["bottom_chord_force"]
            if kind == "howe":
                assert r["diagonal_tension"] == 0.0
    # Vierendeel: chord moments and post moments are in equilibrium at every joint, and the chord forces
    # times the depth plus the two chord moments make up the girder moment at the panel ends
    shears = g9006.panel_shears(8, 12.0)
    posts = g9006.post_moments(8, 2.0, 12.0)
    assert sum(shears) == pytest.approx(0.0)
    assert posts[4] == pytest.approx(0.0)
    assert posts[1] == pytest.approx((shears[0] + shears[1]) * 2.0 / 4.0)
    mids = g9006.panel_mid_moments(8, 2.0, 12.0)
    for k in range(1, 9):
        x = (k - 0.5) * 2.0
        beam = 42.0 * x - 12.0 * sum(x - 2.0 * j for j in range(1, k))
        assert mids[k - 1] == pytest.approx(beam)
    # plate girder: at the least-weight depth the web area equals the two flanges, and the area is a minimum
    modulus, lam = 2.4e7, 140.0
    depth = (1.5 * modulus * lam) ** (1.0 / 3.0)
    web, flange, area = g5401.proportions(modulus, depth, lam)
    assert web * depth == pytest.approx(2.0 * flange)
    for factor in (0.9, 0.97, 1.03, 1.1):
        other = g5401.proportions(modulus, factor * depth, lam)[2]
        assert area < other < 1.02 * area
    # and the proportions deliver the modulus asked for, by the exact thin-walled expression
    inertia = 2.0 * flange * (depth / 2.0) ** 2 + web * depth**3 / 12.0
    assert inertia / (depth / 2.0) == pytest.approx(modulus)


def test_steel_batch_25_independent_checks():
    # warping torsion: solve E·I_w·ψ″ − G·J·ψ = m for ψ = φ″ by finite differences (ψ = 0 at fork supports)
    # and compare the bimoment −E·I_w·ψ at midspan with the closed forms
    def bimoment_fd(span, a, torque, uniform, cells=4000):
        h = span / cells
        load = [uniform] * (cells + 1)
        load[cells // 2] += torque / h
        # unknowns ψ_1..ψ_{n-1}; a²·(ψ_{i-1} − 2ψ_i + ψ_{i+1})/h² − ψ_i = m_i   (ψ scaled by G·J)
        lower = upper = a**2 / h**2
        diag = -2.0 * a**2 / h**2 - 1.0
        c, d = [0.0] * (cells + 1), [0.0] * (cells + 1)
        for i in range(1, cells):
            denom = diag - lower * c[i - 1]
            c[i] = upper / denom
            d[i] = (load[i] - lower * d[i - 1]) / denom
        psi = [0.0] * (cells + 1)
        for i in range(cells - 1, 0, -1):
            psi[i] = d[i] - c[i] * psi[i + 1]
        return -(a**2) * psi[cells // 2]

    for span, a in ((6000.0, 1700.0), (3000.0, 4000.0), (12000.0, 900.0)):
        point = g3510.torsion_response(span, a, 5.0e6, 0.0)
        assert point["bimoment"] == pytest.approx(bimoment_fd(span, a, 5.0e6, 0.0), rel=2e-3)
        spread = g3510.torsion_response(span, a, 0.0, 2.0e3)
        assert spread["bimoment"] == pytest.approx(bimoment_fd(span, a, 0.0, 2.0e3), rel=1e-4)
        # the St Venant and warping torques at a support add up to the reaction torque
        both = g3510.torsion_response(span, a, 5.0e6, 2.0e3)
        assert both["st_venant_end"] + both["warping_end"] == pytest.approx(5.0e6 / 2.0 + 2.0e3 * span / 2.0)
    # short member: the flanges carry everything in bending, B = T·L/4; long member: B = T·a/2
    assert g3510.torsion_response(100.0, 5000.0, 4.0e6, 0.0)["bimoment"] == pytest.approx(4.0e6 * 100.0 / 4.0, rel=1e-3)
    assert g3510.torsion_response(50000.0, 500.0, 4.0e6, 0.0)["bimoment"] == pytest.approx(4.0e6 * 500.0 / 2.0)
    # stepped column: top displacement of the free cantilever by numerical integration of M·m̄/(E·I)
    height, upper, ei_u, ei_l, level = 12000.0, 4000.0, 4.0e14, 2.0e15, 3000.0
    steps = 24000
    moment, force = 2.0e8, 3.0e4

    def integrate(fn):
        h = height / steps
        return sum(fn((i + 0.5) * h) for i in range(steps)) * h

    def stiff(x):
        return ei_u if x < upper else ei_l

    flexibility = integrate(lambda x: x * x / stiff(x))
    delta = integrate(lambda x: ((moment if x > upper else 0.0) + force * max(0.0, x - level)) * x / stiff(x))
    got_f, got_d = g8215.top_displacements(height, upper, ei_u, ei_l, moment, force, level)
    assert got_f == pytest.approx(flexibility, rel=1e-6)
    assert got_d == pytest.approx(delta, rel=1e-6)
    # bent: horizontal and moment equilibrium of the whole frame, and equal sway of the two tops
    r = _run(
        "G-8215",
        height="12 m",
        upper_height="4 m",
        upper_inertia="2e9 mm**4",
        lower_inertia="1e10 mm**4",
        elastic_modulus="206000 MPa",
        top_force="20 kN",
        left_moment="200 kN*m",
        right_moment="-80 kN*m",
        left_force="30 kN",
        right_force="12 kN",
        crane_force_level="3 m",
    )
    assert r["left_base_shear"] + r["right_base_shear"] == pytest.approx(20.0 + 30.0 + 12.0)
    total = 20.0 * 12.0 + 200.0 - 80.0 + (30.0 + 12.0) * 9.0
    assert r["left_base_moment"] + r["right_base_moment"] == pytest.approx(total)
    # equipment legs: with the force along a diameter through a leg, the leg forces W/n + 4M·cos θ/(n·D)
    # are in vertical and moment equilibrium
    for n in (3, 4, 6, 8):
        r = _run(
            "G-9405",
            weight="300 kN",
            lateral_force="50 kN",
            force_height="4 m",
            legs=n,
            leg_circle_diameter="2.4 m",
            leg_length="1.5 m",
            leg_base="fixed",
        )
        forces = [300.0 / n + 4.0 * 200.0 / (n * 2.4) * math.cos(2.0 * math.pi * i / n) for i in range(n)]
        assert sum(forces) == pytest.approx(300.0)
        assert sum(f * 1.2 * math.cos(2.0 * math.pi * i / n) for i, f in enumerate(forces)) == pytest.approx(200.0)
        assert r["max_leg_compression"] == pytest.approx(max(forces))
        assert r["leg_moment"] == pytest.approx(50.0 / n * 1.5 / 2.0)


def test_steel_batch_26_en_plate_slenderness_agrees_with_elastic_critical_stresses():
    # EN 1993-1-5 writes the slendernesses with the constants 28.4, 37.4 and 86.4; they must equal
    # √(f_y/σ_cr) and 0.76·√(f_yw/τ_cr) with the elastic critical stresses of G-5001 and G-5002 for E = 210 GPa
    steel = {"elastic_modulus": "210000 MPa", "yield_strength": "355 MPa"}
    for psi in (1.0, 0.5, 0.0, -0.5, -2.0):
        plate = _run("G-5001", width="900 mm", thickness="8 mm", edges="simply_supported", stress_ratio=psi, **steel)
        en = _run("G-5004", width="900 mm", thickness="8 mm", yield_strength="355 MPa", stress_ratio=psi)
        assert en["plate_slenderness"] == pytest.approx(plate["plate_slenderness"], rel=2e-3)
        assert en["effective_width"] == pytest.approx(en["reduction_factor"] * en["compressed_width"])
        assert en["effective_width_edge_1"] + en["effective_width_edge_2"] == pytest.approx(en["effective_width"])
    for spacing in (None, "900 mm", "3000 mm"):
        extra = {} if spacing is None else {"length": spacing}
        panel = _run("G-5002", depth="1500 mm", thickness="10 mm", edges="simply_supported", **extra, **steel)
        extra = {} if spacing is None else {"stiffener_spacing": spacing}
        web = _run(
            "G-5101", web_depth="1500 mm", web_thickness="10 mm", yield_strength="355 MPa", end_post="rigid", **extra
        )
        tau_cr = panel["critical_shear_stress"]
        assert web["web_slenderness"] == pytest.approx(0.76 * math.sqrt(355.0 / tau_cr), rel=3e-3)
        assert web["shear_buckling_factor"] == pytest.approx(panel["shear_buckling_factor"])
    # outstand: uniform compression gives the same k_σ whichever edge is named, and ρ never exceeds 1
    free = _run("G-5005", width="160 mm", thickness="8 mm", yield_strength="355 MPa", largest_compression="free_edge")
    fixed = _run(
        "G-5005", width="160 mm", thickness="8 mm", yield_strength="355 MPa", largest_compression="supported_edge"
    )
    assert free["reduction_factor"] == pytest.approx(fixed["reduction_factor"])
    assert 0.0 < free["reduction_factor"] <= 1.0


def test_steel_batch_27_en_shear_interaction_and_flange_checks():
    # interaction (7.1): the moment returned as M_V,Rd must give an interaction value of exactly 1
    girder = {
        "plastic_moment_resistance": "7400 kN*m",
        "flange_moment_resistance": "5414 kN*m",
        "web_shear_resistance": "1692 kN",
    }
    for shear in (900.0, 1200.0, 1500.0, 1692.0):
        first = _run("G-5103", design_moment="6500 kN*m", design_shear=f"{shear} kN", **girder)
        limit = first["moment_resistance_with_shear"]
        at_limit = _run("G-5103", design_moment=f"{limit} kN*m", design_shear=f"{shear} kN", **girder)
        assert at_limit["interaction"] == pytest.approx(1.0)
        assert 5414.0 - 1e-9 <= limit <= 7400.0
    # flange contribution: parabolic in M_Ed/M_f,Rd, and the anchorage length is at least a quarter of a
    panel = {
        "flange_width": "400 mm",
        "flange_thickness": "25 mm",
        "flange_yield_strength": "355 MPa",
        "web_depth": "1500 mm",
        "web_thickness": "10 mm",
        "web_yield_strength": "355 MPa",
        "stiffener_spacing": "2000 mm",
    }
    zero = _run("G-5102", design_moment="0 kN*m", **panel)
    half = _run("G-5102", design_moment=f"{zero['flange_moment_resistance_used'] / 2} kN*m", **panel)
    assert half["flange_shear_contribution"] == pytest.approx(0.75 * zero["flange_shear_contribution"])
    assert zero["anchorage_length"] > 0.25 * 2000.0
    # flange induced buckling: a web of the minimum thickness sits exactly on the limit
    for use in ("plastic_rotation", "plastic_moment", "elastic_moment"):
        base = {
            "web_depth": "1800 mm",
            "compression_flange_area": "15000 mm**2",
            "flange_yield_strength": "355 MPa",
            "resistance_utilized": use,
        }
        thin = _run("G-5015", web_thickness="10 mm", **base)["minimum_web_thickness"]
        assert _run("G-5015", web_thickness=f"{thin} mm", **base)["utilization"] == pytest.approx(1.0)


def test_steel_batch_28_en_transverse_force_limits():
    web = {
        "web_depth": "1200 mm",
        "web_yield_strength": "355 MPa",
        "flange_width": "300 mm",
        "flange_thickness": "20 mm",
        "flange_yield_strength": "355 MPa",
        "stiff_bearing_length": "150 mm",
    }
    previous = 0.0
    for thickness in (6, 8, 10, 14, 20, 30, 40):
        r = _run("G-5206", web_thickness=f"{thickness} mm", load_application="one_flange", **web)
        # resistance = χ_F·ℓ_y·t_w·f_yw never exceeds yielding over the loaded length, and for a slender web
        # equals 0.5·√(F_cr·F_y) with F_y = ℓ_y·t_w·f_yw
        yield_force = r["effective_loaded_length"] * thickness * 355.0 / 1e3
        assert r["force_resistance"] <= yield_force * (1 + 1e-12)
        if r["slenderness"] > 0.5:
            assert r["force_resistance"] == pytest.approx(0.5 * math.sqrt(r["critical_force"] * yield_force))
        else:
            assert r["m2"] == 0.0
        assert r["force_resistance"] > previous
        previous = r["force_resistance"]
    both = _run("G-5206", web_thickness="10 mm", load_application="both_flanges", **web)
    one = _run("G-5206", web_thickness="10 mm", load_application="one_flange", **web)
    assert both["force_resistance"] == pytest.approx(one["force_resistance"] * math.sqrt(3.5 / 6.0))
    # interaction: the allowable force and the allowable η1 both land on 1.4
    r = _run("G-5207", design_force="500 kN", force_resistance="800 kN", eta_1=0.9)
    at_force = _run("G-5207", design_force=f"{r['allowable_force']} kN", force_resistance="800 kN", eta_1=0.9)
    assert at_force["interaction"] == pytest.approx(1.4)
    at_eta = _run("G-5207", design_force="500 kN", force_resistance="800 kN", eta_1=r["allowable_eta_1"])
    assert at_eta["interaction"] <= 1.4 + 1e-12


def test_steel_batch_29_en_stiffener_requirements():
    # (9.6): the two expressions meet at a/h_w = √2, and the provided I_st agrees with G-1206 (plates)
    from calcbasis_mechanical.steel.g5305_en_intermediate_transverse_stiffener import required_inertia

    assert required_inertia(1000.0, 8.0, 1000.0 * math.sqrt(2.0) * (1 - 1e-12)) == pytest.approx(
        required_inertia(1000.0, 8.0, 1000.0 * math.sqrt(2.0))
    )
    r = _run(
        "G-5305",
        web_depth="1200 mm",
        web_thickness="8 mm",
        stiffener_spacing="1500 mm",
        web_yield_strength="235 MPa",
        stiffener_outstand="90 mm",
        stiffener_thickness="10 mm",
    )
    web_strip = 30.0 * 8.0 + 10.0
    by_parts = 10.0 * 188.0**3 / 12.0 + (web_strip - 10.0) * 8.0**3 / 12.0
    assert r["provided_inertia"] == pytest.approx(by_parts)
    assert r["effective_area"] == pytest.approx(2 * 90.0 * 10.0 + web_strip * 8.0)
    # (9.3): a flat exactly at the limiting b/t has a utilization of 1
    limit = _run("G-5309", yield_strength="355 MPa", outstand="100 mm", thickness="10 mm")["limit_width_to_thickness"]
    at_limit = _run("G-5309", yield_strength="355 MPa", outstand=f"{limit * 10.0} mm", thickness="10 mm")
    assert at_limit["utilization"] == pytest.approx(1.0)
    # end post: the area needed is inversely proportional to the stiffener distance
    near = _run("G-5302", web_depth="1800 mm", web_thickness="12 mm", stiffener_distance="250 mm")
    far = _run("G-5302", web_depth="1800 mm", web_thickness="12 mm", stiffener_distance="500 mm")
    assert near["required_area"] == pytest.approx(2.0 * far["required_area"])
    assert near["required_area"] * 250.0 == pytest.approx(near["required_section_modulus"])


def test_steel_batch_30_en_shear_lag_welds_corrugated_web():
    from calcbasis_mechanical.steel.g5008_en_shear_lag_effective_width import shear_lag_factor
    from calcbasis_mechanical.steel.g5410_en_corrugated_web_girder import corrugation

    # Table 3.1: the two ranges of κ meet at 0.70 to within half a percent, and β never rises with κ
    for location, large in (("sagging", 5.9), ("hogging", 8.6)):
        assert shear_lag_factor(0.70, location) == pytest.approx(1.0 / (large * 0.70), rel=7e-3)
        values = [shear_lag_factor(0.02 + 0.01 * i, location) for i in range(200)]
        assert all(b <= a + 1e-12 for a, b in zip(values, values[1:], strict=False))
    assert shear_lag_factor(0.5, "end_support") == pytest.approx(0.6 * shear_lag_factor(0.5, "sagging"))
    assert shear_lag_factor(0.03, "end_support") == shear_lag_factor(0.03, "sagging")
    # I_z of a corrugation by numerical integration along the folded centre line
    flat, projection, depth, t = 180.0, 110.0, 95.0, 4.0
    g = corrugation(flat, projection, depth, t)
    n = 20000
    inclined = sum((-depth / 2.0 + depth * (i + 0.5) / n) ** 2 for i in range(n)) * t * g["inclined"] / n
    assert g["inertia"] == pytest.approx(t * flat * (depth / 2.0) ** 2 + inclined, rel=1e-8)
    # a web stocky in both modes reaches the plastic shear resistance h_w·t_w·f_yw/√3
    stocky = _run(
        "G-5410",
        web_depth="800 mm",
        web_thickness="10 mm",
        web_yield_strength="235 MPa",
        flat_length="120 mm",
        inclined_projection="90 mm",
        corrugation_depth="80 mm",
    )
    assert stocky["shear_resistance"] == pytest.approx(235.0 / math.sqrt(3.0) * 800.0 * 10.0 * 1e-3)
    # weld flow: the two branches are equal when V_Ed = V_lim and χ_w = η
    web = dict(web_depth="1000 mm", web_thickness="10 mm", web_yield_strength="355 MPa", web_factor=1.2)
    low = _run("G-5308", design_shear="100 kN", **web)
    assert low["limit_shear"] * 1e3 / 1000.0 == pytest.approx(low["full_shear_flow"])
    assert low["shear_flow"] == pytest.approx(100.0)


def test_steel_batch_31_gb_local_compression_and_stiffeners():
    from calcbasis_mechanical.steel.g5306_gb_transverse_stiffener_sizing import stiffener_inertia
    from calcbasis_mechanical.steel.g5307_gb_longitudinal_stiffener import required_inertia

    # (6.3.6-4) and (6.3.6-5) differ by about 2 % at a/h_0 = 0.85, and the second grows with a/h_0 up to 2
    at = required_inertia(1000.0, 10.0, 850.0)
    beyond = required_inertia(1000.0, 10.0, 850.0001)
    assert at == pytest.approx(1.5e6)
    assert beyond / at == pytest.approx((2.5 - 0.45 * 0.85) * 0.85**2 / 1.5, rel=1e-6)
    values = [required_inertia(1000.0, 10.0, 860.0 + 10.0 * i) for i in range(115)]
    assert all(b > a for a, b in zip(values, values[1:], strict=False))
    # I_z of a pair about the web centre line equals two single plates by the parallel-axis theorem plus
    # the strip of the same thickness across the web
    bs, ts, tw = 110.0, 8.0, 10.0
    single = ts * bs**3 / 12.0 + ts * bs * (bs / 2.0 + tw / 2.0) ** 2
    assert stiffener_inertia(bs, ts, tw, True) == pytest.approx(2.0 * single + ts * tw**3 / 12.0)
    assert stiffener_inertia(bs, ts, tw, False) == pytest.approx(ts * bs**3 / 12.0 + ts * bs * (bs / 2.0) ** 2)
    # local compression: the stress is inversely proportional to l_z, whichever way l_z is found
    base = dict(load="200 kN", web_thickness="8 mm", design_strength="215 MPa")
    simple = _run("G-5208", bearing_length="100 mm", flange_distance="16 mm", rail_height="50 mm", **base)
    assert simple["distribution_length"] == pytest.approx(280.0)
    direct = _run("G-5208", distribution_length="280 mm", **base)
    assert direct["local_stress"] == pytest.approx(simple["local_stress"])
    stiff = _run("G-5208", flange_inertia="8.0e5 mm**4", **base)
    assert stiff["distribution_length"] == pytest.approx(3.25 * (8.0e5 / 8.0) ** (1.0 / 3.0))
    assert stiff["local_stress"] * stiff["distribution_length"] == pytest.approx(200e3 / 8.0)


def test_steel_batch_32_gb_post_buckling_strength():
    from calcbasis_mechanical.steel.g5105_gb_post_buckling_shear import (
        critical_shear_stress,
        shear_slenderness,
        ultimate_shear_factor,
    )
    from calcbasis_mechanical.steel.g5106_gb_post_buckling_moment_shear import (
        effective_depth_factor,
        interaction_value,
    )

    # the three ranges of V_u, τ_cr and ρ join: continuous at the lower limit, a small step down at the upper
    assert ultimate_shear_factor(0.8) == pytest.approx(ultimate_shear_factor(0.8 + 1e-9))
    assert ultimate_shear_factor(1.2 + 1e-9) == pytest.approx(ultimate_shear_factor(1.2), rel=5e-3)
    assert critical_shear_stress(1.2 + 1e-9, 100.0) == pytest.approx(critical_shear_stress(1.2, 100.0), rel=2e-3)
    assert effective_depth_factor(1.25 + 1e-9) == pytest.approx(effective_depth_factor(1.25), rel=1e-3)
    # post-buckling resistance never falls below the buckling load
    for i in range(1, 60):
        lam = 0.05 * i
        assert ultimate_shear_factor(lam) >= critical_shear_stress(lam, 1.0) - 1e-12
    # the two slenderness expressions agree at a = h_0, and h_0/a = 0 gives the long-panel limit
    assert shear_slenderness(1000.0, 8.0, 1000.0, 1.0, 1.0) == pytest.approx(125.0 / (37.0 * math.sqrt(9.34)))
    assert shear_slenderness(1000.0, 8.0, None, 1.0, 1.0) == pytest.approx(
        shear_slenderness(1000.0, 8.0, 1e9, 1.0, 1.0), rel=1e-9
    )
    # interaction: on the boundary curve the value is exactly 1
    m_f, m_eu, v_u = 2000.0, 3000.0, 900.0
    for shear in (450.0, 600.0, 750.0, 900.0):
        moment = m_f + (m_eu - m_f) * (1.0 - (shear / (0.5 * v_u) - 1.0) ** 2)
        assert interaction_value(moment, shear, m_f, m_eu, v_u) == pytest.approx(1.0)
    assert interaction_value(m_eu, 100.0, m_f, m_eu, v_u) == pytest.approx(1.0)
    assert interaction_value(500.0, v_u, m_f, m_eu, v_u) == pytest.approx(1.0)


def test_steel_batch_33_gb_lattice_columns_and_bracing_force():
    from calcbasis_mechanical.steel.g4407_gb_column_bracing_force import bracing_force

    # (7.5.1-2) reduces to N/60 at mid-height, is symmetric in α and grows towards the ends
    assert bracing_force("single_brace", 600.0, 0.5, 1, 1) == pytest.approx(10.0)
    assert bracing_force("single_brace", 600.0, 0.2, 1, 1) == pytest.approx(
        bracing_force("single_brace", 600.0, 0.8, 1, 1)
    )
    assert bracing_force("single_brace", 600.0, 0.2, 1, 1) > bracing_force("single_brace", 600.0, 0.4, 1, 1)
    # a row of one column is the single column, and (7.5.2) is (7.5.1-3) times the group factor of (7.5.1-4)
    assert bracing_force("column_row", 600.0, 0.5, 1, 1) == pytest.approx(10.0)
    assert bracing_force("truss_chords", 900.0, 0.5, 4, 6) == pytest.approx(
        bracing_force("multiple_braces", 900.0, 0.5, 4, 1) * (0.6 + 0.4 / 6)
    )
    # equivalent slenderness: a four-limb battened member about x equals the two-limb battened one
    two = _run("G-2404", member_type="two_limb_battened", slenderness_x=48.0, limb_slenderness=20.0)
    four = _run("G-2404", member_type="four_limb_battened", slenderness_x=48.0, limb_slenderness=20.0)
    assert two["equivalent_slenderness_x"] == pytest.approx(52.0)
    assert four["equivalent_slenderness_x"] == pytest.approx(52.0)
    # lacing: the bar forces of one plane balance the plane's shear across the member
    r = _run(
        "G-2405",
        gross_area="12000 mm**2",
        design_strength="295 MPa",
        yield_strength="345 MPa",
        connection="lacing",
        lacing_angle="50 deg",
        lacing_bars_per_plane=2,
    )
    assert 2 * r["lacing_force"] * math.sin(math.radians(50.0)) == pytest.approx(r["shear_per_plane"])
    assert r["shear"] == pytest.approx(12000.0 * 295.0 / 85.0 / math.sqrt(235.0 / 345.0) * 1e-3)
    # battens: moment equilibrium of the batten, T·c/2 = M_b
    b = _run(
        "G-2405",
        gross_area="12000 mm**2",
        design_strength="215 MPa",
        yield_strength="235 MPa",
        connection="battens",
        batten_pitch="800 mm",
        limb_spacing="320 mm",
    )
    assert b["batten_shear"] * 0.320 / 2.0 == pytest.approx(b["batten_moment"])


def test_steel_batch_34_gb_torsional_slenderness_and_plate_limits():
    from calcbasis_mechanical.steel.g1406_gb_compression_plate_slenderness import basic_limit
    from calcbasis_mechanical.steel.g2304_gb_torsional_equivalent_slenderness import (
        flexural_torsional_slenderness,
        lowest_buckling_load,
        simplified_slenderness,
    )
    from calcbasis_mechanical.steel.g2306_gb_compression_effective_section import angle_factor, wall_factor

    # (7.2.2-4): no offset gives the larger slenderness; it is symmetric in λ_y and λ_z and never below either
    assert flexural_torsional_slenderness(80.0, 60.0, 0.0, 50.0) == pytest.approx(80.0)
    assert flexural_torsional_slenderness(60.0, 80.0, 0.0, 50.0) == pytest.approx(80.0)
    lam = flexural_torsional_slenderness(80.0, 60.0, 20.0, 50.0)
    assert lam == pytest.approx(flexural_torsional_slenderness(60.0, 80.0, 20.0, 50.0))
    assert lam > 80.0
    # the same value satisfies the buckling determinant written in loads: (N_y − N)(N_z − N) = N²·(y_s/i_0)²
    n_y, n_z, n = 1.0 / 80.0**2, 1.0 / 60.0**2, 1.0 / lam**2
    assert (n_y - n) * (n_z - n) == pytest.approx(n**2 * (20.0 / 50.0) ** 2, rel=1e-9)
    # the cubic's lowest root: with no offsets it is the smallest of the three loads; with y_s only it
    # reproduces the quadratic above
    assert lowest_buckling_load(900.0, 500.0, 700.0, 0.0, 0.0) == pytest.approx(500.0)
    root = lowest_buckling_load(5.0, n_y, n_z, 0.0, 0.4)
    assert root == pytest.approx(n, rel=1e-9)
    # simplified expressions are symmetric in the two slendernesses
    assert simplified_slenderness(80.0, 50.0, 0.16) == pytest.approx(simplified_slenderness(50.0, 80.0, 0.16))
    # plate limits: the web limit of the H-section is the box limit at λ = 30 and Q235
    assert basic_limit("h_web", 30.0, 1.0) == pytest.approx(basic_limit("box_wall", None, 1.0))
    assert basic_limit("h_web", 10.0, 1.0) == basic_limit("h_web", 30.0, 1.0)
    assert basic_limit("h_flange", 500.0, 1.0) == pytest.approx(20.0)
    # effective section factors: 1 up to the limit, continuous within 1 % just above it, decreasing after
    assert wall_factor(42.0, 40.0, 1.0) == 1.0
    assert wall_factor(42.01, 40.0, 1.0) == pytest.approx(1.0, abs=0.01)
    assert wall_factor(60.0, 40.0, 1.0) > wall_factor(80.0, 40.0, 1.0)
    assert angle_factor(15.0, 60.0, 1.0) == 1.0
    assert angle_factor(15.01, 60.0, 1.0) == pytest.approx(1.0, abs=0.01)
    # the lower bound for slender members only ever raises ρ
    assert wall_factor(100.0, 120.0, 1.0) == pytest.approx(0.59)
    assert wall_factor(100.0, 120.0, 1.0) > wall_factor(100.0, 40.0, 1.0)
    # box: equal walls get equal factors and A_e = ρ·(wall area) + corners
    r = _run(
        "G-2306",
        section_type="box",
        member_slenderness=40.0,
        yield_strength="235 MPa",
        web_depth="480 mm",
        web_thickness="8 mm",
        flange_width="480 mm",
        flange_thickness="8 mm",
    )
    assert r["effective_factor"] == pytest.approx(r["effective_factor_flange"])
    assert r["effective_area"] == pytest.approx(r["effective_factor"] * 4 * 480 * 8 + 4 * 64)


def test_steel_batch_35_gb_effective_lengths_and_single_angles():
    from calcbasis_mechanical.steel.g2305_gb_single_angle_one_leg import slender_leg_factor, stability_reduction
    from calcbasis_mechanical.steel.g2307_gb_allowable_slenderness import COMPRESSION, TENSION, allowable
    from calcbasis_mechanical.steel.g2308_gb_truss_member_effective_length import FACTORS, length_factor
    from calcbasis_mechanical.steel.g2309_gb_varying_force_and_crossed_members import (
        chord_length_factor,
        crossed_length_factor,
    )

    # η: the two sloping expressions cross the constant 0.7 at λ = 66.7 and λ = 80, and reach 1 at λ = 266.7 and 200
    assert stability_reduction("equal", 200.0 / 3.0) == pytest.approx(0.7)
    assert stability_reduction("unequal_short_leg_connected", 80.0) == pytest.approx(0.7)
    assert stability_reduction("unequal_short_leg_connected", 200.0) == pytest.approx(1.0)
    assert stability_reduction("equal", 5.0) == stability_reduction("equal", 20.0)
    # ρ_e is continuous at w/t = 14·ε_k and falls by 0.3 for every further 14·ε_k
    assert slender_leg_factor(14.0, 1.0) == 1.0
    assert slender_leg_factor(14.0001, 1.0) == pytest.approx(1.0, abs=1e-5)
    assert slender_leg_factor(28.0, 1.0) == pytest.approx(0.7)
    # allowable slenderness: no flag can raise a tension limit, and every table value is 120 to 400
    flags = dict.fromkeys(("crane_truss_bottom_chord", "hard_hook_crane", "compression_under_wind", "long_span"), False)
    for member in TENSION:
        base = allowable(member, "general", False, flags)
        for name in flags:
            assert allowable(member, "general", False, {**flags, name: True}) <= base
    assert all(120.0 <= x <= 200.0 for x in COMPRESSION.values())
    assert all(200.0 <= x <= 400.0 for row in TENSION.values() for x in row if x is not None)
    # effective length factors of clause 7.4.1 are 0.8, 0.9 or 1, or the lateral support spacing
    assert set(FACTORS.values()) == {0.8, 0.9, 1.0, "l1"}
    assert length_factor("gusset_plate", "other_web", "inclined") == 0.9
    # (7.4.3) is linear between 0.5 at N_2 = −N_1 and 1 at N_2 = N_1
    assert chord_length_factor(0.0) == pytest.approx(0.75)
    assert chord_length_factor(-1.0) == pytest.approx(0.5)
    # crossed diagonals: with no force in the other bar the spliced tension bar gives no help (l_0 = l) and a
    # continuous one gives l/√2; a spliced tension bar never helps more than a continuous one
    assert crossed_length_factor("crossed_tension_spliced", 0.0) == pytest.approx(1.0)
    assert crossed_length_factor("crossed_both_continuous", 0.0) == pytest.approx(math.sqrt(0.5))
    for ratio in (0.0, 0.3, 0.6, 1.0, 1.5):
        assert crossed_length_factor("crossed_both_continuous", ratio) <= crossed_length_factor(
            "crossed_tension_spliced", ratio
        )
        assert crossed_length_factor("crossed_tension_spliced", ratio) >= 0.5


def test_steel_batch_36_gb_biaxial_beam_columns_and_fillers():
    from calcbasis_mechanical.steel.g2408_gb_filler_plate_spacing import LIMITS, filler_count
    from calcbasis_mechanical.steel.g4205_gb_biaxial_beam_column import euler_parameter
    from calcbasis_mechanical.steel.g4206_gb_tube_beam_column import direction_factor, moment_ratio

    # fillers: the count always keeps the gap within the limit, and one fewer would not (above the minimum of 2)
    for force in LIMITS:
        for length in (500.0, 984.0, 985.0, 2952.0, 5000.0, 12345.0):
            n = filler_count(force, length, 24.6)
            assert length / (n + 1) <= LIMITS[force] * 24.6 + 1e-9
            if n > (2 if force == "compression" else 0):
                assert length / n > LIMITS[force] * 24.6
    assert filler_count("compression", 100.0, 24.6) == 2
    # N'_E is the Euler load over 1.1
    assert euler_parameter(206000.0, 10000.0, 100.0) == pytest.approx(math.pi**2 * 206000.0 * 10000.0 / 1e4 / 1.1)
    # tube factors: ratio is the smaller end moment over the larger, whichever end is given first
    assert moment_ratio(60.0, 30.0) == moment_ratio(30.0, 60.0) == 0.5
    assert moment_ratio(-60.0, 30.0) == -0.5
    assert moment_ratio(0.0, 0.0) == 1.0
    assert direction_factor(0.25, 1.0) == pytest.approx(1.0)
    assert direction_factor(0.25, -1.0) == pytest.approx(1.0 - 0.35)
    assert direction_factor(0.0, -1.0) == pytest.approx(1.0)
    # (8.2.5) with a moment about x only is the pair of checks of clause 8.2.1 (G-4202 in plane, G-4203 out of plane)
    common = dict(
        axial_force="800 kN",
        moment_x="150 kN*m",
        design_strength="215 MPa",
    )
    r = _run(
        "G-4205",
        moment_y="0 kN*m",
        area="12000 mm**2",
        section_modulus_x="1.8e6 mm**3",
        section_modulus_y="4.5e5 mm**3",
        slenderness_x=50,
        slenderness_y=80,
        stability_factor_x=0.856,
        stability_factor_y=0.688,
        beam_stability_factor_x=0.9,
        beta_mx=1.0,
        beta_my=1.0,
        beta_tx=0.8,
        beta_ty=1.0,
        gamma_x=1.05,
        gamma_y=1.2,
        section="open",
        **common,
    )
    out_of_plane = _run(
        "G-4203",
        area="12000 mm**2",
        section_modulus_1x="1.8e6 mm**3",
        stability_factor_y=0.688,
        beam_stability_factor=0.9,
        beta_tx=0.8,
        section="open",
        **common,
    )
    assert r["utilization_y"] == pytest.approx(out_of_plane["utilization"])
    # the tube check with the y moments left out equals the same check with the x and y moments swapped
    tube = dict(
        axial_force="600 kN",
        area="9896 mm**2",
        section_modulus="7.52e5 mm**3",
        design_strength="215 MPa",
        slenderness=70,
        stability_factor=0.751,
        section_grade="s3_or_better",
    )
    a = _run("G-4206", moment_x_a="60 kN*m", moment_x_b="30 kN*m", **tube)
    b = _run("G-4206", moment_x_a="0 kN*m", moment_x_b="0 kN*m", moment_y_a="60 kN*m", moment_y_b="30 kN*m", **tube)
    assert a["utilization"] == pytest.approx(b["utilization"])


def test_steel_batch_37_gb_lattice_beam_column_effective_web_and_secondary_moment():
    from calcbasis_mechanical.steel.g4207_gb_beam_column_effective_web import buckling_factor, width_factor
    from calcbasis_mechanical.steel.g4208_gb_truss_secondary_moment import FACTORS, secondary_moment_check

    # limb forces of the lattice beam-column balance the axial force and the moment
    r = _run(
        "G-2406",
        axial_force="800 kN",
        moment_x="450 kN*m",
        area="20000 mm**2",
        inertia_x="1.25e9 mm**4",
        edge_distance="210 mm",
        design_strength="215 MPa",
        equivalent_slenderness_x=45,
        stability_factor_x=0.878,
        beta_mx=0.85,
        limb_distance_1="200 mm",
        limb_distance_2="300 mm",
    )
    assert r["limb_force_1"] + r["limb_force_2"] == pytest.approx(800.0)
    assert r["limb_force_1"] * 0.2 - r["limb_force_2"] * 0.3 == pytest.approx(450.0)
    assert r["utilization"] == pytest.approx(r["axial_term"] + r["bending_term"])
    # plate buckling factor: the classical 4.0 in uniform compression and 23.9 in pure bending
    assert buckling_factor(0.0) == pytest.approx(4.0)
    assert buckling_factor(2.0) == pytest.approx(23.9, rel=1e-3)
    assert all(buckling_factor(a / 10) < buckling_factor((a + 1) / 10) for a in range(20))
    lam, rho = width_factor(0.74 * 28.1 * 2.0, 4.0, 1.0)
    assert (lam, rho) == (pytest.approx(0.74), 1.0)
    assert width_factor(28.1 * 2.0, 4.0, 1.0)[1] == pytest.approx(0.81)
    # the two parts of the effective width always add up to it
    for s_min in (150, 50, 0, -100, -150):
        w = _run(
            "G-4207",
            plate="web",
            web_depth="1000 mm",
            web_thickness="8 mm",
            yield_strength="235 MPa",
            stress_max="150 MPa",
            stress_min=f"{s_min} MPa",
        )
        assert w["effective_width_1"] + w["effective_width_2"] == pytest.approx(w["effective_width"])
        assert w["effective_width"] == pytest.approx(w["effective_width_factor"] * w["compression_depth"])
    # secondary moments: at ε = 0.2 the moment is still left out; just above, the factors of the table apply
    assert secondary_moment_check("square_box", 1e6, 20e6, 8000.0, 8e5, 9e5) == (pytest.approx(0.2), 125.0, 1.0)
    eps, stress, beta = secondary_moment_check("square_box", 1e6, 40e6, 8000.0, 8e5, 9.6e5)
    assert (eps, beta) == (pytest.approx(0.4), 1.13)
    assert stress == pytest.approx(125.0 + 0.80 * 40e6 / 9.6e5)
    assert FACTORS["h_web_in_plane"] == (0.85, 1.15) and FACTORS["h_web_perpendicular"] == (0.60, 1.08)


def test_steel_batch_38_gb_frame_column_effective_length():
    from calcbasis_mechanical.steel.g2503_gb_frame_column_length_factor import length_factor, simplified_factor
    from calcbasis_mechanical.steel.g2508_gb_leaning_column_amplification import amplification, storey_factor
    from calcbasis_mechanical.steel.g9106_gb_strong_bracing_criterion import required_stiffness

    # classical limits of the two buckling equations
    assert length_factor("sway", 1e9, 1e9) == pytest.approx(1.0, rel=1e-6)  # both ends fixed against rotation
    assert length_factor("sway", 1e9, 0.0) == pytest.approx(2.0, rel=1e-6)  # one end free to rotate
    assert length_factor("braced", 1e9, 1e9) == pytest.approx(0.5, rel=1e-6)
    assert length_factor("braced", 1e9, 0.0) == pytest.approx(0.6992, rel=1e-4)  # fixed-pinned column
    assert length_factor("braced", 0.0, 0.0) == 1.0
    # symmetric in the two ends, falling as restraint grows, and the simplified expressions stay close
    for frame in ("sway", "braced"):
        previous = None
        for k in (0.05, 0.2, 0.5, 1.0, 3.0, 10.0):
            mu = length_factor(frame, k, 0.3)
            assert mu == pytest.approx(length_factor(frame, 0.3, k))
            assert previous is None or mu < previous
            previous = mu
            assert simplified_factor(frame, k, 0.3) == pytest.approx(mu, rel=0.04)
    # the alignment chart of G-2502 is the same sway equation with G = 1/K
    from calcbasis_mechanical.steel.g2502_alignment_chart_k_factor import k_factor

    assert length_factor("sway", 0.5, 2.0) == pytest.approx(k_factor("sway_uninhibited", 2.0, 0.5), rel=1e-6)
    # leaning columns: the storey expression with equal columns and no leaning load reduces to √(1.2·N_E·n/(K·h))
    assert amplification(600.0, 0.0) == 1.0
    assert amplification(600.0, 600.0) == pytest.approx(2**0.5)
    assert storey_factor(2.0e7, 8.0e5, 2.0e4, 600.0, 300.0) == pytest.approx((25.0 * 1020.0 / 2.0e4) ** 0.5)
    assert required_stiffness(12000.0, 12000.0, 235.0) == pytest.approx(4.4 * 100.0 / 235.0 * 12000.0)


def test_steel_batch_39_gb_stepped_columns_and_beam_bottom_flange():
    from calcbasis_mechanical.steel.g2302_gb_axial_stability import stability_factor
    from calcbasis_mechanical.steel.g2507_gb_stepped_column_length_factor import (
        REDUCTIONS,
        double_step_factor,
        single_step_factor,
    )
    from calcbasis_mechanical.steel.g3211_gb_frame_beam_bottom_flange import critical_stress

    # a "stepped" column with identical segments is a uniform column of the total height:
    # cantilever (K = 2) with a free top, sway-permitted fixed-fixed (K = 1) with the top held against rotation
    for h_u, h_l in ((3.0, 7.0), (5.0, 5.0), (2.0, 9.0)):
        k_1, eta_1, total = h_l / h_u, h_u / h_l, (h_u + h_l) / h_l
        assert single_step_factor("free", k_1, eta_1) == pytest.approx(2.0 * total, rel=1e-6)
        assert single_step_factor("no_rotation", k_1, eta_1) == pytest.approx(total, rel=1e-6)
    h_u, h_m, h_l = 2.0, 3.0, 5.0
    args = (h_l / h_u, h_l / h_m, h_u / h_l, h_m / h_l)
    assert double_step_factor("free", *args) == pytest.approx(2.0 * (h_u + h_m + h_l) / h_l, rel=1e-6)
    assert double_step_factor("no_rotation", *args) == pytest.approx((h_u + h_m + h_l) / h_l, rel=1e-6)
    # a double-stepped column whose middle and bottom segments are identical is a single-stepped one
    single = single_step_factor("free", 0.2 * 8.0 / 3.0, 3.0 / 8.0 * (0.4 / 0.2) ** 0.5)
    double = double_step_factor("free", 0.2 * 5.0 / 3.0, 5.0 / 3.0, 3.0 / 5.0 * (0.4 / 0.2) ** 0.5, 3.0 / 5.0)
    assert double * 5.0 == pytest.approx(single * 8.0, rel=1e-6)
    assert sorted(set(REDUCTIONS.values())) == [0.7, 0.8, 0.9]
    r = _run(
        "G-2507",
        top="free",
        building="single_span_other_roof_braced",
        height_upper="4000 mm",
        height_lower="10000 mm",
        inertia_upper="1.5e9 mm**4",
        inertia_lower="1.0e10 mm**4",
        force_upper="500 kN",
        force_lower="2000 kN",
    )
    assert r["lower_factor"] == pytest.approx(0.8 * r["unreduced_factor"])
    assert r["upper_factor"] * r["eta_1"] == pytest.approx(r["lower_factor"])
    # distortional buckling: φ_1 has its minimum of 1.0 where l² = 5.436·γ·h_w², and the stress is lowest there
    gamma, _, _ = critical_stress(200.0, 16.0, 568.0, 10.0, 3000.0, 206000.0)
    worst = (5.436 * gamma * 568.0**2) ** 0.5
    assert critical_stress(200.0, 16.0, 568.0, 10.0, worst, 206000.0)[1] == pytest.approx(1.0)
    low = critical_stress(200.0, 16.0, 568.0, 10.0, worst, 206000.0)[2]
    assert all(critical_stress(200.0, 16.0, 568.0, 10.0, worst * k, 206000.0)[2] > low for k in (0.5, 0.8, 1.3, 2.0))
    b = _run(
        "G-3211",
        moment_x="400 kN*m",
        flange_width="200 mm",
        flange_thickness="16 mm",
        web_depth="568 mm",
        web_thickness="10 mm",
        length="3000 mm",
        section_modulus_1x="2.5e6 mm**3",
        design_strength="305 MPa",
        yield_strength="355 MPa",
    )
    assert b["stability_factor"] == pytest.approx(stability_factor(b["normalised_slenderness"], "b"))
    # the beam brace force equals the column brace force of G-4407 for the flange force
    brace = _run(
        "G-3212",
        end_connection="torsionally_restrained",
        support_spacing="3000 mm",
        flange_area="4000 mm**2",
        flange_stress="200 MPa",
        arrangement="multiple_braces",
        brace_count=3,
    )
    column = _run("G-4407", arrangement="multiple_braces", axial_force="800 kN", brace_count=3)
    assert brace["bracing_force"] == pytest.approx(column["bracing_force"])


def test_steel_batch_40_gb_analysis_imperfections():
    import math

    from calcbasis_mechanical.steel.g4309_gb_second_order_coefficient import storey_coefficient
    from calcbasis_mechanical.steel.g4310_gb_notional_force_amplification import amplification, storey_root

    # θ is the inverse of the storey sway buckling ratio: a storey of sway stiffness H/Δ buckles at ΣN = (H/Δ)·h
    stiffness = 400.0 / 6.0
    assert storey_coefficient(12000.0, 400.0, 6.0, 3600.0) == pytest.approx(12000.0 / (stiffness * 3600.0))
    frame = _run(
        "G-4309",
        vertical_load_sum="12000 kN",
        horizontal_force_sum="400 kN",
        storey_drift="6 mm",
        storey_height="3600 mm",
    )
    general = _run("G-4309", critical_load_ratio=frame["critical_ratio"])
    assert general["second_order_coefficient"] == pytest.approx(frame["second_order_coefficient"])
    # the root never leaves [2/3, 1] and falls with the number of storeys
    roots = [storey_root(n) for n in range(1, 60)]
    assert roots[0] == 1.0 and roots[-1] == pytest.approx(2.0 / 3.0)
    assert all(a >= b for a, b in zip(roots, roots[1:], strict=False))
    # 1/(1 − θ) is the sum of the geometric series of successive P-Δ corrections
    assert amplification(0.2) == pytest.approx(sum(0.2**k for k in range(200)))
    # the equivalent load gives the same midspan moment as the axial force acting on the bow: q·l²/8 = N·e_0
    m = _run("G-4311", column_curve="c", length="6000 mm", axial_force="900 kN", position="1000 mm")
    assert m["equivalent_load"] * 6.0**2 / 8.0 == pytest.approx(900.0 * m["bow"] * 1e-3)
    assert m["end_reaction"] == pytest.approx(m["equivalent_load"] * 3.0)
    assert m["offset"] == pytest.approx(m["bow"] * math.sin(math.pi / 6.0))


def test_steel_batch_41_gb_plastic_design():
    from calcbasis_mechanical.steel.g4408_gb_plastic_hinge_bracing import slenderness_limit
    from calcbasis_mechanical.steel.g4504_gb_moment_redistribution import ROWS, factors
    from calcbasis_mechanical.steel.g4505_gb_plastic_hinge_strength import moment_capacity, web_reduction

    # redistribution keeps the free bending moment of the span: M_C + (M_A + M_B)/2 is unchanged
    r = _run(
        "G-4504",
        beam_type="steel_beam",
        redistribution=18,
        support_moment_left="320 kN*m",
        support_moment_right="210 kN*m",
        midspan_moment="190 kN*m",
    )
    free = 190.0 + (320.0 + 210.0) / 2.0
    assert r["redistributed_midspan"] + (r["redistributed_left"] + r["redistributed_right"]) / 2.0 == pytest.approx(
        free
    )
    # factors never fall as the redistribution grows, and nothing is allowed above the last row
    for kind, rows in ROWS.items():
        assert factors(kind, rows[-1][0] + 0.01) is None
        sway = [factors(kind, p)[2] for p in range(0, int(rows[-1][0]) + 1)]
        assert all(a <= b for a, b in zip(sway, sway[1:], strict=False))
    # moment limit falls linearly with axial force above 0.15 and reaches zero at n = 1
    assert moment_capacity("plastic_design", 1.0, 500.0) == pytest.approx(0.0)
    assert moment_capacity("moment_redistribution", 0.15, 500.0) == 500.0
    assert moment_capacity("moment_redistribution", 0.6, 500.0) == pytest.approx(1.15 * 0.4 * 500.0)
    mid = (moment_capacity("plastic_design", 0.3, 500.0) + moment_capacity("plastic_design", 0.5, 500.0)) / 2.0
    assert moment_capacity("plastic_design", 0.4, 500.0) == pytest.approx(mid)
    # web reduction runs from 0 at half the shear resistance to 1 at the full resistance
    assert web_reduction(0.5) == 0.0 and web_reduction(1.0) == pytest.approx(1.0)
    assert web_reduction(0.75) == pytest.approx(0.25)
    # the slenderness limit is continuous at r = 0.5 and falls as the moment becomes more uniform
    assert slenderness_limit(0.5, 1.0) == pytest.approx(slenderness_limit(0.5 + 1e-12, 1.0))
    limits = [slenderness_limit(-1.0 + 0.1 * k, 1.0) for k in range(21)]
    assert all(a > b for a, b in zip(limits, limits[1:], strict=False))
    assert limits[0] == pytest.approx(100.0) and limits[-1] == pytest.approx(35.0)


def test_steel_batch_42_gb_section_factor_cover_plate_opening():
    from calcbasis_mechanical.steel.g2004_gb_effective_section_factor import FACTORS
    from calcbasis_mechanical.steel.g5403_gb_cover_plate_cutoff import extension, theoretical_point

    # the factored capacity is η times the capacity of the fully connected member (G-2003)
    full = _run(
        "G-2003", area="2000 mm**2", design_strength="215 MPa", net_area="1800 mm**2", ultimate_strength="370 MPa"
    )
    for kind, eta in FACTORS.items():
        part = _run(
            "G-2004",
            connection=kind,
            area="2000 mm**2",
            design_strength="215 MPa",
            net_area="1800 mm**2",
            ultimate_strength="370 MPa",
        )
        assert part["capacity"] == pytest.approx(eta * full["capacity"])
    # at the theoretical point the parabolic moment diagram equals the reduced resistance
    span, m_max = 12000.0, 1200.0
    for m_r in (100.0, 432.0, 900.0, 1199.0):
        x = theoretical_point(span, m_r / m_max)
        assert 4.0 * m_max * x * (span - x) / span**2 == pytest.approx(m_r)
    assert extension(300.0, 16.0, 12.0) == 300.0 and extension(300.0, 16.0, 11.9) == 450.0
    # web opening: the two tees and the opening make up the beam depth, and the governing ratio is the largest
    w = _run(
        "G-5407",
        shape="rectangular",
        beam_depth="600 mm",
        opening_depth="250 mm",
        opening_length="500 mm",
        tee_depth_top="200 mm",
        clear_spacing="900 mm",
        end_distance="700 mm",
    )
    assert w["tee_depth_bottom"] == pytest.approx(600.0 - 250.0 - 200.0)
    ratios = [v for k, v in w.items() if k.endswith("_utilisation") and k != "governing_utilisation"]
    assert w["governing_utilisation"] == pytest.approx(max(ratios))
    assert w["tee_utilisation"] == pytest.approx(150.0 / 150.0)


def test_steel_batch_43_gb_joints():
    import math

    from calcbasis_mechanical.steel.g6004_gb_panel_zone_shear import strength_factor
    from calcbasis_mechanical.steel.g6005_gb_unstiffened_column_check import required_flange, required_web
    from calcbasis_mechanical.steel.g6205_gb_gusset_plate_strength import segment_factor

    # panel strength is continuous and never rises with slenderness
    values = [strength_factor(0.05 * k) for k in range(1, 25)]
    assert all(a >= b - 1e-12 for a, b in zip(values, values[1:], strict=False))
    assert strength_factor(0.6) == pytest.approx(strength_factor(0.6 + 1e-9))
    assert strength_factor(0.8) == pytest.approx(strength_factor(0.8 + 1e-9))
    # the panel stress is the flange force pair M/h_b spread over the web area h_c·t_w
    p = _run(
        "G-6004",
        column_type="h_section",
        moment_1="300 kN*m",
        moment_2="200 kN*m",
        beam_depth="484 mm",
        panel_width="380 mm",
        thickness="14 mm",
        shear_strength="175 MPa",
        slenderness=0.5,
    )
    assert p["panel_stress"] == pytest.approx(500e6 / 484.0 / (380.0 * 14.0))
    # at the required web thickness the flange force A_fb·f_b equals the web resistance b_e·t_w·f_c
    b_e, t_1, _ = required_web(3200.0, 305.0, 215.0, 16.0, 40.0, 400.0, 1.0)
    assert b_e * t_1 * 215.0 == pytest.approx(3200.0 * 305.0)
    # at the required flange thickness the flange force equals 6.25·t_c²·f_c
    t_c = required_flange(3200.0, 305.0, 215.0)
    assert 6.25 * t_c**2 * 215.0 == pytest.approx(3200.0 * 305.0)
    # η from the von Mises split of the stress on an inclined segment: normal σ·sinα, shear σ·cosα
    for angle in (0.0, 30.0, 45.0, 60.0, 90.0):
        eta = segment_factor(angle)
        a = math.radians(angle)
        assert math.sqrt((eta * math.sin(a)) ** 2 + 3.0 * (eta * math.cos(a)) ** 2) == pytest.approx(1.0)
    g = _run(
        "G-6205",
        thickness="10 mm",
        design_strength="215 MPa",
        segments=[{"length": "100 mm", "angle": "90 deg"}, {"length": "300 mm", "angle": "0 deg"}],
    )
    assert g["capacity"] == pytest.approx((100.0 + 300.0 / math.sqrt(3.0)) * 10.0 * 215.0 * 1e-3)


def test_gb_bearings_and_column_bases():
    from calcbasis_mechanical.steel.g6309_gb_embedded_column_base import bearing_stress, required_depth
    from calcbasis_mechanical.steel.g6311_gb_bearing_contact import line_contact_capacity

    # at the required depth the concrete stress equals the limit, and it falls as the depth grows
    for moment, shear, width, limit in (
        (300e6, 100e3, 300.0, 14.3),
        (0.0, 80e3, 400.0, 13.36),
        (500e6, 0.0, 350.0, 19.1),
    ):
        d = required_depth(moment, shear, width, limit)
        assert bearing_stress(moment, shear, width, d) == pytest.approx(limit, rel=1e-9)
        assert bearing_stress(moment, shear, width, 1.1 * d) < limit
    # closed forms of the two limits: moment only 4M/(b·d²), shear only (1 + √2)·V/(b·d)
    assert bearing_stress(300e6, 0.0, 300.0, 600.0) == pytest.approx(4.0 * 300e6 / (300.0 * 600.0**2))
    assert bearing_stress(0.0, 100e3, 300.0, 600.0) == pytest.approx((1.0 + math.sqrt(2.0)) * 100e3 / (300.0 * 600.0))
    # line contact capacity is linear in n, d and l and quadratic in f
    base = line_contact_capacity(1, 200.0, 300.0, 215.0, 206000.0)
    assert line_contact_capacity(3, 200.0, 300.0, 215.0, 206000.0) == pytest.approx(3.0 * base)
    assert line_contact_capacity(1, 200.0, 300.0, 430.0, 206000.0) == pytest.approx(4.0 * base)
    r = _run("G-6311", bearing_type="roller", diameter="200 mm", contact_length="300 mm", design_strength="215 MPa")
    assert r["capacity"] == pytest.approx(base * 1e-3)
    s = _run(
        "G-6310",
        column_type="lattice_two_limb",
        section_size="1000 mm",
        limb_width="300 mm",
        limb_tension="900 kN",
        grout_tensile_strength="1.43 MPa",
        limb_tube_diameter="300 mm",
    )
    assert s["pullout_depth"] * 1.43 * math.pi * 400.0 == pytest.approx(900e3)


def test_gb_gusset_stability_and_tube_joint_stiffness():
    from calcbasis_mechanical.steel.g6206_gb_gusset_plate_stability import zone_factor
    from calcbasis_mechanical.steel.g6407_gb_tube_joint_stiffness import ty_in_plane, x_in_plane, x_out_of_plane

    # 2.77 is 0.8·√12: the zone is a strip of effective length 0.8·m and radius of gyration t/√12
    lam, phi = zone_factor(150.0, 10.0, 235.0, 206000.0)
    assert lam == pytest.approx(0.8 * 150.0 / (10.0 / math.sqrt(12.0)), rel=1e-3)
    assert 0.0 < phi < 1.0
    # zone capacities are linear in N: the capacity is N divided by the largest zone utilisation
    zones = dict(
        diagonal_angle="45 deg",
        fold_length_1="120 mm",
        projection_1="90 mm",
        strip_length_1="150 mm",
        fold_length_2="160 mm",
        projection_2="160 mm",
        fold_length_3="140 mm",
        projection_3="100 mm",
        strip_length_3="130 mm",
    )
    base = dict(
        gusset_type="with_vertical",
        thickness="10 mm",
        design_strength="215 MPa",
        yield_strength="235 MPa",
        clear_distance="180 mm",
    )
    a = _run("G-6206", force="400 kN", **base, **zones)
    b = _run("G-6206", force=f"{a['capacity']} kN", **base, **zones)
    assert b["utilisation"] == pytest.approx(1.0)
    assert max(b[f"zone_utilisation_{i}"] for i in (1, 2, 3)) == pytest.approx(1.0)
    # the limits of G-6204 are the ones G-6206 reports
    g = _run(
        "G-6204", gusset_type="without_vertical", clear_distance="100 mm", thickness="8 mm", yield_strength="355 MPa"
    )
    assert g["simple_limit"] == pytest.approx(10.0 * math.sqrt(235.0 / 355.0))
    assert g["upper_limit"] == pytest.approx(17.5 * math.sqrt(235.0 / 355.0))
    # bending stiffness scales with E·D³ at fixed β, γ, τ
    k1 = ty_in_plane(206000.0, 300.0, math.pi / 2, 0.5, 15.0, 0.8)
    assert ty_in_plane(206000.0, 600.0, math.pi / 2, 0.5, 15.0, 0.8) == pytest.approx(8.0 * k1)
    # at 90° the angle terms of the X joint expressions drop out
    assert x_in_plane(1.0, 1.0, math.pi / 2, 0.6, 15.0) == pytest.approx(
        0.303 * 0.6**2.35 * 15.0 ** (0.3 * 0.6**13.62 - 1.75)
    )
    assert x_out_of_plane(1.0, 1.0, math.pi / 2, 0.0, 0.6, 15.0) == pytest.approx(2.083 * 15.0**-2.44 * 0.6**2.27)


def test_gb_composite_beam_connectors():
    from calcbasis_mechanical.steel.g7501_gb_composite_effective_width import equivalent_span
    from calcbasis_mechanical.steel.g7506_gb_shear_connector_number import longitudinal_shear
    from calcbasis_mechanical.steel.g7507_gb_shear_connector_strength import deck_factor, stud_strength

    assert equivalent_span("support_hogging", 9000.0, 7500.0) == pytest.approx(3300.0)
    assert equivalent_span("end_span_sagging", 9000.0, None) == pytest.approx(7200.0)
    # the concrete value and the steel limit of a stud cross where √(E_c·f_c) = 0.7·f_u/0.43
    root = 0.7 * 400.0 / 0.43
    concrete, steel = stud_strength(100.0, root, root, 400.0)
    assert concrete == pytest.approx(steel)
    # the sheeting factors never exceed 1 and fall with more studs per rib
    assert deck_factor("ribs_parallel", 200.0, 60.0, 100.0, 1) == 1.0
    one = deck_factor("ribs_perpendicular", 60.0, 60.0, 100.0, 1)
    two = deck_factor("ribs_perpendicular", 60.0, 60.0, 100.0, 2)
    assert two == pytest.approx(one / math.sqrt(2.0))
    assert deck_factor("ribs_perpendicular", 60.0, 60.0, 100.0, 7) == deck_factor(
        "ribs_perpendicular", 60.0, 60.0, 100.0, 3
    )
    assert longitudinal_shear(1720e3, 3432e3, 432e3) == pytest.approx(2152e3)
    # the connectors of full connection carry the whole longitudinal shear
    n = _run(
        "G-7506",
        shear_span="to_end_support",
        steel_area="8000 mm**2",
        steel_strength="215 MPa",
        effective_width="2000 mm",
        slab_thickness="120 mm",
        concrete_strength="14.3 MPa",
        connector_strength="79.388 kN",
    )
    assert n["full_number"] * 79.388 >= n["longitudinal_shear"] > (n["full_number"] - 1) * 79.388


def test_gb_composite_beam_moment_capacity():
    from calcbasis_mechanical.steel.g7502_gb_composite_sagging_moment import sagging_capacity, split, total
    from calcbasis_mechanical.steel.g7504_gb_composite_hogging_moment import hogging_capacity

    parts = [(200.0, 12.0), (8.0, 376.0), (200.0, 12.0)]
    area, moment = total(parts)
    assert area == pytest.approx(7808.0)
    assert moment / area == pytest.approx(200.0)
    # cutting off the top flange exactly
    depth, top_centroid, rest_centroid = split(parts, 2400.0)
    assert depth == pytest.approx(12.0)
    assert top_centroid == pytest.approx(6.0)
    assert rest_centroid == pytest.approx((7808.0 * 200.0 - 2400.0 * 6.0) / 5408.0)
    # with no slab force the partial connection capacity is the plastic moment of the steel beam alone
    bare = sagging_capacity(parts, 215.0, 2000.0, 120.0, 0.0, 14.3, slab_force=1e-6)
    plastic = (2400.0 * 194.0 * 2.0 + 8.0 * 188.0**2) * 215.0
    assert bare["moment"] == pytest.approx(plastic, rel=1e-6)
    # and it rises steadily to the full connection value
    full = sagging_capacity(parts, 215.0, 2000.0, 120.0, 0.0, 14.3)["moment"]
    last = plastic
    for share in (0.25, 0.5, 0.75, 0.999999):
        m = sagging_capacity(parts, 215.0, 2000.0, 120.0, 0.0, 14.3, slab_force=share * 7808.0 * 215.0)["moment"]
        assert last < m <= full * (1.0 + 1e-9)
        last = m
    assert last == pytest.approx(full, rel=1e-5)
    # hogging: with the composite axis in the web the stress blocks reproduce expression (14.2.1-5)
    for bar_force in (100e3, 288e3, 600e3):
        r = hogging_capacity(parts, 215.0, bar_force, 80.0)
        assert r["composite_in_web"]
        assert r["plastic_moment"] == pytest.approx(plastic)
        assert r["y4"] == pytest.approx(bar_force / (2.0 * 8.0 * 215.0))
        assert r["moment"] == pytest.approx(r["plastic_moment"] + bar_force * (r["y3"] + r["y4"] / 2.0))
    # with the axis in the flange the stress block value is below the simplified expression
    r = hogging_capacity(parts, 215.0, 1260e3, 80.0)
    assert not r["composite_in_web"]
    assert r["moment"] < r["plastic_moment"] + 1260e3 * (r["y3"] + r["simplified_y4"] / 2.0)


def test_gb_composite_slab_shear_rebar_stress_and_crane_sway():
    from calcbasis_mechanical.steel.g7511_gb_slab_longitudinal_shear import effective_bars, interface_resistance
    from calcbasis_mechanical.steel.g7512_gb_composite_rebar_stress import cracked_section
    from calcbasis_mechanical.steel.g8203_gb_crane_sway_force import FACTORS, sway_force

    # Table 14.6.3: bars counted on each interface
    assert effective_bars("a-a", 0.4, 0.8, 0.6) == pytest.approx(1.2)
    assert effective_bars("b-b", 0.4, 0.8, 0.6) == pytest.approx(1.6)
    assert effective_bars("c-c", 0.4, 0.8, 0.6) == pytest.approx(2.8)
    assert effective_bars("d-d", 0.4, 0.8, 0.6) == pytest.approx(1.2)
    reinforced, ceiling = interface_resistance(1.43, 300.0, 1.57, 360.0, 14.3)
    assert reinforced == pytest.approx(0.7 * 1.43 * 300.0 + 0.8 * 1.57 * 360.0)
    assert ceiling == pytest.approx(0.25 * 300.0 * 14.3)
    # more bars never lower the utilisation
    low = _run(
        "G-7511",
        interface="b-b",
        span_shear="1000 kN",
        span_length="3 m",
        interface_length="300 mm",
        concrete_tensile_strength="1.43 MPa",
        concrete_strength="14.3 MPa",
        rebar_strength="360 MPa",
        bottom_bars="400 mm**2/m",
    )
    high = _run(
        "G-7511",
        interface="b-b",
        span_shear="1000 kN",
        span_length="3 m",
        interface_length="300 mm",
        concrete_tensile_strength="1.43 MPa",
        concrete_strength="14.3 MPa",
        rebar_strength="360 MPa",
        bottom_bars="800 mm**2/m",
    )
    assert high["utilisation"] < low["utilisation"]

    # cracked section: with almost no bars it is the bare steel beam
    parts = [(200.0, 12.0), (8.0, 376.0), (200.0, 12.0)]
    bare = cracked_section(parts, 1e-9, 80.0)
    steel_inertia = 2.0 * (200.0 * 12.0**3 / 12.0 + 2400.0 * 194.0**2) + 8.0 * 376.0**3 / 12.0
    assert bare["centroid"] == pytest.approx(200.0)
    assert bare["inertia"] == pytest.approx(steel_inertia)
    # parallel axis check from the steel centroid: I = I_s + A_s·A_st/(A_s + A_st)·d²
    r = cracked_section(parts, 1200.0, 80.0)
    assert r["inertia"] == pytest.approx(steel_inertia + 7808.0 * 1200.0 / 9008.0 * 280.0**2)
    assert r["bar_distance"] == pytest.approx(280.0 * 7808.0 / 9008.0)

    assert FACTORS == {"soft_hook": 0.1, "grab_or_magnet": 0.15, "hard_hook": 0.2}
    assert sway_force("grab_or_magnet", 350.0) == pytest.approx(52.5)


def test_gb_crane_fatigue_connector_spacing_and_drift_limits():
    from calcbasis_mechanical.steel.g7513_gb_composite_connector_spacing import limits
    from calcbasis_mechanical.steel.g8002_gb_drift_limits import CASES, limit
    from calcbasis_mechanical.steel.g8211_gb_crane_girder_fatigue import FACTORS, thickness_factor
    from calcbasis_mechanical.welds.w606_gb50017_fatigue_parameters import CATEGORIES

    assert FACTORS == {"heavy_hard_hook": 1.0, "heavy_soft_hook": 0.8, "medium": 0.5}
    assert thickness_factor(None, None) == 1.0
    assert thickness_factor(25.0, None) == 1.0
    assert thickness_factor(None, 30.0) == 1.0
    assert thickness_factor(50.0, None) == pytest.approx(0.5**0.25)
    assert thickness_factor(None, 60.0) == pytest.approx(0.5**0.25)
    # the allowable value at two million cycles agrees with (C/n)^(1/β) of the category
    for name, (c, beta, s2, _, _) in CATEGORIES.items():
        assert (c / 2.0e6) ** (1.0 / beta) == pytest.approx(s2, rel=0.02), name
    # a soft-hook crane always gives 80 % of the hard-hook utilisation
    hard = _run("G-8211", crane="heavy_hard_hook", category="Z7", stress_range="70 MPa")
    soft = _run("G-8211", crane="heavy_soft_hook", category="Z7", stress_range="70 MPa")
    assert soft["utilisation"] == pytest.approx(0.8 * hard["utilisation"])

    spacing, edge = limits("full_contact", 10.0, 235.0)
    assert (spacing, edge) == pytest.approx((220.0, 90.0))
    assert limits("partial_contact", 10.0, 235.0)[0] == pytest.approx(150.0)
    # higher strength steel tightens both limits by ε_k
    assert limits("full_contact", 10.0, 460.0)[0] == pytest.approx(220.0 * (235.0 / 460.0) ** 0.5)

    assert limit("single_storey_no_crane", 9000.0) == pytest.approx(60.0)
    assert limit("crane_load_workshop_transverse_space", 10000.0, a8_crane=True) == pytest.approx(4.5)
    # the reduction never applies outside the workshop crane-load cases
    assert limit("multi_storey_frame", 3600.0, a8_crane=True) == pytest.approx(14.4)
    assert sum(1 for v in CASES.values() if v[2]) == 3


def test_gb_tube_joint_geometry_and_crane_girder_deflection_limits():
    from calcbasis_mechanical.steel.g6406_gb_tube_joint_geometry import slenderness_limit
    from calcbasis_mechanical.steel.g8210_gb_crane_girder_deflection import MEMBERS, allowable

    assert slenderness_limit("circular", 235.0) == pytest.approx(100.0)
    assert slenderness_limit("rectangular", 235.0) == pytest.approx(40.0)
    # the circular limit falls with ε_k² and the rectangular one with ε_k
    assert slenderness_limit("circular", 470.0) == pytest.approx(50.0)
    assert slenderness_limit("rectangular", 470.0) == pytest.approx(40.0 / 2.0**0.5)
    base = dict(
        shape="circular",
        chord_size="219 mm",
        chord_thickness="8 mm",
        branch_size="114 mm",
        branch_thickness="5 mm",
        yield_strength="355 MPa",
        angle="45 deg",
    )
    # eccentricity range is not symmetric: −0.55 passes, +0.30 does not
    inside = _run("G-6406", **base, eccentricity=f"{-0.55 * 219} mm")
    assert inside["failed_rules"] == 0
    outside = _run("G-6406", **base, eccentricity=f"{0.30 * 219} mm")
    assert outside["failed_rules"] == 1

    assert allowable("crane_girder_heavy_duty", 12000.0) == pytest.approx(12.0)
    assert allowable("crane_girder_heavy_duty", 12001.0) == pytest.approx(0.9 * 12.001)
    # the long-span factor belongs to crane girders and crane trusses only
    assert allowable("hoist_rail_beam", 15000.0) == pytest.approx(37.5)
    assert allowable("platform_beam_light_rail", 3000.0, cantilever=True) == pytest.approx(15.0)
    # stiffer limits for harder-working cranes
    order = ["manual_or_single_girder", "light_duty", "medium_duty", "heavy_duty"]
    values = [MEMBERS[f"crane_girder_{name}"][0] for name in order]
    assert values == sorted(values) == [500.0, 750.0, 900.0, 1000.0]


def test_gb_web_stiffener_thresholds_quality_grade_and_camber():
    from calcbasis_mechanical.steel.g1109_gb_steel_quality_grade import GRADES, STEELS, lowest_grade
    from calcbasis_mechanical.steel.g3612_gb_camber import suggested_camber
    from calcbasis_mechanical.steel.g5014_gb_web_stiffener_arrangement import thresholds

    assert thresholds(235.0, "restrained") == pytest.approx((80.0, 170.0))
    assert thresholds(235.0, "unrestrained") == pytest.approx((80.0, 150.0))
    eps = (235.0 / 420.0) ** 0.5
    assert thresholds(420.0, "restrained") == pytest.approx((80.0 * eps, 170.0 * eps))

    # colder never allows a lower grade, and non-welded is never stricter than welded
    for steel in STEELS:
        for tension in (False, True):
            for thickness in (20.0, 60.0):
                last = {}
                for temperature in (20.0, 0.0, -10.0, -20.0, -40.0):
                    welded = lowest_grade(steel, "fatigue_welded", temperature, tension, thickness)
                    bolted = lowest_grade(steel, "fatigue_non_welded", temperature, tension, thickness)
                    plain = lowest_grade(steel, "no_fatigue", temperature, tension, thickness)
                    assert plain <= bolted <= welded < len(GRADES)
                    for key, value in (("w", welded), ("b", bolted), ("p", plain)):
                        assert value >= last.get(key, 0)
                        last[key] = value
    assert GRADES[lowest_grade("Q460", "fatigue_welded", -20.0, False, None)] == "E"
    assert GRADES[lowest_grade("Q235", "fatigue_welded", -19.9, False, None)] == "C"

    assert suggested_camber(20.0, 16.0) == pytest.approx(28.0)
    # with the suggested camber half the live-load deflection remains
    r = _run("G-3612", dead_deflection="13 mm", live_deflection="9 mm")
    assert r["net_deflection"] == pytest.approx(4.5)


def test_aisc_concentrated_forces_on_flanges_and_webs():
    from calcbasis_mechanical.steel.g5203_aisc_web_local_crippling import crippling
    from calcbasis_mechanical.steel.g5204_aisc_web_sidesway_buckling import sidesway

    # J10-5a and J10-5b meet at l_b/d = 0.2, and the end value is half the interior one there
    end_a = crippling(10, 16, 400, 80, 345, 2.0e5, 50)[0]
    end_b = crippling(10, 16, 400, 80.0001, 345, 2.0e5, 50)[0]
    interior = crippling(10, 16, 400, 80, 345, 2.0e5, 300)[0]
    assert end_b == pytest.approx(end_a, rel=1e-5)
    assert interior == pytest.approx(2 * end_a)
    # restrained minus unrestrained is the bare term C_r·t_w³·t_f/h²
    rho, _, restrained = sidesway(10, 16, 340, 6000, 200, "restrained", "below_yield")
    unrestrained = sidesway(10, 16, 340, 6000, 200, "unrestrained", "below_yield")[2]
    assert restrained - unrestrained == pytest.approx(6.6e6 * 1000 * 16 / 340**2)
    assert unrestrained == pytest.approx(0.4 * rho**3 * 6.6e6 * 1000 * 16 / 340**2)
    assert sidesway(10, 16, 340, 3000, 200, "unrestrained", "below_yield")[2] is None
    # in US units: W-shape web 0.5 in., flange 0.75 in., F_y = 50 ksi
    out = _run(
        "G-5201",
        flange_thickness="0.75 in",
        flange_yield_strength="50 ksi",
        end_distance="40 in",
        design_basis="LRFD",
    )
    assert out["nominal_strength"] == pytest.approx(6.25 * 50 * 0.75**2 * 4.4482216, rel=1e-6)
    out = _run(
        "G-5202",
        web_thickness="0.5 in",
        web_yield_strength="50 ksi",
        k_distance="1.25 in",
        bearing_length="4 in",
        end_distance="2 in",
        depth="18 in",
        design_basis="ASD",
    )
    assert out["available_strength"] == pytest.approx(50 * 0.5 * (2.5 * 1.25 + 4) / 1.5 * 4.4482216, rel=1e-6)
    out = _run(
        "G-5205",
        web_thickness="0.5 in",
        web_clear_depth="15 in",
        web_yield_strength="50 ksi",
        end_distance="40 in",
        depth="18 in",
        design_basis="LRFD",
        elastic_modulus="29000 ksi",
    )
    assert out["nominal_strength"] == pytest.approx(24 * 0.5**3 * (29000 * 50) ** 0.5 / 15 * 4.4482216, rel=1e-6)


def test_aisc_stiffeners_panel_zone_and_bearing():
    from calcbasis_mechanical.steel.g5301_aisc_bearing_stiffener import cruciform
    from calcbasis_mechanical.steel.g5304_aisc_transverse_stiffener import inertia_limits
    from calcbasis_mechanical.steel.g6001_aisc_panel_zone_shear import panel_zone

    # I_st2 reaches its 0.5·b_p·t_w³ floor exactly at a/h = 1
    assert inertia_limits(1200, 10, 1200, 345, 345, 2.0e5)[1] == pytest.approx(0.5 * 1200 * 1000)
    assert inertia_limits(1200, 10, 1199, 345, 345, 2.0e5)[1] > 0.5 * 1199 * 1000
    # both panel-zone forms are continuous at their axial thresholds
    lo = panel_zone(345, 360, 12, 0.4, "not_considered")[0]
    assert panel_zone(345, 360, 12, 0.4 + 1e-9, "not_considered")[0] == pytest.approx(lo)
    hi = panel_zone(345, 360, 12, 0.75, "considered", 370, 20, 600)[0]
    assert panel_zone(345, 360, 12, 0.75 + 1e-9, "considered", 370, 20, 600)[0] == pytest.approx(hi)
    # cruciform inertia against a strip-by-strip sum
    bs, ts, tw, strip = 120.0, 16.0, 10.0, 250.0
    area, inertia, _ = cruciform(bs, ts, tw, strip)
    n = 2000
    total = 0.0
    width = 2 * bs + tw
    for i in range(n):
        y = -width / 2 + (i + 0.5) * width / n
        thick = ts if abs(y) > tw / 2 else strip
        total += thick * (width / n) * y**2
    assert inertia == pytest.approx(total, rel=1e-5)
    assert area == pytest.approx(2 * bs * ts + strip * tw)


def test_aisc_f4_f5_i_shaped_flexure():
    from calcbasis_mechanical.steel.g3003_aisc_noncompact_web_flexure import kc_factor, rt_rect
    from calcbasis_mechanical.steel.g3004_aisc_slender_web_flexure import bending_reduction

    # R_pg is 1 at h_c/t_w = 5.7·√(E/F_y) and falls linearly beyond
    e, fy = 2.0e5, 345.0
    edge = 5.7 * (e / fy) ** 0.5
    assert bending_reduction(1.6, edge, e, fy) == pytest.approx(1.0)
    assert bending_reduction(1.6, edge - 10, e, fy) == 1.0
    assert bending_reduction(1.6, edge + 30, e, fy) == pytest.approx(1 - 1.6 / 1680 * 30)
    assert kc_factor(1600, 10) == pytest.approx(0.35)
    assert kc_factor(100, 10) == pytest.approx(0.76)
    assert rt_rect(400, 0.0) == pytest.approx(400 / 12**0.5)

    common = dict(
        yield_strength="345 MPa",
        compression_flange_width="400 mm",
        compression_flange_thickness="25 mm",
        web_thickness="10 mm",
        web_depth="1100 mm",
        unbraced_length="2000 mm",
        flange_type="built_up",
        design_basis="LRFD",
    )
    # 400 x 25 flanges on an 1100 x 10 web: noncompact web, F5 is never above F4
    ix = 2 * (400 * 25**3 / 12 + 400 * 25 * 562.5**2) + 10 * 1100**3 / 12
    sx = ix / 575.0
    zx = 2 * 400 * 25 * 562.5 + 10 * 550**2
    f5 = _run(
        "G-3004",
        compression_modulus=f"{sx} mm**3",
        tension_modulus=f"{sx} mm**3",
        web_compression_depth="1100 mm",
        **common,
    )
    f4 = _run(
        "G-3003",
        compression_modulus=f"{sx} mm**3",
        tension_modulus=f"{sx} mm**3",
        web_compression_depth="1100 mm",
        symmetry="doubly",
        plastic_modulus=f"{zx} mm**3",
        minor_inertia=f"{2 * 25 * 400**3 / 12 + 1100 * 1000 / 12} mm**4",
        flange_inertia=f"{25 * 400**3 / 12} mm**4",
        torsion_constant=f"{(2 * 400 * 25**3 + 1100 * 1000) / 3} mm**4",
        flange_centroid_distance="1125 mm",
        **common,
    )
    assert f5["nominal_moment"] <= f4["nominal_moment"] + 1e-9
    assert f4["nominal_moment"] <= 345 * zx / 1e6


def test_aisc_f9_tees_double_angles_and_h4_flange_rupture():
    from calcbasis_mechanical.steel.g3008_aisc_tee_double_angle_flexure import (
        critical_moment,
        stem_critical_stress,
        tension_lengths,
    )

    e, fy = 199947.96, 345.0
    ry, iy, j, sx, d = 30.0, 4.0e6, 2.0e5, 1.0e5, 200.0
    # L_r of F9-9 is the length at which M_cr of F9-10 falls to M_y
    _, lr = tension_lengths(e, fy, ry, iy, j, sx, d)
    assert critical_moment(e, lr, iy, j, d, True) == pytest.approx(fy * sx, rel=1e-3)
    # B and −B: (B + √(1 + B²))·(−B + √(1 + B²)) = 1
    lb = 3000.0
    plus, minus = critical_moment(e, lb, iy, j, d, True), critical_moment(e, lb, iy, j, d, False)
    assert minus < plus
    assert plus * minus == pytest.approx((1.95 * e / lb) ** 2 * iy * j)
    root = (e / fy) ** 0.5
    assert stem_critical_stress(0.8 * root, e, fy) == fy
    assert stem_critical_stress(root, e, fy) == pytest.approx((1.43 - 0.515) * fy)
    assert stem_critical_stress(2.0 * root, e, fy) == pytest.approx(1.52 * fy / 4.0)

    common = dict(
        stem_stress="compression",
        yield_strength="345 MPa",
        section_modulus="1.0e5 mm**3",
        stem_depth="100 mm",
        stem_thickness="10 mm",
        unbraced_length="200 mm",
        minor_inertia="4.0e6 mm**4",
        torsion_constant="2.0e5 mm**4",
        design_basis="LRFD",
    )
    tee = _run("G-3008", shape="tee", **common)
    pair = _run("G-3008", shape="double_angle", **common)
    # short and compact: the tee stops at M_y, the double angle may reach 1.5·M_y
    assert tee["nominal_strength"] == pytest.approx(34.5)
    assert pair["nominal_strength"] > tee["nominal_strength"]
    assert pair["nominal_strength"] <= 1.5 * 34.5 + 1e-9

    # H4: a flange that is not in tension from either action gives a negative ratio
    h4 = dict(
        yield_strength="345 MPa",
        tensile_strength="450 MPa",
        effective_net_area="8000 mm**2",
        gross_flange_area="2755 mm**2",
        net_flange_area="2059 mm**2",
        section_modulus="1.47e6 mm**3",
        plastic_modulus="1.66e6 mm**3",
        design_basis="LRFD",
    )
    axial_only = _run("G-4004", required_axial="2700 kN", required_moment="0 kN*m", **h4)
    assert axial_only["interaction_ratio"] == pytest.approx(1.0)
    lrfd = _run("G-4004", required_axial="100 kN", required_moment="100 kN*m", **h4)
    asd = _run("G-4004", required_axial="100 kN", required_moment="100 kN*m", **{**h4, "design_basis": "ASD"})
    assert asd["axial_capacity"] / lrfd["axial_capacity"] == pytest.approx(1 / (0.75 * 2.0))
    assert asd["flexural_capacity"] / lrfd["flexural_capacity"] == pytest.approx(1 / (0.90 * 1.67))


def test_aisc_e7_effective_width_and_slender_columns():
    from calcbasis_mechanical.steel.g2105_aisc_slender_element_column import round_hss_area
    from calcbasis_mechanical.steel.g5010_aisc_slender_effective_width import c2_factor, effective_width

    # c_2 of E7-4 reproduces the rounded values printed in table E7.1
    for c1, printed in ((0.18, 1.31), (0.20, 1.38), (0.22, 1.49)):
        assert round(c2_factor(c1), 2) == printed
    e, fy = 199947.96, 345.0
    lam_r = 1.40 * (e / fy) ** 0.5
    # b_e is continuous at λ = λ_r·√(F_y/F_cr): with F_cr = F_y, F_el/F_cr = c_2² there
    edge = lam_r
    full, _, _ = effective_width(edge * 6.0, edge, lam_r, fy, fy, 0.20)
    just_above, _, _ = effective_width(edge * 6.0 * 1.000001, edge * 1.000001, lam_r, fy, fy, 0.20)
    c2 = c2_factor(0.20)
    assert full == pytest.approx(edge * 6.0)
    assert just_above / (edge * 6.0) == pytest.approx((1 - 0.20 * c2) * c2, rel=1e-4)
    assert (1 - 0.20 * c2) * c2 == pytest.approx(1.0, abs=1e-9)
    # round HSS: E7-7 would give 0.038/0.11 + 2/3 = 1.012·A_g just past 0.11E/F_y; A_e is kept at A_g
    lim = 0.11 * e / fy
    assert round_hss_area(1000.0, lim, e, fy) == 1000.0
    assert round_hss_area(1000.0, lim * 1.0001, e, fy) == 1000.0
    assert round_hss_area(1000.0, 0.2 * e / fy, e, fy) == pytest.approx(1000.0 * (0.038 / 0.2 + 2 / 3))
    # a lower member stress leaves more of a slender plate effective
    low, _, _ = effective_width(282.0, 47.0, lam_r, fy, 150.0, 0.20)
    high, _, _ = effective_width(282.0, 47.0, lam_r, fy, 300.0, 0.20)
    assert low > high


def test_aisc_column_stiffeners_and_tie_plates():
    from calcbasis_mechanical.steel.g6006_aisc_column_stiffener_design import pair_properties

    # pair about the web plane: two plates of b_s plus the gap t_w, minus the gap's own share
    area, inertia, r = pair_properties(100.0, 12.0, 0.0)
    assert area == 2400.0
    assert inertia == pytest.approx(12.0 * 200.0**3 / 12.0)
    assert r == pytest.approx(200.0 / 12**0.5)
    _, wide, _ = pair_properties(100.0, 12.0, 20.0)
    assert wide > inertia

    column = dict(
        depth="356 mm",
        web_thickness="11.2 mm",
        flange_thickness="18 mm",
        k_distance="33 mm",
        web_clear_depth="290 mm",
        loading_length="20 mm",
        end_distance="2000 mm",
        yield_strength="345 MPa",
        forces_on_both_flanges="no",
    )
    lrfd = _run("G-6009", force_type="tension", required_strength="100 kN", design_basis="LRFD", **column)
    asd = _run("G-6009", force_type="tension", required_strength="100 kN", design_basis="ASD", **column)
    # flange local bending governs both; φ·Ω = 0.90·1.67
    assert lrfd["available_strength"] / asd["available_strength"] == pytest.approx(0.90 * 1.67)
    # one compressive force on one flange: J10.5 not checked, so no buckling strength reported
    single = _run("G-6009", force_type="compression", required_strength="100 kN", design_basis="LRFD", **column)
    assert "web_buckling_strength" not in single
    both = _run(
        "G-6009",
        force_type="compression",
        required_strength="100 kN",
        design_basis="LRFD",
        **{**column, "forces_on_both_flanges": "yes"},
    )
    assert both["available_strength"] <= single["available_strength"]

    tie = _run(
        "G-2007", line_distance="450 mm", plate_length="300 mm", plate_thickness="9 mm", connector_spacing="150 mm"
    )
    assert tie["requirements_met"] == 1.0
    assert tie["min_length"] == pytest.approx(300.0)
    assert tie["min_thickness"] == pytest.approx(9.0)


def test_aisc_i2_composite_columns_bound_and_continuity():
    enc = dict(
        steel_area="9290 mm**2",
        rebar_area="4000 mm**2",
        concrete_area="236710 mm**2",
        steel_inertia="38.8e6 mm**4",
        rebar_inertia="108.3e6 mm**4",
        concrete_inertia="5061.2e6 mm**4",
        yield_strength="345 MPa",
        concrete_strength="35 MPa",
        rebar_yield_strength="420 MPa",
        design_basis="LRFD",
    )
    # P_n never exceeds P_no, and the two branches of the column curve meet at P_no/P_e = 2.25.
    short = _run("G-7602", effective_length="100 mm", **enc)
    assert short["nominal_strength"] < short["squash_load"]
    assert short["nominal_strength"] == pytest.approx(short["squash_load"], rel=1e-3)
    probe = _run("G-7602", effective_length="4000 mm", **enc)
    lc = 4000 * math.sqrt(2.25 / probe["load_ratio"])
    edge = _run("G-7602", effective_length=f"{lc} mm", **enc)
    assert edge["load_ratio"] == pytest.approx(2.25)
    assert edge["nominal_strength"] == pytest.approx(0.877 * edge["elastic_buckling_load"], rel=2e-3)

    # Filled tube: P_no is continuous at λ_p and at λ_r (rectangular walls, I2-9c and I2-10 meet at λ_r).
    tube = dict(
        shape="rectangular",
        steel_area="4736 mm**2",
        concrete_area="85264 mm**2",
        steel_inertia="65.9e6 mm**4",
        concrete_inertia="605.8e6 mm**4",
        effective_length="4000 mm",
        yield_strength="345 MPa",
        concrete_strength="35 MPa",
        design_basis="LRFD",
    )
    lam_p = 2.26 * math.sqrt(200000 / 345)
    lam_r = 3.00 * math.sqrt(200000 / 345)
    below_p = _run("G-7601", slenderness_ratio=f"{lam_p - 1e-6}", **tube)
    above_p = _run("G-7601", slenderness_ratio=f"{lam_p + 1e-6}", **tube)
    assert below_p["section_class"] == 1 and above_p["section_class"] == 2
    assert above_p["squash_load"] == pytest.approx(below_p["squash_load"], rel=1e-6)
    below_r = _run("G-7601", slenderness_ratio=f"{lam_r - 1e-6}", **tube)
    above_r = _run("G-7601", slenderness_ratio=f"{lam_r + 1e-6}", **tube)
    assert below_r["squash_load"] == pytest.approx(below_r["yield_load"], rel=1e-6)
    assert above_r["squash_load"] == pytest.approx(below_r["squash_load"], rel=1e-6)


def test_aisc_stud_reduction_factors_and_load_transfer_split():
    base = dict(stud_diameter="19 mm", tensile_strength="450 MPa", concrete_strength="28 MPa")
    solid = _run("G-7505", deck="none", **base)
    area = math.pi * 19**2 / 4
    assert solid["steel_limit"] == pytest.approx(0.75 * area * 450 / 1000)
    # Perpendicular deck: R_g falls with studs per rib, R_p drops below e_mid-ht = 50 mm.
    rg = [
        _run("G-7505", deck="perpendicular", studs_per_rib=str(n), edge_distance="60 mm", **base)["group_factor"]
        for n in (1, 2, 3, 5)
    ]
    assert rg == [1.0, 0.85, 0.7, 0.7]
    near = _run("G-7505", deck="perpendicular", edge_distance="49.9 mm", **base)
    assert near["position_factor"] == 0.6

    # I6-1 and I6-2a split the same external force: the two transfer forces add up to P_r.
    common = dict(
        member_type="filled_compact",
        required_force="1000 kN",
        steel_area="8659 mm**2",
        yield_strength="345 MPa",
        squash_load="4649.23 kN",
        design_basis="LRFD",
        anchor_strength="5000 kN",
    )
    on_steel = _run("G-7606", load_applied_to="steel", **common)
    on_concrete = _run("G-7606", load_applied_to="concrete", **common)
    assert on_steel["transfer_force"] + on_concrete["transfer_force"] == pytest.approx(1000)


def test_aisc_shear_lag_cases_and_plate_to_round_hss_trends():
    # Case 5: a slotted HSS tends to U = 1 as the gusset gets longer, and a thicker gusset is nearer the centroid.
    slotted = dict(net_area="4000 mm**2", diameter="168 mm", case="case_5_round")
    short, long_ = (
        _run("G-6207", connection_length=f"{length} mm", gusset_thickness="12 mm", **slotted)["shear_lag_factor"]
        for length in (150, 1500)
    )
    assert short < long_ < 1.0
    assert long_ == pytest.approx(1.0, abs=1e-3)
    thick = _run("G-6207", connection_length="150 mm", gusset_thickness="25 mm", **slotted)
    assert thick["shear_lag_factor"] > short
    # The table's x̄ of a rectangular HSS is the centroid of the U-shaped half, measured from the gusset face.
    box = _run(
        "G-6207",
        case="case_5_rectangular",
        net_area="4000 mm**2",
        width="150 mm",
        height="200 mm",
        wall_thickness="8 mm",
        gusset_thickness="10 mm",
        connection_length="250 mm",
    )
    flange, legs = 200.0 * 8.0, 2.0 * 62.0 * 8.0
    assert box["eccentricity_used"] == pytest.approx((flange * 66.0 + legs * 31.0) / (flange + legs))
    # Case 4 tends to case 2 as the plate gets narrow.
    narrow = _run(
        "G-6207",
        case="case_4",
        net_area="500 mm**2",
        eccentricity="10 mm",
        weld_length_1="150 mm",
        weld_length_2="150 mm",
        plate_width="0.01 mm",
    )
    assert narrow["shear_lag_factor"] == pytest.approx(1 - 10 / 150, rel=1e-6)

    hss = dict(shape="round", wall_thickness="8 mm", yield_strength="317 MPa", design_basis="LRFD", diameter="273 mm")
    tension = _run("G-6401", plate_orientation="transverse", plate_width="200 mm", chord_face="tension", **hss)
    unloaded = _run(
        "G-6401",
        plate_orientation="transverse",
        plate_width="200 mm",
        chord_face="compression",
        chord_axial_force="0.0001 kN",
        chord_area="6660 mm**2",
        **hss,
    )
    assert unloaded["nominal_strength"] == pytest.approx(tension["nominal_strength"], rel=1e-6)
    wider = _run("G-6401", plate_orientation="transverse", plate_width="250 mm", chord_face="tension", **hss)
    assert wider["nominal_strength"] > tension["nominal_strength"]


def test_aisc_plastic_hinge_web_limit_floor_and_beam_column_bracing_sum():
    from calcbasis_mechanical.steel import g4503_aisc_plastic_hinge_requirements as g4503

    root = math.sqrt(200000.0 / 345.0)
    assert g4503.web_limit("i_shape", 345.0, 1.2) == pytest.approx(1.49 * root)
    below = g4503.web_limit("i_shape", 345.0, 0.125)
    above = g4503.web_limit("i_shape", 345.0, 0.125 + 1e-9)
    assert abs(below - above) / below < 1e-3
    assert g4503.moment_ratio(100.0, 400.0, 450.0, False) == 1.0
    common = dict(unbraced_length="4 m", design_basis="LRFD")
    for kind in ("panel", "point"):
        both = _run(
            "G-4404",
            bracing_type=kind,
            required_axial="900 kN",
            required_moment="240 kN*m",
            flange_centroid_distance="480 mm",
            curvature_factor="2",
            **common,
        )
        col = _run("G-4401", bracing_type=kind, required_axial="900 kN", **common)
        beam = _run(
            "G-4402",
            bracing_type=kind,
            required_moment="240 kN*m",
            flange_centroid_distance="480 mm",
            curvature_factor="2",
            **common,
        )
        for key in ("required_strength", "required_stiffness"):
            assert both[key] == pytest.approx(col[key] + beam[key], rel=1e-5)


def test_beam_end_bearing_length_solution_and_splice_shear_symmetry():
    common = dict(
        web_thickness="9 mm",
        flange_thickness="14 mm",
        depth="450 mm",
        k_distance="30 mm",
        web_yield_strength="345 MPa",
        design_basis="LRFD",
    )
    for reaction in ("150 kN", "320 kN", "480 kN"):
        need = _run("G-5209", bearing_length="50 mm", required_reaction=reaction, **common)
        lb = max(need["required_bearing_length"], 1.0)
        at = _run("G-5209", bearing_length=f"{lb} mm", required_reaction=reaction, **common)
        assert at["utilization"] <= 1.0 + 1e-4
        if need["required_bearing_length"] > 31.0:
            assert at["utilization"] == pytest.approx(1.0, rel=1e-4)
    left = _run("G-6301", code="AISC", required_compression="800 kN", member_length="5 m", splice_position="1.5 m")
    right = _run("G-6301", code="AISC", required_compression="800 kN", member_length="5 m", splice_position="3.5 m")
    assert left["splice_moment"] == pytest.approx(right["splice_moment"])
    assert left["splice_shear"] == pytest.approx(right["splice_shear"])


def test_en_built_up_efficiency_continuity_and_amplification_limit():
    from calcbasis_mechanical.steel import g2401_en_laced_column as g2401
    from calcbasis_mechanical.steel import g2402_en_battened_column as g2402

    assert g2402.efficiency(75.0) == 1.0
    assert g2402.efficiency(75.0 + 1e-9) == pytest.approx(1.0)
    assert g2402.efficiency(150.0 - 1e-9) == pytest.approx(0.0, abs=1e-8)
    assert g2402.efficiency(150.0) == 0.0
    # tiny axial force: the chord takes half of N_Ed plus a vanishing bow moment share
    ncr, e0, m_ed, n_ch, v_ed = g2401.chord_forces(1.0, 0.0, 8000.0, 400.0, 3000.0, 2.4e8, 1e12, 210000.0)
    assert m_ed == pytest.approx(e0, rel=1e-6)
    assert n_ch == pytest.approx(0.5 + e0 * 400.0 * 3000.0 / (2 * 2.4e8), rel=1e-6)
    stiffer = _run(
        "G-2401",
        axial_force="1500 kN",
        length="8 m",
        chord_distance="400 mm",
        chord_area="3000 mm**2",
        lacing_system="alternating",
        module_length="800 mm",
        diagonal_area="800 mm**2",
    )
    softer = _run(
        "G-2401",
        axial_force="1500 kN",
        length="8 m",
        chord_distance="400 mm",
        chord_area="3000 mm**2",
        lacing_system="alternating",
        module_length="800 mm",
        diagonal_area="200 mm**2",
    )
    assert stiffer["shear_stiffness"] == pytest.approx(4 * softer["shear_stiffness"], rel=1e-5)
    assert stiffer["chord_force"] < softer["chord_force"]


def test_en_part_class_limits_meet_at_branches_and_flange_slenderness_scales_with_spacing():
    def internal(alpha, psi):
        return _run(
            "G-1404",
            part="internal",
            width_to_thickness="30",
            yield_strength="235 MPa",
            plastic_ratio=str(alpha),
            stress_ratio=str(psi),
        )

    at, above = internal(0.5, -0.9), internal(0.50001, -0.9)
    assert above["limit_class_1"] == pytest.approx(at["limit_class_1"], rel=1e-3)
    assert above["limit_class_2"] == pytest.approx(at["limit_class_2"], rel=2e-3)
    # table 5.2 class 3: the two ψ branches differ by under 0.5 % at ψ = −1
    assert internal(0.6, -0.99999)["limit_class_3"] == pytest.approx(internal(0.6, -1)["limit_class_3"], rel=5e-3)
    base = dict(
        design_moment="300 kN*m",
        section_modulus="2000000 mm**3",
        yield_strength="355 MPa",
        flange_thickness="15 mm",
        depth="500 mm",
        fabrication="rolled",
        flange_radius="50 mm",
    )
    short = _run("G-3106", restraint_spacing="2 m", **base)
    long = _run("G-3106", restraint_spacing="4 m", **base)
    assert long["flange_slenderness"] == pytest.approx(2 * short["flange_slenderness"], rel=1e-5)
    assert long["slenderness_limit"] == pytest.approx(short["slenderness_limit"], rel=1e-9)


def test_en_shear_area_rhs_directions_sum_to_area_and_hinge_force_is_one_and_a_half_splice():
    rhs = dict(area="2880 mm**2", depth="200 mm", width="100 mm")
    depth = _run("G-1215", shape="rhs_depth", **rhs)["shear_area"]
    width = _run("G-1215", shape="rhs_width", **rhs)["shear_area"]
    assert depth + width == pytest.approx(2880.0, rel=1e-6)
    splice = _run("G-4406", location="splice", axial_force="900 kN", members="3")
    hinge = _run("G-4406", location="plastic_hinge", axial_force="900 kN", members="3")
    assert hinge["local_force"] == pytest.approx(1.5 * splice["local_force"], rel=1e-5)


def test_class4_shift_follows_the_slender_flange_and_stable_length_meets_at_psi_0625():
    base = dict(
        shape="welded_i",
        web_depth="800 mm",
        web_thickness="8 mm",
        yield_strength="355 MPa",
    )
    down = _run(
        "G-2206",
        top_flange_width="400 mm",
        top_flange_thickness="12 mm",
        bottom_flange_width="250 mm",
        bottom_flange_thickness="20 mm",
        **base,
    )
    up = _run(
        "G-2206",
        top_flange_width="250 mm",
        top_flange_thickness="20 mm",
        bottom_flange_width="400 mm",
        bottom_flange_thickness="12 mm",
        **base,
    )
    assert down["centroid_shift"] < 0 < up["centroid_shift"]
    assert down["effective_area"] == pytest.approx(up["effective_area"], rel=1e-9)
    seg = dict(radius_z="40 mm", yield_strength="235 MPa", depth="300 mm", flange_thickness="12 mm")
    below = _run("G-4506", moment_ratio="0.624999", **seg)["stable_length"]
    above = _run("G-4506", moment_ratio="0.625", **seg)["stable_length"]
    assert below == pytest.approx(above, rel=1e-5)


def test_tension_flange_cm_is_one_without_gradient_effect_and_sheeting_stiffness_scales_with_fixing():
    tf = dict(
        torsional_spacing="6 m",
        area="8446 mm**2",
        inertia_y="231.3e6 mm**4",
        inertia_z="13.18e6 mm**4",
        warping_constant="490e9 mm**6",
        torsion_constant="510800 mm**4",
        restraint_offset="270 mm",
    )
    # β_t = 0: C_m = 1/B_0 with B_0 = (1 + 10η)/(1 + 20η)
    out = _run("G-3307", end_moment_ratio="0", **tf)
    eta = out["eta"]
    assert out["linear_factor"] == pytest.approx((1 + 20 * eta) / (1 + 10 * eta), rel=1e-5)
    rs = dict(
        length="6 m",
        depth="400 mm",
        inertia_z="13.18e6 mm**4",
        warping_constant="490e9 mm**6",
        torsion_constant="510800 mm**4",
    )
    every = _run("G-4409", shear_stiffness="20000 kN", **rs)
    second = _run("G-4409", shear_stiffness="20000 kN", fixing="every_second_rib", **rs)
    assert second["shear_ratio"] == pytest.approx(5 * every["shear_ratio"], rel=1e-5)


def test_en_column_web_omega_is_continuous_and_plates_raise_resistances():
    from calcbasis_mechanical.steel import g6003_en_column_web_transverse as g6003

    for beta in (0.5, 1.0):
        below = g6003.transverse_omega(beta - 1e-9, 263.3, 11.0, 4745.0)
        above = g6003.transverse_omega(beta + 1e-9, 263.3, 11.0, 4745.0)
        assert below == pytest.approx(above, rel=1e-6)
    assert g6003.transverse_omega(2.0, 263.3, 11.0, 4745.0) < g6003.transverse_omega(1.0, 263.3, 11.0, 4745.0)
    base = dict(
        connection="welded",
        column_type="rolled",
        column_depth="300 mm",
        flange_thickness="19 mm",
        web_thickness="11 mm",
        web_yield="355 MPa",
        shear_area="4745 mm**2",
        transformation_parameter="1",
        root_radius="27 mm",
        beam_flange_thickness="13.5 mm",
        beam_weld="7 mm",
    )
    plain = _run("G-6003", **base)
    one = _run("G-6003", **base, supplementary_plates="1", plate_width="200 mm")
    two = _run("G-6003", **base, supplementary_plates="2", plate_width="200 mm")
    assert plain["compression_resistance"] < one["compression_resistance"] < two["compression_resistance"]
    panel = _run("G-6002", web_depth="208 mm", web_thickness="11 mm", web_yield="355 MPa", shear_area="4745 mm**2")
    plated = _run(
        "G-6002",
        web_depth="208 mm",
        web_thickness="11 mm",
        web_yield="355 MPa",
        shear_area="4745 mm**2",
        supplementary_plates="1",
        plate_width="200 mm",
        plate_thickness="12 mm",
    )
    assert plated["shear_resistance"] / panel["shear_resistance"] == pytest.approx(6945 / 4745, rel=1e-5)


def test_unstiffened_flange_width_never_exceeds_the_plate_in_the_resistance():
    flange = dict(
        section="rolled_i",
        web_thickness="11 mm",
        flange_thickness="19 mm",
        flange_yield="355 MPa",
        plate_thickness="13.5 mm",
        plate_yield="355 MPa",
        plate_ultimate="490 MPa",
        root_radius="27 mm",
    )
    narrow = _run("G-5211", **flange, plate_width="150 mm")
    wide = _run("G-5211", **flange, plate_width="250 mm")
    assert narrow["effective_width"] == pytest.approx(wide["effective_width"])
    assert narrow["flange_resistance"] == pytest.approx(150 * 13.5 * 355 / 1000, rel=1e-5)
    assert wide["flange_resistance"] == pytest.approx(198 * 13.5 * 355 / 1000, rel=1e-5)


def test_joint_classes_follow_the_moment_and_stiffness_limits():
    classes = [
        _run(
            "G-6502",
            location="within_column_height",
            joint_moment=f"{m} kN*m",
            beam_plastic_moment="200 kN*m",
            column_plastic_moment="80 kN*m",
        )["strength_class"]
        for m in (30, 40, 41, 159, 160, 250)
    ]
    assert classes == [3, 3, 2, 2, 1, 1]
    ei = 199947.96 * 231.3e6 / 1e9
    types = []
    for index in (1.0, 2.5, 19.0, 21.0):
        rotation = 60 * 6 / (index * ei)
        types.append(
            _run(
                "G-6505",
                service_moment="60 kN*m",
                service_rotation=f"{rotation:.12g} rad",
                beam_length="6 m",
                beam_inertia="231.3e6 mm**4",
            )["connection_type"]
        )
    assert types == [3, 2, 2, 1]


def test_tau_b_is_continuous_and_net_modulus_is_exact():
    from calcbasis_mechanical.steel.g2505_aisc_alignment_chart_adjusted import tau_b
    from calcbasis_mechanical.steel.g6315_aisc_connecting_element_flexure import net_plastic_modulus

    assert tau_b(0.5) == pytest.approx(1.0)
    assert tau_b(0.5 + 1e-9) == pytest.approx(1.0, rel=1e-8)
    assert tau_b(1.0) == pytest.approx(0.0)

    def exact(t, s, dh, n):
        # Plastic modulus about mid-depth of a plate of depth n·s with holes centred at s/2, 3s/2, ...
        d = n * s
        edges = [0.0, d]
        for i in range(n):
            c = (i + 0.5) * s
            edges += [c - dh / 2, c + dh / 2]
        edges.sort()
        z = 0.0
        for lo, hi in zip(edges[0::2], edges[1::2], strict=True):
            ya, yb = lo - d / 2, hi - d / 2
            if ya >= 0 or yb <= 0:
                z += t * abs(yb * abs(yb) - ya * abs(ya)) / 2
            else:
                z += t * (yb * yb + ya * ya) / 2
        return z

    for n in range(1, 7):
        assert net_plastic_modulus(10, 75, 24, n) == pytest.approx(exact(10, 75, 24, n), rel=1e-12)


def test_story_buckling_k2_returns_alignment_chart_k_for_a_uniform_story():
    out = _run(
        "G-2506",
        method="story_buckling",
        story_load="4000 kN",
        column_load="1000 kN",
        inertia="1.5e8 mm**4",
        column_length="4 m",
        story_buckling_sum=f"{4 * 18500.69 / 1.3**2:.10g} kN",
        chart_k=1.3,
    )
    assert out["k2"] == pytest.approx(1.3, rel=1e-5)


def test_fire_factors_return_table_rows_and_critical_temperatures_match_table_4_1():
    from calcbasis_mechanical.steel.g8405_steel_fire_retention_factors import AISC_TABLE, EN_TABLE, factors
    from calcbasis_mechanical.steel.g8407_en_critical_temperature import critical_temperature

    for row in EN_TABLE:
        assert factors("en_1993_1_2", row[0]) == pytest.approx(row[1:], abs=1e-12)
    for row in AISC_TABLE[1:]:
        assert factors("aisc_360_22", (row[0] - 32.0) * 5.0 / 9.0) == pytest.approx(row[1:], abs=1e-9)
    for mu0, theta in ((0.22, 711), (0.30, 664), (0.40, 620), (0.50, 585), (0.60, 554), (0.62, 549), (0.70, 526)):
        assert abs(critical_temperature(mu0) - theta) <= 0.5


def test_fire_member_checks_reduce_to_ambient_and_i_section_geometry_is_consistent():
    import math

    from calcbasis_mechanical.steel.g8402_en_fire_section_factor import i_section
    from calcbasis_mechanical.steel.g8408_en_fire_member_resistance import chi_fi

    # Without fillets the I section is three plates; each fillet adds (1 - π/4)r² of area.
    area0, per0 = i_section(300, 300, 11, 19, 0)
    assert area0 == pytest.approx(2 * 300 * 19 + 262 * 11)
    assert per0 == pytest.approx(2 * 300 + 4 * 300 - 2 * 11)
    area, per = i_section(300, 300, 11, 19, 27)
    assert area - area0 == pytest.approx(4 * (1 - math.pi / 4) * 27**2)
    assert per0 - per == pytest.approx(4 * (2 - math.pi / 2) * 27)
    # χ_fi tends to 1 at zero slenderness and matches the closed form elsewhere.
    assert chi_fi(0.0, 355) == pytest.approx(1.0)
    lam, alpha = 1.0, 0.65 * math.sqrt(235 / 275)
    phi = 0.5 * (1 + alpha * lam + lam**2)
    assert chi_fi(lam, 275) == pytest.approx(1 / (phi + math.sqrt(phi**2 - lam**2)))
    # Tension in fire at 20 °C equals the normal-temperature resistance.
    cold = _run("G-8408", member="tension", temperature="20 degC", yield_strength="355 MPa", area="5000 mm**2")
    assert cold["fire_resistance"] == pytest.approx(cold["normal_resistance"])
    # AISC flexure at L_b → 0 reaches M_p(T) when C_b = 1.
    beam = _run(
        "G-8412",
        member="flexure",
        temperature="540 degC",
        yield_strength="345 MPa",
        plastic_modulus="1.6e6 mm**3",
        elastic_modulus_section="1.4e6 mm**3",
        unbraced_length="0.001 m",
        rts="55 mm",
        torsion_constant="6.2e5 mm**4",
        flange_distance="420 mm",
    )
    assert beam["nominal_moment"] == pytest.approx(beam["plastic_moment"], rel=1e-3)


def test_fire_curves_thermal_properties_and_step_heating_are_consistent():
    # nominal curves rise monotonically; the parametric curve with Γ = 1 follows A.1, which approximates ISO 834
    temps = [_run("G-8401", curve="standard", time=f"{t} min")["gas_temperature"] for t in (5, 15, 30, 60, 120)]
    assert temps == sorted(temps)
    par = _run(
        "G-8401",
        curve="parametric",
        time="30 min",
        opening_factor="0.04 m**0.5",
        thermal_inertia="1160 J/(m**2*s**0.5*K)",
        fire_load_density="1000 MJ/m**2",
    )
    assert par["opening_gamma"] == pytest.approx(1.0)
    assert par["gas_temperature"] == pytest.approx(
        _run("G-8401", curve="standard", time="30 min")["gas_temperature"], rel=0.03
    )
    # the parametric curve is continuous at t_max for a fuel controlled fire
    fuel = dict(
        curve="parametric",
        opening_factor="0.1 m**0.5",
        thermal_inertia="800 J/(m**2*s**0.5*K)",
        fire_load_density="60 MJ/m**2",
        fire_growth="fast",
    )
    before = _run("G-8401", time="14.999 min", **fuel)["gas_temperature"]
    after = _run("G-8401", time="15.001 min", **fuel)["gas_temperature"]
    assert before == pytest.approx(after, abs=0.5)
    # specific heat is continuous at the branch limits away from the 735 °C spike; conductivity at 800 °C
    for lo, hi in ((599.999, 600.0), (899.999, 900.0)):
        a = _run("G-8406", temperature=f"{lo} degC")["specific_heat"]
        b = _run("G-8406", temperature=f"{hi} degC")["specific_heat"]
        assert a == pytest.approx(b, rel=0.02)
    assert _run("G-8406", temperature="799.999 degC")["thermal_conductivity"] == pytest.approx(27.3, rel=0.01)
    # the step method converges as Δt shrinks, and heavier sections heat more slowly
    coarse = _run("G-8403", curve="standard", section_factor="150 1/m", duration="20 min")["steel_temperature"]
    fine = _run("G-8403", curve="standard", section_factor="150 1/m", duration="20 min", time_step="1 s")
    assert coarse == pytest.approx(fine["steel_temperature"], rel=0.01)
    heavy = _run("G-8403", curve="standard", section_factor="50 1/m", duration="20 min")["steel_temperature"]
    assert heavy < coarse
    # k_sh scales A_m/V: k_sh = 0.5 with 200 m⁻¹ is the same as 100 m⁻¹
    half = _run("G-8403", curve="standard", section_factor="200 1/m", shadow_factor=0.5, duration="15 min")
    full = _run("G-8403", curve="standard", section_factor="100 1/m", duration="15 min")
    assert half["steel_temperature"] == pytest.approx(full["steel_temperature"], rel=1e-12)


def test_protected_heating_thickness_search_and_time_equivalence_are_consistent():
    board = dict(
        curve="standard",
        section_factor="150 1/m",
        protection_conductivity="0.12 W/(m*K)",
        protection_specific_heat="1200 J/(kg*K)",
        protection_density="300 kg/m**3",
    )
    # thicker protection keeps the steel cooler; smaller steps converge
    thin = _run("G-8404", protection_thickness="15 mm", duration="60 min", **board)["steel_temperature"]
    thick = _run("G-8404", protection_thickness="30 mm", duration="60 min", **board)["steel_temperature"]
    assert thick < thin
    fine = _run("G-8404", protection_thickness="15 mm", duration="60 min", time_step="5 s", **board)
    assert thin == pytest.approx(fine["steel_temperature"], rel=0.01)
    # the thickness found by G-8411 gives the critical temperature at the required time in G-8404
    need = _run("G-8411", required_time="75 min", critical_temperature="520 degC", **board)["required_thickness"]
    back = _run("G-8404", protection_thickness=f"{need} mm", duration="75 min", **board)["steel_temperature"]
    assert back == pytest.approx(520.0, abs=0.5)
    # time equivalence is linear in q_f,d and k_c for unprotected steel is 13.7·O
    base = dict(
        material="protected_steel", ventilation_method="openings", compartment_height="3 m", vertical_opening_ratio=0.1
    )
    one = _run("G-8416", fire_load_density="300 MJ/m**2", **base)["equivalent_time"]
    two = _run("G-8416", fire_load_density="600 MJ/m**2", **base)["equivalent_time"]
    assert two == pytest.approx(2 * one)
    bare = _run(
        "G-8416",
        fire_load_density="300 MJ/m**2",
        opening_factor="0.05 m**0.5",
        **dict(base, material="unprotected_steel"),
    )
    assert bare["equivalent_time"] == pytest.approx(one * 13.7 * 0.05)


def test_gb_section_class_cantilever_beta_and_biaxial_stability_are_consistent():
    # the class found by G-2303 gives the same φ as G-2302 with that class
    cls = _run(
        "G-2303",
        section_type="welded_i_or_t",
        thickness="20 mm",
        steel_grade="Q345",
        flange_edges="rolled_or_sheared",
        slenderness_y=90,
        yield_strength="345 MPa",
    )
    direct = _run(
        "G-2302",
        section_class="c",
        effective_length="9000 mm",
        radius_of_gyration="100 mm",
        yield_strength="345 MPa",
        design_strength="305 MPa",
        area="10000 mm**2",
    )
    assert cls["stability_factor_y"] == pytest.approx(direct["stability_factor"], rel=1e-9)
    # β_b of table C.0.4 is nearly continuous at the branch limits
    base = dict(
        member="cantilever",
        depth="400 mm",
        flange_width="200 mm",
        flange_thickness="13 mm",
        area="8337 mm**2",
        section_modulus_x="1190000 mm**3",
        radius_of_gyration_y="45.4 mm",
        yield_strength="235 MPa",
    )
    for load in ("end_load_top_flange", "end_load_bottom_flange", "uniform_load_top_flange"):
        for xi in (1.24, 1.96):
            lo = _run("G-3207", unbraced_length=f"{(xi - 1e-6) * 200 * 400 / 13} mm", load_case=load, **base)
            hi = _run("G-3207", unbraced_length=f"{(xi + 1e-6) * 200 * 400 / 13} mm", load_case=load, **base)
            assert lo["beta_b"] == pytest.approx(hi["beta_b"], abs=0.01)
    # biaxial check is additive
    both = dict(
        section_modulus_x="692000 mm**3",
        section_modulus_y="70000 mm**3",
        stability_factor=0.75,
        plastic_factor_y=1.2,
        design_strength="215 MPa",
    )
    x = _run("G-3209", moment_x="60 kN*m", moment_y="0 kN*m", **both)["utilization"]
    y = _run("G-3209", moment_x="0 kN*m", moment_y="5 kN*m", **both)["utilization"]
    xy = _run("G-3209", moment_x="60 kN*m", moment_y="5 kN*m", **both)["utilization"]
    assert xy == pytest.approx(x + y)


def test_batch76_lrfd_asd_tension_slenderness_brace_spacing():
    # Ω = 1.5/φ makes LRFD and ASD identical at L/D = 3 for any φ
    for phi in (0.75, 0.85, 0.9, 1.0):
        r = _run("G-1006", nominal_strength="1000 kN", resistance_factor=phi, dead_effect="10 kN", live_effect="30 kN")
        assert r["asd_to_lrfd_ratio"] == pytest.approx(1.0, rel=1e-12)
    # the suggested tension limit: r_min and L_max are consistent
    t = _run("G-2001", length="5000 mm", radius_of_gyration="25 mm")
    assert t["minimum_radius"] * 300 == pytest.approx(5000.0)
    assert t["maximum_length"] == pytest.approx(7500.0)
    # the inverted F2 length puts G-3001 exactly at the required moment, in every zone and both bases
    sec = dict(
        yield_strength="345 MPa",
        plastic_modulus="1655000 mm**3",
        elastic_section_modulus="1457000 mm**3",
        radius_of_gyration_y="41.9 mm",
        rts="50.3 mm",
        torsion_constant="516000 mm**4",
        flange_centre_distance="442 mm",
    )
    for mr, cb, basis in (
        (480, 1.0, "LRFD"),
        (300, 1.0, "LRFD"),
        (150, 1.0, "LRFD"),
        (250, 1.0, "ASD"),
        (480, 1.5, "LRFD"),
    ):
        inv = _run("G-3310", required_strength=f"{mr} kN*m", design_basis=basis, cb=cb, **sec)
        lb = inv["max_unbraced_length"]
        fwd = _run("G-3001", unbraced_length=f"{lb} mm", design_basis=basis, cb=cb, **sec)
        assert fwd["available_strength"] == pytest.approx(mr, rel=1e-9)
        longer = _run("G-3001", unbraced_length=f"{lb * 1.01} mm", design_basis=basis, cb=cb, **sec)
        assert longer["available_strength"] < mr
    # L_m: with C_b the strength stays at M_p up to L_m
    inv = _run("G-3310", required_strength="100 kN*m", design_basis="LRFD", cb=1.5, **sec)
    at_lm = _run("G-3001", unbraced_length=f"{inv['full_plastic_length']} mm", design_basis="LRFD", cb=1.5, **sec)
    assert at_lm["nominal_strength"] == pytest.approx(inv["plastic_moment"], rel=1e-9)


def test_batch77_factors_tube_limits_bearing_plate():
    from calcbasis_mechanical.steel.g1111_aisc_resistance_factors import FACTORS

    # every tabulated Ω is 1.5/φ to the rounding used in AISC 360
    for phi, omega, _ in FACTORS.values():
        assert omega == pytest.approx(1.5 / phi, abs=0.006)
    # tube limits: EN and GB coincide up to S3/class 3 and all scale with 235/f_y
    a = _run("G-1409", diameter="200 mm", thickness="5 mm", yield_strength="235 MPa")
    b = _run("G-1409", diameter="200 mm", thickness="5 mm", yield_strength="470 MPa")
    assert a["en_class3_limit"] == a["gb_s3_limit"] == pytest.approx(90.0)
    assert b["gb_s4_limit"] == pytest.approx(50.0)
    assert b["aisc_compression_limit"] == pytest.approx(a["aisc_compression_limit"] / 2)
    # bearing plate: the required thickness exactly develops M_p of the cantilever strip
    base = dict(
        design_basis="LRFD",
        plate_width="360 mm",
        bearing_length="250 mm",
        k_distance="35 mm",
        plate_yield_strength="345 MPa",
        concrete_strength="30 MPa",
    )
    r = _run("G-5210", reaction="600 kN", **base)
    fp, n, t = r["bearing_pressure"], r["cantilever_length"], r["required_thickness"]
    assert 0.9 * 345 * t**2 / 4 == pytest.approx(fp * n**2 / 2, rel=1e-12)
    # the support enlargement is capped at 2
    big = _run("G-5210", reaction="600 kN", support_area="10000000 mm**2", **base)
    assert big["area_factor"] == pytest.approx(2.0)
    assert big["bearing_nominal"] == pytest.approx(1.7 * 30 * 360 * 250 / 1000)


def test_batch78_cold_formed_basics():
    # (3.1) is linear in n·t²/A_g until the cap (f_u + f_yb)/2
    base = dict(basic_yield_strength="300 MPa", ultimate_strength="400 MPa", forming="other", core_thickness="2 mm")
    one = _run("G-7002", gross_area="1000 mm**2", bends=1, **base)["average_yield_strength"]
    two = _run("G-7002", gross_area="1000 mm**2", bends=2, **base)["average_yield_strength"]
    assert two - 300 == pytest.approx(2 * (one - 300))
    assert _run("G-7002", gross_area="10 mm**2", bends=8, **base)["average_yield_strength"] == pytest.approx(350.0)
    # rounded corners: area falls by δ, inertia by 2δ, warping by 4δ
    r = _run(
        "G-7001",
        sharp_area="1000 mm**2",
        flat_width_sum="400 mm",
        internal_radius="4 mm",
        bend_angle="90 deg",
        corners=6,
        thickness="2 mm",
        yield_strength="350 MPa",
        sharp_inertia="1000 mm**4",
        sharp_warping="1000 mm**6",
    )
    d = r["reduction_delta"]
    assert 1000 - r["gross_area"] == pytest.approx(1000 * d)
    assert 1000 - r["second_moment"] == pytest.approx(2000 * d)
    assert 1000 - r["warping_constant"] == pytest.approx(4000 * d)
    # g_r vanishes for a straight continuation and grows with the bend angle
    flat = dict(
        sharp_area="1000 mm**2",
        flat_width_sum="400 mm",
        internal_radius="4 mm",
        corners=1,
        thickness="2 mm",
        yield_strength="350 MPa",
    )
    small = _run("G-7001", bend_angle="30 deg", **flat)["corner_offset"]
    right = _run("G-7001", bend_angle="90 deg", **flat)["corner_offset"]
    assert 0 < small < right
    # table 5.1: a vertical web may reach h/t = 500
    assert _run("G-7003", element="web", width="500 mm", thickness="1 mm", web_angle="90 deg")[
        "governing_ratio"
    ] == pytest.approx(1.0)


def test_batch79_cold_formed_resistances():
    # table 6.1: f_bv is continuous at λ̄_w = 1.40 only with support stiffening; without it drops to 0.67/1.96
    fyb = 350.0
    sw_140 = 1.40 / (0.346 * (fyb / 210000.0) ** 0.5)
    shear = dict(basic_yield_strength="350 MPa", check="shear", web_height="100 mm", thickness="1 mm")
    below = _run("G-7007", web_slant_height=f"{sw_140 * 0.999999:.8f} mm", **shear)["shear_buckling_strength"]
    plain = _run("G-7007", web_slant_height=f"{sw_140 * 1.000001:.8f} mm", **shear)["shear_buckling_strength"]
    held = _run("G-7007", web_slant_height=f"{sw_140 * 1.000001:.8f} mm", support_stiffening="yes", **shear)
    assert below == pytest.approx(0.48 * fyb / 1.40, rel=1e-5)
    assert plain == pytest.approx(0.67 * fyb / 1.96, rel=1e-5)
    assert held["shear_buckling_strength"] == pytest.approx(below, rel=1e-5)
    # (6.5) falls back to W_el·f_yb at λ̄_e = λ̄_e0 and is capped at W_pl·f_yb for stocky elements
    bend = dict(
        basic_yield_strength="350 MPa",
        check="bending",
        elastic_modulus="1000 mm**3",
        effective_modulus="1000 mm**3",
        plastic_modulus="1200 mm**3",
        element="outstand",
        plastic_reserve="yes",
    )
    assert _run("G-7007", element_slenderness=0.673, **bend)["moment_resistance"] == pytest.approx(0.35)
    assert _run("G-7007", element_slenderness=0.1, **bend)["moment_resistance"] == pytest.approx(0.42)
    # web crippling grows with bearing length and drops near a free end
    web = dict(basic_yield_strength="280 MPa", thickness="1.5 mm", web_height="150 mm", inner_radius="3 mm",
               loading="single")  # fmt: skip
    end = _run("G-7008", bearing_length="50 mm", end_distance="0 mm", **web)["web_resistance"]
    longer = _run("G-7008", bearing_length="80 mm", end_distance="0 mm", **web)["web_resistance"]
    inner = _run("G-7008", bearing_length="50 mm", end_distance="1000 mm", **web)["web_resistance"]
    assert end < longer and end < inner
    # (6.28c) lets each ratio go up to 1 only when the other stays at 0.25
    r = _run("G-7009", design_moment="1 kN*m", moment_resistance="1 kN*m", design_force="1 kN",
             web_resistance="4 kN")  # fmt: skip
    assert r["interaction_value"] == pytest.approx(1.25) and r["utilization"] == pytest.approx(1.0)


def test_batch80_cold_formed_buckling():
    # (6.35) lies below both N_cr,y and N_cr,T and tends to the smaller one as y_0 → 0
    sec = dict(area="584 mm**2", inertia_y="2.07e6 mm**4", inertia_z="3.3e5 mm**4", torsion_constant="779 mm**4",
               warping_constant="1.6e9 mm**6", length_y="3000 mm", length_z="1500 mm", torsional_length="3000 mm")  # fmt: skip
    r = _run("G-2204", shear_centre_y="-50 mm", **sec)
    assert r["torsional_flexural_force"] < min(r["flexural_force_y"], r["torsional_force"])
    near = _run("G-2204", shear_centre_y="-0.001 mm", **sec)
    assert near["torsional_flexural_force"] == pytest.approx(min(near["flexural_force_y"], near["torsional_force"]))
    # the root of (6.35) satisfies the coupled equation (N_y − N)(N_T − N) − N²(y_0/i_0)² = 0
    n, ny, nt, i0 = r["torsional_flexural_force"], r["flexural_force_y"], r["torsional_force"], r["polar_radius"]
    assert (ny - n) * (nt - n) == pytest.approx(n**2 * (50 / i0) ** 2, rel=1e-9)
    # χ falls with the curve letter at the same slenderness
    base = dict(yield_strength="350 MPa", mode="flexural", effective_area="800 mm**2", critical_force="400 kN")
    a = _run("G-7010", section="i_built_up", axis="y", **base)["reduction_factor"]
    b = _run("G-7010", section="channel_or_z", **base)["reduction_factor"]
    c = _run("G-7010", section="other", **base)["reduction_factor"]
    assert a > b > c
    # x^0.8 > x for x < 1, so (6.36) is stricter than the linear sum: 0.5 + 0.5 fails
    r = _run("G-7011", design_axial_force="50 kN", buckling_resistance="100 kN", design_moment="4 kN*m",
             moment_resistance="8 kN*m")  # fmt: skip
    assert r["interaction_value"] == pytest.approx(2 * 0.5**0.8) and r["interaction_value"] > 1.0


def test_batch81_stainless():
    # (4.2) at σ = f_y gives the 0.2 % offset secant E/(1 + 0.002E/f_y) whatever n is
    for grade in ("1.4301", "1.4462", "1.4003"):
        r = _run("G-7404", yield_strength="210 MPa", grade=grade, tension_stress="210 MPa",
                 compression_stress="210 MPa")  # fmt: skip
        assert r["secant_modulus"] == pytest.approx(200000 / (1 + 0.002 * 200000 / 210), rel=1e-9)
    # below f_y a larger n (transverse) reduces the modulus less
    lo = _run(
        "G-7404", yield_strength="210 MPa", grade="1.4301", tension_stress="150 MPa", compression_stress="150 MPa"
    )
    tr = _run("G-7404", yield_strength="210 MPa", grade="1.4301", tension_stress="150 MPa", compression_stress="150 MPa",
              direction="transverse")  # fmt: skip
    assert tr["secant_modulus"] > lo["secant_modulus"]
    # χ = 1 on the plateau, and the minor-axis welded curve lies below the major-axis one
    col = dict(yield_strength="210 MPa", mode="compression", area="1000 mm**2")
    assert _run("G-7403", column_type="cold_formed_rectangular_hollow", steel_group="austenitic_duplex",
                critical_force="2500 kN", **col)["reduction_factor"] == 1.0  # fmt: skip
    major = _run("G-7403", column_type="rolled_or_welded_major", critical_force="300 kN", **col)["reduction_factor"]
    minor = _run("G-7403", column_type="rolled_or_welded_minor", critical_force="300 kN", **col)["reduction_factor"]
    assert minor < major < 1.0
    # (5.1) gives ρ ≈ 1 at the class 3 limit of an internal element in compression (k_σ = 4)
    eps = (235 / 210 * 200000 / 210000) ** 0.5
    t = 2.0
    c = 30.7 * eps * t * 1.001
    r = _run("G-7402", yield_strength="210 MPa", element="internal", loading="compression", width=f"{c} mm",
             thickness="2 mm")  # fmt: skip
    assert r["section_class"] == 4
    assert r["effective_width"] == pytest.approx(c, rel=2e-3)


def test_batch82_webs_doublers_hybrid():
    # (6.18) scales with α, so category 2 sheeting with l_a = 10 mm is exactly twice category 1
    sh = dict(webs="two_or_more", basic_yield_strength="350 MPa", thickness="0.75 mm", web_height="100 mm",
              inner_radius="3 mm", web_angle="70 deg", bearing_length="100 mm", end_distance="500 mm",
              profile="sheeting")  # fmt: skip
    c1 = _run("G-7008", category="category_1", **sh)["web_resistance"]
    c2 = _run("G-7008", category="category_2", shear_larger="6 kN", shear_smaller="2 kN", **sh)["web_resistance"]
    assert c2 == pytest.approx(2 * c1, rel=1e-12)
    # l_a is continuous across the interpolation band of (6.19)
    lo = _run("G-7008", category="category_2", shear_larger="6 kN", shear_smaller="4.000001 kN", **sh)
    hi = _run("G-7008", category="category_2", shear_larger="6.5 kN", shear_smaller="3.5 kN", **sh)
    assert lo["web_resistance"] == pytest.approx(_run("G-7008", category="category_2", shear_larger="5 kN",
                                                      shear_smaller="5 kN", **sh)["web_resistance"], rel=1e-5)  # fmt: skip
    assert hi["web_resistance"] == pytest.approx(c2, rel=1e-12)
    # F12: the strength is the least limit-state stress times S_min, whichever order they are given in
    ap = dict(yield_strength="345 MPa", min_section_modulus="200000 mm**3", design_basis="LRFD")
    a = _run("G-3011", ltb_critical_stress="280 MPa", local_critical_stress="300 MPa", **ap)
    b = _run("G-3011", ltb_critical_stress="300 MPa", local_critical_stress="280 MPa", **ap)
    assert a["nominal_moment"] == b["nominal_moment"] == pytest.approx(280 * 200000 / 1e6)
    # a doubler of exactly the required thickness brings the utilization to 1
    pz = dict(yield_strength="345 MPa", column_depth="360 mm", web_thickness="11 mm", gross_area="16000 mm**2",
              axial_force="1000 kN", panel_deformation="not_considered", design_basis="LRFD",
              doubler_yield_strength="345 MPa", required_shear="1200 kN")  # fmt: skip
    t_req = _run("G-6007", **pz)["required_thickness"]
    assert _run("G-6007", doubler_thickness=f"{t_req} mm", **pz)["utilization"] == pytest.approx(1.0, rel=1e-9)
    # with f_yf = f_yw the hybrid web equals the homogeneous web
    r = _run("G-5404", flange_yield_strength="355 MPa", web_yield_strength="355 MPa", web_depth="1500 mm",
             web_thickness="12 mm")  # fmt: skip
    assert r["web_reduction"] == pytest.approx(r["homogeneous_reduction"])


def test_batch83_joints():
    # J4-6 and chapter E nearly meet at L_c/r = 25 (the commentary calls J4-6 a very slight increase)
    g = dict(yield_strength="345 MPa", thickness="12 mm", whitmore_width="250 mm", design_basis="LRFD")
    r = 12 / 12**0.5
    at = _run("G-6203", unbraced_length=f"{25 * r} mm", **g)["nominal_strength"]
    past = _run("G-6203", unbraced_length=f"{25.001 * r} mm", **g)["nominal_strength"]
    assert past < at and past / at > 0.95  # 0.658^(Fy/Fe) at L_c/r = 25
    # von Mises is unchanged by adding the same stress to all three principal stresses (only β_f can change)
    a = _run("G-6313", principal_stress_1="150 MPa", principal_stress_2="20 MPa", principal_stress_3="-40 MPa",
             design_strength="230 MPa")  # fmt: skip
    b = _run("G-6313", principal_stress_1="100 MPa", principal_stress_2="-30 MPa", principal_stress_3="-90 MPa",
             design_strength="230 MPa")  # fmt: skip
    assert a["equivalent_stress"] == pytest.approx(b["equivalent_stress"], rel=1e-12)
    # the arc of radius r through the chord b has sagitta c
    rb = _run("G-6107", flange_width="200 mm", beam_depth="500 mm", flange_thickness="16 mm", cut_start="120 mm",
              cut_length="375 mm", cut_depth="40 mm")  # fmt: skip
    rad = rb["cut_radius"]
    assert rad - (rad**2 - (375 / 2) ** 2) ** 0.5 == pytest.approx(40.0, rel=1e-9)


def test_batch84_serviceability_fatigue():
    # G-7508: I_LB equals the parallel-axis sum about Y_ENA, which is the first-moment centroid
    from calcbasis_mechanical.steel.g7508_aisc_composite_lower_bound_inertia import lower_bound_inertia

    a, i, d1, d3, aq = 6650.0, 2.29e8, 100.0, 225.0, 2898.55
    y, i_lb = lower_bound_inertia(a, i, d1, d3, aq)
    assert abs(a * (y - d3) + aq * (y - 2 * d3 - d1)) < 1e-6
    # moving the axis away from Y_ENA can only increase the second moment
    assert i_lb <= i + a * (y + 1 - d3) ** 2 + aq * (2 * d3 + d1 - y - 1) ** 2
    # G-8001: the 0.9 crane factor starts just above 12 m
    at = _run("G-8001", case="crane_girder_heavy_duty", span="12000 mm")["allowable_total"]
    past = _run("G-8001", case="crane_girder_heavy_duty", span="12001 mm")["allowable_total"]
    assert abs(at - 12.0) < 1e-12 and abs(past - 0.9 * 12.001) < 1e-9
    # G-8302: a welded range is independent of a shift of mean stress; non-welded is not
    r1 = _run("G-8302", code="gb_50017", cycles=1e6, stress_max="60 MPa", stress_min="10 MPa")["stress_range"]
    r2 = _run("G-8302", code="gb_50017", cycles=1e6, stress_max="80 MPa", stress_min="30 MPa")["stress_range"]
    assert abs(r1 - r2) < 1e-12


def test_batch85_seismic_stiffener_brittle():
    # G-1408: Table 17.3.5 joins at N_p/(A·f_y) = 0.15 only approximately for grades I to III
    from calcbasis_mechanical.steel.g1408_gb_seismic_ductility_limits import column_limit

    assert column_limit("III", 0.15, 1.0) == 120.0
    assert abs(column_limit("III", 0.150001, 1.0) - 125.0 * 0.849999) < 1e-9
    # limits never loosen as the ductility grade rises from V to I
    from calcbasis_mechanical.steel.g1408_gb_seismic_ductility_limits import BEAM_SLENDERNESS, PANEL

    order = ("V", "IV", "III", "II", "I")
    for table in (BEAM_SLENDERNESS, PANEL):
        assert all(table[a] >= table[b] for a, b in zip(order, order[1:], strict=False))
    # G-5303: an end stiffener has less web than an interior one, so a smaller area
    from calcbasis_mechanical.steel.g5303_gb_bearing_stiffener import section

    inner, end = section(100, 10, 10, 1.0, False), section(100, 10, 10, 1.0, True)
    assert abs((inner[0] - end[0]) - 150 * 10) < 1e-9
    # G-8306: nothing is enforced above −20 °C
    warm = _run("G-8306", working_temperature="-19 degC", gusset_thickness="12 mm", weld_toe_clearance="5 mm")
    assert warm["items_failed"] == 0.0


def test_batch86_trusses_and_load_tests():
    # G-9005: the shares always add up to the joint moment
    g = dict(
        chord_depth="200 mm",
        chord_force_difference="300 kN",
        chord_inertia_1="4e7 mm**4",
        chord_length_1="2500 mm",
        chord_inertia_2="6e7 mm**4",
        chord_length_2="3500 mm",
        brace_inertia_1="1e7 mm**4",
        brace_length_1="2000 mm",
    )
    for e in ("30 mm", "70 mm"):
        r = _run("G-9005", eccentricity=e, **g)
        parts = sum(r.get(k, 0.0) for k in ("chord_moment_1", "chord_moment_2", "brace_moment_1"))
        assert abs(parts - r["joint_moment"]) < 1e-9
    # G-9610: putting the rating back into 1.2D + 1.6L returns the tested strength
    r = _run("G-9610", max_test_load="9 kPa", in_situ_dead_load="2.4 kPa")
    assert abs(1.2 * 2.4 + 1.6 * r["live_load_rating"] - r["tested_strength"]) < 1e-12
    # G-9004: angle effective slenderness is linear with slope 0.7
    from calcbasis_mechanical.steel.g9004_en_truss_buckling_lengths import effective_slenderness

    assert abs(effective_slenderness("y", 2.0) - effective_slenderness("y", 1.0) - 0.7) < 1e-12


def test_batch87_crane_runways():
    # G-8208: l_eff grows with the cube root of the inertia, so 8x the rail inertia doubles l_eff with I_rf
    base = dict(
        wheel_load="150 kN",
        rail_fixing="rail_rigidly_fixed",
        web_thickness="10 mm",
        flange_thickness="20 mm",
        flange_width="300 mm",
        rail_foot_width="100 mm",
        rail_height="80 mm",
    )
    a = _run("G-8208", rail_flange_inertia="1e7 mm**4", **base)
    b = _run("G-8208", rail_flange_inertia="8e7 mm**4", **base)
    assert abs(b["effective_length"] / a["effective_length"] - 2.0) < 1e-9
    # G-8209: at mu = 0.15 Table 5.2 agrees with the Table 5.3 values for parallel flanges within 3 %
    r = _run(
        "G-8209",
        wheel_load="20 kN",
        flange_type="parallel",
        flange_width="210 mm",
        web_thickness="10 mm",
        edge_distance="15 mm",
        flange_thickness="12 mm",
    )
    for key, value in (("cx0", 0.2), ("cx1", 2.1), ("cx2", 1.7), ("cy0", -1.8)):
        assert abs(r[key] - value) <= 0.03 * abs(value)
    # G-8212: at the upper corner of a Table 2.11 cell, Table 2.12 matches (k_Q·C/N)^(1/m) within 1 %
    for kq, cycles in ((0.25, 5e5), (0.5, 1e6), (1.0, 2e6)):
        r = _run("G-8212", max_wheel_load="100 kN", dynamic_factor=1.1, spectrum_factor=kq, working_cycles=cycles)
        assert abs(r["lambda_normal"] / r["lambda_direct_normal"] - 1.0) < 0.01


def test_batch88_crane_ltb_flange_resistance_bolted_fatigue():
    # G-8206: with no lateral moment or warping, Annex A reduces to M_y/(χ_LT·M_y,Rk) + C_mz·M_z/M_z,Rk
    r = _run(
        "G-8206",
        method="annex_a",
        moment_y="500 kN*m",
        moment_y_resistance="1000 kN*m",
        moment_z_resistance="200 kN*m",
        chi_lt=0.8,
        critical_moment="2000 kN*m",
    )
    assert abs(r["utilization"] - 500 / 800) < 1e-12
    # G-8209: F_f,Rd scales with t_f² at fixed geometry
    g = dict(
        wheel_load="20 kN",
        flange_type="parallel",
        flange_width="200 mm",
        web_thickness="10 mm",
        edge_distance="20 mm",
        yield_strength="275 MPa",
        root_radius="15 mm",
    )
    a = _run("G-8209", flange_thickness="10 mm", **g)
    b = _run("G-8209", flange_thickness="20 mm", **g)
    assert abs(b["flange_resistance"] / a["flange_resistance"] - 4.0) < 1e-9
    # G-8305: doubling the stress range above the fatigue limit cuts the endurance by 2³
    base = dict(detail="one_sided_preloaded_bolts", min_force="0 kN", gross_area="1000 mm**2", cycles=1e5)
    a = _run("G-8305", max_force="100 kN", **base)
    b = _run("G-8305", max_force="200 kN", **base)
    assert abs(a["endurance"] / b["endurance"] - 8.0) < 1e-9


def test_batch89_joint_stiffness_class_column_base_stiffness_composite_shear():
    joint = dict(joint_type="beam_to_column", beam_inertia="231.3e6 mm**4", beam_span="6 m")
    braced = _run("G-6501", frame="braced", initial_stiffness="30000 kN*m", **joint)
    assert braced["rigid_limit"] == pytest.approx(8 * 210000 * 231.3e6 / 6000 / 1e6)
    assert braced["stiffness_class"] == 2
    unbraced = _run("G-6501", frame="unbraced", beam_column_ratio=0.2, initial_stiffness="30000 kN*m", **joint)
    assert unbraced["rigid_limit"] == pytest.approx(25 / 8 * braced["rigid_limit"])
    base = dict(
        concrete_modulus="33000 MPa",
        compression_width="60 mm",
        compression_length="300 mm",
        tension_length="150 mm",
        plate_thickness="30 mm",
        bolt_distance="40 mm",
        anchor_area="490 mm**2",
        anchor_diameter="24 mm",
        grout_thickness="30 mm",
        washer_thickness="4 mm",
        nut_height="19 mm",
        tension_lever_arm="200 mm",
        compression_lever_arm="140 mm",
    )
    bending = _run("G-6308", axial_force="0 kN", moment="50 kN*m", **base)
    compressed = _run("G-6308", axial_force="-500 kN", moment="100 kN*m", **base)
    tensioned = _run("G-6308", axial_force="200 kN", moment="100 kN*m", **base)
    # compression stiffens the base and tension softens it, relative to pure bending
    assert compressed["initial_stiffness"] > bending["initial_stiffness"] > tensioned["initial_stiffness"]
    reduced = _run("G-6308", axial_force="0 kN", moment="150 kN*m", moment_resistance="180 kN*m", **base)
    assert reduced["rotational_stiffness"] == pytest.approx(reduced["initial_stiffness"] / 1.25**2.7)
    shear = _run(
        "G-7519",
        member_type="encased",
        design_basis="LRFD",
        steel_shear="500 kN",
        steel_web_case="other",
        reinforced_concrete_shear="400 kN",
        reinforcement_shear="150 kN",
    )
    assert shear["available_shear"] == pytest.approx(max(450, 300, 0.75 * 650))


def test_batch90_composite_creep_slab_shear_load_width():
    beam = dict(
        concrete_modulus="33000 MPa",
        steel_area="5381 mm**2",
        steel_inertia="83.56e6 mm**4",
        steel_depth="300 mm",
        effective_width="2000 mm",
        slab_thickness="80 mm",
        rib_height="50 mm",
    )
    long_term = _run("G-7509", method="general", creep_coefficient=2.5, **beam)
    assert long_term["permanent_ratio"] == pytest.approx(210000 / 33000 * (1 + 1.1 * 2.5))
    # more creep means a softer section, but never softer than the steel alone
    assert 83.56e6 < long_term["permanent_inertia"] < long_term["shrinkage_inertia"] < long_term["short_term_inertia"]
    mk = dict(
        method="m_k",
        width="1000 mm",
        effective_depth="120 mm",
        sheet_area="1500 mm**2",
        m_factor="180 MPa",
        k_factor="0.1 MPa",
    )
    simple = _run("G-7515", span="3 m", **mk)
    internal = _run("G-7515", span="3 m", span_type="continuous_internal", **mk)
    assert internal["shear_resistance"] > simple["shear_resistance"]
    width = _run(
        "G-7516",
        load_width="100 mm",
        concrete_depth="70 mm",
        rib_height="60 mm",
        span="3 m",
        load_distance="1500 mm",
        span_type="simple_or_exterior",
    )
    assert width["bending_width"] == pytest.approx(240 + 2 * 1500 * 0.5)


def test_batch91_double_angle_compression_and_composite_slab_bending():
    pair = dict(
        back_leg="100 mm",
        outstanding_leg="100 mm",
        thickness="10 mm",
        yield_strength="345 MPa",
        length_x="3000 mm",
        length_y="3000 mm",
        design_basis="LRFD",
    )
    close = _run("G-2106", connector_spacing="500 mm", **pair)
    far = _run("G-2106", connector_spacing="2000 mm", **pair)
    # widely spaced connectors raise the modified slenderness about the axis of symmetry
    assert far["slenderness_y"] > close["slenderness_y"]
    assert far["flexural_torsional_stress"] < close["flexural_torsional_stress"]
    asd = _run("G-2106", connector_spacing="500 mm", **{**pair, "design_basis": "ASD"})
    assert asd["available_strength"] == pytest.approx(close["nominal_strength"] / 1.67)
    slab = dict(
        width="1000 mm",
        overall_depth="150 mm",
        concrete_depth="90 mm",
        sheet_yield="350 MPa",
        concrete_strength="20 MPa",
        sheet_centroid="30 mm",
        sheet_neutral_axis="30 mm",
        sheet_moment="8 kN*m",
    )
    light = _run("G-7514", effective_area="1500 mm**2", **slab)
    heavy = _run("G-7514", effective_area="6000 mm**2", **slab)
    assert light["neutral_axis_in_sheeting"] == 0 and heavy["neutral_axis_in_sheeting"] == 1
    assert heavy["sagging_resistance"] > light["sagging_resistance"]


def test_batch92_gb_cold_formed_effective_width_beam_and_cold_work():
    plate = dict(
        thickness="1 mm", element_type="stiffened", max_stress="205 MPa", min_stress="205 MPa", control_stress="205 MPa"
    )
    alone = _run("G-7201", width="180 mm", **plate)
    restrained = _run("G-7201", width="180 mm", adjacent_type="stiffened", adjacent_width="76 mm", **plate)
    # a narrow adjacent wall restrains the wide one, so more of it is effective
    assert restrained["effective_width"] > alone["effective_width"]
    assert _run("G-7201", width="30 mm", **plate)["effective_width"] == pytest.approx(30)
    beam = dict(
        area="1000 mm**2",
        depth="160 mm",
        inertia_y="0.6e6 mm**4",
        warping_constant="3.0e9 mm**6",
        torsion_constant="2000 mm**4",
        modulus_x="3.5e4 mm**3",
        yield_strength="235 MPa",
        design_strength="205 MPa",
        span="6 m",
        load_case="uniform_load",
        moment="4 kN*m",
        effective_modulus="3.3e4 mm**3",
    )
    free = _run("G-7202", lateral_bracing="none", **beam)
    braced = _run("G-7202", lateral_bracing="midspan", **beam)
    assert braced["stability_factor"] > free["stability_factor"]
    top = _run("G-7202", lateral_bracing="none", load_offset="-80 mm", **beam)
    bottom = _run("G-7202", lateral_bracing="none", load_offset="80 mm", **beam)
    assert top["stability_factor"] < free["stability_factor"] < bottom["stability_factor"]
    cold = dict(design_strength="205 MPa", thickness="2.5 mm", steel_grade="Q235", corners=4, area="1000 mm**2")
    welded_tube = _run("G-7205", forming="round_to_square_tube", **cold)
    open_section = _run("G-7205", forming="other", **cold)
    assert welded_tube["enhanced_strength"] - 205 == pytest.approx(1.7 * (open_section["enhanced_strength"] - 205))


def test_batch93_gb_purlin_wall_girt_and_temperature_blocks():
    sec = dict(
        area="1000 mm**2",
        depth="160 mm",
        inertia_y="0.6e6 mm**4",
        warping_constant="3.0e9 mm**6",
        torsion_constant="2000 mm**4",
        modulus_x="3.5e4 mm**3",
        modulus_y="9000 mm**3",
        yield_strength="235 MPa",
        design_strength="205 MPa",
    )
    purlin = dict(sec, span="6 m", moment_x="4 kN*m")
    free = _run("G-7302", check="wind_suction", lateral_bracing="none", **purlin)
    rods = _run("G-7302", check="wind_suction", lateral_bracing="midspan", **purlin)
    # sag rods shorten the buckling length, so the stability stress falls
    assert rods["stability_stress"] < free["stability_stress"]
    assert "stability_stress" not in _run("G-7302", check="restrained", lateral_bracing="midspan", **purlin)
    girt = dict(
        sec,
        span="6 m",
        moment_x="4 kN*m",
        moment_y="0.4 kN*m",
        shear_x="1.5 kN",
        shear_y="3 kN",
        thickness="2 mm",
        flange_height="50 mm",
        web_height="150 mm",
        design_shear_strength="120 MPa",
        stability_ensured="no",
    )
    pressure = _run("G-7306", **girt)
    suction = _run("G-7306", load_offset="80 mm", **girt)
    # pressure on the compression flange is the less favourable case
    assert pressure["stability_factor"] < suction["stability_factor"]
    assert _run("G-8009", structure="metal_sheet_clad", direction="transverse", block_length="100 m")[
        "limit_length"
    ] == pytest.approx(150)


def test_batch94_aisc_ponding_and_en_sheeting_fasteners():
    roof = dict(
        secondary_length="12 m", secondary_spacing="2.5 m", secondary_inertia="1.0e8 mm**4", primary_length="12 m"
    )
    soft = _run("G-1009", primary_inertia="8.0e8 mm**4", **roof)
    stiff = _run("G-1009", primary_inertia="1.6e9 mm**4", **roof)
    # a stiffer girder lowers C_p and both ponding ratios
    assert stiff["primary_flexibility"] == pytest.approx(soft["primary_flexibility"] / 2)
    assert stiff["secondary_ponding_ratio"] < soft["secondary_ponding_ratio"]
    sheet = dict(diameter="5.5 mm", thickness="0.7 mm", ultimate_strength="360 MPa")
    equal = _run("G-7310", fastener="self_tapping_screw", thickness_thicker="0.7 mm", **sheet)
    thick = _run("G-7310", fastener="self_tapping_screw", thickness_thicker="3 mm", **sheet)
    # below 1 mm the screw keeps alpha = 3.2 sqrt(t/d) however thick the support
    assert thick["alpha"] == pytest.approx(equal["alpha"])
    pull = dict(fastener="self_tapping_screw", washer_diameter="16 mm", support_thickness="2 mm")
    pull.update(support_ultimate_strength="360 MPa", thread_pitch="1.8 mm", **sheet)
    static = _run("G-7311", load_type="static", **pull)
    wind = _run("G-7311", load_type="wind", **pull)
    assert wind["pull_through_resistance"] == pytest.approx(static["pull_through_resistance"] / 2)


def test_batch95_en_cable_resistance_modulus_and_vibration():
    rope = _run(
        "G-9501",
        component="group_b_rope",
        bending_measures="no",
        diameter="60 mm",
        breaking_force_factor="0.6",
        rope_grade="1570 MPa",
        rope_construction="locked_2_z_layers",
    )
    assert rope["breaking_strength"] == pytest.approx(0.6 * 60**2 * 1570 / 1000)
    assert rope["tension_resistance"] == pytest.approx(rope["breaking_strength"] / 1.5)
    swaged = _run(
        "G-9501",
        component="group_b_rope",
        bending_measures="yes",
        diameter="60 mm",
        breaking_force_factor="0.6",
        rope_grade="1570 MPa",
        termination="swaged_socket",
    )
    assert swaged["tension_resistance"] == pytest.approx(rope["breaking_strength"] * 0.9 / 1.35)
    tight = _run("G-9503", elastic_modulus="165000 MPa", span="200 m", stress="600 MPa")
    slack = _run("G-9503", elastic_modulus="165000 MPa", span="200 m", stress="200 MPa")
    assert slack["tangent_modulus"] < tight["tangent_modulus"] < 165000
    short = _run("G-9505", cable_length="60 m", cable_frequency="2 Hz")
    long = _run("G-9505", cable_length="160 m", tension="3000 kN", mass_per_length="60 kg/m")
    assert short["length_class"] == 1 and long["length_class"] == 3
    assert long["cable_frequency"] == pytest.approx((3e6 / 60) ** 0.5 / 320)


def test_batch96_en_partial_factors_sheeting_spans_and_deflection_definitions():
    assert _run("G-1110", resistance="tension_fracture")["partial_factor"] == pytest.approx(1.25)
    assert _run("G-1110", resistance="stainless_member_buckling")["partial_factor"] == pytest.approx(1.10)
    two = _run("G-7308", span="1 m", number_of_spans="2", load="1 kN/m**2", second_moment="1e6 mm**4/m")
    assert two["support_moment"] == pytest.approx(0.125)
    assert two["internal_reaction"] == pytest.approx(1.25)
    three = _run("G-7308", span="1 m", number_of_spans="3", load="1 kN/m**2", second_moment="1e6 mm**4/m")
    assert three["support_moment"] == pytest.approx(0.1)
    assert three["end_reaction"] == pytest.approx(0.4)
    d = _run("G-8003", span="8 m", initial_deflection="20 mm", variable_deflection="18 mm", precamber="10 mm")
    assert d["remaining_deflection"] == pytest.approx(28.0)


def test_batch97_energy_critical_moment_semi_continuous_purlins_and_grating():
    sec = dict(length="6000 mm", inertia_z="6.04e6 mm**4", torsion_constant="1.57e5 mm**4",
               warping_constant="1.25e11 mm**6")  # fmt: skip
    uniform = _run("G-3309", **sec, end_moment_left="50 kN*m", end_moment_right="50 kN*m")
    assert uniform["equivalent_c1"] == pytest.approx(1.0, rel=1e-6)
    top = _run("G-3309", **sec, uniform_load="10 kN/m", uniform_load_height="150 mm")
    centre = _run("G-3309", **sec, uniform_load="10 kN/m")
    assert top["critical_moment"] < centre["critical_moment"]
    rigid = _run("G-7304", span="6 m", number_of_spans="2", load="2 kN/m", second_moment="4e6 mm**4")
    soft = _run("G-7304", span="6 m", number_of_spans="2", load="2 kN/m", second_moment="4e6 mm**4",
                rotational_stiffness="500 kN*m")  # fmt: skip
    assert rigid["support_moment"] == pytest.approx(9.0)
    assert soft["support_moment"] < rigid["support_moment"] and soft["span_moment"] > rigid["span_moment"]
    grating = _run("G-9201", span="1000 mm", bar_depth="40 mm", bar_thickness="5 mm", bar_pitch="30 mm",
                   point_load="1 kN", design_strength="215 MPa")  # fmt: skip
    assert grating["bar_moment"] == pytest.approx(0.25)


def test_batch98_tension_field_comparison_and_floor_plate():
    web = dict(web_depth="1500 mm", web_thickness="10 mm", stiffener_spacing="1500 mm", yield_strength="355 MPa")
    soft = _run("G-5107", **web)
    rigid = _run("G-5107", **web, end_post="rigid")
    assert soft["hoeglund_ratio"] == pytest.approx(0.83 / soft["en_slenderness"])
    assert rigid["hoeglund_ratio"] > soft["hoeglund_ratio"]
    assert soft["elastic_ratio"] < min(soft["basler_ratio"], soft["hoeglund_ratio"], soft["gb_ratio"])
    square = _run("G-9202", short_span="1000 mm", long_span="1000 mm", thickness="8 mm", load="5 kN/m**2",
                  support="four_edges", design_strength="215 MPa")  # fmt: skip
    assert square["deflection_coefficient"] == pytest.approx(0.00406, rel=5e-3)
    assert square["moment_short"] == pytest.approx(square["moment_long"])
    strip = _run("G-9202", short_span="1000 mm", long_span="3000 mm", thickness="8 mm", load="5 kN/m**2",
                 support="two_edges", design_strength="215 MPa")  # fmt: skip
    assert strip["moment_short"] == pytest.approx(0.625)


def test_batch99_flange_forces_uniform_force_method_and_floor_frequency():
    flange = _run("G-6101", moment="300 kN*m", axial_force="100 kN", beam_depth="450 mm", flange_thickness="15 mm")
    assert flange["tension_flange_force"] - flange["compression_flange_force"] == pytest.approx(100.0)
    ufm = _run("G-6201", brace_force="500 kN", brace_angle="45 deg", beam_depth="400 mm", column_depth="300 mm",
               beta="200 mm")  # fmt: skip
    assert ufm["ideal_alpha"] == pytest.approx(250.0)
    assert ufm["column_horizontal"] + ufm["beam_horizontal"] == pytest.approx(500 * math.sqrt(0.5))
    assert ufm["column_vertical"] + ufm["beam_vertical"] == pytest.approx(500 * math.sqrt(0.5))
    beam = _run("G-8101", beam_span="9000 mm", beam_load="6 kN/m", beam_inertia="3.0e8 mm**4")
    both = _run("G-8101", beam_span="9000 mm", beam_load="6 kN/m", beam_inertia="3.0e8 mm**4",
                girder_span="9000 mm", girder_load="6 kN/m", girder_inertia="3.0e8 mm**4")  # fmt: skip
    assert both["system_frequency"] == pytest.approx(beam["beam_frequency"] / math.sqrt(2))


def test_batch100_beam_splice_and_vortex_shedding():
    sec = dict(beam_depth="500 mm", flange_width="200 mm", flange_thickness="16 mm", web_thickness="10 mm")
    splice = _run("G-6302", **sec, moment="200 kN*m", shear="150 kN", bolt_group_eccentricity="60 mm")
    assert splice["flange_moment"] + splice["web_moment"] == pytest.approx(200.0)
    assert splice["web_design_moment"] == pytest.approx(splice["web_moment"] + 9.0)
    stack = dict(diameter="1 m", height="30 m", natural_frequency="1.2 Hz", equivalent_mass="300 kg/m",
                 mean_wind_velocity="25 m/s")  # fmt: skip
    damped = _run("G-9403", **stack, log_decrement="0.04")
    light = _run("G-9403", **stack, log_decrement="0.012")
    assert damped["critical_velocity"] == pytest.approx(1.2 / 0.18)
    assert light["amplitude"] > damped["amplitude"] * 3


def test_batch101_diaphragm_and_sign_post():
    dia = _run("G-9107", lateral_load="10 kN/m", span="40 m", depth="20 m", wall_length="8 m")
    assert dia["chord_force"] == pytest.approx(100.0)
    assert dia["collector_force"] == pytest.approx(120.0)
    sign = dict(wind_pressure="1.0 kN/m**2", sign_width="3 m", sign_height="2 m", sign_centre_height="5 m",
                post_diameter="273 mm", post_thickness="8 mm", design_strength="215 MPa")  # fmt: skip
    offset = _run("G-9407", **sign, eccentricity="1.5 m")
    centred = _run("G-9407", **sign, eccentricity="0 m")
    assert offset["equivalent_stress"] > centred["equivalent_stress"]
    assert offset["base_moment"] == pytest.approx(30.0)


def test_batch102_gb_crane_loads():
    soft = _run("G-8201", max_wheel_load="200 kN", crane_class="5", hook="soft")
    hard = _run("G-8201", max_wheel_load="200 kN", crane_class="5", hook="hard")
    assert soft["girder_wheel_load"] == pytest.approx(210.0)
    assert hard["girder_wheel_load"] == pytest.approx(220.0)
    lateral = _run("G-8202", rated_capacity="20", trolley_weight="7.5", hook="soft")
    assert lateral["transverse_total"] == pytest.approx(0.10 * 27.5 * 9.81)


def test_batch103_osha_access():
    base = dict(post_spacing="1.8 m", post_section_modulus="12000 mm**3", rail_section_modulus="8000 mm**3",
                design_strength="235 MPa", midrail_height="21 in")  # fmt: skip
    short = _run("G-9203", top_rail_height="40 in", **base)
    tall = _run("G-9203", top_rail_height="44 in", **base)
    assert tall["post_moment"] / short["post_moment"] == pytest.approx(44 / 40)
    assert short["post_moment"] == pytest.approx(200 * 4.4482216152605 * 40 * 25.4e-6)
    steep = _run("G-9204", stair_type="standard", riser_height="9 in", tread_depth="10 in", width="30 in")
    assert steep["angle"] == pytest.approx(math.degrees(math.atan(0.9)))
    old = _run("G-9205", ladder_height="100 m", rung_spacing="12 in", clear_width="18 in",
               installed="before_2018_11_19")  # fmt: skip
    assert old["rest_platforms"] == 2


def test_batch104_ibc_deflection_and_platform_load():
    simple = _run("G-8004", member_type="floor", span="6 m", live_deflection="10 mm")
    cant = _run("G-8004", member_type="floor", span="3 m", cantilever="yes", live_deflection="10 mm")
    assert simple["live_limit"] == pytest.approx(cant["live_limit"]) == pytest.approx(6000 / 360)
    plat = _run("G-9207", area_use="working_platform", area="12 m**2", equipment_area="2 m**2")
    assert plat["total_live_load"] == pytest.approx(20.0)


def test_batch105_transport_and_ibc_guard():
    base = dict(top_rail_height="42 in", post_spacing="3 m", post_section_modulus="12000 mm**3",
                rail_section_modulus="8000 mm**3", design_strength="235 MPa", midrail_height="21 in")  # fmt: skip
    osha = _run("G-9203", **base)
    ibc = _run("G-9203", code="ibc", **base)
    assert ibc["post_moment"] > osha["post_moment"]
    assert ibc["rail_moment"] == pytest.approx(50 * 4.4482216152605 / 304.8 * 3000**2 / 8e6)
    eu = _run("G-9608", region="eu", piece_height="3 m", piece_width="2.5 m", deck_height="1 m")
    assert eu["height_margin"] == pytest.approx(0.0)


def test_batch106_tower_angle_and_tube_flange():
    angle = dict(radius_parallel_leg="30.8 mm", radius_minimum="19.8 mm", yield_strength="235 MPa", length="2000 mm")
    staggered = _run("G-9009", case="chord_staggered", **angle)
    aligned = _run("G-9009", case="chord_aligned", **angle)
    assert staggered["slenderness"] == pytest.approx(1.2 * 2000 / 30.8)
    assert aligned["slenderness"] > staggered["slenderness"]
    assert aligned["stability_factor"] < staggered["stability_factor"]
    flange = dict(moment="200 kN*m", bolt_count=16, bolt_circle_diameter="700 mm", fixed_edge_length="120 mm",
                  inner_width="130 mm", outer_width="170 mm", design_strength="215 MPa")  # fmt: skip
    ribbed = _run("G-6316", flange_type="ribbed", **flange)
    plain = _run("G-6316", flange_type="unribbed", **flange)
    assert ribbed["bolt_tension"] == pytest.approx(200e3 * 350 / 980000)
    assert plain["required_thickness"] > ribbed["required_thickness"]


def test_batch107_hong_kong_member_strengths():
    col = dict(check="compression", design_strength="275 MPa", effective_length="2500 mm", radius_of_gyration="50 mm")
    b = _run("G-4609", **col)
    c = _run("G-4609", buckling_curve="c", **col)
    assert b["compressive_strength"] == pytest.approx(237.0, abs=0.6)
    assert c["compressive_strength"] < b["compressive_strength"]
    beam = dict(check="lateral_torsional", design_strength="275 MPa", effective_length="4000 mm",
                radius_of_gyration="50 mm", torsional_index=1e9, buckling_parameter=1)  # fmt: skip
    assert _run("G-4609", fabrication="welded", **beam)["bending_strength"] < _run("G-4609", **beam)["bending_strength"]


def test_batch108_hong_kong_effective_lengths():
    tip = _run("G-3303", length="3 m", support="continuous_lateral_torsional", tip="free")
    tip_m = _run("G-3303", length="3 m", support="continuous_lateral_torsional", tip="free", tip_moment="dominant")
    assert tip["effective_length"] == pytest.approx(3.0)
    assert tip_m["effective_length"] == pytest.approx(3.9)
    beam = _run("G-3305", segment_length="6 m", end_condition="unrestrained", depth="500 mm")
    assert beam["effective_length"] == pytest.approx(8.2)


def test_batch109_hong_kong_combined_check():
    base = dict(check="combined", design_strength="275 MPa", axial_force="800 kN", area="11400 mm**2",
                modulus_x="1.2e6 mm**3", modulus_y="0.4e6 mm**3", moment_x="120 kN*m", moment_y="10 kN*m",
                resistance_sway="1500 kN", resistance_nonsway="1800 kN", resistance_y="1500 kN",
                buckling_moment_resistance="300 kN*m")  # fmt: skip
    braced = _run("G-4609", **base)
    assert "sway_ratio" not in braced
    assert braced["lateral_torsional_ratio"] == pytest.approx(800 / 1500 + 120 / 300 + 10 / 110)
    sway = _run("G-4609", frame="sway", beta_x=0, **base)
    assert sway["moment_factor_x"] == pytest.approx(0.6)


def test_batch110_code_comparisons():
    beam = _run(
        "G-1410",
        action="bending",
        fabrication="welded",
        depth="1200 mm",
        flange_width="300 mm",
        flange_thickness="12 mm",
        web_thickness="8 mm",
        fillet="6 mm",
        yield_strength="355 MPa",
    )
    assert (beam["aisc_class"], beam["en_class"], beam["gb_grade"]) == (3.0, 4.0, 5.0)
    col = _run(
        "G-4610",
        gross_area="5381 mm**2",
        radius_of_gyration="33.5 mm",
        effective_length="500 mm",
        yield_strength="355 MPa",
        design_strength="305 MPa",
        en_curve="b",
        gb_class="b",
    )
    assert col["en_reduction"] == pytest.approx(1.0)
    assert col["en_resistance"] == pytest.approx(5381 * 355 / 1000)


def test_batch111_column_base_shear():
    r = _run(
        "G-6306",
        shear_force="150 kN",
        compression_force="200 kN",
        bolt_count=4,
        stress_area="353 mm**2",
        bolt_class="8.8",
    )
    assert r["gb_shear_key_force"] == pytest.approx(70.0)
    assert r["en_shear_resistance"] == pytest.approx(40 + 4 * 0.248 * 800 * 353 / 1250)


def test_batch112_hong_kong_anchor_shear():
    r = _run(
        "G-6306",
        shear_force="100 kN",
        compression_force="300 kN",
        bolt_count=4,
        stress_area="353 mm**2",
        bolt_class="5.6",
    )
    assert r["hk_bolt_shear_strength"] == pytest.approx(200.0)
    assert r["hk_shear_capacity"] == pytest.approx(282.4)


def test_batch113_footbridge_comfort():
    r = _run("G-8111", vertical_frequency="2.2 Hz", vertical_acceleration="0.9 m/s**2")
    assert r["vertical_check_needed"] == 1.0
    assert r["vertical_ratio"] == pytest.approx(0.9 / 0.7)


def test_batch114_gb_seismic_joint_and_link():
    from calcbasis_mechanical.steel.g8506_gb_eccentric_brace_link import stiffener_spacing

    r = _run(
        "G-8502",
        seismic_grade="grade_2",
        column_yield="345 MPa",
        lower_column_modulus="5.0e6 mm**3",
        lower_axial="2000 kN",
        lower_area="20000 mm**2",
        beam_modulus="6.0e6 mm**3",
        beam_yield="345 MPa",
    )
    assert r["ratio"] == pytest.approx(1225.0 / 2277.0)
    r = _run(
        "G-6008",
        seismic_grade="grade_3",
        column_type="box",
        beam_depth="480 mm",
        column_depth="400 mm",
        thickness="16 mm",
        yield_strength="345 MPa",
        plastic_moment_1="700 kN*m",
    )
    assert r["minimum_thickness"] == pytest.approx(880 / 90)
    assert stiffener_spacing(2.1, 10.0, 500.0) == pytest.approx(200.0 + 0.5 * 220.0)
    assert stiffener_spacing(5.1, 10.0, 500.0) is None


def test_batch115_seismic_braces():
    r = _run("G-8505", layout="v", slenderness=60, section_class="b", area="2000 mm**2", yield_strength="235 MPa")
    assert r["unbalanced_vertical"] > 0.0
    r = _run("G-8507", core_steel="Q195", core_area="1000 mm**2", yield_strength="195 MPa")
    assert r["yield_capacity"] == pytest.approx(1.15 * 195.0)
    assert r["ultimate_capacity"] == pytest.approx(1.5 * 1.15 * 195.0)
    r = _run("G-8511", member_case="composite_column_low_axial")
    assert r["adjustment_factor"] == 0.75


def test_batch116_jgj99_splice_and_comfort():
    from calcbasis_mechanical.steel.g6303_jgj_beam_splice import reduced_plastic_moment
    from calcbasis_mechanical.steel.g8110_jgj_floor_vibration_limits import acceleration_limit

    assert reduced_plastic_moment(100.0, 0.2) == pytest.approx(1.15 * 0.8 * 100.0)
    assert acceleration_limit(3.0, "mall_corridor") == pytest.approx(0.185)
    r = _run("G-8010", occupancy="residential", height="160 m", along_wind_acceleration="0.1 m/s**2")
    assert r["along_ratio"] == pytest.approx(0.5)


def test_batch117_plate_shear_wall():
    base = dict(
        width="2000 mm",
        height="2000 mm",
        thickness="16 mm",
        yield_strength="345 MPa",
        design_strength="305 MPa",
        shear_strength="175 MPa",
    )
    r = _run("G-8513", shear_stress="50 MPa", **base)
    assert r["shear_buckling_coefficient"] == pytest.approx(11.5)
    assert "beam_compression" not in r
    r = _run("G-8513", shear_stress="50 MPa", post_buckling="yes", **base)
    assert r["post_buckling_factor"] > r["shear_stability_factor"]
    assert r["beam_compression"] > 0.0
    r = _run(
        "G-8513",
        shear_stress="50 MPa",
        stiffeners="vertical",
        stiffener_count=1,
        stiffener_inertia="1e8 mm**4",
        stiffener_torsion="1e5 mm**4",
        **base,
    )
    assert r["panel_spacing"] == pytest.approx(1000.0)
    assert r["elastic_shear_buckling_stress"] > 137.0


def test_batch118_performance_coefficients():
    from calcbasis_mechanical.steel.g8510_gb_performance_coefficient import DUCTILITY, MINIMUM

    assert [MINIMUM[k] for k in range(1, 8)] == [1.10, 0.9, 0.70, 0.55, 0.45, 0.35, 0.28]
    assert DUCTILITY["C"][7] == 1 and 1 not in DUCTILITY["B"]
    r = _run("G-8510", performance_level=4, system="frame", plastic_zone_steel="Q345", elastic_zone_steel="Q235")
    assert r["overstrength_factor"] == pytest.approx(1.05)


def test_batch119_capacity_design_forces():
    from calcbasis_mechanical.steel.g8509_gb_capacity_design_forces import residual_factor

    assert residual_factor(0.0) == pytest.approx(0.65 + 0.35 * math.tanh(4.0))
    r = _run(
        "G-8509",
        member="frame_beam",
        yield_strength="235 MPa",
        modulus_end_a="1e6 mm**3",
        modulus_end_b="1e6 mm**3",
        clear_length="4700 mm",
    )
    assert r["hinge_shear"] == pytest.approx(100.0)


def test_batch120_gb50017_chapter17_joint_checks():
    r = _run(
        "G-8502",
        code="gb50017",
        column_class="S3",
        column_steel="Q345",
        beam_steel="Q235",
        column_yield="345 MPa",
        lower_column_modulus="1e6 mm**3",
        lower_axial="0 kN",
        lower_area="10000 mm**2",
        beam_modulus="1e6 mm**3",
        beam_yield="235 MPa",
    )
    assert r["strong_column_factor"] == pytest.approx(1.1 * 1.2)
    p = _run(
        "G-6008",
        code="gb50017",
        ductility_class="I",
        joint_position="edge",
        column_type="h_section",
        beam_depth="500 mm",
        column_depth="400 mm",
        thickness="10 mm",
        yield_strength="345 MPa",
        plastic_moment_1="100 kN*m",
    )
    assert p["yield_stress"] == pytest.approx(0.95 * 100e6 / 2e6)
    k = _run(
        "G-8506",
        code="gb50017",
        depth="400 mm",
        flange_thickness="20 mm",
        web_thickness="10 mm",
        area="10000 mm**2",
        plastic_modulus="1e6 mm**3",
        length="2000 mm",
        yield_strength="235 MPa",
        shear_force="100 kN",
    )
    assert k["link_shear_capacity"] == pytest.approx(235.0)


def test_batch121_plain_material_fatigue():
    from calcbasis_mechanical.steel.g8301_plain_material_fatigue import aisc_strength, en_category, en_strength

    assert en_category("en_gas_cut_drag_lines", True) == 112.0
    assert en_category("en_rolled_product_shear", True) == 100.0
    assert en_strength(160.0, "direct", 2.0e6, False) == pytest.approx(160.0)
    assert en_strength(160.0, "direct", 1.0e9, True) == pytest.approx(0.549 * 0.737 * 160.0, rel=2e-3)
    assert aisc_strength(25.0, 165.0, 1.0e9) == 165.0
    r = _run("G-8301", detail="aisc_open_hole", max_stress="60 MPa", min_stress="-20 MPa", cycles=1e6)
    assert r["stress_range"] == pytest.approx(80.0)


def test_batch122_connection_factor():
    from calcbasis_mechanical.steel.g8509_gb_capacity_design_forces import connection_factor

    assert connection_factor("Q235", "beam_column", True) == 1.45
    assert connection_factor("Q345GJ", "brace_or_splice", False) == 1.15
    assert connection_factor("Q345", "column_base", True) == 1.2
    r = _run("G-8509", member="brace_connection", yield_strength="235 MPa", brace_area="1000 mm**2")
    assert r["required_axial"] == pytest.approx(1.20 * 235.0)


def test_batch123_two_way_stiffened_wall():
    from calcbasis import run

    base = dict(
        width="3000 mm", height="3000 mm", thickness="10 mm", yield_strength="345 MPa", design_strength="305 MPa",
        shear_strength="175 MPa", shear_stress="50 MPa", stiffeners="both", stiffener_count=2,
        stiffener_torsion="50000 mm**4", horizontal_stiffener_count=2, horizontal_stiffener_torsion="50000 mm**4",
    )  # fmt: skip
    stiff = run(
        "mechanical/G-8513", dict(base, stiffener_inertia="5e6 mm**4", horizontal_stiffener_inertia="5e6 mm**4")
    )
    soft = run("mechanical/G-8513", dict(base, stiffener_inertia="5e5 mm**4", horizontal_stiffener_inertia="5e5 mm**4"))
    t_stiff = stiff["intermediates"]["elastic_shear_buckling_stress"]["value"]
    t_soft = soft["intermediates"]["elastic_shear_buckling_stress"]["value"]
    assert stiff["results"]["rigid_stiffeners"]["value"] == 1.0
    assert soft["results"]["rigid_stiffeners"]["value"] == 0.0
    assert t_soft < t_stiff == stiff["intermediates"]["subpanel_shear_buckling_stress"]["value"]


def test_batch124_rhs_joint_modes():
    from calcbasis import run

    base = dict(
        chord_width="200 mm", chord_height="200 mm", chord_thickness="8 mm", chord_design_strength="305 MPa",
        chord_shear_strength="175 MPa", chord_yield_strength="345 MPa", brace_thickness="8 mm",
        brace_design_strength="305 MPa", brace_yield_strength="345 MPa", brace_force_sense="tension",
        joint="t_y", brace_height="150 mm", brace_angle="90 deg",
    )  # fmt: skip
    low = run("mechanical/G-6405", dict(base, brace_width="170 mm"))["results"]["capacity"]["value"]
    mid = run("mechanical/G-6405", dict(base, brace_width="185 mm"))["results"]["capacity"]["value"]
    high = run("mechanical/G-6405", dict(base, brace_width="200 mm"))["results"]["capacity"]["value"]
    assert low < mid < high


def test_batch125_overlap_rises_with_ratio():
    from calcbasis import run

    base = dict(
        chord_width="200 mm", chord_height="200 mm", chord_thickness="8 mm", chord_design_strength="305 MPa",
        chord_shear_strength="175 MPa", chord_yield_strength="345 MPa", brace_thickness="6 mm",
        brace_design_strength="305 MPa", brace_yield_strength="345 MPa", brace_force_sense="compression",
        joint="k_overlap", brace_width="120 mm", brace_height="120 mm", brace_angle="45 deg",
        other_brace_width="120 mm", other_brace_thickness="6 mm",
    )  # fmt: skip
    caps = [run("mechanical/G-6405", dict(base, overlap_ratio=r))["results"]["capacity"]["value"] for r in (30, 45, 50)]
    assert caps[0] < caps[1] < caps[2]


def test_batch126_face_plate_raises_tension_capacity():
    from calcbasis import run

    base = dict(
        chord_width="200 mm", chord_height="200 mm", chord_thickness="8 mm", chord_design_strength="305 MPa",
        chord_shear_strength="175 MPa", chord_yield_strength="345 MPa", brace_thickness="6 mm",
        brace_design_strength="305 MPa", brace_yield_strength="345 MPa", brace_force_sense="tension",
        joint="t_y", brace_width="100 mm", brace_height="100 mm", brace_angle="90 deg",
    )  # fmt: skip
    plain = run("mechanical/G-6405", base)["results"]["capacity"]["value"]
    plate = dict(reinforcement="face_plate", plate_thickness="12 mm", plate_width="180 mm", plate_strength="295 MPa")
    assert run("mechanical/G-6405", dict(base, **plate))["results"]["capacity"]["value"] > 2.0 * plain


def test_batch127_circular_joint_tension_and_moments():
    from calcbasis import run

    base = dict(
        joint="t_y", chord_diameter="219 mm", chord_thickness="8 mm", chord_design_strength="305 MPa",
        chord_shear_strength="175 MPa", chord_yield_strength="345 MPa", brace_diameter="114 mm",
        brace_thickness="5 mm", brace_angle="90 deg", brace_force_sense="compression",
    )  # fmt: skip
    comp = run("mechanical/G-6404", base)["results"]["capacity"]["value"]
    tens = run("mechanical/G-6404", dict(base, brace_force_sense="tension"))["results"]["capacity"]["value"]
    assert tens == pytest.approx(1.4 * comp)
    res = run("mechanical/G-6404", dict(base, in_plane_moment="5 kN*m"))["results"]
    assert res["moment_interaction"]["value"] == pytest.approx(5.0 / res["in_plane_moment_capacity"]["value"])


def test_batch128_dy_joint_equals_x_joint():
    from calcbasis import run

    base = dict(
        chord_diameter="219 mm", chord_thickness="8 mm", chord_design_strength="305 MPa",
        chord_shear_strength="175 MPa", chord_yield_strength="345 MPa", brace_diameter="114 mm",
        brace_thickness="5 mm", brace_angle="45 deg", brace_force_sense="compression",
    )  # fmt: skip
    x = run("mechanical/G-6404", dict(base, joint="x"))["results"]["capacity"]["value"]
    dy = run("mechanical/G-6404", dict(base, joint="dy"))["results"]["capacity"]["value"]
    assert dy == pytest.approx(x)


def test_batch129_spatial_kk_is_point_nine_of_planar_k():
    from calcbasis import run

    base = dict(
        chord_diameter="219 mm", chord_thickness="8 mm", chord_design_strength="305 MPa",
        chord_shear_strength="175 MPa", chord_yield_strength="345 MPa", brace_diameter="114 mm",
        brace_thickness="5 mm", brace_angle="45 deg", brace_force_sense="compression",
        other_brace_angle="45 deg", gap="30 mm",
    )  # fmt: skip
    k = run("mechanical/G-6404", dict(base, joint="k_gap"))["results"]["capacity"]["value"]
    kk = run("mechanical/G-6404", dict(base, joint="kk"))["results"]["capacity"]["value"]
    assert kk == pytest.approx(0.9 * k)


def test_batch130_rectangular_x_moments_scale_with_axial():
    from calcbasis import run

    base = dict(
        joint="x_rect", chord_diameter="219 mm", chord_thickness="8 mm", chord_design_strength="305 MPa",
        chord_shear_strength="175 MPa", chord_yield_strength="345 MPa", brace_diameter="100 mm",
        brace_height="150 mm", brace_thickness="5 mm", brace_angle="90 deg", brace_force_sense="compression",
    )  # fmt: skip
    res = run("mechanical/G-6404", base)["results"]
    assert res["in_plane_moment_capacity"]["value"] == pytest.approx(0.15 * res["capacity"]["value"])


def test_batch131_kt_checks_scale_with_forces():
    from calcbasis import run

    base = dict(
        joint="kt_gap", chord_width="200 mm", chord_height="200 mm", chord_thickness="8 mm",
        chord_design_strength="305 MPa", chord_shear_strength="175 MPa", chord_yield_strength="345 MPa",
        brace_width="120 mm", brace_height="120 mm", brace_thickness="6 mm", brace_design_strength="305 MPa",
        brace_yield_strength="345 MPa", brace_angle="45 deg", brace_force_sense="compression", gap="50 mm",
        other_brace_thickness="6 mm", brace_force="100 kN", other_brace_force="100 kN", vertical_brace_force="20 kN",
    )  # fmt: skip
    one = run("mechanical/G-6405", base)["results"]
    two = run("mechanical/G-6405", dict(base, other_brace_force="200 kN", vertical_brace_force="40 kN"))["results"]
    assert one["capacity"]["value"] == pytest.approx(two["capacity"]["value"])
    assert two["kt_component_ratio"]["value"] == pytest.approx(2 * one["kt_component_ratio"]["value"])


def test_batch132_fire_strength_scales_with_eta():
    from calcbasis import run

    base = dict(check="axial_strength", steel_temperature="550 degC", design_strength="215 MPa",
                axial_force="300 kN", net_area="5000 mm**2")  # fmt: skip
    res = run("mechanical/G-8413", base)["results"]
    eta = res["strength_factor"]["value"]
    assert res["fire_strength"]["value"] == pytest.approx(eta * 215.0)
    assert res["utilization"]["value"] == pytest.approx(60.0 / (eta * 215.0))
    cold = run("mechanical/G-8413", dict(base, steel_temperature="250 degC"))["results"]
    assert cold["strength_factor"]["value"] == 1.0


def test_batch133_required_resistance_inverts_explicit_temperature():
    from calcbasis import run

    r = run("mechanical/G-8414", dict(mode="required_protection", section_factor="120 1/m", fire_time="90 min",
                                      critical_temperature="600 degC"))["results"]["required_resistance"]["value"]  # fmt: skip
    ts = run("mechanical/G-8414", dict(mode="approximate_temperature", section_factor="120 1/m", fire_time="90 min",
                                       protection="intumescent", thermal_resistance=f"{r} m**2*K/W"))["results"]  # fmt: skip
    assert ts["steel_temperature"]["value"] == pytest.approx(600.0)


@pytest.mark.parametrize("steel", ["structural", "fire_resistant"])
def test_batch134_strength_critical_temperature_matches_load_bearing(steel):
    from calcbasis import run

    base = dict(check="combined_strength", steel_type=steel, design_strength="215 MPa", axial_force="300 kN",
                moment_x="40 kN*m", net_area="6000 mm**2", net_modulus_x="800000 mm**3", plastic_factor_x=1.05)  # fmt: skip
    td = run("mechanical/G-8413", dict(base, method="critical_temperature", steel_temperature="400 degC"))
    t = td["results"]["critical_temperature"]["value"]
    u = run("mechanical/G-8413", dict(base, steel_temperature=f"{t} degC"))["results"]["utilization"]["value"]
    assert u == pytest.approx(1.0, rel=1e-9)


def test_batch135_flexural_torsional_reduces_to_axial_formula():
    from calcbasis import run

    base = dict(check="flexural_torsional", axial_force="60 kN", design_strength="205 MPa", area="798 mm**2",
                slenderness_x=50.0, warping_constant="3.9e9 mm**6", torsion_constant="1663 mm**4",
                member_length="3000 mm", shear_centre_offset="51 mm", radius_x="60.1 mm", radius_y="21.2 mm",
                inertia_y="359600 mm**4", section_integral="2e7 mm**5")  # fmt: skip
    r0 = run("mechanical/G-7203", base)["results"]["flexural_torsional_slenderness"]["value"]
    r1 = run("mechanical/G-7203", dict(base, moment_y="1e-9 kN*m"))["results"]["flexural_torsional_slenderness"][
        "value"
    ]
    assert r1 == pytest.approx(r0, rel=1e-6)
