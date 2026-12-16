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


HORIZONTAL = {"inside_diameter": "2000 mm", "tangent_length": "5000 mm"}
TORI = {"crown_radius": "2000 mm", "knuckle_radius": "200 mm"}


@pytest.mark.parametrize(
    "heads",
    [
        {"head_shape": "flat"},
        {"head_shape": "hemispherical"},
        {"head_shape": "ellipsoidal"},
        {"head_shape": "ellipsoidal", "head_depth": "700 mm"},
        {"head_shape": "torispherical", **TORI},
    ],
)
def test_horizontal_vessel_is_symmetric_and_invertible(heads):
    """Half the diameter is half the volume; levels h and D − h add up to the total; volume → level inverts."""
    half = _run("V-1012", **HORIZONTAL, **heads, liquid_level="1000 mm")
    assert half["fill_fraction"] == pytest.approx(0.5, rel=1e-6)
    low = _run("V-1012", **HORIZONTAL, **heads, liquid_level="600 mm")
    high = _run("V-1012", **HORIZONTAL, **heads, liquid_level="1400 mm")
    assert low["liquid_volume_result"] + high["liquid_volume_result"] == pytest.approx(half["total_volume"], rel=1e-6)
    back = _run("V-1012", **HORIZONTAL, **heads, liquid_volume=f"{low['liquid_volume_result']} m**3")
    assert back["liquid_level_result"] == pytest.approx(600.0, abs=1e-3)


@pytest.mark.parametrize(
    ("shape", "extra"),
    [
        ("hemispherical", {}),
        ("ellipsoidal", {}),
        ("torispherical", TORI),
        ("conical", {"half_apex_angle": "30 deg"}),
        ("conical", {"half_apex_angle": "30 deg", "small_diameter": "300 mm"}),
    ],
)
def test_vertical_vessel_agrees_with_the_head_volume(shape, extra):
    """Filled to the bottom tangent line the vessel holds the head volume of V-1011; the level inverts."""
    head = _run("V-1011", shape=shape, inside_diameter="2000 mm", **extra)
    common = {"inside_diameter": "2000 mm", "tangent_length": "3000 mm", "bottom_head": shape, "top_head": "flat"}
    at_tangent = _run("V-1013", **common, **extra, liquid_level=f"{head['head_depth_result']} mm")
    assert at_tangent["liquid_volume_result"] == pytest.approx(head["volume"], rel=1e-9)
    assert at_tangent["total_volume"] == pytest.approx(head["volume"] + math.pi * 3.0, rel=1e-9)
    back = _run("V-1013", **common, **extra, liquid_volume=f"{0.4 * head['volume']} m**3")
    again = _run("V-1013", **common, **extra, liquid_level=f"{back['liquid_level_result']} mm")
    assert again["liquid_volume_result"] == pytest.approx(0.4 * head["volume"], rel=1e-7)


def test_torispherical_head_tends_to_the_hemisphere():
    """With the crown and knuckle radii both equal to D/2 the torispherical head is a hemisphere."""
    tori = _run(
        "V-1011", shape="torispherical", inside_diameter="2000 mm", crown_radius="1000 mm", knuckle_radius="1000 mm"
    )
    hemi = _run("V-1011", shape="hemispherical", inside_diameter="2000 mm")
    for key in ("volume", "inside_surface_area", "head_depth_result"):
        assert tori[key] == pytest.approx(hemi[key], rel=1e-9)
    assert hemi["equivalent_cylinder_length"] == pytest.approx(2000.0 / 3.0)


def test_static_head_and_test_pressures():
    head = _run("V-1002", top_pressure="0.5 MPa", liquid_density="1000 kg/m**3", liquid_height="5 m")
    assert head["static_head"] == pytest.approx(1000 * 9.80665 * 5 / 1e6)
    assert head["static_head_fraction"] == pytest.approx(head["static_head"] / head["component_pressure"])
    common = {"allowable_stress_test": "138 MPa", "allowable_stress_design": "118 MPa"}
    hydro = _run("V-1301", maximum_allowable_working_pressure="1 MPa", **common)
    pneu = _run("V-1302", maximum_allowable_working_pressure="1 MPa", **common)
    assert hydro["test_pressure"] / pneu["test_pressure"] == pytest.approx(1.3 / 1.1)
    r = api.run_calculation(
        "mechanical/V-1012",
        {**HORIZONTAL, "head_shape": "ellipsoidal", "liquid_level": "1 m", "liquid_volume": "1 m**3"},
    )
    assert r["status"] == "error" and r["error"]["code"] == "invalid_value"
