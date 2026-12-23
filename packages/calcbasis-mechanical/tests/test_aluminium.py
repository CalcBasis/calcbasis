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
