"""Checks between the aluminium structure calculations that single verification cases cannot make."""

from __future__ import annotations

import calcbasis_mechanical  # noqa: F401
import pytest
from calcbasis import run


def q(value, unit):
    return {"value": value, "unit": unit}


def out(calc_id, **inputs):
    result = run(f"mechanical/{calc_id}", inputs)
    assert result["status"] == "ok", result
    return {name: item["value"] for name, item in {**result["results"], **result["intermediates"]}.items()}


POST = {
    "axial_force": q(100.0, "kN"),
    "hardening": "weak",
    "proof_strength": q(240.0, "MPa"),
    "design_strength": q(200.0, "MPa"),
    "area": q(2000.0, "mm**2"),
    "radius_x": q(50.0, "mm"),
    "radius_y": q(30.0, "mm"),
    "effective_length_x": q(2.0, "m"),
    "effective_length_y": q(1.8, "m"),
}


@pytest.mark.parametrize("hardening", ["weak", "strong"])
def test_the_column_uses_the_factor_of_the_factor_calculation(hardening):
    column = out("A-2102", **{**POST, "hardening": hardening, "welding": "none"})
    factor = out("A-2101", slenderness=60.0, proof_strength=q(240.0, "MPa"), hardening=hardening)
    assert column["total_factor_y"] == pytest.approx(factor["column_factor"])


def test_a_channel_with_its_shear_centre_at_the_centroid_and_stiff_in_torsion_is_a_plain_column():
    plain = out("A-2102", **POST, welding="none")
    channel = out(
        "A-2103",
        **POST,
        shear_centre_distance=q(0.0, "mm"),
        torsion_constant=q(1e8, "mm**4"),
        warping_constant=q(0.0, "mm**6"),
        far_edge=q(40.0, "mm"),
        near_edge=q(40.0, "mm"),
        torsion_length=q(1.8, "m"),
    )
    assert channel["resistance"] == pytest.approx(plain["resistance"], rel=1e-6)


@pytest.mark.parametrize("plate", ["supported", "outstand"])
@pytest.mark.parametrize("hardening", ["weak", "strong"])
def test_the_effective_thickness_starts_to_fall_at_the_width_limit(plate, hardening):
    common = {"plate": plate, "hardening": hardening, "welded": "no", "proof_strength": q(200.0, "MPa")}
    limit = out("A-1501", width=q(100.0, "mm"), thickness=q(5.0, "mm"), **common)["ratio_limit"]
    below = out(
        "A-1601", width=q(5.0 * limit * 0.999, "mm"), thickness=q(5.0, "mm"), section_symmetry="double", **common
    )
    above = out("A-1601", width=q(5.0 * limit * 1.6, "mm"), thickness=q(5.0, "mm"), section_symmetry="double", **common)
    assert below["effective_share"] == pytest.approx(1.0)
    assert above["effective_share"] < 0.95


def test_the_critical_moment_leads_to_a_lower_beam_factor_when_the_load_stands_on_top():
    beam = {
        "load_case": "uniform_load_pinned",
        "length": q(4.0, "m"),
        "side_support": "no",
        "inertia_y": q(1.4e6, "mm**4"),
        "torsion_constant": q(5e4, "mm**4"),
        "warping_constant": q(1.3e10, "mm**6"),
    }
    factors = []
    for height in (-100.0, 0.0, 100.0):
        moment = out("A-3003", load_height=q(height, "mm"), **beam)["critical_moment"]
        factors.append(
            out(
                "A-3002",
                hardening="weak",
                design_strength=q(200.0, "MPa"),
                critical_moment=q(moment, "kN*m"),
                modulus=q(1.9e5, "mm**3"),
                moment=q(5.0, "kN*m"),
            )["beam_factor"]
        )
    assert factors == sorted(factors)
    assert factors[0] < factors[2]


def test_the_softening_factor_leads_to_the_strength_of_the_zone():
    zone = out("A-1201", alloy="6061_6063_T5_T6", proof_strength=q(240.0, "MPa"), tensile_strength=q(265.0, "MPa"))
    design = out(
        "A-1001",
        proof_strength=q(240.0, "MPa"),
        tensile_strength=q(265.0, "MPa"),
        haz_factor=zone["haz_factor"],
    )
    assert design["haz_strength"] == pytest.approx(zone["haz_tensile_strength"] / 1.3)


def test_the_punching_resistance_limits_the_bolt():
    punching = out(
        "A-6002",
        tension=q(1.0, "kN"),
        plate_thickness=q(3.0, "mm"),
        shear_strength=q(115.0, "MPa"),
        across_flats=q(16.0, "mm"),
        across_corners=q(17.77, "mm"),
    )
    assert out(
        "A-6002",
        tension=q(punching["resistance"], "kN"),
        plate_thickness=q(3.0, "mm"),
        shear_strength=q(115.0, "MPa"),
        across_flats=q(16.0, "mm"),
        across_corners=q(17.77, "mm"),
    )["utilization"] == pytest.approx(1.0)


def test_the_needed_leg_of_a_fillet_weld_gives_full_use():
    weld = {
        "transverse_force": q(12.0, "kN"),
        "longitudinal_force": q(20.0, "kN"),
        "weld_count": 2,
        "weld_strength": q(85.0, "MPa"),
    }
    first = out("A-6402", leg=q(6.0, "mm"), length=q(112.0, "mm"), **weld)
    # The weld runs keep their effective length of 100 mm.
    leg = first["needed_leg"]
    again = out("A-6402", leg=q(leg, "mm"), length=q(100.0 + 2 * leg, "mm"), **weld)
    assert again["utilization"] == pytest.approx(1.0)


ALLOY = {"hardening": "strong", "proof_strength": q(200.0, "MPa")}


@pytest.mark.parametrize(("flange", "plate"), [("between_webs", "supported"), ("one_web", "outstand")])
def test_a_flat_panel_flange_follows_the_plate_calculation(flange, plate):
    size = {"width": q(80.0, "mm"), "thickness": q(1.0, "mm")}
    panel = out("A-9001", flange=flange, **size, **ALLOY)
    single = out("A-1601", plate=plate, welded="no", section_symmetry="other", **size, **ALLOY)
    assert panel["effective_thickness"] == pytest.approx(single["effective_thickness"])


def test_the_stiffener_factor_carries_over_to_the_panel_flange():
    size = {"width": q(120.0, "mm"), "thickness": q(1.0, "mm"), "rib_height": q(6.0, "mm")}
    rib = out("A-1603", stiffening="one_rib", proof_strength=ALLOY["proof_strength"], **size)
    panel = out("A-9001", flange="between_webs_one_rib", **size, **ALLOY)
    assert panel["critical_stress"] == pytest.approx(rib["critical_stress"])


def test_two_halves_of_a_soft_zone_give_the_whole_zone():
    section = {
        "area": q(3080.0, "mm**2"),
        "inertia": q(2.1e7, "mm**4"),
        "depth": q(200.0, "mm"),
        "centroid_height": q(100.0, "mm"),
        "haz_factor": 0.5,
    }

    def zone(height, level):
        return {"zone_width": q(6.0, "mm"), "zone_height": q(height, "mm"), "zone_level": q(level, "mm")}

    whole = out("A-1208", zones=[zone(40.0, 30.0)], **section)
    halves = out("A-1208", zones=[zone(20.0, 20.0), zone(20.0, 40.0)], **section)
    assert halves["effective_inertia"] == pytest.approx(whole["effective_inertia"])
    assert halves["centroid_shift"] == pytest.approx(whole["centroid_shift"])


def test_weak_bracing_moves_the_frame_column_from_sway_to_braced():
    column = {
        "frame": "braced",
        "height": q(4.0, "m"),
        "radius_of_gyration": q(60.0, "mm"),
        "sway_factor": 1.6,
        "braced_factor": 0.8,
        "resistance_braced": q(1000.0, "kN"),
        "resistance_sway": q(600.0, "kN"),
        **ALLOY,
    }
    factors = [
        out("A-4402", bracing_stiffness=q(stiffness, "kN"), **column)["column_factor"]
        for stiffness in (0.0, 600.0, 1200.0, 1799.0, 1800.0)
    ]
    assert factors == sorted(factors)
    sway = {name: column[name] for name in ("height", "radius_of_gyration", "sway_factor")}
    assert factors[0] == pytest.approx(out("A-4402", frame="sway_first_order", **sway, **ALLOY)["column_factor"])
    assert factors[-1] == pytest.approx(factors[-2], rel=1e-3)


EN_ALLOY = {"proof_strength": q(250.0, "MPa"), "ultimate_strength": q(290.0, "MPa")}


def test_the_strut_check_uses_the_curve_of_the_reduction_factor():
    curve = out(
        "A-2202",
        length=q(1800.0, "mm"),
        ends="both_ends_pinned",
        radius_of_gyration=q(25.0, "mm"),
        area=q(1200.0, "mm**2"),
        buckling_class="B",
        proof_strength=EN_ALLOY["proof_strength"],
    )
    strut = out(
        "A-2203",
        force=q(10.0, "kN"),
        buckling_length=q(1800.0, "mm"),
        radius_of_gyration=q(25.0, "mm"),
        area=q(1200.0, "mm**2"),
        buckling_class="B",
        proof_strength=EN_ALLOY["proof_strength"],
        local_weld_factor=0.6,
        weld_distance=q(400.0, "mm"),
    )
    assert strut["reduction_factor"] == pytest.approx(curve["reduction_factor"])
    weld = out(
        "A-2205",
        mode="flexural_class_B",
        relative_slenderness=curve["relative_slenderness"],
        weakening="long_weld",
        strength_factor=0.6,
        distance=q(400.0, "mm"),
        buckling_length=q(1800.0, "mm"),
        **EN_ALLOY,
    )
    assert strut["resistance_at_weld"] == pytest.approx(weld["product"] * strut["squash_resistance"])


@pytest.mark.parametrize("part", ["internal", "outstand"])
@pytest.mark.parametrize("buckling_class", ["A", "B"])
@pytest.mark.parametrize("welds", ["no", "yes"])
def test_the_local_factor_starts_at_the_limit_of_class_3(part, buckling_class, welds):
    key = {"part": part, "buckling_class": buckling_class, "welds": welds}
    limit = out("A-1503", member="beam", slenderness_parameter=1.0, proof_strength=q(250.0, "MPa"), **key)["limit_3"]
    shares = [
        out("A-1605", slenderness_parameter=limit * k, thickness=q(5.0, "mm"), proof_strength=q(250.0, "MPa"), **key)[
            "effective_share"
        ]
        for k in (1.0, 1.001, 1.5, 3.0)
    ]
    assert shares[0] == 1.0
    assert shares[1] == pytest.approx(1.0, abs=0.02)
    assert shares == sorted(shares, reverse=True)


def test_a_tube_follows_the_internal_part_with_its_own_slenderness():
    tube = out(
        "A-1505",
        member="beam",
        outer_diameter=q(202.0, "mm"),
        thickness=q(2.0, "mm"),
        buckling_class="A",
        proof_strength=q(200.0, "MPa"),
    )
    part = out(
        "A-1605",
        part="internal",
        buckling_class="A",
        slenderness_parameter=tube["slenderness_parameter"],
        thickness=q(2.0, "mm"),
        proof_strength=q(200.0, "MPa"),
    )
    assert tube["effective_share"] == pytest.approx(part["effective_share"])


def test_the_factor_of_the_soft_zone_carries_over_to_the_weld_factor():
    zone = out("A-1203", haz_proof_strength=q(125.0, "MPa"), haz_ultimate_strength=q(185.0, "MPa"), **EN_ALLOY)
    weld = out(
        "A-2205",
        mode="flexural_class_A",
        relative_slenderness=0.9,
        weakening="weld",
        strength_factor=zone["haz_ultimate_factor"],
        distance=q(500.0, "mm"),
        buckling_length=q(2000.0, "mm"),
        **EN_ALLOY,
    )
    assert weld["local_factor"] == pytest.approx(zone["local_weld_factor"])


def test_the_critical_moment_of_eurocode_9_falls_as_the_load_rises():
    beam = {
        "loading": "uniform_load",
        "length": q(4000.0, "mm"),
        "inertia_minor": q(1.0e6, "mm**4"),
        "torsion_constant": q(1.0e5, "mm**4"),
        "warping_constant": q(1.0e10, "mm**6"),
    }
    moments = [out("A-3103", load_height=q(z, "mm"), **beam)["critical_moment"] for z in (-100.0, 0.0, 100.0)]
    assert moments == sorted(moments, reverse=True)


def test_the_shear_reduction_has_no_step_at_half_the_resistance():
    beam = {
        "moment": q(10.0, "kN*m"),
        "moment_resistance": q(54.0, "kN*m"),
        "shear_resistance": q(100.0, "kN"),
        "section": "i_class_1_2",
        "depth": q(220.0, "mm"),
        "flange_width": q(100.0, "mm"),
        "flange_thickness": q(10.0, "mm"),
        "web_thickness": q(6.0, "mm"),
        "proof_strength": q(220.0, "MPa"),
    }
    at, above, full = (out("A-3403", shear=q(v, "kN"), **beam)["reduced_resistance"] for v in (50.0, 50.1, 100.0))
    assert above == pytest.approx(at, rel=1e-4)
    assert full == pytest.approx(42.0)


def test_a_joint_that_is_checked_at_its_own_life_is_fully_used():
    curve = {"category": q(36.0, "MPa"), "slope": q(3.4, "1"), "curve_type": "welded"}
    stress = q(40.0, "MPa")
    life = out("A-7006", stress_range=stress, gamma_mf=q(1.2, "1"), **curve)["life"]
    check = {"approach": "safe_life_1", "consequence_class": "CC2", "check": "cycles"}
    use = out("A-7007", stress_range=stress, cycles=q(life, "1"), **check, **curve)["utilization"]
    assert use == pytest.approx(1.0)


def test_the_low_cycle_curve_meets_the_normal_curve():
    curve = {"category": q(36.0, "MPa"), "slope": q(3.4, "1"), "gamma_mf": q(1.0, "1"), "cycles": q(1.0e5, "1")}
    normal = out("A-7006", curve_type="welded", **curve)["design_strength"]
    for ratio in (-1.0, -0.5, 0.0):
        few = out("A-7011", detail="7.6_or_9.1_to_9.4_welded", stress_ratio=q(ratio, "1"), **curve)
        assert few["design_strength"] == pytest.approx(normal)


def test_insulation_and_stocky_sections_slow_the_heating():
    fire = {"curve": "standard", "duration": q(6.0, "min")}
    thin, stocky = (out("A-8101", section_factor=q(f, "1/m"), **fire)["metal_temperature"] for f in (120.0, 60.0))
    board = {
        "protection_thickness": q(20.0, "mm"),
        "protection_conductivity": q(0.12, "W/(m*K)"),
        "protection_specific_heat": q(1000.0, "J/(kg*K)"),
        "protection_density": q(300.0, "kg/m**3"),
    }
    covered = out("A-8102", section_factor=q(120.0, "1/m"), **board, **fire)["metal_temperature"]
    assert covered < stocky < thin
