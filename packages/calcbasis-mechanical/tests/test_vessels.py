import math

import calcbasis_mechanical  # noqa: F401
import pytest
from calcbasis import api

BASE = {
    "design_pressure": "2 MPa",
    "allowable_stress": "138 MPa",
    "joint_efficiency": 1,
    "corrosion_allowance": "0 mm",
}


def _values(result):
    assert result["status"] == "ok", result
    return {k: v["value"] for k, v in {**result["results"], **result["intermediates"]}.items()}


def _run(calc, **inputs):
    return _values(api.run_calculation(f"mechanical/{calc}", inputs))


@pytest.mark.parametrize(
    ("calc", "extra"),
    [
        ("V-2002", {}),
        ("V-2003", {}),
        ("V-2103", {}),
        ("V-2101", {}),
        ("V-2101", {"head_depth": "300 mm"}),
        ("V-2201", {"half_apex_angle": "25 deg"}),
        ("V-2004", {"shape": "cylinder"}),
        ("V-2004", {"shape": "sphere"}),
    ],
)
def test_inside_and_outside_basis_describe_the_same_wall(calc, extra):
    """The thickness found from the inside diameter, added to it, gives an outside diameter that needs the same."""
    inside = _run(calc, **BASE, **extra, inside_diameter="1000 mm")
    t = inside["required_thickness"]
    if calc == "V-2201":
        outside_diameter = 1000 + 2 * t * math.cos(math.radians(25))
    else:
        outside_diameter = 1000 + 2 * t
    if "head_depth" in extra:
        extra = {"head_depth": f"{300 + t} mm"}
        # The factor K then comes from the outside proportions, so the two differ slightly.
        tolerance = 2e-2
    else:
        tolerance = 1e-9
    outside = _run(calc, **BASE, **extra, outside_diameter=f"{outside_diameter} mm")
    assert outside["required_thickness"] == pytest.approx(t, rel=tolerance)


@pytest.mark.parametrize(
    ("calc", "extra"),
    [
        ("V-2002", {"inside_diameter": "1000 mm"}),
        ("V-2002", {"outside_diameter": "1000 mm"}),
        ("V-2002", {"inside_diameter": "1000 mm", "circumferential_joint_efficiency": 0.4}),
        ("V-2002", {"outside_diameter": "1000 mm", "circumferential_joint_efficiency": 0.4}),
        ("V-2003", {"inside_diameter": "1000 mm"}),
        ("V-2003", {"outside_diameter": "1000 mm"}),
        ("V-2103", {"inside_diameter": "1000 mm"}),
        ("V-2101", {"inside_diameter": "1000 mm"}),
        ("V-2101", {"outside_diameter": "1000 mm", "head_depth": "200 mm"}),
        ("V-2102", {"crown_radius": "1000 mm", "knuckle_radius": "100 mm"}),
        ("V-2201", {"inside_diameter": "1000 mm", "half_apex_angle": "30 deg"}),
        ("V-2201", {"outside_diameter": "1000 mm", "half_apex_angle": "30 deg"}),
        ("V-2004", {"shape": "cylinder", "inside_diameter": "1000 mm"}),
        ("V-2004", {"shape": "cylinder", "outside_diameter": "1000 mm"}),
        ("V-2004", {"shape": "cylinder", "inside_diameter": "1000 mm", "circumferential_joint_efficiency": 0.01}),
        ("V-2004", {"shape": "sphere", "inside_diameter": "1000 mm"}),
        ("V-2004", {"shape": "sphere", "outside_diameter": "1000 mm"}),
    ],
)
def test_allowable_pressure_of_the_required_thickness_is_the_design_pressure(calc, extra):
    """Thickness and pressure formulas are inverses, with and without corrosion allowance."""
    for allowance in (0.0, 3.0):
        common = {**BASE, "corrosion_allowance": f"{allowance} mm", **extra}
        need = _run(calc, **common)["thickness_with_allowance"]
        back = _run(calc, **common, nominal_thickness=f"{need} mm")
        assert back["maximum_allowable_pressure"] == pytest.approx(2.0, rel=1e-9)


def test_head_shapes_in_order():
    hemi = _run("V-2103", **BASE, inside_diameter="1000 mm")["required_thickness"]
    ell = _run("V-2101", **BASE, inside_diameter="1000 mm")["required_thickness"]
    tori = _run("V-2102", **BASE, crown_radius="1000 mm", knuckle_radius="60 mm")["required_thickness"]
    cyl = _run("V-2002", **BASE, inside_diameter="1000 mm")["required_thickness"]
    assert ell == pytest.approx(2 * hemi)
    assert hemi < ell < cyl < tori
    assert tori / ell == pytest.approx(1.770621, rel=1e-6)


def test_ellipsoidal_head_of_ratio_one_is_the_hemisphere():
    hemi = _run("V-2103", **BASE, inside_diameter="1000 mm")
    ell = _run("V-2101", **BASE, inside_diameter="1000 mm", head_depth="500 mm")
    assert ell["stress_factor"] == pytest.approx(0.5)
    assert ell["required_thickness"] == pytest.approx(hemi["required_thickness"])


def test_torispherical_head_with_equal_radii_is_the_hemisphere():
    hemi = _run("V-2103", **BASE, inside_diameter="1000 mm")
    tori = _run("V-2102", **BASE, crown_radius="500 mm", knuckle_radius="500 mm")
    assert tori["stress_factor"] == pytest.approx(1.0)
    assert tori["required_thickness"] == pytest.approx(hemi["required_thickness"])


def test_sphere_and_hemispherical_head_agree():
    for basis in ("inside_diameter", "outside_diameter"):
        common = {**BASE, basis: "3000 mm", "corrosion_allowance": "2 mm", "nominal_thickness": "30 mm"}
        assert _run("V-2003", **common) == _run("V-2103", **common)


def test_thick_formulas_meet_the_thin_ones_at_low_pressure():
    low = {**BASE, "design_pressure": "0.5 MPa", "inside_diameter": "1000 mm"}
    for shape, thin in (("cylinder", "V-2002"), ("sphere", "V-2003")):
        thick = _run("V-2004", **low, shape=shape)["required_thickness"]
        assert thick == pytest.approx(_run(thin, **low)["required_thickness"], rel=5e-3)


def test_thick_shell_stress_at_the_bore_equals_the_allowable():
    """Lamé: with the returned thickness the largest stress at the bore is S·E."""
    se, p, r = 150.0, 90.0, 250.0
    common = {
        "design_pressure": f"{p} MPa",
        "inside_diameter": f"{2 * r} mm",
        "allowable_stress": f"{se} MPa",
        "joint_efficiency": 1,
        "corrosion_allowance": "0 mm",
    }
    ro = r + _run("V-2004", **common, shape="cylinder")["required_thickness"]
    assert p * (ro**2 + r**2) / (ro**2 - r**2) == pytest.approx(se)
    ro = r + _run("V-2004", **common, shape="sphere")["required_thickness"]
    assert p * (ro**3 + 2 * r**3) / (2 * (ro**3 - r**3)) == pytest.approx(se)
    weak = _run("V-2004", **common, shape="cylinder", circumferential_joint_efficiency=0.2)
    ro = r + weak["longitudinal_stress_thickness"]
    assert p * r**2 / (ro**2 - r**2) == pytest.approx(se * 0.2)
    assert weak["required_thickness"] == pytest.approx(weak["longitudinal_stress_thickness"])


def test_membrane_stress_matches_the_code_formulas_without_their_correction_terms():
    t = _run("V-2002", **BASE, inside_diameter="2000 mm")["required_thickness"]
    # UG-27 is the membrane formula with the radius R + 0.6·t.
    stress = _run("V-2001", shape="cylinder", pressure="2 MPa", thickness=f"{t} mm", radius=f"{1000 + 0.6 * t} mm")
    assert stress["circumferential_stress"] == pytest.approx(138.0)
    assert stress["meridional_stress"] == pytest.approx(69.0)
    sphere = _run("V-2001", shape="sphere", pressure="2 MPa", thickness="10 mm", radius="1000 mm")
    assert sphere["circumferential_stress"] == sphere["meridional_stress"] == pytest.approx(100.0)
    assert sphere["equivalent_stress"] == pytest.approx(100.0)
    cone = _run("V-2001", shape="cone", pressure="2 MPa", thickness="10 mm", radius="1000 mm", half_apex_angle="0 deg")
    cyl = _run("V-2001", shape="cylinder", pressure="2 MPa", thickness="10 mm", radius="1000 mm")
    assert cone == cyl


def test_corrosion_allowance_enters_through_the_corroded_bore():
    plain = _run("V-2002", **BASE, inside_diameter="1006 mm")["required_thickness"]
    corroded = _run("V-2002", **{**BASE, "corrosion_allowance": "3 mm"}, inside_diameter="1000 mm")
    assert corroded["required_thickness"] == pytest.approx(plain)
    assert corroded["thickness_with_allowance"] == pytest.approx(plain + 3.0)
    # On the outside diameter the radius does not change.
    a = _run("V-2002", **BASE, outside_diameter="1000 mm")["required_thickness"]
    b = _run("V-2002", **{**BASE, "corrosion_allowance": "3 mm"}, outside_diameter="1000 mm")["required_thickness"]
    assert a == b


def test_errors_and_warnings():
    r = api.run_calculation("mechanical/V-2002", {**BASE, "design_pressure": "60 MPa", "inside_diameter": "1000 mm"})
    assert r["status"] == "error" and r["error"]["code"] == "out_of_scope"
    r = api.run_calculation(
        "mechanical/V-2002",
        {**BASE, "inside_diameter": "1000 mm", "nominal_thickness": "2 mm", "corrosion_allowance": "3 mm"},
    )
    assert r["status"] == "error" and r["error"]["code"] == "invalid_value"
    r = api.run_calculation("mechanical/V-2201", {**BASE, "inside_diameter": "1000 mm", "half_apex_angle": "31 deg"})
    assert r["status"] == "error" and r["error"]["code"] == "out_of_scope"
    r = api.run_calculation("mechanical/V-2002", {**BASE, "inside_diameter": "1000 mm", "nominal_thickness": "300 mm"})
    assert [w["code"] for w in r["warnings"]] == ["thick_wall"] and "maximum_allowable_pressure" not in r["results"]
    r = api.run_calculation(
        "mechanical/V-2102",
        {**BASE, "crown_radius": "1100 mm", "knuckle_radius": "50 mm", "skirt_outside_diameter": "1000 mm"},
    )
    assert {w["code"] for w in r["warnings"]} == {"small_knuckle", "flat_crown"}
