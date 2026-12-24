"""Checks between the concrete calculations that single verification cases cannot make."""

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


TEE = {
    "width": q(300.0, "mm"),
    "height": q(700.0, "mm"),
    "tension_cover": q(60.0, "mm"),
    "flange_width": q(600.0, "mm"),
    "flange_height": q(100.0, "mm"),
    "concrete": "C30",
    "steel": "HRB400",
}


@pytest.mark.parametrize("moment", [300.0, 506.2, 506.3, 700.0, 1000.0])
def test_the_designed_section_carries_its_moment(moment):
    design = out("R-2001", **TEE, moment=q(moment, "kN*m"), compression_cover=q(40.0, "mm"))
    steel = {"compression_steel": q(design["compression_steel"], "mm**2"), "compression_cover": q(40.0, "mm")}
    check = out(
        "R-2002",
        **TEE,
        tension_steel=q(design["steel_by_moment"], "mm**2"),
        **(steel if design["compression_steel"] > 0.0 else {}),
    )
    assert check["capacity"] == pytest.approx(moment)
    assert check["block_depth"] == pytest.approx(design["block_depth"])


BEAM = {
    "width": q(250.0, "mm"),
    "height": q(600.0, "mm"),
    "concrete": "C30",
    "stirrup_diameter": q(8.0, "mm"),
}


@pytest.mark.parametrize("shear", [200.0, 300.0, 450.0])
def test_the_largest_spacing_carries_the_shear_force(shear):
    beam = {**BEAM, "effective_depth": q(560.0, "mm"), "shear": q(shear, "kN")}
    spacing = out("R-2102", **beam)["largest_spacing"]
    result = out("R-2102", **beam, spacing=q(spacing, "mm"))
    assert result["utilization"] <= 100.0 + 1e-9
    if spacing < result["table_spacing"] and result["needed_steel"] > 2.5 * result["minimum_ratio"] * 1.000001:
        assert result["utilization"] == pytest.approx(100.0)


def test_bending_with_torsion_agrees_with_shear_and_torsion_alone():
    torsion = {
        **BEAM,
        "shear": q(150.0, "kN"),
        "torsion": q(20.0, "kN*m"),
        "core_cover": q(35.0, "mm"),
        "steel": "HRB400",
    }
    alone = out("R-2204", **torsion, effective_depth=q(560.0, "mm"))
    together = out("R-2205", **torsion, moment=q(100.0, "kN*m"), tension_cover=q(40.0, "mm"))
    for name in ("outer_leg", "torsion_bars", "torsion_factor", "torsion_modulus", "bar_levels"):
        assert together[name] == pytest.approx(alone[name]), name
    levels = together["bar_levels"]
    total = together["tension_side"] + together["compressed_side"] + (levels - 2.0) * together["each_level"]
    assert total == pytest.approx(together["bending_steel"] + together["torsion_bars"])


def test_torsion_shares_add_up():
    section = {
        "width": q(300.0, "mm"),
        "height": q(700.0, "mm"),
        "flange_width": q(900.0, "mm"),
        "flange_height": q(120.0, "mm"),
        "concrete": "C35",
    }
    parts = out("R-2201", **section, effective_depth=q(640.0, "mm"), torsion=q(40.0, "kN*m"))
    steel = out(
        "R-2202",
        **section,
        torsion=q(40.0, "kN*m"),
        core_cover=q(35.0, "mm"),
        steel="HRB400",
        stirrup_diameter=q(10.0, "mm"),
    )
    assert steel["torsion_modulus"] == pytest.approx(parts["torsion_modulus"])
    assert steel["web_torsion"] + steel["flange_torsion"] == pytest.approx(40.0)
    assert steel["web_torsion"] / 40.0 == pytest.approx(parts["web_modulus"] / parts["torsion_modulus"])
