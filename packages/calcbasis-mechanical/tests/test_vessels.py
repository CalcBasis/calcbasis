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


def _plate_centre_deflection(edge, a, t, e_mod, nu, pressure=None, force=None, n=4000):
    """Centre deflection of a circular plate by finite differences on the slope equation.

    φ'' + φ'/r − φ/r² = Q(r)/D with Q the shear per unit length, φ(0) = 0, and φ(a) = 0 (clamped) or
    φ' + ν·φ/r = 0 (simply supported); the deflection is the integral of the slope.
    """
    rigidity = e_mod * t**3 / (12 * (1 - nu * nu))
    h = a / n
    lower, diag, upper, rhs = [0.0] * (n + 1), [0.0] * (n + 1), [0.0] * (n + 1), [0.0] * (n + 1)
    diag[0] = 1.0
    for i in range(1, n):
        r = i * h
        lower[i] = 1 / h**2 - 1 / (2 * h * r)
        diag[i] = -2 / h**2 - 1 / r**2
        upper[i] = 1 / h**2 + 1 / (2 * h * r)
        shear = pressure * r / 2 if pressure is not None else force / (2 * math.pi * r)
        rhs[i] = shear / rigidity
    if edge == "clamped":
        diag[n] = 1.0
    else:  # second-order one-sided derivative: (3φ_n − 4φ_{n−1} + φ_{n−2})/(2h) + ν·φ_n/a = 0
        diag[n] = 3 / (2 * h) + nu / a
        lower[n] = -4 / (2 * h)
        extra = 1 / (2 * h)  # coefficient of φ_{n−2}; eliminated with row n−1
        factor = extra / lower[n - 1]
        lower[n] -= factor * diag[n - 1]
        diag[n] -= factor * upper[n - 1]
        rhs[n] -= factor * rhs[n - 1]
    for i in range(1, n + 1):  # Thomas algorithm
        m = lower[i] / diag[i - 1]
        diag[i] -= m * upper[i - 1]
        rhs[i] -= m * rhs[i - 1]
    phi = [0.0] * (n + 1)
    phi[n] = rhs[n] / diag[n]
    for i in range(n - 1, -1, -1):
        phi[i] = (rhs[i] - upper[i] * phi[i + 1]) / diag[i]
    return -h * (sum(phi) - 0.5 * (phi[0] + phi[n]))


@pytest.mark.parametrize("edge", ["clamped", "simply_supported"])
@pytest.mark.parametrize("load", [{"pressure": 0.1}, {"force": 10000.0}])
def test_circular_plate_agrees_with_numerical_integration(edge, load):
    numeric = _plate_centre_deflection(edge, 500.0, 20.0, 200000.0, 0.3, **load)
    inputs = {"pressure": "0.1 MPa"} if "pressure" in load else {"central_force": "10000 N"}
    plate = _run(
        "V-2311",
        edge=edge,
        plate_radius="500 mm",
        thickness="20 mm",
        elastic_modulus="200000 MPa",
        poisson_ratio=0.3,
        **inputs,
    )
    assert plate["maximum_deflection"] == pytest.approx(numeric, rel=2e-3)


def test_flat_head_matches_simply_supported_plate_stress():
    """With C = 0.3 the code thickness puts the simply supported plate stress at about S (ν = 0.3)."""
    head = _run(
        "V-2301",
        design_pressure="1 MPa",
        diameter="1000 mm",
        attachment_factor=0.3,
        allowable_stress="138 MPa",
        joint_efficiency=1,
        corrosion_allowance="0 mm",
    )
    plate = _run(
        "V-2311",
        edge="simply_supported",
        plate_radius="500 mm",
        thickness=f"{head['required_thickness']} mm",
        elastic_modulus="200000 MPa",
        poisson_ratio=0.3,
        pressure="1 MPa",
    )
    assert plate["maximum_stress"] == pytest.approx(138.0 * 3 * 3.3 / 32 / 0.3, rel=1e-9)
    assert plate["maximum_stress"] == pytest.approx(138.0, rel=0.04)


@pytest.mark.parametrize(
    ("component", "calc", "extra"),
    [
        ("cylinder", "V-2002", {}),
        ("sphere", "V-2003", {}),
        ("ellipsoidal_head", "V-2101", {}),
        ("ellipsoidal_head", "V-2101", {"head_depth": "300 mm"}),
        ("torispherical_head", "V-2102", {"crown_radius": "1000 mm", "knuckle_radius": "100 mm"}),
        ("conical_shell", "V-2201", {"half_apex_angle": "25 deg"}),
    ],
)
def test_component_rating_agrees_with_the_thickness_calculations(component, calc, extra):
    """V-1309 returns the pressure that the thickness calculation reports for the same corroded wall."""
    rating = _run(
        "V-1309",
        component=component,
        inside_diameter="1000 mm",
        nominal_thickness="12 mm",
        allowable_stress="138 MPa",
        joint_efficiency=0.85,
        corrosion_allowance="1.5 mm",
        **extra,
    )
    diameter = {} if calc == "V-2102" else {"inside_diameter": "1000 mm"}
    design = _run(
        calc,
        **{**BASE, "joint_efficiency": 0.85, "corrosion_allowance": "1.5 mm", "design_pressure": "0.5 MPa"},
        **diameter,
        nominal_thickness="12 mm",
        **extra,
    )
    assert rating["allowable_pressure"] == pytest.approx(design["maximum_allowable_pressure"], rel=1e-12)
    new = _run(
        "V-1310",
        component=component,
        inside_diameter="1000 mm",
        nominal_thickness="12 mm",
        allowable_stress="138 MPa",
        joint_efficiency=0.85,
        **extra,
    )
    assert new["allowable_pressure"] > rating["allowable_pressure"]


def test_sphere_volume_and_mass_consistency():
    sphere = _run("V-1014", inside_diameter="3000 mm", liquid_level="1000 mm")
    back = _run("V-1014", inside_diameter="3000 mm", liquid_volume=f"{sphere['liquid_volume_result']} m**3")
    assert back["liquid_level_result"] == pytest.approx(1000.0, abs=1e-3)
    common = {"inside_diameter": "2000 mm", "thickness": "10 mm", "density": "7850 kg/m**3"}
    hemi = _run("V-1015", component="hemispherical", **common)
    tori = _run("V-1015", component="torispherical", **common, crown_radius="1000 mm", knuckle_radius="1000 mm")
    assert tori["mass"] == pytest.approx(hemi["mass"], rel=1e-9)
    flanged = _run("V-1015", component="hemispherical", **common, straight_flange="100 mm")
    assert flanged["mass"] - hemi["mass"] == pytest.approx(math.pi * 2.010 * 0.1 * 0.010 * 7850, rel=1e-9)


TEMPS = {
    "hot_inlet_temperature": "150 degC",
    "hot_outlet_temperature": "95 degC",
    "cold_inlet_temperature": "30 degC",
    "cold_outlet_temperature": "80 degC",
}


def test_gb_test_pressure_factors():
    common = {"design_pressure": "1 MPa", "allowable_stress_test": "189 MPa", "allowable_stress_design": "170 MPa"}
    liquid = _run("V-1305", test_medium="liquid", **common)
    gas = _run("V-1305", test_medium="gas", **common)
    both = _run("V-1305", test_medium="gas_liquid", **common)
    assert liquid["test_pressure"] / gas["test_pressure"] == pytest.approx(1.25 / 1.1)
    assert both["test_pressure"] == gas["test_pressure"]
    assert "test_stress" not in liquid
    shell = {"inside_diameter": "1000 mm", "effective_thickness": "8 mm", "yield_strength": "345 MPa"}
    checked = _run("V-1305", test_medium="gas", joint_coefficient=1, **shell, **common)
    assert checked["test_stress"] == pytest.approx(checked["test_pressure"] * 1008 / 16)
    assert checked["stress_limit"] == pytest.approx(0.8 * 345)


def test_lmtd_matches_numerical_integration_of_the_exchanger():
    """March along a counterflow exchanger and compare Q/(UA) with the log mean difference."""
    lmtd = _run("V-9002", flow_arrangement="counterflow", **TEMPS)["log_mean_temperature_difference"]
    c_hot, c_cold = 1000.0, 1100.0  # W/K, chosen so that the duties agree: 1000·55 = 1100·50
    steps, ua = 20000, 55000.0 / lmtd
    hot, cold = 150.0, 80.0  # hot inlet end
    for _ in range(steps):
        dq = ua / steps * (hot - cold)
        hot -= dq / c_hot
        cold -= dq / c_cold
    assert hot == pytest.approx(95.0, abs=2e-3)
    assert cold == pytest.approx(30.0, abs=2e-3)


def test_correction_factor_agrees_with_effectiveness_ntu():
    """Q = UA·F·ΔT_lm and Q = ε·C_min·ΔT_max must describe the same shell-and-tube exchanger."""
    for shells in (1, 2, 3):
        f = _run("V-9003", shell_passes=shells, **TEMPS)
        c_hot, c_cold = 1000.0, 1100.0
        ua = 55000.0 / f["corrected_temperature_difference"]
        e = _run(
            "V-9006",
            flow_arrangement="shell_and_tube",
            shell_passes=shells,
            hot_capacity_rate=f"{c_hot} W/K",
            cold_capacity_rate=f"{c_cold} W/K",
            overall_conductance=f"{ua} W/K",
            hot_inlet_temperature="150 degC",
            cold_inlet_temperature="30 degC",
        )
        assert e["heat_duty"] == pytest.approx(55.0, rel=1e-9)
        assert e["hot_outlet_temperature"] == pytest.approx(95.0, rel=1e-9)
        assert e["cold_outlet_temperature"] == pytest.approx(80.0, rel=1e-9)


@pytest.mark.parametrize(
    "arrangement",
    [
        "counterflow",
        "parallel_flow",
        "shell_and_tube",
        "crossflow_unmixed",
        "crossflow_hot_mixed",
        "crossflow_cold_mixed",
    ],
)
def test_effectiveness_rating_and_sizing_are_inverse(arrangement):
    common = {
        "flow_arrangement": arrangement,
        "hot_capacity_rate": "800 W/K",
        "cold_capacity_rate": "1300 W/K",
        "shell_passes": 2,
    }
    rated = _run("V-9006", overall_conductance="1200 W/K", **common)
    sized = _run("V-9006", effectiveness=rated["effectiveness_result"], **common)
    assert sized["overall_conductance_result"] == pytest.approx(1200.0, rel=1e-8)
    assert 0.0 < rated["effectiveness_result"] < rated["effectiveness_limit"] <= 1.0
    # A stream with a very large capacity rate (condensing or boiling) gives 1 − exp(−NTU) in every arrangement.
    isothermal = _run("V-9006", overall_conductance="1200 W/K", **{**common, "cold_capacity_rate": "1e12 W/K"})
    assert isothermal["effectiveness_result"] == pytest.approx(1.0 - math.exp(-1.5), rel=1e-6)
    # C_r = 1 is the limit of the general expressions.
    near = _run("V-9006", overall_conductance="1200 W/K", **{**common, "cold_capacity_rate": "800.0008 W/K"})
    equal = _run("V-9006", overall_conductance="1200 W/K", **{**common, "cold_capacity_rate": "800 W/K"})
    assert equal["effectiveness_result"] == pytest.approx(near["effectiveness_result"], rel=1e-6)


def test_crossflow_mixed_side_follows_the_stream_not_the_size():
    base = {"overall_conductance": "1500 W/K", "hot_capacity_rate": "800 W/K", "cold_capacity_rate": "1300 W/K"}
    swapped = {"overall_conductance": "1500 W/K", "hot_capacity_rate": "1300 W/K", "cold_capacity_rate": "800 W/K"}
    hot_mixed = _run("V-9006", flow_arrangement="crossflow_hot_mixed", **base)
    cold_mixed = _run("V-9006", flow_arrangement="crossflow_cold_mixed", **swapped)
    assert hot_mixed["effectiveness_result"] == pytest.approx(cold_mixed["effectiveness_result"])
    other = _run("V-9006", flow_arrangement="crossflow_cold_mixed", **base)
    assert other["effectiveness_result"] != pytest.approx(hot_mixed["effectiveness_result"], rel=1e-4)


def test_overall_coefficient_and_fouling_allowance_agree():
    tube = {
        "outside_coefficient": "1500 W/(m**2*K)",
        "inside_coefficient": "4000 W/(m**2*K)",
        "tube_outside_diameter": "25 mm",
        "tube_wall_thickness": "2 mm",
        "wall_conductivity": "16 W/(m*K)",
        "outside_fouling_resistance": "0.0002 m**2*K/W",
        "inside_fouling_resistance": "0.0003 m**2*K/W",
    }
    u = _run("V-9008", **tube)
    assert u["overall_coefficient_inside"] * 21 == pytest.approx(u["overall_coefficient"] * 25)
    margin = _run(
        "V-9011",
        clean_coefficient=f"{u['clean_coefficient']} W/(m**2*K)",
        fouling_resistance=f"{u['fouling_resistance_total']} m**2*K/W",
    )
    assert margin["service_coefficient_result"] == pytest.approx(u["overall_coefficient"])
    back = _run(
        "V-9011",
        clean_coefficient=f"{u['clean_coefficient']} W/(m**2*K)",
        excess_area=margin["excess_area_result"],
    )
    assert back["fouling_resistance_result"] == pytest.approx(u["fouling_resistance_total"])


def test_heat_duty_balances_between_the_two_sides():
    hot = _run(
        "V-9001",
        stream="cooled",
        mass_flow="2 kg/s",
        specific_heat="2200 J/(kg*K)",
        inlet_temperature="150 degC",
        outlet_temperature="95 degC",
    )
    cold = _run(
        "V-9001",
        stream="heated",
        mass_flow="1.5 kg/s",
        specific_heat="4180 J/(kg*K)",
        inlet_temperature="30 degC",
        heat_duty=f"{hot['heat_duty_result']} kW",
    )
    assert cold["outlet_temperature_result"] == pytest.approx(30 + 2 * 2200 * 55 / (1.5 * 4180))
    partial = _run(
        "V-9001",
        stream="heated",
        mass_flow="1 kg/s",
        specific_heat="4200 J/(kg*K)",
        inlet_temperature="100 degC",
        heat_duty="1000 kW",
        latent_heat="2257 kJ/kg",
        phase_change_fraction=0.4,
    )
    assert partial["latent_duty"] == pytest.approx(902.8)
    assert partial["outlet_temperature_result"] == pytest.approx(100 + 97.2e3 / 4200)


def test_en_test_pressure_switches_at_the_stress_ratio():
    low = _run(
        "V-1304", maximum_allowable_pressure="1 MPa", design_stress_test="114 MPa", design_stress_design="100 MPa"
    )
    high = _run(
        "V-1304", maximum_allowable_pressure="1 MPa", design_stress_test="115 MPa", design_stress_design="100 MPa"
    )
    assert low["test_pressure"] == pytest.approx(1.43) and low["stress_ratio_governs"] == 0
    assert high["test_pressure"] == pytest.approx(1.25 * 1.15) and high["stress_ratio_governs"] == 1


@pytest.mark.parametrize("mixing", ["both_unmixed", "hot_mixed", "cold_mixed", "both_mixed"])
def test_crossflow_factor_agrees_with_the_effectiveness_relations(mixing):
    """UA from Q/(F·ΔT_lm) put into the crossflow ε-NTU relation must return the same outlet temperatures."""
    from calcbasis_mechanical.vessels.v9004_crossflow_correction import crossflow_effectiveness

    for th1, th2, tc1, tc2 in [(150, 95, 30, 80), (150, 110, 30, 90), (120, 120, 20, 80)]:
        temps = {
            "hot_inlet_temperature": f"{th1} degC",
            "hot_outlet_temperature": f"{th2} degC",
            "cold_inlet_temperature": f"{tc1} degC",
            "cold_outlet_temperature": f"{tc2} degC",
        }
        f = _run("V-9004", mixing=mixing, **temps)
        assert 0.0 < f["correction_factor"] <= 1.0
        c_cold = 1000.0
        duty = c_cold * (tc2 - tc1)
        c_hot = duty / (th1 - th2) if th1 > th2 else 1e15
        ua = duty / f["corrected_temperature_difference"]
        c_min, c_max = min(c_hot, c_cold), max(c_hot, c_cold)
        cmax_mixed = (mixing == "hot_mixed") == (c_hot >= c_cold)
        e = crossflow_effectiveness(mixing, ua / c_min, c_min / c_max, cmax_mixed)
        assert e * c_min * (th1 - tc1) == pytest.approx(duty, rel=1e-8)


def test_crossflow_one_fluid_mixed_matches_v9006_and_ranks_between_the_others():
    temps = {**TEMPS}
    unmixed = _run("V-9004", mixing="both_unmixed", **temps)["correction_factor"]
    hot = _run("V-9004", mixing="hot_mixed", **temps)["correction_factor"]
    cold = _run("V-9004", mixing="cold_mixed", **temps)["correction_factor"]
    mixed = _run("V-9004", mixing="both_mixed", **temps)["correction_factor"]
    assert mixed < min(hot, cold) and max(hot, cold) < unmixed < 1.0
    lmtd = _run("V-9002", flow_arrangement="counterflow", **temps)["log_mean_temperature_difference"]
    rated = _run(
        "V-9006",
        flow_arrangement="crossflow_hot_mixed",
        hot_capacity_rate="1000 W/K",
        cold_capacity_rate="1100 W/K",
        overall_conductance=f"{55000.0 / (hot * lmtd)} W/K",
        hot_inlet_temperature="150 degC",
        cold_inlet_temperature="30 degC",
    )
    assert rated["hot_outlet_temperature"] == pytest.approx(95.0, rel=1e-8)


def test_shells_required_is_the_first_count_that_meets_the_minimum():
    temps = {
        "hot_inlet_temperature": "180 degC",
        "hot_outlet_temperature": "70 degC",
        "cold_inlet_temperature": "40 degC",
        "cold_outlet_temperature": "130 degC",
    }
    need = _run("V-9005", minimum_correction_factor=0.8, **temps)
    n = int(need["shell_passes_required"])
    assert n > 1
    assert _run("V-9003", shell_passes=n, **temps)["correction_factor"] == pytest.approx(need["correction_factor"])
    fewer = api.run_calculation("mechanical/V-9003", {"shell_passes": n - 1, **temps})
    assert fewer["status"] == "error" or fewer["results"]["correction_factor"]["value"] < 0.8


def test_wall_temperatures_are_consistent_with_the_overall_coefficient():
    tube = {
        "outside_coefficient": "800 W/(m**2*K)",
        "inside_coefficient": "5000 W/(m**2*K)",
        "tube_outside_diameter": "25 mm",
        "tube_wall_thickness": "2.5 mm",
        "wall_conductivity": "16 W/(m*K)",
        "outside_fouling_resistance": "0.0002 m**2*K/W",
        "inside_fouling_resistance": "0.0001 m**2*K/W",
    }
    w = _run("V-9012", outside_fluid_temperature="200 degC", inside_fluid_temperature="60 degC", **tube)
    u = _run("V-9008", **tube)
    assert w["overall_coefficient"] == pytest.approx(u["overall_coefficient"])
    assert w["heat_flux"] == pytest.approx(u["overall_coefficient"] * 140.0)
    # The inside film carries the same heat on the smaller inside surface.
    assert 5000.0 * (w["inside_deposit_temperature"] - 60.0) * 20.0 == pytest.approx(w["heat_flux"] * 25.0)
    order = [200.0, w["outside_deposit_temperature"], w["outside_wall_temperature"]]
    order += [w["inside_wall_temperature"], w["inside_deposit_temperature"], 60.0]
    assert order == sorted(order, reverse=True)


def test_preliminary_sizing_round_trip():
    common = {
        "heat_duty": "800 kW",
        "overall_coefficient": "450 W/(m**2*K)",
        "mean_temperature_difference": "38 delta_degC",
        "tube_outside_diameter": "25 mm",
    }
    by_length = _run("V-9013", tube_length="6 m", **common)
    assert by_length["required_area"] == pytest.approx(800e3 / (450 * 38))
    assert by_length["tube_count_result"] == math.ceil(by_length["required_area"] / (math.pi * 0.025 * 6))
    assert by_length["area_margin"] >= 0.0
    by_count = _run("V-9013", tube_count=by_length["tube_count_result"], **common)
    assert by_count["tube_length_result"] <= 6.0
    assert by_count["installed_area"] == pytest.approx(by_length["required_area"])


def test_equivalent_stress_from_components_and_from_principal_stresses_agree():
    v = _run(
        "V-7103",
        stress_x="80 MPa",
        stress_y="-30 MPa",
        stress_z="10 MPa",
        shear_xy="25 MPa",
        shear_yz="-15 MPa",
        shear_zx="40 MPa",
    )
    s1, s2, s3 = v["principal_stress_1"], v["principal_stress_2"], v["principal_stress_3"]
    assert s1 >= s2 >= s3
    assert math.sqrt(0.5 * ((s1 - s2) ** 2 + (s2 - s3) ** 2 + (s3 - s1) ** 2)) == pytest.approx(v["von_mises_stress"])
    assert s1 + s2 + s3 == pytest.approx(60.0)  # first invariant
    # determinant of the tensor (third invariant)
    det = 80 * (-30 * 10 - 225) - 25 * (25 * 10 + 15 * 40) + 40 * (25 * -15 + 30 * 40)
    assert s1 * s2 * s3 == pytest.approx(det)
    # Tresca is never below von Mises and at most 2/sqrt(3) times it.
    assert v["von_mises_stress"] <= v["tresca_stress"] <= 2 / math.sqrt(3) * v["von_mises_stress"] + 1e-9


def test_tube_velocity_scales_with_the_number_of_passes():
    base = {
        "mass_flow": "30 kg/s",
        "density": "995 kg/m**3",
        "tube_outside_diameter": "19.05 mm",
        "tube_wall_thickness": "2.11 mm",
        "tube_count": 240,
    }
    one = _values(api.run_calculation("mechanical/V-9101", {**base, "tube_passes": 1, "target_velocity": "2.5 m/s"}))
    four = _run("V-9101", **base, tube_passes=4)
    assert four["velocity"] == pytest.approx(4 * one["velocity"])
    # The suggested number of passes reaches the target and one pass fewer does not.
    n = one["passes_for_target"]
    assert n * one["velocity"] >= 2.5 > (n - 1) * one["velocity"]


def test_film_condensation_energy_balance_and_row_effect():
    steam = {
        "saturation_temperature": "100 degC",
        "wall_temperature": "90 degC",
        "liquid_density": "960 kg/m**3",
        "vapour_density": "0.6 kg/m**3",
        "liquid_conductivity": "0.68 W/(m*K)",
        "liquid_viscosity": "0.30 mPa*s",
        "latent_heat": "2257 kJ/kg",
    }
    plate = _run("V-9301", geometry="vertical", height="0.5 m", **steam)
    assert plate["heat_flux"] == pytest.approx(plate["heat_transfer_coefficient"] * 10.0)
    assert plate["condensate_rate"] * 2257e3 == pytest.approx(plate["heat_flux"] * 0.5)
    assert plate["film_reynolds_number"] == pytest.approx(4 * plate["condensate_rate"] / 0.30e-3)
    # Nusselt: the mean coefficient falls with the fourth root of the height.
    tall = _run("V-9301", geometry="vertical", height="8 m", **steam)
    assert tall["heat_transfer_coefficient"] == pytest.approx(plate["heat_transfer_coefficient"] / 2.0)
    one = _run("V-9301", geometry="horizontal_tube", tube_outside_diameter="25 mm", **steam)
    rows = _run("V-9301", geometry="horizontal_tube", tube_outside_diameter="25 mm", tube_rows=64, **steam)
    assert rows["heat_transfer_coefficient"] == pytest.approx(one["heat_transfer_coefficient"] / 2.0)


def _fin_by_finite_differences(m, length, tip_ratio, n=4000):
    """Efficiency of a straight fin with a convecting tip: θ'' = m²θ, θ(0) = 1, θ'(L) = -tip_ratio·θ(L)."""
    h = length / n
    # tridiagonal system for θ_1..θ_n
    lower, diag, upper, rhs = [0.0] * n, [-(2.0 + (m * h) ** 2)] * n, [1.0] * n, [0.0] * n
    lower[1:] = [1.0] * (n - 1)
    rhs[0] = -1.0
    # tip node: ghost point from the convective condition
    lower[-1] = 2.0
    diag[-1] = -(2.0 + (m * h) ** 2) - 2.0 * h * tip_ratio
    for i in range(1, n):
        w = lower[i] / diag[i - 1]
        diag[i] -= w * upper[i - 1]
        rhs[i] -= w * rhs[i - 1]
    theta = [0.0] * n
    theta[-1] = rhs[-1] / diag[-1]
    for i in range(n - 2, -1, -1):
        theta[i] = (rhs[i] - upper[i] * theta[i + 1]) / diag[i]
    theta = [1.0, *theta]
    side = h * (sum(theta) - 0.5 * (theta[0] + theta[-1]))  # ∫θ dx
    return side, theta[-1]


def test_straight_fin_corrected_length_against_finite_differences():
    h, k, t, length = 50.0, 200.0, 0.002, 0.03
    v = _run(
        "V-9402",
        fin_type="straight",
        heat_transfer_coefficient=f"{h} W/(m**2*K)",
        fin_conductivity=f"{k} W/(m*K)",
        fin_thickness="2 mm",
        fin_height="30 mm",
    )
    m = math.sqrt(2 * h / (k * t))
    side, tip = _fin_by_finite_differences(m, length, h / k)
    # heat from both sides and the tip, over the heat of an isothermal fin with the same surface
    exact = (2 * side + t * tip) / (2 * length + t)
    assert v["fin_efficiency"] == pytest.approx(exact, rel=2e-3)


def test_annular_fin_tends_to_the_straight_fin_for_a_large_tube():
    common = {"heat_transfer_coefficient": "50 W/(m**2*K)", "fin_conductivity": "200 W/(m*K)", "fin_thickness": "1 mm"}
    straight = _run("V-9402", fin_type="straight", fin_height="20 mm", **common)
    annular = _run(
        "V-9402", fin_type="annular", tube_outside_diameter="20000 mm", fin_outside_diameter="20040 mm", **common
    )
    assert annular["fin_efficiency"] == pytest.approx(straight["fin_efficiency"], rel=2e-3)


@pytest.mark.parametrize("capacity", [None, 10000.0])
def test_batch_time_against_numerical_integration(capacity):
    mass, cp, ua, t_medium, t1, t2 = 5000.0, 4180.0, 5000.0, 120.0, 20.0, 80.0
    inputs = {
        "batch_mass": f"{mass} kg",
        "specific_heat": f"{cp} J/(kg*K)",
        "overall_coefficient": "500 W/(m**2*K)",
        "area": "10 m**2",
        "initial_temperature": f"{t1} degC",
        "final_temperature": f"{t2} degC",
        "medium_temperature": f"{t_medium} degC",
    }
    if capacity:
        inputs["medium_capacity_rate"] = f"{capacity} W/K"
    v = _values(api.run_calculation("mechanical/V-9602", inputs))

    def rate(temp):  # W into the batch
        if capacity is None:
            return ua * (t_medium - temp)
        return capacity * (1.0 - math.exp(-ua / capacity)) * (t_medium - temp)

    temp, time, dt = t1, 0.0, 0.5
    while temp < t2:  # classical Runge-Kutta
        k1 = rate(temp) / (mass * cp)
        k2 = rate(temp + 0.5 * dt * k1) / (mass * cp)
        k3 = rate(temp + 0.5 * dt * k2) / (mass * cp)
        k4 = rate(temp + dt * k3) / (mass * cp)
        temp += dt * (k1 + 2 * k2 + 2 * k3 + k4) / 6.0
        time += dt
    assert v["time"] * 3600.0 == pytest.approx(time, abs=1.0)
    assert v["initial_heat_rate"] * 1e3 == pytest.approx(rate(t1))
    assert v["final_heat_rate"] * 1e3 == pytest.approx(rate(t2))


TUBE_SIDE = {
    "mass_flow": "30 kg/s",
    "tube_outside_diameter": "19.05 mm",
    "tube_wall_thickness": "2.11 mm",
    "tube_count": 200,
    "tube_passes": 2,
    "dynamic_viscosity": "0.8 mPa*s",
}


def test_tube_side_coefficient_is_consistent_with_the_velocity_calculation():
    h = _run("V-9102", specific_heat="4180 J/(kg*K)", thermal_conductivity="0.61 W/(m*K)", **TUBE_SIDE)
    vel = _run("V-9101", density="995 kg/m**3", **TUBE_SIDE)
    assert h["reynolds_number"] == pytest.approx(vel["reynolds_number"])
    assert h["mass_velocity"] == pytest.approx(vel["mass_velocity"])
    assert h["coefficient_outside_basis"] == pytest.approx(h["heat_transfer_coefficient"] * 14.83 / 19.05)
    # Gnielinski and Sieder-Tate agree within about 10 % for water in fully turbulent flow.
    assert h["nusselt_sieder_tate"] == pytest.approx(h["nusselt_number"], rel=0.10)


def test_laminar_tube_coefficient_tends_to_the_developed_value_for_a_long_tube():
    oil = {
        "mass_flow": "0.2 kg/s",
        "tube_outside_diameter": "25.4 mm",
        "tube_wall_thickness": "2.77 mm",
        "tube_count": 60,
        "tube_passes": 2,
        "dynamic_viscosity": "15 mPa*s",
        "specific_heat": "2000 J/(kg*K)",
        "thermal_conductivity": "0.13 W/(m*K)",
    }
    long_tube = _run("V-9102", tube_length="5000 m", **oil)
    assert long_tube["nusselt_number"] == pytest.approx(3.66, rel=0.01)
    short = _run("V-9102", tube_length="2 m", **oil)
    assert short["nusselt_number"] > long_tube["nusselt_number"]


def test_tube_side_pressure_drop_parts_and_pass_scaling():
    common = {**TUBE_SIDE, "density": "995 kg/m**3", "tube_length": "5 m", "roughness": "0.046 mm"}
    two = _run("V-9103", return_loss_coefficient=2.5, **common)
    assert two["pressure_drop"] == pytest.approx(two["friction_pressure_drop"] + two["return_pressure_drop"])
    assert two["return_pressure_drop"] == pytest.approx(2.5 * 2 * two["velocity_head"])
    # The straight-tube part equals the pipe pressure drop of P-304 for one tube over both passes.
    bore = math.pi / 4 * 0.01483**2
    pipe = _run(
        "P-304",
        inside_diameter="14.83 mm",
        length="10 m",
        volumetric_flow=f"{30 / 995 / 100 * 3600} m**3/h",
        density="995 kg/m**3",
        dynamic_viscosity="0.8 mPa*s",
        roughness="0.046 mm",
        method="churchill",
    )
    assert two["velocity"] == pytest.approx(30 / 995 / 100 / bore)
    assert two["friction_pressure_drop"] == pytest.approx(pipe["pressure_drop"], rel=1e-6)
    # Twice the passes: twice the velocity, so the return losses rise eightfold.
    four = _run("V-9103", return_loss_coefficient=2.5, **{**common, "tube_passes": 4})
    assert four["return_pressure_drop"] == pytest.approx(8 * two["return_pressure_drop"])


KERN_SHELL = {
    "mass_flow": "11 kg/s",
    "shell_inside_diameter": "584 mm",
    "baffle_spacing": "152.4 mm",
    "tube_outside_diameter": "19 mm",
    "tube_pitch": "25.4 mm",
    "dynamic_viscosity": "0.803 mPa*s",
}


def test_kern_equivalent_diameter_is_four_times_free_area_over_wetted_perimeter():
    d, p = 19.0, 25.4
    square = _run("V-9202", tube_layout="square", density="995 kg/m**3", baffle_count=22, **KERN_SHELL)
    assert square["equivalent_diameter"] == pytest.approx(4 * (p * p - math.pi * d * d / 4) / (math.pi * d))
    tri = _run("V-9202", tube_layout="triangular", density="995 kg/m**3", baffle_count=22, **KERN_SHELL)
    free = 0.5 * p * p * math.sqrt(3) / 2 - math.pi * d * d / 8  # triangle less half a tube
    assert tri["equivalent_diameter"] == pytest.approx(4 * free / (math.pi * d / 2))
    # Same flow area for both layouts; the smaller equivalent diameter gives the higher pressure drop.
    assert tri["crossflow_area"] == pytest.approx(square["crossflow_area"])
    assert tri["pressure_drop"] > square["pressure_drop"]


def test_kern_coefficient_and_pressure_drop_share_the_flow_and_scale_with_baffles():
    h = _run(
        "V-9201",
        tube_layout="square",
        specific_heat="4180 J/(kg*K)",
        thermal_conductivity="0.615 W/(m*K)",
        **KERN_SHELL,
    )
    dp = _run("V-9202", tube_layout="square", density="995 kg/m**3", baffle_count=22, **KERN_SHELL)
    assert h["reynolds_number"] == pytest.approx(dp["reynolds_number"])
    more = _run("V-9202", tube_layout="square", density="995 kg/m**3", baffle_count=45, **KERN_SHELL)
    assert more["pressure_drop"] == pytest.approx(2 * dp["pressure_drop"])
    # Half the baffle spacing: twice the mass velocity, coefficient up by 2^0.55.
    close = _run(
        "V-9201",
        tube_layout="square",
        specific_heat="4180 J/(kg*K)",
        thermal_conductivity="0.615 W/(m*K)",
        **{**KERN_SHELL, "baffle_spacing": "76.2 mm"},
    )
    assert close["heat_transfer_coefficient"] == pytest.approx(h["heat_transfer_coefficient"] * 2**0.55)


def test_tube_bank_row_factor_and_velocity():
    from calcbasis_mechanical.vessels.v9203_tube_bank_crossflow import maximum_velocity_ratio, row_factor

    assert row_factor(1, "staggered") == 0.64
    assert row_factor(6, "aligned") == pytest.approx(0.935)
    assert row_factor(18, "staggered") == pytest.approx(0.995)
    assert row_factor(40, "aligned") == 1.0
    values = [row_factor(n, "staggered") for n in range(1, 25)]
    assert values == sorted(values)
    # Equilateral layout with pitch 1.25 d: the transverse gap governs.
    ratio, diagonal = maximum_velocity_ratio(1.0, 1.25, 1.25 * math.sqrt(3) / 2, "staggered")
    assert not diagonal
    assert ratio == pytest.approx(5.0)
    air = {
        "approach_velocity": "6 m/s",
        "tube_outside_diameter": "16.4 mm",
        "transverse_pitch": "31.3 mm",
        "longitudinal_pitch": "34.3 mm",
        "density": "1.217 kg/m**3",
        "dynamic_viscosity": "0.018036 mPa*s",
        "specific_heat": "995.95 J/(kg*K)",
        "thermal_conductivity": "0.0253 W/(m*K)",
    }
    deep = _run("V-9203", arrangement="staggered", tube_rows=20, **air)
    few = _run("V-9203", arrangement="staggered", tube_rows=3, **air)
    assert few["heat_transfer_coefficient"] == pytest.approx(0.84 * deep["heat_transfer_coefficient"])


def test_stiffening_ring_bar_equals_section():
    shell = {"shell_outside_diameter": "2000 mm", "shell_thickness": "12 mm"}
    bar = _run("V-3201", ring_height="120 mm", ring_thickness="16 mm", **shell)
    section = _run(
        "V-3201",
        ring_area="1920 mm**2",
        ring_moment_of_inertia="2304000 mm**4",
        ring_centroid_distance="60 mm",
        **shell,
    )
    for key in ("combined_moment_of_inertia", "combined_area", "neutral_axis_offset"):
        assert section[key] == pytest.approx(bar[key])
    # Parallel-axis sum written out independently.
    width = 1.10 * math.sqrt(2000 * 12)
    a_s, a_r = width * 12, 1920.0
    y = a_r * 66 / (a_s + a_r)
    inertia = width * 12**3 / 12 + a_s * y**2 + 2304000 + a_r * (66 - y) ** 2
    assert bar["effective_width_used"] == pytest.approx(width)
    assert bar["combined_moment_of_inertia"] == pytest.approx(inertia)


def test_saddle_statics_match_zick_closed_forms():
    from calcbasis_mechanical.vessels.v6001_saddle_moments import moments

    for length, a, r, h in [
        (10.0, 1.5, 1.25, 0.625),
        (6.0, 0.4, 1.0, 1.0),
        (20.0, 3.0, 1.5, 0.0),
        (8.0, 0.0, 0.9, 0.45),
    ]:
        q = 1000.0
        got = moments(q, length, a, r, h)
        end = 1 + 4 * h / (3 * length)
        m2 = q * length / 4 * ((1 + 2 * (r * r - h * h) / length**2) / end - 4 * a / length)
        assert got["midspan"] == pytest.approx(m2)
        assert got["shear"] == pytest.approx(q * (length - 2 * a) / (length + 4 * h / 3))
        if a > 0:
            m1 = q * a * (1 - (1 - a / length + (r * r - h * h) / (2 * a * length)) / end)
            assert got["saddle"] == pytest.approx(m1)
    case = _run(
        "V-6001",
        total_mass="60000 kg",
        tangent_length="10 m",
        shell_diameter="2500 mm",
        saddle_distance="1.5 m",
        head_depth="625 mm",
    )
    assert case["saddle_reaction"] == pytest.approx(60000 * 9.80665 / 2 / 1000)
    assert "midspan_bending_stress" not in case


def _stepped_cantilever_omega(sections, modulus, guess):
    """Exact Euler-Bernoulli frequency of a stepped cantilever by Krylov-function transfer of (y, y', M, V)."""

    def residual(omega):
        states = [[0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]]
        for length, d_o, t, mass in sections:
            ei = modulus * math.pi / 64 * (d_o**4 - (d_o - 2 * t) ** 4)
            beta = (mass / length * omega**2 / ei) ** 0.25
            x = beta * length
            s, tt = (math.cosh(x) + math.cos(x)) / 2, (math.sinh(x) + math.sin(x)) / 2
            u, v = (math.cosh(x) - math.cos(x)) / 2, (math.sinh(x) - math.sin(x)) / 2
            new = []
            for y0, y1, m0, v0 in states:
                y2, y3 = m0 / ei, v0 / ei
                new.append(
                    [
                        y0 * s + y1 * tt / beta + y2 * u / beta**2 + y3 * v / beta**3,
                        y0 * beta * v + y1 * s + y2 * tt / beta + y3 * u / beta**2,
                        ei * (y0 * beta**2 * u + y1 * beta * v + y2 * s + y3 * tt / beta),
                        ei * (y0 * beta**3 * tt + y1 * beta**2 * u + y2 * beta * v + y3 * s),
                    ]
                )
            states = new
        return states[0][2] * states[1][3] - states[0][3] * states[1][2]

    # No root below the bracket, one inside it.
    signs = {residual(guess * k / 20) > 0 for k in range(1, 19)}
    assert len(signs) == 1
    low, high = 0.9 * guess, 1.1 * guess
    assert residual(low) * residual(high) < 0
    for _ in range(80):
        mid = (low + high) / 2
        if residual(low) * residual(mid) <= 0:
            high = mid
        else:
            low = mid
    return (low + high) / 2


def test_vessel_period_against_exact_beam_solutions():
    from calcbasis_mechanical.vessels.v6305_natural_period import fundamental_frequency

    modulus = 195e9
    uniform = [(30.0, 2.0, 0.012, 60000.0)]
    omega, height = fundamental_frequency(uniform, modulus)
    ei = modulus * math.pi / 64 * (2.0**4 - 1.976**4)
    assert height == 30.0
    assert omega == pytest.approx(3.516015 * math.sqrt(ei / (2000.0 * 30.0**4)), rel=2e-5)
    # Splitting a uniform column into sections changes nothing.
    split, _ = fundamental_frequency([(10.0, 2.0, 0.012, 20000.0), (20.0, 2.0, 0.012, 40000.0)], modulus)
    assert split == pytest.approx(omega, rel=1e-5)
    stepped = [(5.0, 3.0, 0.016, 12000.0), (15.0, 2.4, 0.012, 45000.0), (12.0, 1.6, 0.008, 18000.0)]
    omega, _ = fundamental_frequency(stepped, modulus)
    exact = _stepped_cantilever_omega(stepped, modulus, omega)
    assert omega == pytest.approx(exact, rel=1e-4)
    case = _run(
        "V-6305",
        sections=[
            {"length": "5 m", "outside_diameter": "3000 mm", "thickness": "16 mm", "mass": "12000 kg"},
            {"length": "15 m", "outside_diameter": "2400 mm", "thickness": "12 mm", "mass": "45000 kg"},
            {"length": "12 m", "outside_diameter": "1600 mm", "thickness": "8 mm", "mass": "18000 kg"},
        ],
        elastic_modulus="195000 MPa",
    )
    assert case["natural_period"] == pytest.approx(2 * math.pi / exact, rel=1e-4)


EXPANSION = {
    "shell_outside_diameter": "620 mm",
    "shell_thickness": "10 mm",
    "tube_outside_diameter": "19.05 mm",
    "tube_wall_thickness": "2.11 mm",
    "tube_count": 300,
    "tube_length": "6 m",
    "assembly_temperature": "20 degC",
    "shell_modulus": "200000 MPa",
    "tube_modulus": "190000 MPa",
    "shell_temperature": "80 degC",
    "tube_temperature": "150 degC",
    "shell_expansion_coefficient": "12e-6 1/K",
    "tube_expansion_coefficient": "17e-6 1/K",
}


def test_differential_expansion_equilibrium_and_compatibility():
    r = _run("V-8008", **EXPANSION)
    # Equal and opposite forces.
    assert r["shell_stress"] * r["shell_metal_area"] == pytest.approx(-r["tube_stress"] * r["tube_metal_area"])
    assert r["force_per_tube"] == pytest.approx(abs(r["tube_stress"]) * r["tube_metal_area"] / 300 / 1000)
    # Both parts end up with the same length.
    shell = 12e-6 * 60 + r["shell_stress"] / 200000
    tubes = 17e-6 * 130 + r["tube_stress"] / 190000
    assert shell == pytest.approx(tubes)
    assert r["common_elongation"] == pytest.approx(shell * 6000)
    assert r["shell_stress"] > 0 > r["tube_stress"]
    # Same free expansion on both sides: no force.
    none = _run("V-8008", **{**EXPANSION, "tube_temperature": "80 degC", "tube_expansion_coefficient": "12e-6 1/K"})
    assert none["shell_stress"] == pytest.approx(0, abs=1e-9)


def test_finned_tube_geometry_feeds_fin_efficiency():
    g = _run(
        "V-8504",
        root_diameter="25.4 mm",
        fin_outside_diameter="57.15 mm",
        fin_thickness="0.4 mm",
        fins_per_metre="394 1/m",
    )
    fins = 394 * (math.pi / 2 * (0.05715**2 - 0.0254**2) + math.pi * 0.05715 * 0.0004)
    root = math.pi * 0.0254 * (1 - 394 * 0.0004)
    assert g["fin_area_per_length"] == pytest.approx(fins)
    assert g["root_area_per_length"] == pytest.approx(root)
    assert g["total_area_per_length"] == pytest.approx(fins + root)
    assert g["area_ratio"] == pytest.approx((fins + root) / (math.pi * 0.0254))
    assert g["fin_area_fraction"] == pytest.approx(fins / (fins + root))
    assert g["fin_height"] == pytest.approx(15.875)
    assert "bundle_area" not in g


def test_natural_convection_orientation_and_scaling():
    from calcbasis_mechanical.vessels.v9016_natural_convection import nusselt

    # Documented values of the ht library.
    assert nusselt("vertical_plate", 0.69 * 2.63e9, 0.69, True) == pytest.approx(147.16185223770603)
    assert nusselt("horizontal_cylinder", 0.69 * 2.63e9, 0.69, True) == pytest.approx(139.13493970073597)
    assert nusselt("sphere", 0.7 * 1e7, 0.7, True) == pytest.approx(25.670869440317578)
    assert nusselt("horizontal_plate_up", 5.54 * 3.21e8, 5.54, True) == pytest.approx(181.73121274384457)
    assert nusselt("horizontal_plate_up", 5.54 * 3.21e8, 5.54, False) == pytest.approx(55.44564799362829)
    # A sphere in a fluid at rest tends to pure conduction.
    assert nusselt("sphere", 1e-12, 0.7, True) == pytest.approx(2.0, abs=1e-3)
    air = {
        "characteristic_length": "250 mm",
        "density": "1.127 kg/m**3",
        "dynamic_viscosity": "0.01907 mPa*s",
        "specific_heat": "1007 J/(kg*K)",
        "thermal_conductivity": "0.02662 W/(m*K)",
        "expansion_coefficient": "0.003193358 1/K",
    }
    hot_up = _run(
        "V-9016", geometry="horizontal_plate_up", surface_temperature="60 degC", fluid_temperature="20 degC", **air
    )
    cold_down = _run(
        "V-9016", geometry="horizontal_plate_down", surface_temperature="20 degC", fluid_temperature="60 degC", **air
    )
    cold_up = _run(
        "V-9016", geometry="horizontal_plate_up", surface_temperature="20 degC", fluid_temperature="60 degC", **air
    )
    assert hot_up["heat_transfer_coefficient"] == pytest.approx(cold_down["heat_transfer_coefficient"])
    assert cold_up["nusselt_number"] == pytest.approx(0.27 * cold_up["rayleigh_number"] ** 0.25)
    assert hot_up["rayleigh_number"] == pytest.approx(hot_up["grashof_number"] * hot_up["prandtl_number"])


def test_radiation_special_cases_agree_with_general_formula():
    common = {
        "surface_1_temperature": "100 degC",
        "surface_2_temperature": "20 degC",
        "emissivity_1": 0.8,
        "area_1": "2 m**2",
    }
    enclosed = _run("V-9017", configuration="enclosed_body", emissivity_2=0.3, area_2="5 m**2", **common)
    general = _run("V-9017", configuration="view_factor", emissivity_2=0.3, area_2="5 m**2", view_factor=1, **common)
    assert enclosed["heat_flow"] == pytest.approx(general["heat_flow"])
    plates = _run("V-9017", configuration="parallel_plates", emissivity_2=0.3, **common)
    same_area = _run("V-9017", configuration="enclosed_body", emissivity_2=0.3, area_2="2 m**2", **common)
    assert plates["heat_flux"] == pytest.approx(same_area["heat_flux"])
    small = _run("V-9017", configuration="small_body", **common)
    huge = _run("V-9017", configuration="enclosed_body", emissivity_2=0.3, area_2="2e9 m**2", **common)
    assert small["heat_flow"] == pytest.approx(huge["heat_flow"], rel=1e-8)
    assert small["exchange_factor"] == pytest.approx(0.8)
    # The coefficient returns the flux with the temperature difference, and the flow reverses with the sign.
    assert small["radiation_coefficient"] * 80 == pytest.approx(small["heat_flux"])
    back = _run(
        "V-9017",
        configuration="small_body",
        **{**common, "surface_1_temperature": "20 degC", "surface_2_temperature": "100 degC"},
    )
    assert back["heat_flow"] == pytest.approx(-small["heat_flow"])


def _zone(duty, hot_in, hot_out, cold_in, cold_out, u):
    return {
        "duty": f"{duty} kW",
        "hot_inlet_temperature": f"{hot_in} degC",
        "hot_outlet_temperature": f"{hot_out} degC",
        "cold_inlet_temperature": f"{cold_in} degC",
        "cold_outlet_temperature": f"{cold_out} degC",
        "overall_coefficient": f"{u} W/(m**2*K)",
    }


def test_zone_weighted_difference_is_consistent():
    # Splitting one counterflow exchanger with a constant coefficient into two zones changes nothing.
    whole = _run("V-9014", zones=[_zone(1000, 120, 60, 20, 70, 500)])
    lmtd = _run(
        "V-9002",
        flow_arrangement="counterflow",
        hot_inlet_temperature="120 degC",
        hot_outlet_temperature="60 degC",
        cold_inlet_temperature="20 degC",
        cold_outlet_temperature="70 degC",
    )
    assert whole["weighted_temperature_difference"] == pytest.approx(lmtd["log_mean_temperature_difference"])
    split = _run("V-9014", zones=[_zone(400, 120, 96, 50, 70, 500), _zone(600, 96, 60, 20, 50, 500)])
    assert split["total_area"] == pytest.approx(whole["total_area"])
    assert split["weighted_temperature_difference"] == pytest.approx(whole["weighted_temperature_difference"])
    assert split["mean_overall_coefficient"] == pytest.approx(500)
    three = _run(
        "V-9014",
        zones=[_zone(300, 150, 100, 56, 60, 150), _zone(2400, 100, 100, 24, 56, 900), _zone(300, 100, 40, 20, 24, 400)],
    )
    assert three["total_duty"] == pytest.approx(
        three["mean_overall_coefficient"] * three["total_area"] * three["weighted_temperature_difference"] / 1e3
    )


ANNULUS = {
    "mass_flow": "1.2 kg/s",
    "inner_pipe_outside_diameter": "42.2 mm",
    "outer_pipe_inside_diameter": "62.7 mm",
    "leg_length": "6 m",
    "hairpins": 4,
    "density": "995 kg/m**3",
    "dynamic_viscosity": "0.8 mPa*s",
    "specific_heat": "4180 J/(kg*K)",
    "thermal_conductivity": "0.615 W/(m*K)",
    "roughness": "0.046 mm",
    "return_loss_coefficient": 1,
}


def test_double_pipe_annulus_matches_tube_relations():
    kern = _run("V-9601", heat_transfer_diameter="heated_perimeter", **ANNULUS)
    hyd = _run("V-9601", heat_transfer_diameter="hydraulic", **ANNULUS)
    assert kern["heat_transfer_diameter_value"] == pytest.approx((62.7**2 - 42.2**2) / 42.2)
    assert hyd["heat_transfer_diameter_value"] == pytest.approx(20.5)
    assert kern["reynolds_number"] == pytest.approx(
        hyd["reynolds_number"] * kern["heat_transfer_diameter_value"] / 20.5
    )
    # The pressure drop does not depend on the heat transfer convention.
    assert kern["pressure_drop"] == pytest.approx(hyd["pressure_drop"])
    assert kern["pressure_drop"] == pytest.approx(kern["friction_pressure_drop"] + kern["return_pressure_drop"])
    # A single tube with the bore of the hydraulic diameter and the same mass velocity gives the same Nusselt number.
    flow = 1.2 * (math.pi / 4 * 0.0205**2) / (kern["flow_area"] / 1e6)
    tube = _run(
        "V-9102",
        mass_flow=f"{flow} kg/s",
        tube_outside_diameter="24.5 mm",
        tube_wall_thickness="2 mm",
        tube_count=1,
        tube_passes=1,
        tube_length="6 m",
        dynamic_viscosity="0.8 mPa*s",
        specific_heat="4180 J/(kg*K)",
        thermal_conductivity="0.615 W/(m*K)",
    )
    assert hyd["nusselt_number"] == pytest.approx(tube["nusselt_number"])
    # Two parallel banks: half the velocity, half the path.
    par = _run("V-9601", heat_transfer_diameter="hydraulic", parallel_streams=2, **ANNULUS)
    assert par["velocity"] == pytest.approx(hyd["velocity"] / 2)
    assert par["return_pressure_drop"] == pytest.approx(hyd["return_pressure_drop"] / 8)
    assert par["surface_area"] == pytest.approx(hyd["surface_area"])


def test_tube_count_round_trip_and_trends():
    from calcbasis_mechanical.vessels.v8112_tube_count import CONSTANTS

    tubes = {"tube_outside_diameter": "19.05 mm", "tube_pitch": "23.8125 mm"}
    for layout, table in CONSTANTS.items():
        counts = []
        for passes in table:
            n = _run("V-8112", tube_layout=layout, tube_passes=passes, bundle_diameter="800 mm", **tubes)
            back = _run("V-8112", tube_layout=layout, tube_passes=passes, tube_count=int(n["tube_count"]), **tubes)
            assert 0 <= 800 - back["bundle_diameter"] < 0.5
            assert n["tube_count"] <= n["single_pass_limit"]
            counts.append(n["tube_count"])
        # More passes, fewer tubes.
        assert counts == sorted(counts, reverse=True)
    tri = _run("V-8112", tube_layout="triangular", tube_passes=1, bundle_diameter="800 mm", **tubes)
    square = _run("V-8112", tube_layout="square", tube_passes=1, bundle_diameter="800 mm", **tubes)
    assert 1.10 < tri["tube_count"] / square["tube_count"] < 1.20
    wide = _run(
        "V-8112",
        tube_layout="triangular",
        tube_passes=1,
        bundle_diameter="800 mm",
        tube_outside_diameter="19.05 mm",
        tube_pitch="25.4 mm",
    )
    assert wide["tube_count"] == math.floor(
        tri["tube_count"] * 0 + 0.319 * (800 / 19.05) ** 2.142 * (23.8125 / 25.4) ** 2
    )


SKIRT = {
    "skirt_outside_diameter": "2424 mm",
    "overturning_moment": "1800 kN*m",
    "allowable_tensile_stress": "140 MPa",
    "joint_efficiency": 0.55,
    "allowable_compressive_stress": "90 MPa",
}


def test_skirt_required_thickness_is_fully_utilised():
    for mass in (40000, 120000, 400000):
        need = _run("V-6101", mass=f"{mass} kg", **SKIRT)
        at = _run("V-6101", mass=f"{mass} kg", skirt_thickness=f"{need['required_thickness']} mm", **SKIRT)
        assert max(at["tension_utilisation"], at["compression_utilisation"]) == pytest.approx(1.0)
        # Exact ring section properties differ from the thin-ring ones by (t/D)² only.
        d_o, t = 2424.0, need["required_thickness"]
        d_i = d_o - 2 * t
        area = math.pi / 4 * (d_o**2 - d_i**2)
        modulus = math.pi / 32 * (d_o**4 - d_i**4) / d_o
        exact = 1800e6 / modulus + mass * 9.80665 / area
        assert at["compressive_stress"] == pytest.approx(exact, rel=5e-3)
    # No moment: pure compression W/(π·D·t).
    still = _run("V-6101", mass="120000 kg", skirt_thickness="12 mm", **{**SKIRT, "overturning_moment": "0 kN*m"})
    assert still["compressive_stress"] == pytest.approx(120000 * 9.80665 / (math.pi * 2412 * 12))
    assert still["tensile_stress"] == pytest.approx(-still["compressive_stress"])


def test_anchor_bolt_group_statics():
    # Sum the bolt forces of a rigid base rotating about its centre line: the largest equals 4M/(N·D).
    moment, circle = 1800e6, 2600.0
    for count in (3, 4, 8, 12, 20):
        r = circle / 2
        ys = [r * math.cos(2 * math.pi * i / count) for i in range(count)]
        largest = moment * max(ys) / sum(y * y for y in ys)
        got = _run(
            "V-6104",
            overturning_moment="1800 kN*m",
            mass="0 kg",
            bolt_count=count,
            bolt_circle_diameter="2600 mm",
            allowable_bolt_stress="120 MPa",
        )
        assert got["bolt_tension"] == pytest.approx(largest / 1e3)
    with_weight = _run(
        "V-6104",
        overturning_moment="1800 kN*m",
        mass="40000 kg",
        bolt_count=12,
        bolt_circle_diameter="2600 mm",
        allowable_bolt_stress="120 MPa",
        bolt_root_area="1650.669979 mm**2",
    )
    assert with_weight["utilisation"] == pytest.approx(1.0)


def _wind(height, diameter, pressure):
    return {"height": f"{height} m", "effective_diameter": f"{diameter} mm", "wind_pressure": f"{pressure} Pa"}


def test_wind_sections_agree_with_a_cantilever_and_with_refinement():
    one = _run("V-6304", sections=[_wind(30, 2500, 900)])
    assert one["base_shear"] == pytest.approx(900 * 2.5 * 30 / 1e3)
    assert one["base_moment"] == pytest.approx(900 * 2.5 * 30**2 / 2 / 1e3)
    cut = _run("V-6304", sections=[_wind(30, 2500, 900)], elevation="12 m")
    assert cut["shear"] == pytest.approx(900 * 2.5 * 18 / 1e3)
    assert cut["moment"] == pytest.approx(900 * 2.5 * 18**2 / 2 / 1e3)
    # Cutting the same tower into more sections changes nothing.
    many = _run("V-6304", sections=[_wind(7, 2500, 900), _wind(11, 2500, 900), _wind(12, 2500, 900)], elevation="12 m")
    assert many["moment"] == pytest.approx(cut["moment"])
    assert many["base_moment"] == pytest.approx(one["base_moment"])
    tower = [_wind(10, 3000, 800), _wind(10, 3000, 1000), _wind(10, 2600, 1150)]
    low = _run("V-6304", sections=tower, elevation="10 m")
    base = _run("V-6304", sections=tower)
    # Moment at the base = moment at 10 m + shear at 10 m × 10 m + the first section's own moment.
    assert base["moment"] == pytest.approx(low["moment"] + low["shear"] * 10 + 24.0 * 5)


def test_tube_data_matches_gauge_table_and_section_formulas():
    from calcbasis_mechanical.vessels.v8314_tube_data import BWG

    assert BWG["16"] == 0.065 and BWG["14"] == 0.083 and BWG["18"] == 0.049
    assert list(BWG.values()) == sorted(BWG.values(), reverse=True)
    gauge = _run("V-8314", tube_outside_diameter="19.05 mm", bwg_gauge="14", metal_density="7850 kg/m**3")
    wall = _run("V-8314", tube_outside_diameter="19.05 mm", wall_thickness="2.1082 mm", metal_density="7850 kg/m**3")
    for key, value in gauge.items():
        assert wall[key] == pytest.approx(value)
    assert gauge["inside_diameter"] / 25.4 == pytest.approx(0.584)
    assert gauge["flow_area"] + gauge["metal_area"] == pytest.approx(math.pi / 4 * 19.05**2)
    assert gauge["radius_of_gyration"] == pytest.approx(math.sqrt(19.05**2 + gauge["inside_diameter"] ** 2) / 4)
    # The tube frequency calculation uses the same moment of inertia.
    span = _run(
        "V-8401",
        tube_outside_diameter="19.05 mm",
        tube_wall_thickness="2.1082 mm",
        span_length="1 m",
        end_condition="pinned_pinned",
        elastic_modulus="200000 MPa",
        metal_density="7850 kg/m**3",
        tube_fluid_density="0 kg/m**3",
        shell_fluid_density="0 kg/m**3",
        added_mass_coefficient=1,
    )
    assert span["moment_of_inertia"] == pytest.approx(gauge["moment_of_inertia"])
    assert span["effective_mass_per_length"] == pytest.approx(gauge["mass_per_length"])


def test_tube_frequency_eigenvalues_and_scaling():
    from calcbasis_mechanical.vessels.v8401_tube_natural_frequency import SPANS

    # The eigenvalues solve the frequency equations of the three spans, and K the buckling equations.
    lam, k = SPANS["fixed_pinned"]
    assert math.tan(lam) == pytest.approx(math.tanh(lam), rel=1e-5)
    assert math.tan(k) == pytest.approx(k, rel=1e-5)
    lam, k = SPANS["fixed_fixed"]
    assert math.cos(lam) * math.cosh(lam) == pytest.approx(1.0, rel=1e-4)
    assert k == pytest.approx(2 * math.pi)
    base = {
        "tube_outside_diameter": "19.05 mm",
        "tube_wall_thickness": "2.11 mm",
        "end_condition": "pinned_pinned",
        "elastic_modulus": "200000 MPa",
        "metal_density": "7850 kg/m**3",
        "tube_fluid_density": "995 kg/m**3",
        "shell_fluid_density": "850 kg/m**3",
        "added_mass_coefficient": 1.8,
    }
    short = _run("V-8401", span_length="0.45 m", **base)
    long = _run("V-8401", span_length="0.9 m", **base)
    assert short["natural_frequency"] == pytest.approx(4 * long["natural_frequency"])
    # Tension equal to three times the Euler load doubles the frequency of a pinned span.
    pulled = _run("V-8401", span_length="0.9 m", axial_force=f"{3 * long['euler_load']} kN", **base)
    assert pulled["natural_frequency"] == pytest.approx(2 * long["natural_frequency"])
    assert long["frequency_constant"] == pytest.approx(math.pi**2)


def test_edge_bending_hemisphere_classical_values():
    out = _run(
        "V-2014",
        junction="hemispherical_head",
        pressure="2 MPa",
        mean_radius="1000 mm",
        thickness="10 mm",
        elastic_modulus="200 GPa",
    )
    beta = (3 * 0.91) ** 0.25 / math.sqrt(1000 * 10)
    assert out["edge_shear"] == pytest.approx(2 / (8 * beta))
    assert out["edge_moment"] == pytest.approx(0.0, abs=1e-9)
    # Timoshenko's factors for a cylinder with hemispherical ends, nu = 0.3.
    assert out["meridional_stress_factor"] == pytest.approx(1.293, abs=5e-4)
    assert out["circumferential_stress_factor"] == pytest.approx(1.032, abs=1e-3)
    # The largest bending moment of an edge shear is 0.3224·Q/β.
    bending = 6 * 0.3224 * out["edge_shear"] / beta / 10**2
    assert out["meridional_stress_shell"] - 100.0 == pytest.approx(bending, rel=1e-3)


def test_edge_bending_thickness_step_matches_edge_coefficients():
    # Independent solution with the edge coefficients of a semi-infinite cylinder:
    # w = (Q + β·M)/(2·β³·D), θ = (Q + 2·β·M)/(2·β²·D).
    nu, radius, p, e_mod, t1, t2 = 0.3, 1000.0, 2.0, 2e5, 10.0, 20.0

    def shell(t):
        return (3 * (1 - nu**2)) ** 0.25 / math.sqrt(radius * t), e_mod * t**3 / (12 * (1 - nu**2))

    (b1, d1), (b2, d2) = shell(t1), shell(t2)
    gap = p * radius**2 * (1 - nu / 2) / e_mod * (1 / t2 - 1 / t1)
    a11 = -1 / (2 * b1**3 * d1) - 1 / (2 * b2**3 * d2)
    a12 = 1 / (2 * b1**2 * d1) - 1 / (2 * b2**2 * d2)
    a21 = 1 / (2 * b1**2 * d1) - 1 / (2 * b2**2 * d2)
    a22 = -1 / (b1 * d1) - 1 / (b2 * d2)
    det = a11 * a22 - a12 * a21
    shear, moment = gap * a22 / det, -a21 * gap / det
    out = _run(
        "V-2014",
        junction="thickness_change",
        pressure="2 MPa",
        mean_radius="1000 mm",
        thickness="10 mm",
        adjoining_thickness="20 mm",
        elastic_modulus="200 GPa",
    )
    assert out["edge_shear"] == pytest.approx(abs(shear))
    assert out["edge_moment"] == pytest.approx(abs(moment))
    # The junction moves between the two free growths, nearer to the stiffer shell.
    assert 0.425 < out["junction_displacement"] < 0.85


def _mean_temperature(a, b, t_in, t_out, power):
    # Simpson mean of the steady temperature weighted with r (cylinder, power 1) or r² (sphere, power 2).
    def temperature(r):
        if power == 1:
            return t_out + (t_in - t_out) * math.log(b / r) / math.log(b / a)
        return t_out + (t_in - t_out) * a * (b - r) / (r * (b - a))

    n = 2000
    h = (b - a) / n
    num = den = 0.0
    for i in range(n + 1):
        r = a + i * h
        weight = (1 if i in (0, n) else 4 if i % 2 else 2) * r**power
        num += weight * temperature(r)
        den += weight
    return num / den


@pytest.mark.parametrize(("shape", "power"), [("cylinder", 1), ("sphere", 2)])
@pytest.mark.parametrize("wall", [20.0, 150.0, 400.0])
def test_wall_thermal_stress_equals_mean_minus_surface_temperature(shape, power, wall):
    # With stress-free surfaces the tangential surface stress of a free hollow cylinder or sphere is
    # E·α·(T_mean − T_surface)/(1 − ν); the mean is taken over the cross-section or the volume.
    a, t_in, t_out, e_mod, alpha, nu = 400.0, 260.0, 180.0, 190e3, 13e-6, 0.3
    out = _run(
        "V-2016",
        shape=shape,
        inside_diameter=f"{2 * a} mm",
        thickness=f"{wall} mm",
        inside_temperature=f"{t_in} degC",
        outside_temperature=f"{t_out} degC",
        elastic_modulus="190 GPa",
        expansion_coefficient="13.0e-6 1/K",
    )
    mean = _mean_temperature(a, a + wall, t_in, t_out, power)
    scale = e_mod * alpha / (1 - nu)
    assert out["inside_surface_stress"] == pytest.approx(scale * (mean - t_in), rel=1e-6)
    assert out["outside_surface_stress"] == pytest.approx(scale * (mean - t_out), rel=1e-6)
    assert out["inside_surface_stress"] < 0 < out["outside_surface_stress"]


def test_thick_cylinder_limit_pressures_order_and_thin_limit():
    out = _run(
        "V-2601",
        outside_diameter="300 mm",
        inside_diameter="200 mm",
        yield_strength="400 MPa",
        tensile_strength="600 MPa",
        strain_hardening_exponent=0.15,
    )
    assert out["first_yield_pressure"] < out["full_plastic_pressure"] < out["burst_pressure_faupel"]
    assert out["full_plastic_pressure"] < out["burst_pressure_faupel"] < out["burst_pressure_nadai"]
    assert out["burst_pressure_turner"] < out["burst_pressure_svensson"] < out["burst_pressure_nadai"]
    # Yield strength equal to tensile strength: Faupel reduces to the full-plastic (Nadai) pressure.
    flat = _run(
        "V-2601",
        outside_diameter="300 mm",
        inside_diameter="200 mm",
        yield_strength="500 MPa",
        tensile_strength="500 MPa",
    )
    assert flat["burst_pressure_faupel"] == pytest.approx(flat["full_plastic_pressure"])
    assert flat["burst_pressure_nadai"] == pytest.approx(flat["full_plastic_pressure"])
    # Thin wall: the Tresca collapse pressure tends to σ_y·t/R_mean.
    thin = _run("V-2601", outside_diameter="1010 mm", inside_diameter="1000 mm", yield_strength="300 MPa")
    assert thin["full_plastic_pressure_tresca"] == pytest.approx(300 * 5 / 502.5, rel=1e-4)


def test_cylinder_buckling_formulas_agree():
    from calcbasis_mechanical.piping.p220_external_pressure_buckling import long_tube, von_mises
    from calcbasis_mechanical.vessels.v3013_cylinder_elastic_buckling import critical_length, windenburg_trilling

    e_mod, nu, d = 2e5, 0.3, 1000.0
    worst = 0.0
    for ratio in (50, 100, 200, 500, 1000):
        t = d / ratio
        l_c = critical_length(nu, t, d)
        # At the critical length the short-cylinder formula meets the long-cylinder pressure.
        assert windenburg_trilling(e_mod, nu, t, d, l_c) == pytest.approx(long_tube(e_mod, nu, t, d / 2), rel=0.02)
        for l_over_d in (0.3, 0.5, 1, 2, 4, 8):
            length = l_over_d * d
            if length < l_c:
                p_vm = von_mises(e_mod, nu, t, d / 2, length)[0]
                worst = max(worst, abs(windenburg_trilling(e_mod, nu, t, d, length) / p_vm - 1))
    assert worst < 0.16
    out = _run(
        "V-3013", outside_diameter="2000 mm", thickness="10 mm", unsupported_length="2 m", elastic_modulus="200 GPa"
    )
    assert out["critical_pressure"] == pytest.approx(min(out["short_cylinder_pressure"], out["von_mises_pressure"]))
    assert out["short_cylinder_pressure"] == pytest.approx(out["von_mises_pressure"], rel=0.05)


def test_shell_of_revolution_radii_and_equilibrium():
    from calcbasis_mechanical.vessels.v7109_revolution_shell_membrane import radii, stresses

    blank = dict.fromkeys(
        (
            "semi_major_axis",
            "semi_minor_axis",
            "crown_radius",
            "knuckle_radius",
            "diameter",
            "bend_radius",
            "tube_radius",
            "half_apex_angle",
        )
    )
    a, b = 1000.0, 400.0
    for x in (100.0, 500.0, 900.0):
        v = {**blank, "shape": "ellipsoid", "distance_from_axis": x, "semi_major_axis": a, "semi_minor_axis": b}
        r_theta, r_phi, _ = radii(v)
        # Curvature of the profile z(x) = b·√(1 − x²/a²) by central differences.
        h = 1e-2
        z = [b * math.sqrt(1 - (x + k * h) ** 2 / a**2) for k in (-1, 0, 1)]
        slope, second = (z[2] - z[0]) / (2 * h), (z[2] - 2 * z[1] + z[0]) / h**2
        assert r_phi == pytest.approx((1 + slope**2) ** 1.5 / abs(second), rel=1e-4)
        assert r_theta == pytest.approx(x * math.sqrt(1 + slope**2) / abs(slope), rel=1e-6)
    p, t = 1.5, 12.0
    points = [
        {"shape": "ellipsoid", "distance_from_axis": 700.0, "semi_major_axis": a, "semi_minor_axis": b},
        {
            "shape": "torispherical",
            "distance_from_axis": 960.0,
            "crown_radius": 2000.0,
            "knuckle_radius": 200.0,
            "diameter": 2000.0,
        },
        {"shape": "torus", "distance_from_axis": 230.0, "bend_radius": 300.0, "tube_radius": 100.0},
        {"shape": "torus", "distance_from_axis": 380.0, "bend_radius": 300.0, "tube_radius": 100.0},
    ]
    for point in points:
        meridional, hoop, r_theta, r_phi, _ = stresses(p, t, {**blank, **point})
        assert meridional / r_phi + hoop / r_theta == pytest.approx(p / t)
    # A torus of very large bend radius is a straight tube.
    straight = _run(
        "V-7109",
        shape="torus",
        pressure="1 MPa",
        thickness="5 mm",
        distance_from_axis="1000050 mm",
        bend_radius="1000000 mm",
        tube_radius="100 mm",
    )
    assert straight["meridional_stress"] == pytest.approx(20.0, rel=1e-4)
    assert straight["circumferential_stress"] == pytest.approx(10.0)
    # An ellipsoid with equal semi-axes is a sphere, and V-7109 agrees with V-2001 for a cone.
    ball = _run(
        "V-7109",
        shape="ellipsoid",
        pressure="1 MPa",
        thickness="10 mm",
        distance_from_axis="300 mm",
        semi_major_axis="800 mm",
        semi_minor_axis="800 mm",
    )
    assert ball["meridional_stress"] == pytest.approx(40.0)
    assert ball["circumferential_stress"] == pytest.approx(40.0)
    cone = {"pressure": "1 MPa", "thickness": "10 mm", "half_apex_angle": "25 deg"}
    here = _run("V-7109", shape="cone", distance_from_axis="600 mm", **cone)
    there = _run("V-2001", shape="cone", radius="600 mm", **cone)
    assert here["circumferential_stress"] == pytest.approx(there["circumferential_stress"])
    assert here["meridional_stress"] == pytest.approx(there["meridional_stress"])


def test_pressure_dilation_matches_edge_bending_growths():
    # The free growths used in the junction analysis of V-2014 are the radial growths of V-2015.
    common = {"pressure": "2 MPa", "mean_radius": "1000 mm", "thickness": "10 mm", "elastic_modulus": "200 GPa"}
    cylinder = _run("V-2015", shape="cylinder", length="10 m", **common)
    sphere = _run("V-2015", shape="sphere", **common)
    assert cylinder["radial_growth"] == pytest.approx(2 * 1000**2 * (1 - 0.15) / (2e5 * 10))
    assert sphere["radial_growth"] == pytest.approx(2 * 1000**2 * 0.7 / (2 * 2e5 * 10))
    joint = _run("V-2014", junction="hemispherical_head", **common)
    assert joint["junction_displacement"] == pytest.approx((cylinder["radial_growth"] + sphere["radial_growth"]) / 2)
    # Volume strain of the cylinder from the deformed dimensions, to first order.
    r, length = 995.0, 10000.0
    grown = math.pi * (r * (1 + cylinder["circumferential_strain"])) ** 2 * (length + cylinder["length_growth"])
    assert grown / (math.pi * r**2 * length) - 1 == pytest.approx(cylinder["volume_strain"], rel=1e-3)


def test_cone_development_arc_lengths_and_area():
    out = _run(
        "V-2212",
        large_diameter="2400 mm",
        small_diameter="1200 mm",
        height="1500 mm",
        thickness="12 mm",
        density="7850 kg/m**3",
    )
    theta = math.radians(out["pattern_angle"])
    # The two arcs of the pattern are the two circumferences, and the sector area is the cone area.
    assert out["pattern_outer_radius"] * theta == pytest.approx(math.pi * 2400)
    assert out["pattern_inner_radius"] * theta == pytest.approx(math.pi * 1200)
    sector = theta / 2 * (out["pattern_outer_radius"] ** 2 - out["pattern_inner_radius"] ** 2) / 1e6
    assert out["surface_area"] == pytest.approx(sector)
    assert out["mass"] == pytest.approx(sector * 0.012 * 7850)
    assert out["pattern_angle"] == pytest.approx(360 * math.sin(math.radians(out["half_apex_angle_used"])))


def test_tower_deflection_uniform_and_stepped():
    def row(height, diameter, wall, load):
        return {
            "height": f"{height} m",
            "outside_diameter": f"{diameter} mm",
            "thickness": f"{wall} mm",
            "lateral_load": f"{load} N/m",
        }

    def inertia(diameter, wall):
        return math.pi / 64 * (diameter**4 - (diameter - 2 * wall) ** 4) / 1e12

    e_mod = 200e9
    both = _run("V-6308", sections=[row(30, 2000, 12, 2400)], elastic_modulus="200 GPa", top_force="20 kN")
    i_one = inertia(2000, 12)
    expected = 2400 * 30**4 / (8 * e_mod * i_one) + 20e3 * 30**3 / (3 * e_mod * i_one)
    assert both["top_deflection"] == pytest.approx(expected * 1e3)
    # Splitting a uniform column into sections changes nothing.
    split = _run(
        "V-6308",
        sections=[row(7, 2000, 12, 2400), row(11, 2000, 12, 2400), row(12, 2000, 12, 2400)],
        elastic_modulus="200 GPa",
        top_force="20 kN",
    )
    assert split["top_deflection"] == pytest.approx(both["top_deflection"])
    # Stepped tower against trapezoidal integration of M·(H − z)/(E·I).
    data = [(10, 3000, 16, 2400), (10, 3000, 12, 3000), (10, 2600, 10, 2990)]
    stepped = _run("V-6308", sections=[row(*d) for d in data], elastic_modulus="200 GPa")
    n, total = 30000, 30.0
    dz = total / n
    loads = [0.0] * n  # load per slice, N/m
    stiffness = [0.0] * n
    for k in range(n):
        z = (k + 0.5) * dz
        _, diameter, wall, load = data[min(int(z // 10), 2)]
        loads[k], stiffness[k] = load, e_mod * inertia(diameter, wall)
    shear = moment = deflection = 0.0
    moments = [0.0] * n
    for k in range(n - 1, -1, -1):  # from the top down: moment at mid-slice
        moment += shear * dz / 2 + loads[k] * dz * dz / 8
        moments[k] = moment
        moment += shear * dz / 2 + loads[k] * dz * 3 * dz / 8
        shear += loads[k] * dz
    for k in range(n):
        deflection += moments[k] * (total - (k + 0.5) * dz) / stiffness[k] * dz
    assert stepped["top_deflection"] == pytest.approx(deflection * 1e3, rel=1e-5)
    assert stepped["base_moment"] == pytest.approx(1317.5)


def test_thermal_shock_fraction_limits_and_numerical_check():
    from calcbasis_mechanical.vessels.v7015_thermal_shock import reduction

    assert reduction(1e6) == pytest.approx(1.0, abs=1e-4)
    assert reduction(0.01) == pytest.approx(0.01 / 3.25, rel=0.01)
    values = [reduction(b) for b in (0.2, 0.5, 1, 2, 5, 10, 20, 50)]
    assert values == sorted(values)

    # Explicit finite differences for a plate of half-thickness 1 with convection at the surface: the
    # normalised surface stress is T_surface − T_mean, and its largest value over time is compared.
    def peak(biot, n=40):
        dx = 1.0 / n
        dt = 0.2 * dx * dx
        temp = [0.0] * (n + 1)
        best = 0.0
        for step in range(int(3.0 / dt)):
            new = temp[:]
            for i in range(1, n):
                new[i] = temp[i] + dt / dx**2 * (temp[i + 1] - 2 * temp[i] + temp[i - 1])
            new[0] = temp[0] + dt / dx**2 * 2 * (temp[1] - temp[0])
            new[n] = temp[n] + dt / dx**2 * 2 * (temp[n - 1] - temp[n] + dx * biot * (1 - temp[n]))
            temp = new
            mean = (sum(temp) - 0.5 * (temp[0] + temp[n])) * dx
            stress = temp[n] - mean
            if stress > best:
                best = stress
            elif stress < 0.98 * best and step > 50:
                break
        return best

    for biot in (0.5, 2.0, 10.0):
        assert reduction(biot) == pytest.approx(peak(biot), rel=0.06)


def test_steam_consumption_uses_steam_table_latent_heat():
    out = _run("V-9310", heat_duty="500 kW", steam_pressure="400 kPa", dryness_fraction=1)
    table = _values(api.run_calculation("mechanical/P-123", {"pressure": "400 kPa", "quality": 0}))
    assert out["latent_heat"] == pytest.approx(table["evaporation_enthalpy"])
    assert out["saturation_temperature"] == pytest.approx(table["saturation_temperature"])
    assert out["steam_flow"] == pytest.approx(500 * 3600 / table["evaporation_enthalpy"])
    assert out["condensate_volume_flow"] == pytest.approx(out["steam_flow"] * table["liquid_specific_volume"] * 1000)
    # Published steam tables: h_fg = 2133.8 kJ/kg at 4 bar absolute.
    assert out["latent_heat"] == pytest.approx(2133.8, rel=5e-4)
    wet = _run("V-9310", heat_duty="500 kW", steam_pressure="400 kPa", dryness_fraction=0.9)
    assert wet["steam_flow"] == pytest.approx(out["steam_flow"] / 0.9)


def test_axial_buckling_knockdown_limits_and_cases():
    from calcbasis_mechanical.vessels.v3305_axial_buckling import knockdown

    assert knockdown(1e-9) == pytest.approx(1.0, abs=1e-4)
    axial = [knockdown(x) for x in (50, 100, 300, 1000, 1499)]
    assert axial == sorted(axial, reverse=True) and axial[-1] > 0.15
    for x in (50, 300, 1400):
        assert knockdown(x, "bending") > knockdown(x)
    a = _run("V-3305", load_case="axial_compression", mean_radius="800 mm", thickness="4 mm", elastic_modulus="70 GPa")
    b = _run("V-3305", load_case="bending", mean_radius="800 mm", thickness="4 mm", elastic_modulus="70 GPa")
    assert a["classical_stress"] == pytest.approx(b["classical_stress"])
    assert a["classical_stress"] == pytest.approx(0.6052 * 70e3 * 4 / 800, rel=1e-3)
    # A uniform stress σ on a thin ring gives the force 2πrtσ; a linearly varying one with the same peak gives πr²tσ.
    assert b["buckling_moment"] * 1e6 / (a["buckling_force"] * 1e3) == pytest.approx(
        800 / 2 * b["knockdown_factor"] / a["knockdown_factor"]
    )


def test_base_ring_bearing_integrates_to_the_loads():
    out = _run(
        "V-6107",
        mass="90000 kg",
        overturning_moment="250 kN*m",
        ring_outside_diameter="3000 mm",
        ring_inside_diameter="2600 mm",
    )
    # Integrate the linear pressure over the ring numerically: it must return the weight and the moment.
    n, m = 720, 40
    force = moment = 0.0
    mean, amp = out["weight_pressure"], out["moment_pressure"]
    for i in range(n):
        theta = 2 * math.pi * (i + 0.5) / n
        for j in range(m):
            r = 1300 + 200 * (j + 0.5) / m
            p = mean + amp * r * math.cos(theta) / 1500
            da = r * (2 * math.pi / n) * (200 / m)
            force += p * da
            moment += p * da * r * math.cos(theta)
    assert force == pytest.approx(90000 * 9.80665, rel=1e-6)
    assert moment == pytest.approx(250e6, rel=1e-4)
    assert out["bearing_stress"] == pytest.approx(mean + amp)


def test_leg_loads_match_a_rigid_body_solution_in_the_worst_direction():
    for count in (3, 4, 6, 8):
        out = _run(
            "V-6201", mass="6000 kg", leg_count=count, leg_circle_diameter="1800 mm", overturning_moment="25 kN*m"
        )
        # Rigid vessel on equal springs: leg load = W/N + M·x_i/Σx²; scan the direction of the moment.
        worst = least = None
        for k in range(720):
            phi = 2 * math.pi * k / 720
            xs = [900 * math.cos(2 * math.pi * i / count - phi) for i in range(count)]
            sxx = sum(x * x for x in xs)
            loads = [6000 * 9.80665 / count + 25e6 * x / sxx for x in xs]
            worst = max(loads) if worst is None else max(worst, max(loads))
            least = min(loads) if least is None else min(least, min(loads))
        assert out["maximum_leg_load"] * 1e3 == pytest.approx(worst, rel=1e-9)
        assert out["minimum_leg_load"] * 1e3 == pytest.approx(least, rel=1e-9)


def test_nucleate_boiling_is_consistent_between_superheat_and_flux():
    water = dict(pressure="500 kPa", critical_pressure="22064 kPa", molar_mass="18.015 g/mol")
    for method in ("mostinski", "cooper"):
        a = _run("V-9304", method=method, wall_superheat="8 delta_degC", **water)
        b = _run("V-9304", method=method, heat_flux=f"{a['heat_flux']} kW/m**2", **water)
        assert b["wall_superheat_result"] == pytest.approx(8.0)
        assert b["heat_transfer_coefficient"] == pytest.approx(a["heat_transfer_coefficient"])
        assert a["heat_flux"] * 1e3 == pytest.approx(a["heat_transfer_coefficient"] * 8.0)
    props = dict(
        liquid_density="958 kg/m**3",
        vapour_density="0.6 kg/m**3",
        liquid_viscosity="0.28 mPa*s",
        liquid_conductivity="0.68 W/(m*K)",
        liquid_specific_heat="4217 J/(kg*K)",
        latent_heat="2257 kJ/kg",
        surface_tension="58.9 mN/m",
        surface_fluid_coefficient=0.013,
        prandtl_exponent=1.0,
    )
    a = _run("V-9304", method="rohsenow", wall_superheat="10 delta_degC", **props)
    b = _run("V-9304", method="rohsenow", wall_superheat="20 delta_degC", **props)
    assert b["heat_flux"] == pytest.approx(8 * a["heat_flux"])  # cube law
    c = _run("V-9304", method="rohsenow", heat_flux=f"{a['heat_flux']} kW/m**2", **props)
    assert c["wall_superheat_result"] == pytest.approx(10.0)
    # A rougher surface boils better in Cooper's correlation.
    rough = _run("V-9304", method="cooper", wall_superheat="8 delta_degC", surface_roughness="5 um", **water)
    smooth = _run("V-9304", method="cooper", wall_superheat="8 delta_degC", **water)
    assert rough["heat_transfer_coefficient"] > smooth["heat_transfer_coefficient"]


def test_critical_heat_flux_constants_and_bundle_factor():
    from calcbasis_mechanical.vessels.v9305_critical_heat_flux import cylinder_constant

    # The two branches of the cylinder constant meet near R' = 1.17 (0.123·1.17^-0.25 = 0.1183).
    assert cylinder_constant(1.17) == pytest.approx(0.118, rel=0.01)
    assert cylinder_constant(0.2) > cylinder_constant(1.0) > 0.118
    water = dict(
        latent_heat="2257 kJ/kg",
        liquid_density="957.9 kg/m**3",
        vapour_density="0.5956 kg/m**3",
        surface_tension="58.9 mN/m",
    )
    plate = _run("V-9305", method="zuber", zuber_constant=0.149, **water)
    # Water at 1 atm: the well-known peak heat flux of about 1.26 MW/m² with the flat-plate constant.
    assert plate["critical_heat_flux"] == pytest.approx(1260, rel=0.02)
    tube = _run("V-9305", method="horizontal_tube", tube_outside_diameter="25 mm", **water)
    assert tube["critical_heat_flux"] == pytest.approx(plate["critical_heat_flux"] * 0.118 / 0.149)
    small = _run(
        "V-9305",
        method="horizontal_tube",
        tube_outside_diameter="25 mm",
        bundle_diameter="300 mm",
        tube_count=30,
        **water,
    )
    large = _run(
        "V-9305",
        method="horizontal_tube",
        tube_outside_diameter="25 mm",
        bundle_diameter="1200 mm",
        tube_count=900,
        **water,
    )
    assert small["bundle_factor"] == 1.0
    assert large["bundle_factor"] == pytest.approx(3.1 * 1200 / (900 * 25))
    assert large["bundle_critical_heat_flux"] == pytest.approx(tube["critical_heat_flux"] * large["bundle_factor"])


def test_lifting_moments_match_numerical_integration_and_optimum_overhang():
    from calcbasis_mechanical.vessels.v6603_lifting_bending import moments

    weight, length, a, b = 1000.0, 10.0, 1.5, 3.0
    r1, r2, m1, m2, m_span = moments(weight, length, a, b)
    assert r1 + r2 == pytest.approx(weight)
    assert r1 * a + r2 * (length - b) == pytest.approx(weight * length / 2)
    # Integrate the shear along the beam and compare the moment diagram.
    n = 20000
    w = weight / length
    shear = moment = 0.0
    largest = 0.0
    at_first = at_second = None
    for i in range(n):
        x = (i + 0.5) * length / n
        if at_first is None and x > a:
            at_first = moment
            shear += r1
        if at_second is None and x > length - b:
            at_second = moment
            shear += r2
        shear -= w * length / n
        moment += shear * length / n
        if a < x < length - b:
            largest = max(largest, moment)
    assert at_first == pytest.approx(m1, rel=2e-3)
    assert at_second == pytest.approx(m2, rel=2e-3)
    assert largest == pytest.approx(m_span, rel=2e-3)
    # Equal overhangs of 0.2071·L make the hogging and sagging moments equal.
    c = (math.sqrt(2.0) - 1.0) / 2.0 * length
    _, _, m1, _, m_span = moments(weight, length, c, c)
    assert -m1 == pytest.approx(m_span)
    out = _run(
        "V-6603",
        mass="1000 kg",
        length="10 m",
        first_lift_position="0 m",
        outside_diameter="500 mm",
        thickness="5 mm",
        dynamic_factor=2.0,
    )
    assert out["largest_moment"] == pytest.approx(2.0 * 1000 * 9.80665 * 10 / 8 / 1e3)


def test_saddle_friction_and_mass_summary_basics():
    out = _run("V-6010", sliding_saddle_load="150 kN", friction_coefficient=0.1, saddle_height="900 mm", bolt_count=4)
    assert out["friction_force"] == pytest.approx(15.0)
    assert out["saddle_moment"] == pytest.approx(13.5)
    assert out["shear_per_bolt"] == pytest.approx(3.75)
    assert "thermal_movement" not in out
    parts = [
        {"mass": "2000 kg", "elevation": "1000 mm", "offset": "0 mm"},
        {"mass": "6000 kg", "elevation": "5000 mm", "offset": "200 mm"},
    ]
    one = _run("V-6502", parts=parts)
    assert one["centre_of_gravity_elevation"] == pytest.approx(4000.0)
    assert one["centre_of_gravity_offset"] == pytest.approx(150.0)
    assert one["eccentric_moment"] == pytest.approx(6000 * 9.80665 * 0.2 / 1e3)
    # The order of the parts does not matter, and shifting the datum shifts the result by the same amount.
    two = _run("V-6502", parts=parts[::-1])
    assert two["centre_of_gravity_elevation"] == pytest.approx(one["centre_of_gravity_elevation"])
    shifted = [dict(p, elevation=f"{float(p['elevation'].split()[0]) + 500} mm") for p in parts]
    assert _run("V-6502", parts=shifted)["centre_of_gravity_elevation"] == pytest.approx(4500.0)


def test_tube_condensation_limits():
    base = dict(
        mass_flow="0.05 kg/s",
        tube_inside_diameter="20 mm",
        liquid_viscosity="0.2 mPa*s",
        liquid_conductivity="0.1 W/(m*K)",
        liquid_specific_heat="2500 J/(kg*K)",
        liquid_density="600 kg/m**3",
        vapour_density="10 kg/m**3",
        pressure="500 kPa",
        critical_pressure="4000 kPa",
    )
    # At x = 0 Boyko-Kruzhilin is single-phase flow with 0.021·Re^0.8·Pr^0.43, and Shah is Dittus-Boelter.
    liquid = _run("V-9302", method="boyko_kruzhilin", vapour_quality=0, **base)
    re, pr = liquid["liquid_only_reynolds_number"], liquid["liquid_prandtl_number"]
    assert re == pytest.approx(0.05 / (math.pi / 4 * 0.02**2) * 0.02 / 0.2e-3)
    assert liquid["heat_transfer_coefficient"] == pytest.approx(0.021 * re**0.8 * pr**0.43 * 0.1 / 0.02)
    shah0 = _run("V-9302", method="shah", vapour_quality=0, **base)
    assert shah0["heat_transfer_coefficient"] == pytest.approx(0.023 * re**0.8 * pr**0.4 * 0.1 / 0.02)
    # More vapour, more shear: every method rises with quality over the middle range.
    for method in ("shah", "akers", "boyko_kruzhilin"):
        values = [
            _run("V-9302", method=method, vapour_quality=x, **base)["heat_transfer_coefficient"]
            for x in (0.1, 0.3, 0.6, 0.9)
        ]
        assert values == sorted(values)
    # The three methods agree within a factor of two at mid quality for this hydrocarbon-like fluid.
    mid = [
        _run("V-9302", method=m, vapour_quality=0.5, **base)["heat_transfer_coefficient"]
        for m in ("shah", "akers", "boyko_kruzhilin")
    ]
    assert max(mid) / min(mid) < 2.0


def test_plate_exchanger_correlation_and_geometry():
    from calcbasis_mechanical.vessels.v9501_plate_heat_transfer import enlargement_factor, friction_factor, nusselt

    # fluids.geometry.PlateExchanger(amplitude=5e-4, wavelength=3.7e-3) documents an enlargement of 1.16119.
    assert enlargement_factor(1.0, 3.7) == pytest.approx(1.16119, abs=1e-5)
    assert enlargement_factor(1e-9, 10.0) == pytest.approx(1.0)
    # Martin's own approximation of the same integral.
    x = math.pi * 3.0 / 11.0
    approx = (1 + math.sqrt(1 + x * x) + 4 * math.sqrt(1 + x * x / 2)) / 6
    assert enlargement_factor(3.0, 11.0) == pytest.approx(approx, rel=3e-3)
    # ht documentation values.
    assert friction_factor(20000, 45) == pytest.approx(0.7818916308365043)
    assert nusselt(2000.0, 0.7, 45.0) == pytest.approx(30.427601053757)
    # Steeper corrugations: more friction and more heat transfer.
    assert friction_factor(3000, 30) < friction_factor(3000, 45) < friction_factor(3000, 60)
    assert nusselt(3000, 4, 30) < nusselt(3000, 4, 60)
    common = dict(
        mass_flow="8 kg/s",
        channel_count=20,
        plate_width="400 mm",
        channel_gap="3 mm",
        chevron_angle="60 deg",
        enlargement_factor=1.2,
        density="1000 kg/m**3",
        viscosity="0.8 mPa*s",
    )
    heat = _run("V-9501", conductivity="0.6 W/(m*K)", specific_heat="4180 J/(kg*K)", **common)
    drop = _run("V-9502", port_length="1.0 m", **common)
    assert heat["friction_factor"] == pytest.approx(drop["friction_factor"])
    u = 8 / (1000 * 20 * 0.003 * 0.4)
    assert drop["channel_velocity"] == pytest.approx(u)
    assert drop["channel_pressure_drop"] * 1e3 == pytest.approx(
        drop["friction_factor"] * 1.0 / 0.005 * 1000 * u * u / 2
    )
    twice = _run("V-9502", port_length="1.0 m", pass_count=2, **common)
    assert twice["channel_pressure_drop"] == pytest.approx(2 * drop["channel_pressure_drop"])


def test_rectangular_plate_series_and_table():
    from calcbasis_mechanical.vessels.v2312_rectangular_plate import clamped_coefficients, navier_centre

    # Timoshenko and Woinowsky-Krieger, table for simply supported plates, ν = 0.3.
    w, m_short, m_long = navier_centre(1.0, 0.3)
    assert w == pytest.approx(0.00406, rel=2e-3)
    assert m_short == pytest.approx(0.0479, rel=2e-3) and m_long == pytest.approx(m_short)
    w, m_short, m_long = navier_centre(2.0, 0.3)
    assert w == pytest.approx(0.01013, rel=1e-3)
    assert m_short == pytest.approx(0.1017, rel=1e-3) and m_long == pytest.approx(0.0464, rel=2e-3)
    # A very long plate is a simply supported beam strip: w = 5·q·b⁴/(384·D), M = q·b²/8.
    w, m_short, _ = navier_centre(8.0, 0.3)
    assert w == pytest.approx(5 / 384, rel=1e-3) and m_short == pytest.approx(1 / 8, rel=2e-3)
    # Clamped: square plate M_edge = 0.0513·q·a² and w = 0.00126·q·a⁴/D; long strip q·b²/12 and q·b⁴/(384·D).
    edge, centre, alpha = clamped_coefficients(1.0)
    assert edge == pytest.approx(6 * 0.0513, rel=1e-3) and centre == pytest.approx(6 * 0.0231, rel=2e-3)
    assert alpha == pytest.approx(0.00126 * 12 * 0.91, rel=5e-3)
    edge, centre, alpha = clamped_coefficients(5.0)
    assert edge == pytest.approx(0.5) and centre == pytest.approx(0.25)
    assert alpha == pytest.approx(12 * 0.91 / 384, rel=2e-3)
    values = [clamped_coefficients(r)[0] for r in (1.0, 1.1, 1.3, 1.5, 1.7, 1.9, 2.0, 2.5)]
    assert values == sorted(values)
    # Clamping the edges lowers the deflection by a factor of about 3 to 5.
    common = dict(
        long_side="900 mm", short_side="600 mm", thickness="8 mm", pressure="20 kPa", elastic_modulus="200 GPa"
    )
    free = _run("V-2312", edges="simply_supported", **common)
    held = _run("V-2312", edges="clamped", **common)
    assert 3.0 < free["maximum_deflection"] / held["maximum_deflection"] < 5.0
    assert held["centre_stress_short_span"] < free["centre_stress_short_span"]


def test_exchanger_mass_adds_up():
    out = _run(
        "V-8319",
        shell_outside_diameter="500 mm",
        shell_thickness="8 mm",
        shell_length="4 m",
        tube_outside_diameter="25 mm",
        tube_wall_thickness="2 mm",
        tube_count=100,
        tube_length="4 m",
        shell_density="7850 kg/m**3",
        tube_density="8900 kg/m**3",
        other_parts_mass="500 kg",
    )
    assert out["empty_mass"] == pytest.approx(out["shell_mass"] + out["tube_mass"] + 500)
    assert out["tube_mass"] == pytest.approx(100 * math.pi / 4 * (0.025**2 - 0.021**2) * 4 * 8900)
    assert out["tube_side_volume"] + out["shell_side_volume"] + out["tube_mass"] / 8900 == pytest.approx(
        math.pi / 4 * 0.484**2 * 4
    )
    assert out["flooded_mass"] - out["empty_mass"] == pytest.approx(
        1000 * (out["tube_side_volume"] + out["shell_side_volume"])
    )
    assert out["heat_transfer_area"] == pytest.approx(100 * math.pi * 0.025 * 4)


def test_flow_boiling_parts_and_trends():
    base = dict(
        mass_flow="0.1 kg/s",
        tube_inside_diameter="20 mm",
        liquid_density="800 kg/m**3",
        vapour_density="5 kg/m**3",
        liquid_viscosity="0.3 mPa*s",
        vapour_viscosity="0.01 mPa*s",
        liquid_conductivity="0.12 W/(m*K)",
        liquid_specific_heat="2400 J/(kg*K)",
        latent_heat="350 kJ/kg",
        surface_tension="18 mN/m",
        saturation_pressure_difference="30 kPa",
        wall_superheat="6 delta_degC",
    )
    for variant in ("chen_edelstein", "chen_bennett"):
        out = _run("V-9306", variant=variant, vapour_quality=0.1, **base)
        assert out["heat_transfer_coefficient"] == pytest.approx(out["convective_part"] + out["nucleate_part"])
        assert 0.0 < out["suppression_factor"] < 1.0 and out["two_phase_factor"] > 1.0
        assert out["heat_flux"] * 1e3 == pytest.approx(out["heat_transfer_coefficient"] * 6.0)
        # More vapour: the Martinelli parameter falls, the convective factor rises, nucleate boiling is suppressed more.
        more = _run("V-9306", variant=variant, vapour_quality=0.4, **base)
        assert more["martinelli_parameter"] < out["martinelli_parameter"]
        assert more["two_phase_factor"] > out["two_phase_factor"]
        assert more["suppression_factor"] < out["suppression_factor"]
    x, expected = 0.1, (0.9 / 0.1) ** 0.9 * (5 / 800) ** 0.5 * (0.3 / 0.01) ** 0.1
    assert _run("V-9306", variant="chen_edelstein", vapour_quality=x, **base)["martinelli_parameter"] == pytest.approx(
        expected
    )


def test_air_side_geometry_and_scaling():
    geo = dict(
        root_diameter="25.4 mm",
        fin_height="15.9 mm",
        fin_thickness="0.406 mm",
        fin_pitch="2.309 mm",
        transverse_pitch="60.33 mm",
        longitudinal_pitch="52.07 mm",
        air_density="1.161 kg/m**3",
        air_viscosity="0.0185 mPa*s",
    )
    heat = _run(
        "V-9403",
        face_velocity="3 m/s",
        air_conductivity="0.0263 W/(m*K)",
        air_specific_heat="1007 J/(kg*K)",
        fin_conductivity="205 W/(m*K)",
        **geo,
    )
    # Surface ratio of the same bundle from the fluids library class AirCooledExchanger: 23.6135.
    assert heat["area_ratio"] == pytest.approx(23.613511660977412, rel=1e-9)
    assert heat["maximum_velocity"] == pytest.approx(3 / ((60.33 - 25.4 - 2 * 15.9 * 0.406 / 2.309) / 60.33))
    assert 0.0 < heat["fin_efficiency"] < 1.0
    assert heat["bare_tube_coefficient"] < heat["heat_transfer_coefficient"] * heat["area_ratio"]
    fast = _run(
        "V-9403", face_velocity="6 m/s", air_conductivity="0.0263 W/(m*K)", air_specific_heat="1007 J/(kg*K)", **geo
    )
    assert fast["heat_transfer_coefficient"] / heat["heat_transfer_coefficient"] == pytest.approx(2**0.681)
    four = _run("V-9404", face_velocity="3 m/s", tube_rows=4, **geo)
    eight = _run("V-9404", face_velocity="3 m/s", tube_rows=8, **geo)
    head = 1.161 * four["maximum_velocity"] ** 2 / 2
    assert eight["pressure_drop"] - four["pressure_drop"] == pytest.approx(4 * four["row_loss_coefficient"] * head)
    assert four["contraction_ratio"] == pytest.approx(3 / four["maximum_velocity"])
    # A close row pitch makes the diagonal gaps the smallest flow area.
    wide = dict(geo, transverse_pitch="100 mm", longitudinal_pitch="30 mm")
    tight = _run("V-9404", face_velocity="3 m/s", tube_rows=4, **wide)
    blocked = 25.4 + 2 * 15.9 * 0.406 / 2.309
    assert tight["maximum_velocity"] == pytest.approx(3 * 100 / (2 * (math.hypot(30, 50) - blocked)))
    assert tight["maximum_velocity"] > 3 * 100 / (100 - blocked)


def test_batch_16_weights_saddles_tube_bank_agitated_vessel():
    # V-1017: the three cases share the installed parts.
    parts = [{"mass": "8000 kg", "elevation": "4000 mm"}, {"mass": "1500 kg", "elevation": "1000 mm"}]
    weights = _run(
        "V-1017",
        parts=parts,
        operating_contents_mass="6000 kg",
        operating_contents_elevation="3000 mm",
        test_liquid_mass="20000 kg",
        test_liquid_elevation="4200 mm",
    )
    assert weights["operating_mass"] - weights["empty_mass"] == pytest.approx(6000)
    assert weights["test_centre_of_gravity"] == pytest.approx((8000 * 4000 + 1500 * 1000 + 20000 * 4200) / 29500)
    assert weights["empty_weight"] == pytest.approx(9500 * 9.80665 / 1e3)
    # V-6002: at the balanced distance V-6001 returns equal moments; a plain beam balances at 0.2071 L.
    vessel = dict(total_mass="60000 kg", tangent_length="12 m", shell_diameter="2400 mm", head_depth="600 mm")
    place = _run("V-6002", **vessel)
    check = _run("V-6001", saddle_distance=f"{place['balanced_distance']} m", **vessel)
    assert check["moment_at_saddle"] == pytest.approx(check["moment_at_midspan"], rel=1e-9)
    assert check["moment_at_saddle"] == pytest.approx(place["balanced_moment"], rel=1e-9)
    near = _run("V-6001", saddle_distance="0.6 m", **vessel)
    assert near["moment_at_midspan"] == pytest.approx(place["stiffened_midspan_moment"])
    beam = _run("V-6002", total_mass="1000 kg", tangent_length="12 m", shell_diameter="10 mm", head_depth="0 mm")
    assert beam["balanced_ratio"] == pytest.approx((math.sqrt(2) - 1) / 2, rel=1e-5)
    # V-9204: the loss is proportional to the number of rows; V_max agrees with V-9203.
    bank = dict(
        approach_velocity="6 m/s",
        tube_outside_diameter="16.4 mm",
        transverse_pitch="31.3 mm",
        longitudinal_pitch="34.3 mm",
        arrangement="staggered",
        density="1.217 kg/m**3",
        dynamic_viscosity="0.01802 mPa*s",
    )
    seven = _run("V-9204", tube_rows=7, **bank)
    fourteen = _run("V-9204", tube_rows=14, **bank)
    assert fourteen["pressure_drop"] == pytest.approx(2 * seven["pressure_drop"])
    assert seven["pressure_drop"] == pytest.approx(seven["velocity_heads"] * 1.217 * seven["maximum_velocity"] ** 2 / 2)
    heat = _run("V-9203", tube_rows=7, specific_heat="1007 J/(kg*K)", thermal_conductivity="0.0253 W/(m*K)", **bank)
    assert heat["maximum_velocity"] == pytest.approx(seven["maximum_velocity"])
    assert heat["reynolds_number"] == pytest.approx(seven["reynolds_number"])
    # The digitised Zukauskas charts (ht.dP_Zukauskas) give 235.2 Pa for this bank; Jakob is within 6 %.
    assert seven["pressure_drop"] == pytest.approx(235.2, rel=0.06)
    # V-9603: h scales with N^(2/3) inside one range; the anchor changes constants at Re 300.
    stirred = dict(
        impeller_diameter="600 mm",
        vessel_diameter="1800 mm",
        density="1000 kg/m**3",
        dynamic_viscosity="1 mPa*s",
        specific_heat="4180 J/(kg*K)",
        thermal_conductivity="0.6 W/(m*K)",
    )
    slow = _run("V-9603", impeller="paddle", speed="20 rpm", **stirred)
    fast = _run("V-9603", impeller="paddle", speed="40 rpm", **stirred)
    assert fast["heat_transfer_coefficient"] / slow["heat_transfer_coefficient"] == pytest.approx(2 ** (2 / 3))
    assert slow["reynolds_number"] == pytest.approx(1000 * (20 / 60) * 0.36 / 1e-3)
    thick = dict(stirred, impeller_diameter="1700 mm", dynamic_viscosity="5000 mPa*s")
    assert _run("V-9603", impeller="anchor", speed="30 rpm", **thick)["reynolds_exponent"] == 0.5
    assert _run("V-9603", impeller="anchor", speed="60 rpm", **thick)["reynolds_exponent"] == pytest.approx(2 / 3)
    # V-9605: outside coefficient is 0.87/0.36·Re^(0.62 − 2/3) times the paddle wall coefficient.
    coil = _run(
        "V-9605",
        speed="40 rpm",
        coil_mass_flow="2 kg/s",
        coil_tube_inside_diameter="40 mm",
        coil_diameter="1400 mm",
        coil_fluid_viscosity="0.8 mPa*s",
        coil_fluid_specific_heat="4180 J/(kg*K)",
        coil_fluid_conductivity="0.62 W/(m*K)",
        **stirred,
    )
    ratio = 0.87 / 0.36 * fast["reynolds_number"] ** (0.62 - 2 / 3)
    assert coil["outside_coefficient"] == pytest.approx(ratio * fast["heat_transfer_coefficient"])
    assert coil["inside_coefficient"] == pytest.approx(1.1 * coil["straight_tube_coefficient"])
    # Schmidt's correlation for the same coil (ht.helical_turbulent_Nu_Schmidt) gives 6267 W/(m²·K).
    assert coil["inside_coefficient"] == pytest.approx(6267.2, rel=0.08)
    assert coil["critical_reynolds_number"] == pytest.approx(6359.577443831724)


def test_batch_17_attachments_air_cooler_plate_pack_tank_heating():
    # V-1018: items add up; without the optional items only the shell insulation remains.
    base = dict(
        shell_outside_diameter="2000 mm",
        insulated_length="10 m",
        insulation_thickness="100 mm",
        insulation_density="120 kg/m**3",
    )
    bare = _run("V-1018", **base)
    assert bare["insulation_mass"] == pytest.approx(math.pi / 4 * (2.2**2 - 2.0**2) * 10 * 120)
    assert bare["total_mass"] == pytest.approx(bare["insulation_mass"])
    full = _run("V-1018", platform_area="12 m**2", platform_unit_mass="200 kg/m**2", **base)
    assert full["total_mass"] - bare["total_mass"] == pytest.approx(2400)
    # V-9401: the result satisfies both the heat balance of the air and the rate equation.
    cooler = _run(
        "V-9401",
        heat_duty="2000 kW",
        hot_inlet_temperature="120 degC",
        hot_outlet_temperature="60 degC",
        air_inlet_temperature="35 degC",
        overall_coefficient="450 W/(m**2*K)",
        correction_factor=0.95,
        face_velocity="3 m/s",
        tube_rows=4,
        tube_outside_diameter="25.4 mm",
        transverse_pitch="63.5 mm",
        tube_length="9 m",
    )
    t2 = cooler["air_outlet_temperature"]
    lmtd = ((120 - t2) - (60 - 35)) / math.log((120 - t2) / (60 - 35))
    assert cooler["bare_tube_area"] == pytest.approx(2.0e6 / (450 * 0.95 * lmtd), rel=1e-8)
    assert cooler["mean_temperature_difference"] == pytest.approx(0.95 * lmtd, rel=1e-8)
    assert cooler["bare_tube_area"] == pytest.approx(4 * math.pi * 25.4 / 63.5 * cooler["face_area"])
    rho = 101325 / (287.05 * 308.15)
    assert cooler["air_mass_flow"] == pytest.approx(cooler["face_area"] * rho * 3)
    cp = 2.0e6 / (cooler["air_mass_flow"] * (t2 - 35))
    assert 1004 < cp < 1010
    assert cooler["tube_count"] * math.pi * 0.0254 * 9 == pytest.approx(cooler["bare_tube_area"])
    # V-9503: the pack is odd, has N − 1 channels shared equally, and covers the area.
    plate = dict(
        hot_inlet_temperature="80 degC",
        hot_outlet_temperature="50 degC",
        cold_inlet_temperature="30 degC",
        cold_outlet_temperature="60 degC",
        overall_coefficient="4000 W/(m**2*K)",
        plate_area="0.5 m**2",
    )
    for duty in (5, 120, 500, 1333):
        for passes in (1, 2, 3):
            pack = _run("V-9503", heat_duty=f"{duty} kW", correction_factor=0.9, passes=passes, **plate)
            assert pack["total_plates"] % 2 == 1
            assert pack["channels_per_side"] == (pack["total_plates"] - 1) / 2
            assert pack["channels_per_side"] == passes * pack["channels_per_pass"]
            assert pack["installed_area"] >= pack["required_area"]
            assert pack["required_area"] == pytest.approx(duty * 1e3 / (4000 * 0.9 * 20))
    # V-9606 uses the same relation as V-9016 for a horizontal cylinder.
    oil = dict(
        density="870 kg/m**3",
        dynamic_viscosity="12 mPa*s",
        specific_heat="2000 J/(kg*K)",
        thermal_conductivity="0.13 W/(m*K)",
        expansion_coefficient="0.0007 1/K",
    )
    coil = _run(
        "V-9606",
        heat_duty="50 kW",
        tube_outside_diameter="60.3 mm",
        surface_temperature="120 degC",
        liquid_temperature="50 degC",
        **oil,
    )
    free = _run(
        "V-9016",
        geometry="horizontal_cylinder",
        characteristic_length="60.3 mm",
        surface_temperature="120 degC",
        fluid_temperature="50 degC",
        **oil,
    )
    assert coil["heat_transfer_coefficient"] == pytest.approx(free["heat_transfer_coefficient"])
    assert coil["required_area"] * coil["heat_flux"] == pytest.approx(50)
    # V-9607: insulation satisfies the surface balance; more insulation loses less; the bottom is 2·D·k·ΔT.
    tank = dict(
        tank_diameter="12 m",
        shell_height="10 m",
        liquid_temperature="60 degC",
        ambient_temperature="5 degC",
        emissivity=0.9,
        ground_conductivity="1.5 W/(m*K)",
        ground_temperature="10 degC",
    )
    thin = _run("V-9607", wall_insulation_thickness="50 mm", insulation_conductivity="0.045 W/(m*K)", **tank)
    thick = _run("V-9607", wall_insulation_thickness="100 mm", insulation_conductivity="0.045 W/(m*K)", **tank)
    flux = (60 - thin["wall_surface_temperature"]) * 0.045 / 0.05
    assert flux == pytest.approx(thin["wall_coefficient"] * (thin["wall_surface_temperature"] - 5), rel=1e-9)
    assert thin["wall_heat_loss"] == pytest.approx(flux * math.pi * 12 * 10 / 1e3)
    assert thick["wall_heat_loss"] < thin["wall_heat_loss"]
    assert thin["bottom_heat_loss"] == pytest.approx(2 * 12 * 1.5 * 50 / 1e3)
    assert thin["total_heat_loss"] == pytest.approx(
        thin["wall_heat_loss"] + thin["roof_heat_loss"] + thin["bottom_heat_loss"]
    )
    windy = _run("V-9607", wind_speed="10 m/s", **tank)
    calm = _run("V-9607", **tank)
    assert windy["wall_heat_loss"] > calm["wall_heat_loss"]
    assert calm["wall_surface_temperature"] == 60


def test_batch_18_mawp_summary_remaining_life_longitudinal_vortex_larson_miller():
    # V-1311: order of the rows does not matter; the limiting row follows the component.
    rows = [
        {"component_mawp": "1.25 MPa", "static_head": "0 kPa"},
        {"component_mawp": "1.21 MPa", "static_head": "45 kPa"},
        {"component_mawp": "1.30 MPa", "static_head": "98 kPa"},
    ]
    first = _run("V-1311", components=rows)
    swapped = _run("V-1311", components=rows[::-1])
    assert first["vessel_mawp"] == pytest.approx(1.165)
    assert swapped["vessel_mawp"] == pytest.approx(first["vessel_mawp"])
    assert (first["limiting_component"], swapped["limiting_component"]) == (2, 2)
    assert first["margin_to_next"] == pytest.approx(1.202 - 1.165)

    # V-1314: interval rules at the 4-year and 20-year break points.
    def life(actual):
        return _run(
            "V-1314",
            actual_thickness=f"{actual} mm",
            previous_thickness=f"{actual + 1} mm",
            years_between_readings="5 year",
            required_thickness="8 mm",
        )

    assert life(8.6)["remaining_life"] == pytest.approx(3.0)
    assert life(8.6)["inspection_interval"] == pytest.approx(2.0)
    assert life(8.3)["inspection_interval"] == pytest.approx(1.5)
    assert life(9.0)["inspection_interval"] == pytest.approx(2.5)
    assert life(11.0)["inspection_interval"] == pytest.approx(7.5)
    assert life(13.0)["inspection_interval"] == pytest.approx(10.0)
    assert life(8.0)["remaining_life"] == 0
    # V-2011: bending cancels in the mean; pressure alone gives half the hoop membrane stress on D_m.
    load = dict(inside_diameter="2000 mm", thickness="12 mm")
    both = _run("V-2011", pressure="1 MPa", axial_force="-400 kN", bending_moment="1500 kN*m", **load)
    mean = (both["tension_side_stress"] + both["compression_side_stress"]) / 2
    assert mean == pytest.approx(both["pressure_stress"] + both["axial_stress"])
    assert both["pressure_stress"] == pytest.approx(1.0 * 2012 / (4 * 12))
    section_modulus = math.pi / 32 * (2024**4 - 2000**4) / 2024  # exact ring, mm³
    assert both["bending_stress"] == pytest.approx(1500e6 / section_modulus, rel=0.01)
    area = math.pi / 4 * (2024**2 - 2000**2)
    assert both["axial_stress"] == pytest.approx(-400e3 / area, rel=1e-9)
    flipped = _run("V-2011", pressure="1 MPa", axial_force="-400 kN", bending_moment="-1500 kN*m", **load)
    assert flipped["tension_side_stress"] == pytest.approx(both["tension_side_stress"])
    # V-6306: at the critical speed the shedding frequency equals the natural frequency.
    stack = _run("V-6306", natural_frequency="0.8 Hz", diameter="2.4 m", design_wind_speed="9.6 m/s")
    assert stack["critical_wind_speed"] == pytest.approx(9.6)
    assert stack["shedding_frequency"] == pytest.approx(0.8)
    assert stack["speed_ratio"] == pytest.approx(1.0)
    # V-7018: the conversion is reversible and the same temperature returns the same time.
    there = _run("V-7018", temperature="550 degC", time="100000 h", constant=20, second_temperature="570 degC")
    back = _run(
        "V-7018",
        temperature="570 degC",
        time=f"{there['equivalent_time']} h",
        constant=20,
        second_temperature="550 degC",
    )
    assert back["equivalent_time"] == pytest.approx(1.0e5, rel=1e-9)
    assert back["larson_miller_parameter"] == pytest.approx(there["larson_miller_parameter"])
    same = _run("V-7018", temperature="550 degC", time="100000 h", constant=20, second_temperature="550 degC")
    assert same["life_factor"] == pytest.approx(1.0)


def test_vessels_batch_19_independent_checks():
    # V-1313: the fixed allowance takes over exactly where 10 % of the MAWP equals 3 psi.
    psi = 0.006894757
    low = _run("V-1313", mawp=f"{20 * psi} MPa", case="single_device")
    assert low["allowable_accumulation"] == pytest.approx(3 * psi, rel=1e-6)
    high = _run("V-1313", mawp=f"{40 * psi} MPa", case="single_device")
    assert high["allowable_accumulation"] == pytest.approx(4 * psi, rel=1e-6)
    # V-6604: saddle loads and edge loads each add up to the vertical force.
    ship = dict(
        mass="50000 kg",
        centre_of_gravity_height="2.2 m",
        saddle_spacing="8 m",
        saddle_base_width="2.6 m",
        longitudinal_acceleration=0.8,
        transverse_acceleration=0.5,
    )
    up = _run("V-6604", vertical_acceleration=0.0, **ship)
    weight = 50000 * 9.80665 / 1000
    assert up["maximum_saddle_load"] + up["minimum_saddle_load"] == pytest.approx(weight)
    assert up["maximum_edge_load"] + up["minimum_edge_load"] == pytest.approx(weight / 2)
    # moment balance about the light saddle
    assert up["maximum_saddle_load"] * 8.0 == pytest.approx(weight * 4.0 + up["longitudinal_force"] * 2.2)
    # V-7012: reversing the sign of the history changes nothing; one closed block counts full cycles.
    series = (0, 60, 10, 90, -20, 40, 0, 100, 0)
    plain = _run("V-7012", history=[{"stress": f"{s} MPa"} for s in series], slope=3)
    mirror = _run("V-7012", history=[{"stress": f"{-s} MPa"} for s in series], slope=3)
    assert mirror == pytest.approx(plain)
    # a block starting and ending at its largest peak closes into full cycles: 100-(-20) once, then inner ones
    block = (100, 0, 60, 10, 90, -20, 40, 0, 100)
    closed = _run("V-7012", history=[{"stress": f"{s} MPa"} for s in block], slope=3)
    assert closed["cycle_count"] == pytest.approx(4.0)
    assert closed["largest_range"] == pytest.approx(120.0)
    # hand count: 120 (100 to -20 and back), 50 (60-10), 40 (40-0)... the inner pairs
    total = closed["equivalent_range"] ** 3 * 4.0
    assert total == pytest.approx(120.0**3 + 50.0**3 + 90.0**3 + 40.0**3)
    # V-7013: the two branches meet at the break points and the limit falls with X.
    for profile, x_break in (("linear", 0.5), ("parabolic", 0.615)):
        below = _run(
            "V-7013", primary_membrane_stress=f"{200 * (x_break - 1e-6)} MPa", yield_strength="200 MPa", profile=profile
        )
        above = _run(
            "V-7013", primary_membrane_stress=f"{200 * (x_break + 1e-6)} MPa", yield_strength="200 MPa", profile=profile
        )
        assert below["limit_factor"] == pytest.approx(above["limit_factor"], rel=2e-3)
        assert below["limit_factor"] > above["limit_factor"]
    # V-7102: membrane plus bending reproduces the force and the moment of the distribution (dense sampling).
    t, n = 30.0, 60
    stress = [120.0 * math.exp(-3.0 * i / n) - 20.0 for i in range(n + 1)]
    rows = [{"position": f"{t * i / n} mm", "stress": f"{s} MPa"} for i, s in enumerate(stress)]
    lin = _run("V-7102", points=rows)
    exact_m = 120.0 * (1 - math.exp(-3.0)) / 3.0 - 20.0
    # ∫0..1 e^{-3u}(1/2 − u) du = (1/2)(1−e^{-3})/3 − (1 − 4e^{-3})/9
    integral = 0.5 * (1 - math.exp(-3.0)) / 3.0 - (1 - 4 * math.exp(-3.0)) / 9.0
    exact_b = 6.0 * 120.0 * integral
    assert lin["membrane_stress"] == pytest.approx(exact_m, rel=1e-3)
    assert lin["bending_stress"] == pytest.approx(exact_b, rel=1e-3)
    assert lin["peak_stress_first"] == pytest.approx(100.0 - exact_m - exact_b, rel=5e-3)


def test_vessels_batch_20_independent_checks():
    # V-1211: expanding in two steps gives the same end temperature as in one.
    gas = dict(heat_capacity_ratio=1.4)
    one = _run("V-1211", initial_temperature="30 degC", initial_pressure="8 MPa", final_pressure="0.5 MPa", **gas)
    mid = _run("V-1211", initial_temperature="30 degC", initial_pressure="8 MPa", final_pressure="2 MPa", **gas)
    two = _run(
        "V-1211",
        initial_temperature=f"{mid['isentropic_temperature']} degC",
        initial_pressure="2 MPa",
        final_pressure="0.5 MPa",
        **gas,
    )
    assert two["isentropic_temperature"] == pytest.approx(one["isentropic_temperature"], abs=1e-9)
    # V-2508: equal forces, and both cylinders end at the same length.
    jacket = dict(
        shell_outside_diameter="1220 mm",
        shell_thickness="10 mm",
        jacket_outside_diameter="1340 mm",
        jacket_thickness="8 mm",
        length="3000 mm",
        shell_temperature="150 degC",
        jacket_temperature="60 degC",
        assembly_temperature="20 degC",
        shell_expansion_coefficient="16.5e-6 1/K",
        jacket_expansion_coefficient="12.0e-6 1/K",
        shell_modulus="190000 MPa",
        jacket_modulus="200000 MPa",
    )
    out = _run("V-2508", **jacket)
    a_i, a_o = math.pi * 1210 * 10, math.pi * 1332 * 8
    assert out["shell_stress"] * a_i + out["jacket_stress"] * a_o == pytest.approx(0.0, abs=1e-6)
    shell_growth = (16.5e-6 * 130 + out["shell_stress"] / 190000) * 3000
    jacket_growth = (12.0e-6 * 40 + out["jacket_stress"] / 200000) * 3000
    assert shell_growth == pytest.approx(jacket_growth)
    assert out["common_expansion"] == pytest.approx(shell_growth)
    # V-6503: the resultant does not depend on the orientation of the axes.
    items = [(40000, 0.0, 0.0), (8000, 2.1, 0.0), (1500, 0.0, -1.8)]
    plain = _run("V-6503", items=[{"mass": f"{m} kg", "offset_x": f"{x} m", "offset_y": f"{y} m"} for m, x, y in items])
    c, s = math.cos(0.7), math.sin(0.7)
    turned = _run(
        "V-6503",
        items=[
            {"mass": f"{m} kg", "offset_x": f"{x * c - y * s} m", "offset_y": f"{x * s + y * c} m"} for m, x, y in items
        ],
    )
    assert turned["eccentric_moment"] == pytest.approx(plain["eccentric_moment"])
    assert turned["eccentricity"] == pytest.approx(plain["eccentricity"])
    # V-7110: zero net force and equal total strain in the two layers.
    clad = _run(
        "V-7110",
        clad_thickness="4 mm",
        base_thickness="25 mm",
        clad_modulus="180000 MPa",
        base_modulus="195000 MPa",
        clad_poisson=0.31,
        base_poisson=0.29,
        clad_expansion_coefficient="17.0e-6 1/K",
        base_expansion_coefficient="12.5e-6 1/K",
        temperature="250 degC",
        stress_free_temperature="20 degC",
    )
    assert clad["clad_stress"] * 4 + clad["base_stress"] * 25 == pytest.approx(0.0, abs=1e-9)
    strain_c = clad["clad_stress"] * (1 - 0.31) / 180000 + 17.0e-6 * 230
    strain_b = clad["base_stress"] * (1 - 0.29) / 195000 + 12.5e-6 * 230
    assert strain_c == pytest.approx(strain_b)
    # V-1010: the minimum is not applied when rate times life is larger.
    free = _run("V-1010", corrosion_rate="0.1 mm/year", design_life="25 year", minimum_allowance="1 mm")
    assert free["corrosion_allowance"] == pytest.approx(2.5)


def test_vessels_batch_21_independent_checks():
    from calcbasis_mechanical.vessels.v9007_tema_shell_effectiveness import counterflow, shell_effectiveness

    # V-9007: a J shell with one tube pass is a counterflow half and a parallel-flow half in series on the tube
    # side, each with half the shell stream and half the area.
    def composite(r: float, ntu: float) -> float:
        p_counter = counterflow(r / 2.0, ntu)
        p_parallel = (1.0 - math.exp(-ntu * (1.0 + r / 2.0))) / (1.0 + r / 2.0)
        tube_mid = p_counter * r / 2.0
        shell_a = 1.0 - p_counter
        shell_b = 1.0 - p_parallel * (1.0 - tube_mid)
        return 1.0 - (shell_a + shell_b) / 2.0

    for r, ntu in ((0.5, 1.0), (2.0, 2.5), (3.0, 0.8), (1.0, 4.0)):
        assert shell_effectiveness("J", 1, r, ntu) == pytest.approx(composite(r, ntu), rel=1e-12)
    # all shells tend to 1 − exp(−NTU) when the tube stream is very large, and stay below counterflow.
    for shell, passes in (("E", 2), ("E", 4), ("G", 1), ("G", 2), ("H", 1), ("H", 2), ("J", 1), ("J", 2), ("J", 4)):
        assert shell_effectiveness(shell, passes, 0.01, 1.3) == pytest.approx(1.0 - math.exp(-1.3), rel=5e-3)
        for r in (0.4, 1.0, 2.0, 4.0, 2.5):
            assert shell_effectiveness(shell, passes, r, 2.0) < counterflow(r, 2.0)
            # continuity across the special values handled by limits
            near = shell_effectiveness(shell, passes, r * (1.0 + 1e-6), 2.0)
            assert near == pytest.approx(shell_effectiveness(shell, passes, r, 2.0), rel=1e-5)
    # the 1-2 E shell is symmetric in the two streams: P2(R, NTU) = P1(1/R, NTU·R)
    assert shell_effectiveness("E", 2, 0.6, 1.7) * 0.6 == pytest.approx(shell_effectiveness("E", 2, 1 / 0.6, 1.7 * 0.6))
    # energy balance with temperatures
    out = _run(
        "V-9007",
        shell_type="H",
        tube_passes="2",
        shell_capacity_rate="6000 W/K",
        tube_capacity_rate="9000 W/K",
        conductance="8000 W/K",
        shell_inlet_temperature="180 degC",
        tube_inlet_temperature="25 degC",
    )
    assert 6000 * (180 - out["shell_outlet_temperature"]) == pytest.approx(9000 * (out["tube_outlet_temperature"] - 25))
    assert out["heat_duty"] * 1000 == pytest.approx(6000 * (180 - out["shell_outlet_temperature"]))
    # V-9211: doubling the diameter divides the loss by 16.
    nozzle = dict(
        mass_flow="12 kg/s", inlet_density="990 kg/m**3", inlet_loss_coefficient=1.0, outlet_loss_coefficient=0.5
    )
    small = _run("V-9211", inlet_diameter="80 mm", outlet_diameter="80 mm", **nozzle)
    large = _run("V-9211", inlet_diameter="160 mm", outlet_diameter="160 mm", **nozzle)
    assert small["nozzle_pressure_drop"] == pytest.approx(16.0 * large["nozzle_pressure_drop"])
    # V-6011: edge loads add up to half the weight; the saddle load change balances the fixed saddle moment.
    lateral = _run(
        "V-6011",
        operating_weight="420 kN",
        effective_diameter="2.8 m",
        overall_length="10 m",
        centreline_height="1.9 m",
        saddle_spacing="6 m",
        saddle_base_width="2.2 m",
        wind_pressure="900 Pa",
        shape_factor=0.7,
        seismic_coefficient=0.2,
    )
    assert lateral["minimum_edge_load"] + lateral["maximum_edge_load"] == pytest.approx(210.0)
    assert lateral["longitudinal_load_change"] * 6.0 == pytest.approx(lateral["fixed_saddle_moment"])
    # V-2012 and V-2013: round trips.
    pipe = _run("V-2012", required_thickness="4.4 mm", corrosion_allowance="1.6 mm", undertolerance=0.125)
    back = _run(
        "V-2012",
        required_thickness="4.4 mm",
        corrosion_allowance="1.6 mm",
        undertolerance=0.125,
        nominal_thickness=f"{pipe['minimum_nominal_thickness']} mm",
    )
    assert back["thickness_ratio"] == pytest.approx(1.0)
    flush = _run(
        "V-2013", code="GB_150", thicker_thickness="32 mm", thinner_thickness="20 mm", alignment="one_side_flush"
    )
    centred = _run("V-2013", code="GB_150", thicker_thickness="32 mm", thinner_thickness="20 mm", alignment="centred")
    assert flush["taper_length"] == pytest.approx(2.0 * centred["taper_length"]) == pytest.approx(36.0)


def test_vessels_batch_22_independent_checks():
    # V-3014: Boyle's law and the steam-table saturation pressure at 30 degC (4.247 kPa).
    r = _run("V-3014", case="steam_condensing", cooled_temperature="30 degC")
    assert r["minimum_internal_pressure"] == pytest.approx(4.247, rel=2e-4)
    r = _run(
        "V-3014",
        case="drain_without_vent",
        initial_pressure="150 kPa",
        initial_gas_volume="1 m**3",
        liquid_removed="2 m**3",
        atmospheric_pressure="100 kPa",
    )
    assert r["minimum_internal_pressure"] == pytest.approx(50.0)
    assert r["external_design_pressure"] == pytest.approx(50.0)
    assert r["vacuum_fraction"] == pytest.approx(0.5)

    # V-8320: the design force is the larger of friction and the specified multiple of the weight.
    for mu, k in ((0.3, 1.5), (1.8, 1.5), (0.5, 0.5)):
        r = _run("V-8320", bundle_mass="12000 kg", friction_coefficient=mu, weight_multiple=k, pulling_eyes=3)
        weight = 12000 * 9.80665 / 1000
        assert r["design_pulling_force"] == pytest.approx(max(mu, k) * weight)
        assert r["load_per_eye"] * 3 == pytest.approx(r["design_pulling_force"])

    # V-9015: the two friction corrections and the heat-transfer correction are powers of one ratio.
    r = _run(
        "V-9015",
        inlet_temperature="200 degC",
        outlet_temperature="100 degC",
        wall_temperature="60 degC",
        caloric_fraction=0.3,
        bulk_viscosity="3 mPa*s",
        wall_viscosity="9 mPa*s",
    )
    assert r["caloric_temperature"] == pytest.approx(130.0)
    assert r["film_temperature"] == pytest.approx(105.0)
    assert r["heat_transfer_correction"] * r["friction_correction_turbulent"] == pytest.approx(1.0)
    assert math.log(r["friction_correction_laminar"]) / math.log(r["viscosity_ratio"]) == pytest.approx(-0.25)

    # The caloric fraction counts from the colder end, so reversing the stream changes nothing.
    r = _run("V-9015", inlet_temperature="100 degC", outlet_temperature="200 degC", caloric_fraction=0.3)
    assert r["caloric_temperature"] == pytest.approx(130.0)

    # V-9018: march the lumped energy balance m c dT/dt = h A (T_inf - T) with small explicit steps.
    inputs = dict(
        characteristic_length="15 mm",
        heat_transfer_coefficient="80 W/(m**2*K)",
        conductivity="50 W/(m*K)",
        density="7800 kg/m**3",
        specific_heat="470 J/(kg*K)",
        initial_temperature="400 degC",
        ambient_temperature="30 degC",
    )
    r = _run("V-9018", time="900 s", **inputs)
    temp, dt = 400.0, 0.05
    for _ in range(int(900 / dt)):
        temp += dt * 80.0 * (30.0 - temp) / (7800.0 * 470.0 * 0.015)
    assert r["temperature"] == pytest.approx(temp, rel=1e-4)
    back = _run("V-9018", target_temperature=f"{r['temperature']} degC", **inputs)
    assert back["time_to_target"] == pytest.approx(900.0, rel=1e-9)

    # V-9609: mass and energy balance close with steam-table enthalpies at 400 kPa (hg 2738.1, hf 604.7 kJ/kg).
    r = _run(
        "V-9609",
        liquid_flow="2 kg/s",
        specific_heat="4180 J/(kg*K)",
        inlet_temperature="20 degC",
        outlet_temperature="80 degC",
        steam_pressure="400 kPa",
        dryness_fraction=1.0,
    )
    steam = r["steam_flow"] / 3600
    assert r["outlet_flow"] == pytest.approx(2 + steam)
    assert steam * r["heat_per_mass"] == pytest.approx(r["heat_duty"])
    assert r["heat_per_mass"] == pytest.approx(2738.1 - 335.3, rel=2e-4)
    wet = _run(
        "V-9609",
        liquid_flow="2 kg/s",
        specific_heat="4180 J/(kg*K)",
        inlet_temperature="20 degC",
        outlet_temperature="80 degC",
        steam_pressure="400 kPa",
        dryness_fraction=0.9,
    )
    assert r["heat_per_mass"] - wet["heat_per_mass"] == pytest.approx(0.1 * 2133.4, rel=5e-4)


def test_vessels_batch_23_independent_checks():
    # V-6108: at zero angle the cone gives the cylindrical skirt stresses of V-6101's formula.
    common = dict(weight="600 kN", moment="1800 kN*m", mean_diameter="2500 mm", thickness="12 mm")
    flat = _run("V-6108", half_apex_angle="0 deg", **common)
    axial = 600e3 / (math.pi * 2500 * 12)
    bending = 4 * 1800e6 / (math.pi * 2500**2 * 12)
    assert flat["compressive_stress"] == pytest.approx(axial + bending)
    assert flat["tensile_stress"] == pytest.approx(bending - axial)
    cone = _run("V-6108", half_apex_angle="12 deg", **common)
    # Vertical equilibrium: the vertical component of the meridional force is unchanged by the angle.
    assert cone["meridional_force"] * math.cos(math.radians(12)) == pytest.approx(flat["meridional_force"])
    assert cone["radial_thrust"] == pytest.approx(cone["meridional_force"] * math.sin(math.radians(12)))

    # V-8316: the heat flux through each resistance is the same on both sides of the mid-wall.
    r = _run(
        "V-8316",
        shell_inlet_temperature="200 degC",
        shell_outlet_temperature="120 degC",
        tube_inlet_temperature="40 degC",
        tube_outlet_temperature="70 degC",
        mean_temperature_difference="100 delta_degC",
        outside_coefficient="600 W/(m**2*K)",
        inside_coefficient="3000 W/(m**2*K)",
        outside_fouling_resistance="0.0003 m**2*K/W",
        inside_fouling_resistance="0.0002 m**2*K/W",
        wall_resistance="0.00005 m**2*K/W",
        tube_od="25 mm",
        tube_id="20 mm",
    )
    assert r["tube_fluid_mean_temperature"] == pytest.approx(55.0)
    assert r["shell_fluid_mean_temperature"] == pytest.approx(155.0)
    inner = 1.25 * (1 / 3000 + 0.0002) + 0.000025
    outer = 0.000025 + 0.0003 + 1 / 600
    flux_in = (r["tube_metal_temperature"] - 55.0) / inner
    flux_out = (155.0 - r["tube_metal_temperature"]) / outer
    assert flux_in == pytest.approx(flux_out)
    assert flux_in == pytest.approx(r["overall_coefficient"] * 100.0)

    # V-8407: an empty duct (vanishing tubes) gives the open-duct half-wave frequency c/(2w).
    r = _run(
        "V-8407",
        shell_diameter="2000 mm",
        tube_od="0.001 mm",
        tube_pitch="100 mm",
        layout="square",
        specific_heat_ratio=1.4,
        pressure="101.325 kPa",
        density="1.2041 kg/m**3",
    )
    assert r["speed_of_sound_used"] == pytest.approx(343.2, rel=1e-3)
    assert r["acoustic_frequency_1"] == pytest.approx(r["speed_of_sound_used"] / 4.0, rel=1e-6)
    assert r["acoustic_frequency_3"] == pytest.approx(3 * r["acoustic_frequency_1"])

    # V-9207: values of the open-source ht library ('HEDH' closed forms), computed separately.
    base = dict(
        crossflow_tube_fraction=0.6,
        shell_baffle_leakage_area="2000 mm**2",
        tube_baffle_leakage_area="5000 mm**2",
        crossflow_area="40000 mm**2",
        bypass_area_fraction=0.2,
        sealing_strip_pairs=2,
        crossflow_rows=12,
        baffle_count=10,
        baffle_spacing="300 mm",
        inlet_spacing="450 mm",
        outlet_spacing="400 mm",
    )
    r = _run("V-9207", reynolds_number=5000, **base)
    assert r["baffle_cut_factor"] == pytest.approx(0.982)
    assert r["leakage_factor"] == pytest.approx(0.7808804362545745)
    assert r["bypass_factor"] == pytest.approx(0.9262050047566578)
    assert r["spacing_factor"] == pytest.approx(0.9547634508144398)
    assert r["laminar_factor"] == 1.0
    r = _run("V-9207", reynolds_number=60, total_rows_crossed=40, **base)
    assert r["bypass_factor"] == pytest.approx(0.9205421804705711)
    assert r["spacing_factor"] == pytest.approx(0.9736719232951443)
    assert r["laminar_factor"] == pytest.approx(0.8895822898302499)
    assert _run("V-9207", reynolds_number=10, total_rows_crossed=40, **base)["laminar_factor"] == pytest.approx(
        0.7791645796604999
    )
    assert _run("V-9207", reynolds_number=10, total_rows_crossed=5000, **base)["laminar_factor"] == pytest.approx(0.4)

    # V-9505: area bookkeeping. Per metre of passage the primary and fin areas add up to the wetted perimeter.
    r = _run(
        "V-9505",
        fin_pitch="2.5 mm",
        plate_spacing="8 mm",
        fin_thickness="0.25 mm",
        fin_conductivity="170 W/(m*K)",
        heat_transfer_coefficient="300 W/(m**2*K)",
    )
    primary, fin = 2 * 2.25, 2 * 7.75
    assert r["fin_area_fraction"] == pytest.approx(fin / (primary + fin))
    assert r["hydraulic_diameter"] == pytest.approx(4 * 2.25 * 7.75 / (primary + fin))
    assert r["area_density"] == pytest.approx((primary + fin) / (2.5 * 8) * 1000)
    # Effective area: primary at full temperature difference plus fin area times its efficiency.
    assert r["surface_efficiency"] == pytest.approx((primary + r["fin_efficiency"] * fin) / (primary + fin))
    ml = math.sqrt(2 * 300 / (170 * 0.00025)) * 0.003875
    assert r["fin_efficiency"] == pytest.approx(math.tanh(ml) / ml)


def test_vessels_batch_24_independent_checks():
    # V-8404: Connors' relation is dimensionally a velocity; doubling the frequency doubles V_c, and
    # four times the damping doubles it too.
    base = dict(tube_od="25.4 mm", mass_per_length="1.5 kg/m", density="1000 kg/m**3", instability_constant=3.3)
    a = _run("V-8404", natural_frequency="30 Hz", log_decrement=0.05, **base)
    assert a["critical_velocity"] == pytest.approx(3.3 * 30 * 0.0254 * math.sqrt(1.5 * 0.05 / (1000 * 0.0254**2)))
    b = _run("V-8404", natural_frequency="60 Hz", log_decrement=0.05, **base)
    c = _run("V-8404", natural_frequency="30 Hz", log_decrement=0.2, **base)
    assert b["critical_velocity"] == pytest.approx(2 * a["critical_velocity"])
    assert c["critical_velocity"] == pytest.approx(2 * a["critical_velocity"])

    # V-8405: resonant first-mode response of a pinned span by modal analysis.
    # Modal force 2FL/π, modal mass mL/2, magnification π/δ.
    velocity, d, mass, fn, delta, rho, cl = 2.0, 0.02, 1.1, 35.0, 0.08, 950.0, 0.09
    r = _run(
        "V-8405",
        crossflow_velocity="2 m/s",
        tube_od="20 mm",
        strouhal_number=0.25,
        natural_frequency="35 Hz",
        lift_coefficient=cl,
        density="950 kg/m**3",
        log_decrement=delta,
        mass_per_length="1.1 kg/m",
    )
    force, span = 0.5 * cl * rho * velocity**2 * d, 1.0
    modal_force, modal_mass = 2 * force * span / math.pi, mass * span / 2
    static = modal_force / (modal_mass * (2 * math.pi * fn) ** 2)
    assert r["resonant_amplitude"] == pytest.approx(static * math.pi / delta * 1000, rel=1e-9)
    assert r["vortex_frequency"] == pytest.approx(25.0)

    # V-9205: circle-segment results against numerical integration over the chord position.
    r = _run(
        "V-9205",
        shell_diameter="800 mm",
        bundle_diameter="770 mm",
        tube_od="25 mm",
        tube_pitch="32 mm",
        layout="square_90",
        baffle_cut=0.3,
        baffle_spacing="300 mm",
        tube_count=420,
        shell_baffle_clearance="5 mm",
        tube_hole_clearance="0.8 mm",
        pass_lane_width="0 mm",
    )

    def beyond_chord(diameter: float, distance: float) -> float:
        """Area of the circle beyond a chord at the given distance from the centre (midpoint rule)."""
        radius, steps = diameter / 2, 200000
        width = (radius - distance) / steps
        return sum(2 * math.sqrt(radius**2 - (distance + (i + 0.5) * width) ** 2) * width for i in range(steps))

    chord = 800 * (0.5 - 0.3)
    window_fraction = beyond_chord(745.0, chord) / (math.pi / 4 * 745.0**2)
    assert r["window_tube_fraction"] == pytest.approx(window_fraction, rel=1e-6)
    assert r["crossflow_tube_fraction"] == pytest.approx(1 - 2 * window_fraction, rel=1e-6)
    gross = beyond_chord(800.0, chord)
    assert r["window_flow_area"] == pytest.approx(gross - 420 * window_fraction * math.pi / 4 * 25**2, rel=1e-6)
    assert r["crossflow_area"] == pytest.approx(300 * (30 + 745 / 32 * 7))
    # Shell leakage: annular gap over the arc that the baffle covers.
    covered = 1 - math.acos(1 - 0.6) / math.pi
    assert r["shell_baffle_leakage_area"] == pytest.approx(math.pi * 800 * 2.5 * covered)

    # V-9208: limits and proportions.
    base = dict(
        ideal_crossflow_pressure_drop="500 Pa",
        mass_flow="20 kg/s",
        density="1000 kg/m**3",
        reynolds_number=1.0e4,
        crossflow_area="50000 mm**2",
        window_flow_area="50000 mm**2",
        crossflow_rows=10,
        window_rows=5,
        baffle_count=9,
        bypass_area_fraction=0.0,
        sealing_strip_pairs=0,
        baffle_spacing="200 mm",
    )
    tight = _run("V-9208", shell_baffle_leakage_area="0 mm**2", tube_baffle_leakage_area="0 mm**2", **base)
    assert tight["crossflow_pressure_drop"] == pytest.approx(8 * 0.5)
    assert tight["window_pressure_drop"] == pytest.approx(9 * (2 + 3) * 400.0**2 / 2000 / 1000)
    assert tight["end_zone_pressure_drop"] == pytest.approx(0.5 * 1.5 * 2)
    leaky = _run("V-9208", shell_baffle_leakage_area="3000 mm**2", tube_baffle_leakage_area="6000 mm**2", **base)
    r_l = math.exp(-1.33 * (1 + 1 / 3) * 0.18 ** (0.8 - 0.15 * (1 + 1 / 3)))
    assert leaky["leakage_factor"] == pytest.approx(r_l)
    assert leaky["crossflow_pressure_drop"] == pytest.approx(tight["crossflow_pressure_drop"] * r_l)
    assert leaky["window_pressure_drop"] == pytest.approx(tight["window_pressure_drop"] * r_l)
    assert leaky["end_zone_pressure_drop"] == pytest.approx(tight["end_zone_pressure_drop"])

    # V-9406: energy balance of the air and the cube law.
    r = _run(
        "V-9406",
        air_volume_flow="40 m**3/s",
        pressure_rise="200 Pa",
        fan_efficiency=0.75,
        drive_efficiency=0.92,
        air_density="1.1 kg/m**3",
        heat_duty="800 kW",
        inlet_air_temperature="30 degC",
        speed_ratio=0.5,
    )
    assert r["air_mass_flow"] * 1006.0 * r["air_temperature_rise"] == pytest.approx(800e3)
    assert r["motor_input_power"] * 0.92 * 0.75 == pytest.approx(40 * 200 / 1000)
    assert r["scaled_shaft_power"] == pytest.approx(r["shaft_power"] / 8)
    assert r["scaled_volume_flow"] * r["scaled_pressure_rise"] / 0.75 / 1000 == pytest.approx(r["scaled_shaft_power"])


def test_vessels_batch_25_independent_checks():
    # V-3001: a third of each head depth is added, nothing at a ring.
    r = _run(
        "V-3001",
        straight_length="4000 mm",
        end_1="head",
        end_2="line_of_support",
        head_depth_1="450 mm",
        outside_diameter="1800 mm",
        thickness="10 mm",
    )
    assert r["design_length"] == pytest.approx(4150.0)
    assert r["length_diameter_ratio"] == pytest.approx(4150.0 / 1800.0)
    assert r["diameter_thickness_ratio"] == pytest.approx(180.0)

    # V-3003: the elastic formula is the chart form with B = A·E/2, and the published sample (psi, inches)
    # by Pressure Vessel Engineering: R_o/t = 48.142/0.142, B = 5097 psi, P_a = 15.0 psi.
    psi = 0.00689475729
    r = _run(
        "V-3003",
        outside_radius=f"{48.142 * 25.4} mm",
        thickness=f"{0.142 * 25.4} mm",
        elastic_modulus="200000 MPa",
        factor_b=f"{5097 * psi} MPa",
    )
    assert r["allowable_external_pressure"] / psi == pytest.approx(15.0, abs=0.05)
    elastic = _run("V-3003", outside_radius="2000 mm", thickness="8 mm", elastic_modulus="195000 MPa")
    on_line = _run(
        "V-3003",
        outside_radius="2000 mm",
        thickness="8 mm",
        elastic_modulus="195000 MPa",
        factor_b=f"{elastic['factor_a'] * 195000 / 2} MPa",
    )
    assert on_line["allowable_external_pressure"] == pytest.approx(elastic["allowable_external_pressure"])
    # Classical sphere: critical membrane stress p·R/(2t) = E·t/(R·√(3(1−ν²))).
    mean = 2000 - 4
    stress = elastic["classical_buckling_pressure"] * mean / (2 * 8)
    assert stress == pytest.approx(195000 * 8 / (mean * math.sqrt(3 * (1 - 0.09))))

    # V-3101: published ellipsoidal sample: K_o = 0.895, R_o = 42.973 in, t = 0.127 in, B = 5107 psi, 15.1 psi.
    r = _run(
        "V-3101",
        head_shape="ellipsoidal",
        thickness=f"{0.127 * 25.4} mm",
        elastic_modulus="200000 MPa",
        outside_diameter="1219.2 mm",
        outside_height=f"{1219.2 / (2 * 1.9895)} mm",
        factor_b=f"{5107 * psi} MPa",
    )
    assert r["k_factor"] == pytest.approx(0.895, abs=5e-4)
    assert r["equivalent_radius"] / 25.4 == pytest.approx(42.973, abs=0.01)
    assert r["allowable_external_pressure"] / psi == pytest.approx(15.1, abs=0.05)
    # A hemispherical head is the sphere of V-3003.
    head = _run(
        "V-3101", head_shape="hemispherical", thickness="8 mm", elastic_modulus="195000 MPa", outside_diameter="4000 mm"
    )
    assert head["allowable_external_pressure"] == pytest.approx(elastic["allowable_external_pressure"])

    # V-3301: the elastic allowable is 0.0625·E·t/R_o and never exceeds S.
    r = _run(
        "V-3301", outside_radius="2000 mm", thickness="10 mm", elastic_modulus="200000 MPa", allowable_stress="150 MPa"
    )
    assert r["allowable_compressive_stress"] == pytest.approx(0.0625 * 200000 * 10 / 2000)
    r = _run(
        "V-3301", outside_radius="400 mm", thickness="10 mm", elastic_modulus="200000 MPa", allowable_stress="150 MPa"
    )
    assert r["allowable_compressive_stress"] == pytest.approx(150.0)
    assert r["buckling_governs"] == 0.0

    # V-4006: brute-force the rule for a grid of inputs.
    for neck, shell, ext, std, ca in (
        (0.5, 6.0, None, 5.49, 1.5),
        (7.0, 3.0, 4.0, 3.91, 0.0),
        (0.2, 0.8, 0.5, 9.53, 3.0),
    ):
        kwargs = dict(
            opening_kind="nozzle",
            neck_required_thickness=f"{neck} mm",
            corrosion_allowance=f"{ca} mm",
            shell_required_thickness_internal=f"{shell} mm",
            standard_wall_thickness=f"{std} mm",
        )
        if ext is not None:
            kwargs["shell_required_thickness_external"] = f"{ext} mm"
        r = _run("V-4006", **kwargs)
        t_b1 = max(shell, 1.5) + ca
        t_b2 = max(ext, 1.5) + ca if ext is not None else 0.0
        expected = max(neck + ca, min(0.875 * std + ca, max(t_b1, t_b2)))
        assert r["minimum_neck_thickness"] == pytest.approx(expected)


def test_vessels_batch_26_independent_checks():
    # V-1004: every rule returns its own minimum, and corrosion is added on top.
    for rule, minimum in (
        ("asme_general", 1.5),
        ("asme_air_steam_water_carbon_steel", 2.5),
        ("asme_unfired_steam_boiler", 6.0),
        ("gb_carbon_low_alloy_steel", 3.0),
        ("gb_high_alloy_steel", 2.0),
    ):
        out = _run("V-1004", rule=rule, corrosion_allowance="1 mm")
        assert out["required_thickness"] == pytest.approx(minimum + 1.0)

    # V-1102: the 0.9 basis never exceeds two thirds of the room-temperature yield.
    out = _run(
        "V-1102",
        tensile_strength="515 MPa",
        yield_strength="205 MPa",
        yield_at_temperature="200 MPa",
        material_class="austenitic_or_nickel",
        yield_basis="nine_tenths",
    )
    assert out["allowable_stress"] == pytest.approx(2.0 * 205.0 / 3.0)

    # V-4001: the cluster factor on a cylinder runs from 2.5 along the axis to 1 around the circumference.
    def spacing(angle):
        return _run(
            "V-4001",
            code="asme_viii_1",
            opening_diameter="40 mm",
            shell_required_thickness="8 mm",
            neighbour_diameter="60 mm",
            centre_distance="500 mm",
            grouping="cluster_of_three_or_more",
            angle_to_axis=f"{angle} deg",
        )["minimum_spacing"]

    assert spacing(0) == pytest.approx(250.0)
    assert spacing(60) == pytest.approx(175.0)
    assert spacing(90) == pytest.approx(100.0)

    # V-6309: the developed strake length equals a numerically integrated helix.
    out = _run("V-6309", outside_diameter="2.5 m", height="50 m", pitch_ratio=6.0, covered_fraction=0.4)
    radius, pitch, covered, steps = 1.25, 15.0, 20.0, 20000
    length, previous = 0.0, (radius, 0.0, 0.0)
    for i in range(1, steps + 1):
        z = covered * i / steps
        phi = 2.0 * math.pi * z / pitch
        point = (radius * math.cos(phi), radius * math.sin(phi), z)
        length += math.dist(previous, point)
        previous = point
    assert out["strake_length_each"] == pytest.approx(length, rel=1e-6)

    # V-9309: the two Chun-Seban expressions meet at the quoted transition within 1 %.
    water = {
        "tube_count": 100,
        "tube_id": "45 mm",
        "density": "958 kg/m**3",
        "viscosity": "0.000282 Pa*s",
        "conductivity": "0.679 W/(m*K)",
        "specific_heat": "4216 J/(kg*K)",
    }
    below = _run("V-9309", mass_flow="3.19 kg/s", **water)
    above = _run("V-9309", mass_flow="3.20 kg/s", **water)
    assert below["film_reynolds"] < below["transition_reynolds"] < above["film_reynolds"]
    assert above["film_coefficient"] == pytest.approx(below["film_coefficient"], rel=0.01)
    # Nusselt's smooth film: h = k/δ·(4/3) averaged, i.e. h* = (4/3)^(1/3)·Re^(-1/3).
    nu = 0.000282 / 958.0
    scale = (nu**2 / 9.80665) ** (1.0 / 3.0)
    expected = (4.0 / 3.0) ** (1.0 / 3.0) * below["film_reynolds"] ** (-1.0 / 3.0) * 0.679 / scale
    assert below["nusselt_film_coefficient"] == pytest.approx(expected, rel=1e-3)


def test_vessels_batch_27_independent_checks():
    # V-1020: bending geometry. Outer fibre strain = (R_f + t/2)/R_f - 1 for flat plate, in percent.
    out = _run("V-1020", shape="cylinder", thickness="30 mm", final_radius="600 mm")
    assert out["forming_strain"] == pytest.approx(100.0 * ((600.0 + 15.0) / 600.0 - 1.0))
    # Pre-curved plate: change of curvature times half thickness.
    out = _run("V-1020", shape="cylinder", thickness="30 mm", final_radius="600 mm", original_radius="1500 mm")
    assert out["forming_strain"] == pytest.approx(100.0 * 15.0 * (1.0 / 600.0 - 1.0 / 1500.0))

    # V-1111 and V-1102 give the same hot-yield criterion (both two thirds); the tensile factors differ.
    gb = _run(
        "V-1111",
        material="carbon_low_alloy_steel",
        tensile_strength="485 MPa",
        yield_strength="260 MPa",
        yield_at_temperature="200 MPa",
    )
    asme = _run(
        "V-1102",
        tensile_strength="485 MPa",
        yield_strength="260 MPa",
        yield_at_temperature="200 MPa",
        material_class="general",
    )
    assert gb["hot_yield_criterion"] == pytest.approx(asme["hot_yield_criterion"])
    assert gb["tensile_criterion"] / asme["tensile_criterion"] == pytest.approx(3.5 / 2.7)

    # V-7101: the governing ratio is the largest of the individual ratios.
    out = _run(
        "V-7101",
        allowable_stress="120 MPa",
        general_membrane="90 MPa",
        local_membrane="150 MPa",
        membrane_plus_bending="170 MPa",
        primary_plus_secondary="300 MPa",
    )
    assert out["governing_ratio"] == pytest.approx(max(90 / 120, 150 / 180, 170 / 180, 300 / 360))

    # V-9407: mixing the fractions reproduces the wanted inlet temperature; heat flux is the same on both sides.
    out = _run(
        "V-9407",
        ambient_temperature="-18 degC",
        inlet_air_temperature="7 degC",
        air_temperature_rise="22 delta_degC",
        process_temperature="65 degC",
        inside_coefficient="900 W/(m**2*K)",
        air_coefficient="500 W/(m**2*K)",
        inside_fouling="0.0003 m**2*K/W",
        area_ratio=1.2,
    )
    x = out["recirculation_fraction"]
    assert (1.0 - x) * -18.0 + x * out["exhaust_temperature"] == pytest.approx(7.0)
    wall = out["wall_temperature"]
    flux_air = 500.0 * (wall - 7.0)
    flux_inside = (65.0 - wall) / ((1.0 / 900.0 + 0.0003) * 1.2)
    assert flux_air == pytest.approx(flux_inside)

    # V-9608: doubling the heated length halves the surface load and the sheath temperature rise.
    base = {"power": "20 kW", "element_count": 6, "element_diameter": "10 mm"}
    more = {"film_coefficient": "800 W/(m**2*K)", "fluid_temperature": "50 degC"}
    one = _run("V-9608", heated_length="1 m", **base, **more)
    two = _run("V-9608", heated_length="2 m", **base, **more)
    assert one["surface_load"] == pytest.approx(2.0 * two["surface_load"])
    assert one["sheath_temperature_rise"] == pytest.approx(2.0 * two["sheath_temperature_rise"])
    assert one["surface_load"] == pytest.approx(20000.0 / (6 * math.pi * 0.010 * 1.0))


def test_vessels_batch_28_independent_checks():
    # V-1009: the three volume steps of the small-vessel exemption.
    for volume, pressure, expected in (
        (0.03, 4.0, 1.0),
        (0.03, 4.2, 0.0),
        (0.07, 2.4, 1.0),
        (0.13, 2.0, 0.0),
        (0.2, 0.5, 0.0),
    ):
        out = _run("V-1009", design_pressure=f"{pressure} MPa", inside_dimension="300 mm", volume=f"{volume} m**3")
        assert out["inspection_exempt"] == expected

    # V-1103 against V-1102: same yield criteria, tensile criterion larger by 3.5/2.4.
    common = {"tensile_strength": "550 MPa", "yield_strength": "415 MPa", "material_class": "general"}
    div2 = _run("V-1103", **common)
    div1 = _run("V-1102", **common)
    assert div2["tensile_criterion"] / div1["tensile_criterion"] == pytest.approx(3.5 / 2.4)
    assert div2["division_1_room_value"] == pytest.approx(div1["allowable_stress"])

    # V-6504: deflection by numerical double integration of M/EI for a simply supported beam.
    out = _run(
        "V-6504",
        design_load="4000 Pa",
        beam_span="2.4 m",
        tributary_width="0.7 m",
        beam_mass_per_length="8 kg/m",
        section_modulus="35 cm**3",
        moment_of_inertia="260 cm**4",
        elastic_modulus="190000 MPa",
    )
    w, span, ei, n = out["beam_line_load"], 2.4, 190000e6 * 260e-8, 4000
    h = span / n
    slope, y, ys = 0.0, 0.0, [0.0]
    for i in range(n):
        x = (i + 0.5) * h
        slope += -(w * x * (span - x) / 2.0) / ei * h
        y += slope * h
        ys.append(y)
    mid = ys[n // 2] - ys[n] * 0.5  # remove the rigid rotation so both ends sit at zero
    assert out["beam_deflection"] == pytest.approx(abs(mid) * 1000.0, rel=2e-3)

    # V-7014: with no straightening the pinned factor is twice the fixed one, and both follow from statics.
    base = {"thickness": "16 mm", "offset": "0 mm", "angular_misalignment": "1.5 deg", "half_span": "150 mm"}
    pinned = _run("V-7014", **base)
    fixed = _run("V-7014", end_restraint="fixed", **base)
    y = 150.0 * math.radians(1.5) / 2.0
    assert pinned["angular_term"] == pytest.approx(6.0 * y / 16.0)
    assert fixed["angular_term"] == pytest.approx(3.0 * y / 16.0)
    # Membrane tension straightens the joint and lowers the factor.
    loaded = _run("V-7014", membrane_stress="200 MPa", **base)
    assert loaded["magnification_factor"] < pinned["magnification_factor"]

    # V-7104: a pure hydrostatic state of S each uses three quarters of the limit.
    out = _run(
        "V-7104",
        principal_stress_1="100 MPa",
        principal_stress_2="100 MPa",
        principal_stress_3="100 MPa",
        allowable_stress="100 MPa",
    )
    assert out["triaxial_ratio"] == pytest.approx(0.75)


def test_vessels_batch_29_independent_checks():
    base = {
        "design_pressure": "3 MPa",
        "inside_diameter": "1600 mm",
        "allowable_stress": "140 MPa",
        "joint_efficiency": 1,
        "corrosion_allowance": "0 mm",
    }
    # Thin shells: every code is within 1 % of the mean-diameter membrane thickness P·D_m/(2·S).
    thin = {}
    for calc in ("V-2005", "V-2006", "V-2007", "V-2008", "V-2009"):
        t = _run(calc, shape="cylinder", **base)["required_thickness"]
        thin[calc] = t
        assert t == pytest.approx(3.0 * (1600.0 + t) / (2.0 * 140.0), rel=0.01)
    # VIII-2 is never thicker than the mean-diameter formulas, and UG-27 is the thickest.
    ug27 = _run("V-2002", **base)["required_thickness"]
    assert thin["V-2005"] < thin["V-2006"] < ug27

    # Entering the required thickness as nominal returns the design pressure (inverse consistency).
    for calc in ("V-2005", "V-2006", "V-2007", "V-2008", "V-2009"):
        for shape in ("cylinder", "sphere"):
            t = _run(calc, shape=shape, **base)["required_thickness"]
            back = _run(calc, shape=shape, nominal_thickness=f"{t!r} mm", **base)
            assert back["maximum_allowable_pressure"] == pytest.approx(3.0, rel=1e-9)
            assert back["pressure_ratio"] == pytest.approx(1.0, rel=1e-9)

    # GB/T 150.3 stress check: σ = p·(D_i + δ_e)/(2·δ_e) equals the pressure ratio times [σ]·φ.
    out = _run("V-2007", shape="cylinder", nominal_thickness="20 mm", **base)
    stress = 3.0 * (1600.0 + 20.0) / (2.0 * 20.0)
    assert out["pressure_ratio"] * 140.0 == pytest.approx(stress)

    # PD 5500 sphere: e = p·D_i/(4·f − 1.2·p) and the outside form p·D_o/(4·f + 0.8·p) agree.
    e = _run("V-2009", shape="sphere", **base)["required_thickness"]
    assert e == pytest.approx(3.0 * 1600.0 / (4.0 * 140.0 - 1.2 * 3.0))
    outside = {k: v for k, v in base.items() if k != "inside_diameter"}
    e_out = _run("V-2009", shape="sphere", outside_diameter=f"{1600.0 + 2.0 * e!r} mm", **outside)["required_thickness"]
    assert e_out == pytest.approx(e)
    assert e_out == pytest.approx(3.0 * (1600.0 + 2.0 * e) / (4.0 * 140.0 + 0.8 * 3.0))

    # VIII-2 against the fully plastic thick-cylinder solution: P = S·ln(K).
    out = _run("V-2005", shape="cylinder", **{**base, "design_pressure": "40 MPa"})
    assert math.log(out["wall_ratio"]) * 140.0 == pytest.approx(40.0)


def test_vessels_batch_30_independent_checks():
    # V-2010: each code's column equals the code-specific calculation run on its own.
    common = dict(design_pressure="2.4 MPa", inside_diameter="1800 mm", corrosion_allowance="1.5 mm")
    stresses = {
        "asme_div1": ("V-2002", 138.0),
        "asme_div2": ("V-2005", 153.0),
        "en13445": ("V-2006", 160.0),
        "gb150": ("V-2007", 148.0),
        "ad2000": ("V-2008", 158.0),
        "pd5500": ("V-2009", 150.0),
    }
    both = _run(
        "V-2010",
        shape="cylinder",
        joint_efficiency=0.85,
        **common,
        **{f"stress_{key}": f"{s} MPa" for key, (_calc, s) in stresses.items()},
    )
    for key, (calc, s) in stresses.items():
        extra = {} if calc == "V-2002" else {"shape": "cylinder"}
        joint = 1.0 if key == "pd5500" else 0.85
        single = _run(calc, allowable_stress=f"{s} MPa", joint_efficiency=joint, **common, **extra)
        assert both[f"thickness_{key}"] == pytest.approx(single["required_thickness"], rel=1e-12)
    values = [both[f"thickness_{key}"] for key in stresses]
    assert both["spread"] == pytest.approx((max(values) / min(values) - 1.0) * 100.0)


def test_vessels_batch_31_independent_checks():
    # V-1307: with no liquid head the highest test pressure of one cylinder is the GB/T 150.3 allowable
    # pressure (V-2007) taken with 0.9 R_eL as the allowable stress.
    course = {
        "spherical": 0,
        "inside_diameter": "1600 mm",
        "effective_thickness": "12 mm",
        "yield_strength": "345 MPa",
        "joint_coefficient": 0.85,
        "static_head": "0 kPa",
    }
    test = _run("V-1307", test_pressure="2 MPa", test_medium="liquid", components=[course])
    shell = _run(
        "V-2007",
        shape="cylinder",
        design_pressure="2 MPa",
        inside_diameter="1600 mm",
        allowable_stress=f"{0.9 * 345} MPa",
        joint_efficiency=0.85,
        corrosion_allowance="0 mm",
        nominal_thickness="12 mm",
    )
    assert test["maximum_test_pressure"] == pytest.approx(shell["maximum_allowable_pressure"], rel=1e-12)
    # A liquid head lowers the pressure allowed at the top by exactly that head.
    lower = _run(
        "V-1307", test_pressure="2 MPa", test_medium="liquid", components=[{**course, "static_head": "150 kPa"}]
    )
    assert test["maximum_test_pressure"] - lower["maximum_test_pressure"] == pytest.approx(0.15)


def test_vessels_batch_32_independent_checks():
    # V-6301: published SkyCiv example values (K_z 0.865 / 0.914, q 1202.87 / 1271.01 Pa).
    wind = dict(wind_speed="52 m/s", exposure="C", directionality_factor=0.85, ground_elevation="110 m")
    low = _run("V-6301", height="5 m", **wind)
    high = _run("V-6301", height="6.5 m", **wind)
    assert low["exposure_coefficient"] == pytest.approx(0.865, abs=5e-4)
    assert high["exposure_coefficient"] == pytest.approx(0.914, abs=5e-4)
    assert low["velocity_pressure"] == pytest.approx(1202.87, rel=5e-4)
    assert high["velocity_pressure"] == pytest.approx(1271.01, rel=5e-4)
    # K_z rises with height and from exposure B to D at the same height.
    values = [_run("V-6301", height="20 m", **{**wind, "exposure": e})["exposure_coefficient"] for e in "BCD"]
    assert values == sorted(values)
    # V-1005: efficiency never rises when less of the weld is examined.
    from calcbasis_mechanical.vessels.v1005_joint_efficiency import TABLE

    for joints in TABLE.values():
        for row in joints.values():
            ordered = [row[k] for k in ("full", "spot", "none") if k in row]
            assert ordered == sorted(ordered, reverse=True)
    # V-1001: design pressure of the vacuum case is continuous at the 0.08 MPa switch.
    assert _run("V-1001", case="vacuum_with_relief", pressure_difference="0.08 MPa")[
        "design_pressure"
    ] == pytest.approx(0.1)


def test_vessels_batch_33_independent_checks():
    # V-9009: resistances printed in the public reproduction of the table (rounded there to two digits).
    printed = {
        "river_water": (0.0003, 0.0001),
        "sea_water": (0.001, 0.0003),
        "cooling_tower_water": (0.0003, 0.00017),
        "towns_water_hard": (0.001, 0.0005),
        "steam_condensate": (0.00067, 0.0002),
        "flue_gases": (0.0005, 0.0002),
        "boiling_organics": (0.0004, 0.0004),
    }
    for fluid, (dirty, clean) in printed.items():
        out = _run("V-9009", fluid=fluid)
        assert out["fouling_resistance"] == pytest.approx(dirty, rel=0.2)
        assert out["fouling_resistance_clean"] == pytest.approx(clean, rel=0.2)
        assert out["fouling_resistance"] >= out["fouling_resistance_clean"]


def test_vessels_batch_34_independent_checks():
    # V-4002 / V-4004: Paget Equipment example (5 in. nozzle with pad), printed areas in square inches.
    in2 = 645.16
    paget = {
        "opening_diameter": "4.938 inch",
        "shell_thickness": "0.25 inch",
        "nozzle_thickness": "0.3125 inch",
        "shell_allowable_stress": "18800 psi",
        "nozzle_allowable_stress": "17100 psi",
        "joint_efficiency_e1": 1.0,
        "outer_weld_leg": "0.25 inch",
        "pad_thickness": "0.25 inch",
        "pad_outside_diameter": "8 inch",
        "pad_allowable_stress": "18800 psi",
        "pad_weld_leg": "0.1786 inch",
    }
    out = _run("V-4002", shell_required_thickness="0.2255 inch", nozzle_required_thickness="0.0291 inch", **paget)
    printed = {
        "required_area": 1.1263,
        "shell_area": 0.1196,
        "nozzle_area": 0.3222,
        "outer_weld_area": 0.0568,
        "pad_weld_area": 0.0319,
        "pad_area": 0.6093,
        "available_area": 1.1398,
    }
    for key, value in printed.items():
        assert out[key] / in2 == pytest.approx(value, abs=6.0e-5), key
    ext = _run("V-4004", shell_required_thickness="0.215809 inch", nozzle_required_thickness="0.0193 inch", **paget)
    for key, value in {
        "required_area": 0.5389,
        "shell_area": 0.1669,
        "nozzle_area": 0.3334,
        "available_area": 1.1983,
    }.items():
        assert ext[key] / in2 == pytest.approx(value, abs=6.0e-5), key

    # V-8312: the three UG-28 examples of the API 510 course slides (psi), and continuity of the two branches.
    for do, t, b, pa in ((40.0, 1.25, 13000.0, 541.66), (54.0, 1.125, 15000.0, 416.66)):
        got = _run(
            "V-8312",
            tube_outside_diameter=f"{do} inch",
            wall_thickness=f"{t} inch",
            undertolerance=0.0,
            corrosion_allowance="0 mm",
            allowable_stress="17500 psi",
            joint_efficiency=1.0,
            external_pressure="100 psi",
            factor_b=f"{b} psi",
        )
        assert got["allowable_external_pressure"] / 0.00689476 == pytest.approx(pa, rel=2.0e-3)
    from calcbasis_mechanical.vessels.v8312_tube_wall_pressure import external_allowable

    thin, _ = external_allowable(10.0, 100.0, None)
    thick, _ = external_allowable(10.0 - 1.0e-9, 100.0, 1.0e9)
    assert thin == pytest.approx(thick, rel=1.0e-3)

    # V-8313: the factor tends to 1 for a gentle bend and the two results are consistent.
    bend = _run(
        "V-8313",
        tube_outside_diameter="19.05 mm",
        bend_mean_radius="5000 mm",
        straight_required_thickness="1.5 mm",
        nominal_wall="2.11 mm",
    )
    assert bend["wall_before_bending"] == pytest.approx(1.5, rel=1.0e-3)
    assert bend["wall_after_bending"] * bend["bend_factor"] == pytest.approx(2.11)

    # V-9010: every range is ordered and the printed extremes are present.
    from calcbasis_mechanical.vessels.v9010_typical_overall_coefficients import COEFFICIENTS

    assert len(COEFFICIENTS) == 36
    assert all(0.0 < low < high for low, high in COEFFICIENTS.values())
    assert min(low for low, _ in COEFFICIENTS.values()) == 5.0
    assert max(high for _, high in COEFFICIENTS.values()) == 4000.0


def test_vessels_batch_35_independent_checks():
    # V-6401: SkyCiv ASCE 7-16 example; its printed values carry Cs rounded to 0.0645.
    kip = 4.4482216
    heights = (15.0, 30.0, 45.0, 60.0, 75.0)
    weights = (1878.951, 1878.951, 1878.951, 1878.951, 1432.401)
    out = _run(
        "V-6401",
        sds=0.708,
        sd1=0.402,
        s1=0.402,
        response_modification=8,
        importance_factor=1.0,
        period="0.7792 s",
        long_period="16 s",
        levels=[{"weight": f"{w} kip", "height": f"{h} ft"} for w, h in zip(weights, heights, strict=True)],
    )
    assert out["coefficient_basic"] == pytest.approx(0.0885, abs=5.0e-5)
    assert out["coefficient_upper"] == pytest.approx(0.0645, abs=5.0e-5)
    assert out["coefficient_lower"] == pytest.approx(0.0312, abs=5.0e-5)
    assert out["distribution_exponent"] == pytest.approx(1.1396, abs=5.0e-5)
    assert out["seismic_weight"] / kip == pytest.approx(8948.203, rel=1.0e-6)
    assert out["base_shear"] / kip == pytest.approx(577.159, rel=3.0e-4)
    # printed storey forces (kips), bottom to top
    printed = (35.3501, 77.8845, 123.6315, 171.5980, 168.6950)
    moment = sum(f * h for f, h in zip(printed, heights, strict=True))  # kip ft
    assert out["overturning_moment"] / (kip * 0.3048) == pytest.approx(moment, rel=3.0e-4)

    # V-1308: the test pressure is always the design pressure; the requirement follows clause 4.7.2.
    for toxicity, leakage, required in (
        ("extreme", "tolerated", 1.0),
        ("high", "not_tolerated", 1.0),
        ("moderate", "not_tolerated", 1.0),
        ("mild_or_none", "tolerated", 0.0),
    ):
        got = _run("V-1308", design_pressure="1.0 MPa", toxicity=toxicity, slight_leakage=leakage)
        assert got["tightness_test_pressure"] == pytest.approx(1.0)
        assert got["leak_test_required"] == required


def test_vessels_batch_36_independent_checks():
    # V-1019: the limits of Table 1 join without a step at the edges of the thickness ranges.
    from calcbasis_mechanical.vessels.v1019_fabrication_tolerances import misalignment_limit

    for joint, edges in (("A", (12.0, 50.0)), ("B", (20.0, 40.0, 50.0))):
        for edge in edges:
            below = misalignment_limit(edge, joint)
            above = misalignment_limit(edge + 1.0e-6, joint)
            assert above == pytest.approx(below, rel=0.05), (joint, edge)
    assert misalignment_limit(200.0, "A") == 10.0
    assert misalignment_limit(200.0, "B") == 20.0
    assert misalignment_limit(60.0, "B", 3.0) == 1.5
    assert misalignment_limit(60.0, "B", 6.0) == 2.0
    assert misalignment_limit(4.0, "A", 6.0) == 1.0

    # V-1021: every steel group of the table, at a thickness just above and just below its limit.
    from calcbasis_mechanical.vessels.v1021_pwht_requirement import GROUPS

    common = {"preheat": "below_100_degC", "toxicity": "moderate", "stress_corrosion": "none_noted"}
    for group, (limit, _, cold) in GROUPS.items():
        extra = {"design_temperature": "0 degC"} if cold is not None else {}
        if limit is None:
            assert _run("V-1021", steel_group=group, joint_thickness="80 mm", **common)["pwht_required"] == 0.0
            continue
        above = _run("V-1021", steel_group=group, joint_thickness=f"{limit + 1.0} mm", **common, **extra)
        assert above["pwht_required"] == 1.0, group
        if limit > 0.0:
            below = _run("V-1021", steel_group=group, joint_thickness=f"{limit - 1.0} mm", **common, **extra)
            assert below["pwht_required"] == 0.0, group

    # V-1022: each condition of 10.3.1 alone switches an otherwise spot-examined vessel to full examination.
    base = {
        "vessel_category": "II",
        "design_pressure": "1.0 MPa",
        "pressure_test": "hydraulic",
        "joint_coefficient": 0.85,
        "design_documents": "not_specified",
        "welding": "other",
        "toxicity": "moderate",
        "service": "not_low_temperature",
        "design_temperature": "100 degC",
        "steel_group": "carbon_q345r_q370r_austenitic",
        "joint_thickness": "16 mm",
    }
    assert _run("V-1022", **base)["full_examination"] == 0.0
    for change in (
        {"vessel_category": "III", "design_pressure": "1.6 MPa"},
        {"pressure_test": "pneumatic_or_combined"},
        {"joint_coefficient": 1.0},
        {"design_documents": "full_examination_specified"},
        {"welding": "flux_cored_wire"},
        {"toxicity": "extreme"},
        {"service": "low_temperature_vessel", "design_temperature": "-41 degC"},
        {"service": "low_temperature_vessel", "design_temperature": "-30 degC", "joint_thickness": "26 mm"},
        {"joint_thickness": "31 mm"},
        {"steel_group": "15crmor_14cr1mor_duplex", "joint_thickness": "17 mm"},
        {"steel_group": "ferritic_stainless_or_other_crmo"},
        {"steel_group": "low_alloy_rm_over_540"},
    ):
        assert _run("V-1022", **{**base, **change})["full_examination"] == 1.0, change
    assert _run("V-1022", **{**base, "vessel_category": "III"})["full_examination"] == 0.0

    # V-1107: the fractions are the safety factors of EN 13445-3 (1.5 and 2.4; 1.5, 1.2 and 3).
    out = _run("V-1107", material="ferritic_steel", yield_strength_t="240 MPa", tensile_strength_20="480 MPa")
    assert out["design_stress"] == pytest.approx(min(240.0 / 1.5, 480.0 / 2.4))
    out = _run(
        "V-1107",
        material="austenitic_steel_elongation_above_35",
        yield_strength_t="150 MPa",
        tensile_strength_t="400 MPa",
    )
    assert out["design_stress"] == pytest.approx(max(150.0 / 1.5, min(150.0 / 1.2, 400.0 / 3.0)))


def test_vessels_batch_37_independent_checks():
    # V-1016: depth against the head maker's formula, volume by slicing the profile.
    for da, s in ((1000.0, 10.0), (2400.0, 16.0), (600.0, 6.0)):
        out = _run(
            "V-1016",
            head_type="klopper_din_28011",
            outside_diameter=f"{da} mm",
            wall_thickness=f"{s} mm",
            straight_flange="0 mm",
        )
        assert out["inside_depth"] == pytest.approx(0.1935 * da - 0.455 * s, rel=2e-3)
        assert out["volume"] * 1e9 == pytest.approx(0.1 * (da - 2 * s) ** 3, rel=0.02)
    for form, crown_k, knuckle_k in (("klopper_din_28011", 1.0, 0.1), ("korbbogen_din_28013", 0.8, 0.154)):
        da, s = 1600.0, 12.0
        out = _run(
            "V-1016", head_type=form, outside_diameter=f"{da} mm", wall_thickness=f"{s} mm", straight_flange="0 mm"
        )
        crown, knuckle, r0 = crown_k * da, knuckle_k * da, da / 2 - s
        depth = out["inside_depth"]
        z_join = knuckle * math.sqrt(1 - ((r0 - knuckle) / (crown - knuckle)) ** 2)  # knuckle height above the rim
        n, volume = 20000, 0.0
        for i in range(n):
            z = (i + 0.5) * depth / n
            if z < z_join:
                radius = r0 - knuckle + math.sqrt(knuckle**2 - z**2)
            else:
                radius = math.sqrt(crown**2 - (crown - depth + z) ** 2)
            volume += math.pi * radius**2 * depth / n
        assert out["volume"] * 1e9 == pytest.approx(volume, rel=1e-6)

    # V-1118: in every thickness range the four classes share one total band; B is -0.3, C has no minus,
    # D is symmetrical.
    for t in (3, 6, 10, 20, 30, 60, 100, 200, 250):
        rows = {c: _run("V-1118", nominal_thickness=f"{t} mm", tolerance_class=c) for c in "ABCD"}
        bands = {round(r["lower_tolerance"] + r["upper_tolerance"], 9) for r in rows.values()}
        assert len(bands) == 1, t
        assert rows["B"]["lower_tolerance"] == 0.3
        assert rows["C"]["lower_tolerance"] == 0.0
        assert rows["D"]["lower_tolerance"] == rows["D"]["upper_tolerance"]

    # V-2406: C = 3.2 is the centre stress of a simply supported circular plate of diameter p (nu = 0.3).
    base = {"stay_pitch": "240 mm", "design_pressure": "0.8 MPa", "allowable_stress": "130 MPa"}
    out = _run("V-2406", **base, stay_attachment="nuts_inside_and_outside_with_washers")
    plate = 240.0 * math.sqrt(3 * (3 + 0.3) * 0.8 / (32 * 130.0))
    assert out["required_thickness"] == pytest.approx(plate, rel=0.01)
    # the chosen plate at the required thickness carries exactly the design pressure
    back = _run(
        "V-2406",
        **base,
        stay_attachment="nuts_inside_and_outside_with_washers",
        plate_thickness=f"{out['required_thickness']!r} mm",
    )
    assert back["allowable_pressure"] == pytest.approx(0.8)
    assert back["maximum_pitch"] == pytest.approx(240.0)


def _air_cooler_cells(rows, passes, ntu, r, n=600):
    """Outside-stream effectiveness of a tube bundle from the heat balance of n cells along each row.

    The outside stream (capacity rate 1, inlet 0) crosses rows 1..rows; the tube stream (capacity rate 1/r,
    inlet 1) enters the rows the outside stream leaves by, is mixed between passes and reverses direction.
    """
    per = rows // passes
    c = 1.0 / r / per
    a = -math.expm1(-ntu / rows) / n
    inlet = [1.0] * passes
    for _ in range(500):
        air = [0.0] * n
        new = [1.0] + [0.0] * (passes - 1)
        for row in range(rows):
            ps = passes - 1 - row // per
            t = inlet[ps]
            for i in range(n) if ps % 2 == 0 else reversed(range(n)):
                mean = (t + a * air[i] / (2 * c)) / (1 + a / (2 * c))
                q = a * (mean - air[i])
                air[i] += q * n
                t -= q / c
            if ps + 1 < passes:
                new[ps + 1] += t / per
        if max(abs(x - y) for x, y in zip(new, inlet, strict=True)) < 1e-13:
            break
        inlet = new
    return sum(air) / n


def test_vessels_batch_38_independent_checks():
    from calcbasis_mechanical.vessels.v9004_crossflow_correction import crossflow_factor
    from calcbasis_mechanical.vessels.v9405_air_cooler_correction import ARRANGEMENTS, row_effectiveness, row_factor
    from calcbasis_mechanical.vessels.v9504_offset_strip_fin import factors

    # V-9405: every closed form against the cell-by-cell heat balance.
    for name, (rows, passes) in ARRANGEMENTS.items():
        for ntu, r in ((0.5, 0.5), (1.5, 1.0), (3.0, 2.0), (2.0, 0.2)):
            assert row_effectiveness(name, ntu, r) == pytest.approx(
                _air_cooler_cells(rows, passes, ntu, r), rel=2e-6
            ), (
                name,
                ntu,
                r,
            )
    # value documented by the ht library for two rows in two passes
    assert row_effectiveness("two_rows_two_passes_counterflow", 2.0, 0.5) == pytest.approx(0.7523072855817072)
    # one row is crossflow with the tube stream mixed (V-9004); more rows move towards both unmixed
    p, r = 25.0 / 90.0, 2.4
    one = row_factor("one_row", p, r)[0]
    assert one == pytest.approx(crossflow_factor("hot_mixed", p, r), rel=1e-9)
    four = row_factor("four_rows_one_pass", p, r)[0]
    assert one < row_factor("two_rows_one_pass", p, r)[0] < four < crossflow_factor("both_unmixed", p, r)
    assert four < row_factor("four_rows_two_passes_counterflow", p, r)[0]
    assert (
        row_factor("four_rows_two_passes_counterflow", p, r)[0]
        < row_factor("four_rows_four_passes_counterflow", p, r)[0]
    )
    # the tube stream may be the cold one: same P and R give the same factor
    hot = _run(
        "V-9405",
        hot_inlet_temperature="120 degC",
        hot_outlet_temperature="60 degC",
        cold_inlet_temperature="30 degC",
        cold_outlet_temperature="55 degC",
        tube_side_stream="hot",
        arrangement="three_rows_one_pass",
    )
    cold = _run(
        "V-9405",
        hot_inlet_temperature="120 degC",
        hot_outlet_temperature="95 degC",
        cold_inlet_temperature="30 degC",
        cold_outlet_temperature="90 degC",
        tube_side_stream="cold",
        arrangement="three_rows_one_pass",
    )
    assert cold["correction_factor"] == pytest.approx(hot["correction_factor"])

    # V-9504: limits of the two correlations. At low Re the brackets tend to 1 (laminar power laws); at high
    # Re the exponents combine to Re^(-0.5403 + 0.134) and Re^(-0.7422 + 0.4429).
    j1, f1 = factors(10.0, 0.25, 0.03, 0.07)
    j2, f2 = factors(20.0, 0.25, 0.03, 0.07)
    assert math.log(j2 / j1) / math.log(2.0) == pytest.approx(-0.5403, abs=2e-3)
    assert math.log(f2 / f1) / math.log(2.0) == pytest.approx(-0.7422, abs=2e-3)
    j1, f1 = factors(1.0e7, 0.25, 0.03, 0.07)
    j2, f2 = factors(2.0e7, 0.25, 0.03, 0.07)
    assert math.log(j2 / j1) / math.log(2.0) == pytest.approx(-0.4063, abs=2e-3)
    assert math.log(f2 / f1) / math.log(2.0) == pytest.approx(-0.2993, abs=2e-3)
    # film coefficient and pressure gradient follow from j and f
    out = _run(
        "V-9504",
        fin_spacing="1.5 mm",
        fin_height="6.2 mm",
        fin_thickness="0.1 mm",
        strip_length="3.2 mm",
        mass_velocity="10 kg/(m**2*s)",
        dynamic_viscosity="0.0185 mPa*s",
        specific_heat="1007 J/(kg*K)",
        prandtl_number=0.71,
        density="1.1 kg/m**3",
    )
    assert out["heat_transfer_coefficient"] == pytest.approx(out["colburn_factor"] * 10 * 1007 / 0.71 ** (2 / 3))
    assert out["pressure_gradient"] == pytest.approx(
        4 * out["friction_factor"] / (out["hydraulic_diameter"] / 1000) * 10**2 / (2 * 1.1)
    )
    assert 0.2 < out["colburn_factor"] / out["friction_factor"] < 0.35


def test_vessels_batch_39_independent_checks():
    from calcbasis_mechanical.vessels.v2108_gb_formed_heads import may_buckle
    from calcbasis_mechanical.vessels.v3105_gb_head_external_pressure import k1

    # V-3010: in the elastic range [p] = 0.0833·E/(R_o/δ_e)², one third above the ASME value 0.0625·E/(R_o/t)²
    gb = _run("V-3010", outside_radius="2000 mm", effective_thickness="8 mm", elastic_modulus="195000 MPa")
    assert gb["allowable_external_pressure"] == pytest.approx(195000.0 / 12.0 / 250.0**2)
    asme = _run("V-3003", outside_radius="2000 mm", thickness="8 mm", elastic_modulus="195000 MPa")
    assert gb["allowable_external_pressure"] / asme["allowable_external_pressure"] == pytest.approx(4.0 / 3.0)
    assert gb["factor_a"] == pytest.approx(asme["factor_a"])
    # V-3105: a hemisphere is the sphere, and an ellipsoidal head of ratio 1 has K1 = 0.5 (the same sphere)
    common = dict(effective_thickness="8 mm", elastic_modulus="195000 MPa", factor_b="60 MPa")
    hemi = _run("V-3105", head_shape="hemispherical", outside_diameter="4000 mm", **common)
    ell = _run("V-3105", head_shape="ellipsoidal", outside_diameter="4000 mm", diameter_depth_ratio="1", **common)
    sphere = _run("V-3010", outside_radius="2000 mm", **common)
    assert hemi["allowable_external_pressure"] == pytest.approx(sphere["allowable_external_pressure"])
    assert ell["allowable_external_pressure"] == pytest.approx(sphere["allowable_external_pressure"])
    assert k1(1.9) == pytest.approx(0.855) and k1(2.6) == pytest.approx(1.18)
    assert all(k1(a) < k1(a + 0.1) for a in (1.0, 1.35, 1.7, 2.05, 2.4))
    # V-2108: K = 1 and the cylinder-like formula for the standard head; M tabulated values
    std = _run(
        "V-2108",
        head_shape="ellipsoidal",
        design_pressure="1.6 MPa",
        allowable_stress="170 MPa",
        joint_efficiency="1",
        inside_diameter="2000 mm",
        diameter_depth_ratio="2",
    )
    assert std["required_thickness"] == pytest.approx(1.6 * 2000.0 / (340.0 - 0.8))
    tor = dict(
        head_shape="torispherical",
        design_pressure="0.3 MPa",
        allowable_stress="137 MPa",
        joint_efficiency="0.85",
        inside_diameter="4000 mm",
        crown_radius="4000 mm",
        knuckle_radius="400 mm",
        yield_strength="205 MPa",
    )
    need = _run("V-2108", **tor)
    assert need["shape_factor"] == pytest.approx(1.54, abs=0.005)  # tabulated M at R_i/r = 10
    assert need["buckling_possible"] == 1.0
    # the buckling thickness and the buckling pressure are inverses up to the rounded exponents of the standard
    back = _run("V-2108", **tor, effective_thickness=f"{need['buckling_thickness']} mm")
    assert back["buckling_pressure_limit"] == pytest.approx(0.3, rel=0.03)
    ell = dict(
        head_shape="ellipsoidal",
        design_pressure="0.15 MPa",
        allowable_stress="137 MPa",
        joint_efficiency="1",
        inside_diameter="5000 mm",
        diameter_depth_ratio="2",
        yield_strength="205 MPa",
    )
    need = _run("V-2108", **ell)
    assert need["buckling_possible"] == 1.0
    back = _run("V-2108", **ell, effective_thickness=f"{need['buckling_thickness']} mm")
    assert back["buckling_pressure_limit"] == pytest.approx(0.15, rel=0.08)  # 1.29 against 1/0.77 = 1.299
    # thick heads are never judged to buckle, thin ones always are
    assert not may_buckle("ellipsoidal", 2.0, 100.0) and may_buckle("ellipsoidal", 2.0, 1000.0)
    assert not may_buckle("torispherical", 5.0, 100.0) and may_buckle("torispherical", 5.0, 1000.0)
    # V-2109: the cylinder and cap thicknesses are the shell formulas of V-2007
    cap = _run(
        "V-2109",
        design_pressure="1 MPa",
        inside_diameter="1200 mm",
        crown_radius="1000 mm",
        head_allowable_stress="150 MPa",
        shell_allowable_stress="150 MPa",
        joint_efficiency="1",
        factor_q="2.2",
    )
    assert cap["shell_thickness"] == pytest.approx(1200.0 / 299.0)
    assert cap["head_thickness"] == pytest.approx(2000.0 / 599.0)
    assert cap["reinforced_thickness"] == pytest.approx(2.2 * cap["shell_thickness"])
    assert cap["minimum_reinforced_length"] ** 2 == pytest.approx(2.0 * 1200.0 * cap["reinforced_thickness"])


def test_vessels_batch_40_independent_checks():
    from calcbasis_mechanical.vessels.v2207_gb_conical_shell import knuckle_factors
    from calcbasis_mechanical.vessels.v3106_gb_cone_external_pressure import equivalent_length

    # V-2207: entries of tables 7-6 (K) and 7-7 (f) of GB/T 150.3-2024, as (angle, r/D_iL, value)
    for angle, ratio, k in (
        (10, 0.10, 0.6644),
        (30, 0.10, 0.7544),
        (60, 0.10, 1.3500),
        (60, 0.20, 1.0000),
        (45, 0.30, 0.6402),
        (55, 0.40, 0.6028),
        (35, 0.15, 0.7161),
        (30, 0.50, 0.5000),
    ):
        assert knuckle_factors(math.radians(angle), ratio)[0] == pytest.approx(k, abs=1.5e-4)
    for angle, ratio, f in ((30, 0.10, 0.5619), (45, 0.15, 0.6450), (60, 0.20, 0.8000), (20, 0.30, 0.5128)):
        assert knuckle_factors(math.radians(angle), ratio)[1] == pytest.approx(f, abs=1.5e-4)
    # the cone next to a knuckle is the plain cone formula at the diameter where the knuckle ends
    common = dict(design_pressure="1.6 MPa", allowable_stress="170 MPa", joint_efficiency="0.85")
    knuckled = _run(
        "V-2207",
        half_apex_angle="45 deg",
        large_end_diameter="2000 mm",
        large_end="knuckle",
        large_knuckle_radius="300 mm",
        **common,
    )
    reduced = 2000.0 - 2.0 * 300.0 * (1.0 - math.cos(math.radians(45.0)))
    plain = _run("V-2207", half_apex_angle="45 deg", large_end_diameter=f"{reduced} mm", large_end="plain", **common)
    assert knuckled["cone_thickness"] == pytest.approx(plain["cone_thickness"])
    # a plain cone is the cylinder of V-2007 divided by cos α
    assert plain["cone_thickness"] == pytest.approx(
        1.6 * reduced / (2 * 170 * 0.85 - 1.6) / math.cos(math.radians(45.0))
    )
    # V-3106: knuckle terms add to the plain length; a cone with equal ends would be a cylinder of length L_x
    alpha = math.radians(30.0)
    base = equivalent_length(700.0, 2020.0, 1020.0, alpha)
    assert base == pytest.approx(350.0 * (1.0 + 1020.0 / 2020.0))
    both = equivalent_length(700.0, 2020.0, 1020.0, alpha, 200.0, 14.0, 60.0)
    assert both - base == pytest.approx(214.0 * 0.5 + 60.0 * 1020.0 / 2020.0 * 0.5)
    assert equivalent_length(700.0, 2020.0, 2020.0, alpha) == pytest.approx(700.0)
    cone = _run(
        "V-3106",
        large_diameter="2020 mm",
        small_diameter="1020 mm",
        axial_length="866 mm",
        half_apex_angle="30 deg",
        nominal_thickness="12 mm",
        thickness_allowance="2 mm",
        factor_a="0.0012",
        elastic_modulus="200000 MPa",
    )
    assert cone["effective_thickness"] == pytest.approx(10.0 * math.cos(alpha))
    assert cone["allowable_external_pressure"] == pytest.approx(
        2 * 0.0012 * 2.0e5 / 3 / (2020.0 / (10.0 * math.cos(alpha)))
    )


def test_vessels_batch_41_independent_checks():
    from calcbasis_mechanical.vessels.v2211_gb_eccentric_cone import angles
    from calcbasis_mechanical.vessels.v2308_gb_flat_cover import shape_factor

    # V-2308: the bolted cover is the ASME form of V-2302 with 1.78 in place of 1.9
    gb = _run(
        "V-2308",
        design_pressure="1.6 MPa",
        allowable_stress="147 MPa",
        joint_efficiency="1",
        shape="circular",
        attachment="bolted_gasket_9_10",
        calculation_diameter="700 mm",
        operating_bolt_load="520000 N",
        seating_bolt_load="610000 N",
        gasket_moment_arm="30 mm",
        ambient_allowable_stress="170 MPa",
    )
    by_hand = 700.0 * math.sqrt(0.3 * 1.6 / 147.0 + 1.78 * 520000.0 * 30.0 / (147.0 * 700.0**3))
    assert gb["operating_thickness"] == pytest.approx(by_hand)
    # seating does not depend on the pressure
    assert gb["seating_thickness"] == pytest.approx(700.0 * math.sqrt(1.78 * 610000.0 * 30.0 / (170.0 * 700.0**3)))
    # a square cover has Z = 1, and the cap of 2.5 starts at a/b = 0.375
    assert shape_factor(500.0, 500.0) == pytest.approx(1.0)
    assert shape_factor(375.0, 1000.0) == pytest.approx(2.5) and shape_factor(100.0, 1000.0) == 2.5
    # a circular cover with K = 0.3 is the clamped-edge plate of V-2311 type: thickness scales with √p and D
    one = _run(
        "V-2308",
        design_pressure="1 MPa",
        allowable_stress="150 MPa",
        joint_efficiency="1",
        shape="circular",
        attachment="locked_butt_7b",
        calculation_diameter="600 mm",
    )
    four = _run(
        "V-2308",
        design_pressure="4 MPa",
        allowable_stress="150 MPa",
        joint_efficiency="1",
        shape="circular",
        attachment="locked_butt_7b",
        calculation_diameter="1200 mm",
    )
    assert one["required_thickness"] == pytest.approx(600.0 * math.sqrt(0.5 / 150.0))
    assert four["required_thickness"] == pytest.approx(4.0 * one["required_thickness"])
    # V-2211: one side parallel to the axis at the largest offset; zero offset is the concentric cone of V-2207
    steep, flat = angles(1600.0, 1000.0, 300.0, 900.0)
    assert flat == pytest.approx(0.0, abs=1e-12) and math.tan(steep) == pytest.approx(600.0 / 900.0)
    common = dict(
        design_pressure="1 MPa", allowable_stress="150 MPa", joint_efficiency="1", factor_q1="1.2", factor_q2="1.8"
    )
    ecc = _run(
        "V-2211",
        large_end_diameter="1600 mm",
        small_end_diameter="1000 mm",
        axis_offset="0 mm",
        axial_length="900 mm",
        **common,
    )
    con = _run(
        "V-2207",
        half_apex_angle=f"{math.degrees(math.atan(300.0 / 900.0))} deg",
        large_end_diameter="1600 mm",
        large_end="plain",
        small_end_diameter="1000 mm",
        small_end="plain",
        **common,
    )
    assert ecc["cone_thickness"] == pytest.approx(con["cone_thickness"])
    assert ecc["large_end_thickness"] == pytest.approx(con["large_end_thickness"])
    assert ecc["small_end_thickness"] == pytest.approx(con["small_end_thickness"])
    assert ecc["required_thickness"] == pytest.approx(
        max(con[k] for k in ("cone_thickness", "large_end_thickness", "small_end_thickness"))
    )


def test_vessels_batch_42_independent_checks():
    from calcbasis_mechanical.vessels.v4012_gb_opening_reinforcement import areas, diameter_limit

    # limits of the equal-area method (8.1.2)
    assert diameter_limit("cylinder", 1000.0) == 500.0 and diameter_limit("cylinder", 1500.0) == 520.0
    assert diameter_limit("cylinder", 1800.0) == 600.0 and diameter_limit("cylinder", 4000.0) == 1000.0
    assert diameter_limit("formed_head_or_sphere", 3000.0) == 1500.0 and diameter_limit("cone", 1200.0) == 400.0
    # with f_r = 1, no excess in the nozzle and a wide plate, the metal removed d·δ is replaced by (B − d)(δ_e − δ):
    # a shell twice as thick as required reinforces itself exactly when B = 2·d
    a = areas(300.0, 10.0, 20.0, 20.0, 8.0, 5.0, 5.0, 100.0, 0.0, 0.0, 1.0)
    assert a["effective_width"] == 600.0 and a["nozzle_excess_area"] == 0.0
    assert a["shell_excess_area"] == pytest.approx(a["required_area"])
    # a weaker nozzle (f_r < 1) raises the required area and lowers both available areas
    b = areas(300.0, 10.0, 14.0, 16.0, 12.0, 10.0, 2.0, 100.0, 30.0, 1.0, 0.8)
    c = areas(300.0, 10.0, 14.0, 16.0, 12.0, 10.0, 2.0, 100.0, 30.0, 1.0, 1.0)
    assert b["required_area"] > c["required_area"]
    assert b["shell_excess_area"] < c["shell_excess_area"] and b["nozzle_excess_area"] == pytest.approx(
        0.8 * c["nozzle_excess_area"]
    )
    # heights are capped by √(d·δ_nt) and by the actual projection
    assert c["outside_height"] == pytest.approx(60.0) and c["inside_height"] == 30.0
    # external pressure needs half the area
    common = dict(
        shell_type="cylinder",
        shell_inside_diameter="1200 mm",
        opening_diameter="156 mm",
        shell_required_thickness="8.2 mm",
        shell_effective_thickness="10 mm",
        shell_nominal_thickness="12 mm",
        nozzle_nominal_thickness="8 mm",
        nozzle_effective_thickness="6.5 mm",
        nozzle_required_thickness="0.4 mm",
        outside_projection="120 mm",
        strength_ratio="0.9",
    )
    inside = _run("V-4012", loading="internal_pressure", **common)
    outside = _run("V-4012", loading="external_pressure", **common)
    assert outside["required_area"] == pytest.approx(0.5 * inside["required_area"])
    assert outside["available_area"] == pytest.approx(inside["available_area"])
    # V-4001: the GB rule still gives the table 8-1 walls
    gb = _run(
        "V-4001",
        code="gb_150_3",
        opening_diameter="57 mm",
        design_pressure="1.6 MPa",
        nozzle_wall_thickness="5 mm",
        connection="welded",
    )
    assert gb["minimum_nozzle_wall"] == 5.0 and gb["exempt"] == 1.0


def test_vessels_batch_43_independent_checks():
    from calcbasis_mechanical.vessels.v4201_gb_ligament_efficiency import diagonal, equivalent_longitudinal

    # end values of the equivalent longitudinal efficiency: along the axis the plain ligament, around the
    # circumference twice the plain ligament (the axial stress is half the hoop stress)
    for ratio in (1.2, 1.5, 2.0, 5.0, 20.0):
        assert equivalent_longitudinal(0.0, ratio) == pytest.approx(1.0 - 1.0 / ratio)
        assert equivalent_longitudinal(math.pi / 2.0, ratio) == pytest.approx(2.0 * (1.0 - 1.0 / ratio))
        assert equivalent_longitudinal(math.radians(89.999), ratio) == pytest.approx(
            2.0 * (1.0 - 1.0 / ratio), rel=1.0e-4
        )
    # in a staggered pattern cos θ = S1/(2·S3); with that angle figure 8-9 and figure 8-10 are the same rule
    d = 51.0
    for s1, s3 in ((102.0, 102.0), (120.0, 90.0), (150.0, 80.0), (90.0, 140.0), (200.0, 100.0)):
        theta = math.acos(s1 / (2.0 * s3))
        assert diagonal((s1 - d) / s1, s3, s1) == pytest.approx(equivalent_longitudinal(theta, s3 / d))
    # the same rule multiplied through by cos²θ, which stays finite at 90°
    for deg, ratio in ((30.0, 1.5), (45.0, 2.0), (60.0, 3.0), (75.0, 1.3)):
        c2 = math.cos(math.radians(deg)) ** 2
        other = (1.0 + c2 - (1.0 / ratio) * math.sqrt(3.0 * c2 + 1.0)) / (1.5 * c2 + 0.5)
        assert equivalent_longitudinal(math.radians(deg), ratio) == pytest.approx(other)
    r = _run(
        "V-4201", arrangement="staggered", hole_diameter="51 mm", longitudinal_pitch="120 mm", diagonal_pitch="90 mm"
    )
    assert r["ligament_efficiency"] == pytest.approx(min(r["longitudinal_efficiency"], r["diagonal_efficiency"]))
    one = _run(
        "V-4201", arrangement="longitudinal_group", hole_diameter="51 mm", group_length="102 mm", hole_count="1 1"
    )
    assert one["ligament_efficiency"] == pytest.approx(0.5)

    # low-temperature low-stress condition: the adjusted temperature moves by 50 or 40 °C only when it applies
    base = dict(
        design_temperature="-60 degC",
        component_kind="membrane_governed",
        tensile_strength="490 MPa",
        ambient_allowable_stress="181 MPa",
    )
    ok = _run("V-1208", heat_treatment="post_weld_heat_treated", membrane_stress="45 MPa", **base)
    aw = _run("V-1208", heat_treatment="as_welded", membrane_stress="45 MPa", **base)
    no = _run("V-1208", heat_treatment="as_welded", membrane_stress="46 MPa", **base)
    assert ok["selection_temperature"] == pytest.approx(-10.0) and aw["selection_temperature"] == pytest.approx(-20.0)
    assert no["low_stress_condition"] == 0.0 and no["selection_temperature"] == pytest.approx(-60.0)


def test_vessels_batch_44_independent_checks():
    from calcbasis_mechanical.vessels.v1001_design_pressure import margin_rule
    from calcbasis_mechanical.vessels.v3304_gb_axial_compression_allowable import (
        class_limits,
        ideal_critical_stress,
        knock_down,
    )

    # the class boundaries in ω are the same conditions as β = 0.2 and β = 1.2
    e, nu, rel, length = 200000.0, 0.3, 300.0, 5000.0
    k = math.sqrt(3.0 * (1.0 - nu**2))
    for beta_target in (0.2, 1.2):
        ratio = beta_target * e / (k * rel)  # R_o/δ_e that gives this β
        t = 10.0
        radius = ratio * t
        sigma_cr = e * t / (radius * k)
        assert rel / sigma_cr == pytest.approx(beta_target)
        omega = length / math.sqrt(radius * t)
        omega_p, omega_e = class_limits(length, radius, e, rel, nu)
        assert omega == pytest.approx(omega_p if beta_target == 0.2 else omega_e)
    # ρ is continuous at both boundaries and never above 0.9
    assert knock_down(10.0, 10.0, 24.5) == 0.9
    assert knock_down(10.0 + 1.0e-9, 10.0, 24.5) == pytest.approx(0.9)
    at_e = 0.207 + 0.602 * math.exp(-0.067 * 24.5)
    assert knock_down(24.5, 10.0, 24.5) == pytest.approx(at_e)
    assert knock_down(24.5 + 1.0e-9, 10.0, 24.5) == pytest.approx(at_e)
    assert knock_down(1.0e4, 10.0, 24.5) == pytest.approx(0.207)
    # σ_acr: yield below β = 0.2, nearly continuous there (0.1946 against 0.2 of σ_cr)
    assert ideal_critical_stress(1000.0, 0.2, 50.0, 200.0) == 200.0
    assert ideal_critical_stress(1000.0, 0.2 + 1.0e-9, 50.0, 200.0) == pytest.approx(194.64, rel=1.0e-4)
    assert ideal_critical_stress(100.0, 2.0, 1.0e3, 200.0) == pytest.approx(101.2)
    # thicker wall never lowers the allowable stress
    values = [
        _run(
            "V-3304",
            outside_diameter="3000 mm",
            effective_thickness=f"{t} mm",
            length="6000 mm",
            elastic_modulus="200000 MPa",
            yield_strength="300 MPa",
            allowable_stress="200 MPa",
        )["allowable_compressive_stress"]
        for t in (4, 6, 8, 12, 16, 24, 40)
    ]
    assert values == sorted(values)

    # V-1001: the three margin rules of annex B.4.8 join without a gap at 0.5 MPa
    assert margin_rule(0.5)[0] == pytest.approx(0.55) and margin_rule(0.4999999)[0] == pytest.approx(0.55)
    assert margin_rule(10.0)[0] == pytest.approx(10.7) and margin_rule(9.999)[0] == pytest.approx(10.9989)
    assert margin_rule(0.05) == (None, None) and margin_rule(35.0) == (None, None)
    r = _run("V-1001", case="safety_valve", working_pressure="2 MPa")
    assert r["design_pressure"] == pytest.approx(2.2) and r["set_tolerance"] == pytest.approx(0.066)


def test_vessels_batch_45_independent_checks():
    from calcbasis_mechanical.vessels.v8007_gb_tube_stability_stress import radius_of_gyration, stability_stress
    from calcbasis_mechanical.vessels.v8307_gb_impingement_entrance_area import (
        bundle_entrance_area,
        shell_entrance_area,
    )
    from calcbasis_mechanical.vessels.v8308_gb_channel_cover_thickness import (
        allowable_deflection,
        deflection,
        deflection_thickness,
    )

    # V-8007: i equals √(I/A) of the tube section; the two formulas meet at R_eL/3 when l_cr/i = C_r
    d, t = 25.0, 2.5
    inertia = math.pi * (d**4 - (d - 2 * t) ** 4) / 64.0
    area = math.pi * (d**2 - (d - 2 * t) ** 2) / 4.0
    assert radius_of_gyration(d, t) == pytest.approx(math.sqrt(inertia / area))
    e, rel = 195000.0, 205.0
    c_r = math.pi * math.sqrt(2.0 * e / rel)
    assert stability_stress(c_r, e, rel) == pytest.approx(rel / 3.0)
    assert stability_stress(c_r * (1.0 - 1.0e-9), e, rel) == pytest.approx(rel / 3.0)
    # elastic branch is the Euler stress over 1.5; short tubes tend to R_eL/1.5
    assert stability_stress(200.0, e, rel) == pytest.approx(math.pi**2 * e / 200.0**2 / 1.5)
    assert stability_stress(1.0e-9, e, rel) == pytest.approx(rel / 1.5)
    values = [stability_stress(x, e, rel) for x in range(10, 400, 10)]
    assert values == sorted(values, reverse=True)
    # an interior span governs over a shorter end span only when it exceeds end/√2
    common = dict(
        tube_outside_diameter="25 mm",
        tube_wall_thickness="2.5 mm",
        support="baffled",
        elastic_modulus="195000 MPa",
        yield_strength="205 MPa",
        allowable_stress="137 MPa",
    )
    assert _run("V-8007", end_span="1000 mm", baffle_span="700 mm", **common)["buckling_length"] == pytest.approx(
        1000.0 / math.sqrt(2.0)
    )
    assert _run("V-8007", end_span="1000 mm", baffle_span="720 mm", **common)["buckling_length"] == pytest.approx(720.0)

    # V-8308: formula (8-5) is formula (8-6) solved for the thickness at y = [Y]
    args = (640.0, 715.0, 1.6, 191000.0, 196.0, 4698.0)
    for limit in (0.8, 1.25, 2.0):
        thickness = deflection_thickness(*args, limit)
        assert deflection(*args, thickness) == pytest.approx(limit)
    assert allowable_deflection(600.0) == 0.8
    assert allowable_deflection(640.0) == pytest.approx(0.8) and allowable_deflection(1000.0) == pytest.approx(1.25)
    assert allowable_deflection(1600.0) == 2.0 and allowable_deflection(2400.0) == 2.0
    # deflection falls with the cube of the thickness
    assert deflection(*args, 40.0) / deflection(*args, 80.0) == pytest.approx(8.0)

    # V-8307: with a plate nothing flows through the bundle under the nozzle; without one the term is the
    # nozzle bore area times the open fraction of the tube field
    bore, pitch, tube = 203.0, 32.0, 25.0
    assert shell_entrance_area(bore, 60.0, pitch, tube, 1.0, True) == pytest.approx(math.pi * bore * 60.0)
    extra = shell_entrance_area(bore, 60.0, pitch, tube, 0.866, False) - math.pi * bore * 60.0
    assert extra == pytest.approx(math.pi * bore**2 / 4.0 * (pitch - tube) / (0.866 * pitch))
    # a plate as large as B_s·K leaves only the gap between bundle and shell
    assert bundle_entrance_area(400.0, 800.0, 760.0, 200.0, 80000.0, pitch, tube, 1.0) == pytest.approx(400.0 * 40.0)
    # momentum flux scales with the square of the flow
    base = dict(fluid_kind="non_erosive_single_phase", density="995 kg/m**3", nozzle_inside_diameter="203 mm")
    one = _run("V-8307", mass_flow="30 kg/s", impingement_plate="none", **base)["nozzle_momentum_flux"]
    two = _run("V-8307", mass_flow="60 kg/s", impingement_plate="none", **base)["nozzle_momentum_flux"]
    assert two / one == pytest.approx(4.0)


def test_vessels_batch_46_independent_checks():
    from calcbasis_mechanical.vessels.v8306_gb_pass_partition_thickness import (
        allowable_difference,
        partition_thickness,
    )

    # V-8306: the allowable pressure difference is the inverse of formula (8-7)
    for width, dp, factor, stress in ((400.0, 0.1, 0.307, 147.0), (800.0, 0.02, 0.75, 120.0)):
        thickness = partition_thickness(width, dp, factor, stress)
        assert allowable_difference(width, thickness, factor, stress) == pytest.approx(dp)
    # (8-7) is the plate bending stress B·Δp·(b/δ)² set equal to 1.5·[σ]
    thickness = partition_thickness(500.0, 0.06, 0.4968, 147.0)
    assert 0.4968 * 0.06 * (500.0 / thickness) ** 2 == pytest.approx(1.5 * 147.0)
    # thickness grows with the square root of the pressure difference and in proportion to b
    assert partition_thickness(500.0, 0.24, 0.5, 147.0) == pytest.approx(
        2.0 * partition_thickness(500.0, 0.06, 0.5, 147.0)
    )
    assert partition_thickness(1000.0, 0.06, 0.5, 147.0) == pytest.approx(
        2.0 * partition_thickness(500.0, 0.06, 0.5, 147.0)
    )

    # V-8317: same formula as V-8306, with the 6 mm and 8 mm minimums
    common = dict(
        plate_dimension="900 mm", pressure_difference="0.04 MPa", dimension_factor="0.5", allowable_stress="120 MPa"
    )
    plain = _run("V-8306", **common)["calculated_thickness"]
    strips = _run("V-8317", shell_seal="sealing_strips", **common)
    assert strips["calculated_thickness"] == pytest.approx(plain) and strips["required_thickness"] == pytest.approx(
        plain
    )
    small = dict(common, pressure_difference="0.001 MPa")
    assert _run("V-8317", shell_seal="sealing_strips", **small)["required_thickness"] == 6.0
    assert _run("V-8317", shell_seal="welded", **small)["required_thickness"] == 8.0

    # V-1115: the combined value lies between the two allowable stresses, and the membrane force is conserved
    r = _run(
        "V-1115",
        base_allowable_stress="189 MPa",
        clad_allowable_stress="137 MPa",
        base_thickness="20 mm",
        clad_thickness="3 mm",
    )
    assert 137.0 < r["allowable_stress"] < 189.0
    assert r["allowable_stress"] * r["total_thickness"] == pytest.approx(189.0 * 20.0 + 137.0 * 3.0)
    assert r["equivalent_base_thickness"] * 189.0 == pytest.approx(189.0 * 20.0 + 137.0 * 3.0)


def test_vessels_batch_47_independent_checks():
    from calcbasis_mechanical.vessels.v8111_gb_tubesheet_minimum_thickness import expanded_factor
    from calcbasis_mechanical.vessels.v8315_gb_tube_pullout_load import (
        allowable_pullout,
        tube_metal_area,
        tube_stress,
    )

    # V-8111: the three diameter ranges and the hazardous-service rule
    assert [expanded_factor(d, "other") for d in (19.0, 25.0, 25.01, 49.99, 50.0, 57.0)] == [
        0.75,
        0.75,
        0.70,
        0.70,
        0.65,
        0.65,
    ]
    assert expanded_factor(57.0, "explosive_or_highly_toxic") == 1.0
    r = _run(
        "V-8111",
        tube_outside_diameter="25 mm",
        tube_joint="expanded",
        service="other",
        calculated_thickness="48 mm",
        shell_side_allowance="3 mm",
        tube_side_allowance="6 mm",
    )
    assert r["minimum_thickness"] == pytest.approx(18.75) and r["nominal_thickness"] == pytest.approx(57.0)

    # V-8315: the metal area is the ring between outside and bore; tube pressure alone loads the tube by
    # p_t times bore area over metal area, shell pressure alone by p_s times the full end area
    d, wall = 25.0, 2.5
    area = tube_metal_area(d, wall)
    bore = math.pi * (d - 2.0 * wall) ** 2 / 4.0
    assert area == pytest.approx(math.pi * d**2 / 4.0 - bore)
    assert tube_stress(0.0, 1.6, d, area) == pytest.approx(1.6 * bore / area)
    assert tube_stress(2.5, 0.0, d, area) == pytest.approx(-2.5 * (math.pi * d**2 / 4.0) / area)
    # the combined case is the sum of the two single cases
    assert tube_stress(2.5, 1.6, d, area) == pytest.approx(
        tube_stress(2.5, 0.0, d, area) + tube_stress(0.0, 1.6, d, area)
    )
    # equal pressures leave a hydrostatic compression equal to the pressure
    assert tube_stress(3.0, 3.0, d, area) == pytest.approx(-3.0)
    assert allowable_pullout("expanded_ungrooved", 147.0, 131.0) == 2.0
    assert allowable_pullout("expanded_single_groove_or_flared", 147.0, 131.0) == pytest.approx(65.5)
    assert allowable_pullout("expanded_multi_groove", 120.0, 131.0) == pytest.approx(72.0)
    assert allowable_pullout("strength_welded", 147.0, 131.0) == pytest.approx(78.6)
    assert allowable_pullout("strength_welded_pullout_tested", 147.0, 131.0) == pytest.approx(91.7)


def test_jacket_side_coefficient_trends():
    # V-9604: buoyancy only shifts the velocity; a wider inlet lowers the jet velocity and the coefficient.
    jacket = dict(
        mass_flow="2.5 kg/s",
        vessel_outside_diameter="600 mm",
        jacket_inside_diameter="650 mm",
        jacket_height="600 mm",
        density="995.7 kg/m**3",
        dynamic_viscosity="0.798 mPa*s",
        specific_heat="4178.1 J/(kg*K)",
        thermal_conductivity="0.615 W/(m*K)",
    )
    narrow = _run("V-9604", inlet_diameter="25 mm", inlet_type="tangential", **jacket)
    wide = _run("V-9604", inlet_diameter="50 mm", inlet_type="tangential", **jacket)
    assert wide["inlet_velocity"] == pytest.approx(narrow["inlet_velocity"] / 4.0)
    assert wide["characteristic_velocity"] == pytest.approx(narrow["characteristic_velocity"] / 2.0)
    assert wide["heat_transfer_coefficient"] < narrow["heat_transfer_coefficient"]
    buoyant = dict(thermal_expansion="0.000303 1/K", temperature_change="20 delta_degC")
    up = _run(
        "V-9604", inlet_diameter="25 mm", inlet_type="radial", buoyancy_direction="assisting", **buoyant, **jacket
    )
    down = _run(
        "V-9604", inlet_diameter="25 mm", inlet_type="radial", buoyancy_direction="opposing", **buoyant, **jacket
    )
    assert up["characteristic_velocity"] + down["characteristic_velocity"] == pytest.approx(
        2.0 * narrow["characteristic_velocity"]
    )


def test_proof_burst_test_scaling():
    # V-1312: the result is proportional to the burst pressure; the bending exponent squares the thickness factor.
    part = dict(
        joint_efficiency=1.0,
        tensile_strength_minimum="400 MPa",
        specimen_tensile_strength="400 MPa",
        minimum_thickness="20 mm",
        corrosion_allowance="2 mm",
    )
    one = _run("V-1312", burst_pressure="20 MPa", stress_type="membrane", **part)
    two = _run("V-1312", burst_pressure="40 MPa", stress_type="membrane", **part)
    flat = _run("V-1312", burst_pressure="20 MPa", stress_type="bending", **part)
    assert one["maximum_allowable_pressure"] == pytest.approx(20.0 / 4.0 * 0.9)
    assert two["maximum_allowable_pressure"] == pytest.approx(2.0 * one["maximum_allowable_pressure"])
    assert flat["thickness_factor"] == pytest.approx(one["thickness_factor"] ** 2)


def test_jacket_pressures_are_symmetric_in_vacuum():
    # V-2501: evacuating the inner vessel adds as much external pressure as evacuating the jacket adds internal pressure.
    a = _run(
        "V-2501", inner_design_pressure="-0.1 MPa", jacket_design_pressure="0.5 MPa", jacket_test_pressure="0.7 MPa"
    )
    b = _run(
        "V-2501", inner_design_pressure="0.5 MPa", jacket_design_pressure="-0.1 MPa", jacket_test_pressure="0.7 MPa"
    )
    assert a["common_external_pressure"] == pytest.approx(0.6)
    assert b["common_internal_pressure"] == pytest.approx(a["common_external_pressure"])
    assert a["common_internal_pressure"] == 0.0 and b["common_external_pressure"] == 0.0


def test_ring_closure_scales_with_root_of_pressure():
    # V-2502: the ring closure thickness goes with the square root of pressure and of jacket space.
    ring = dict(
        closure_type="ring",
        jacket_type="2",
        allowable_stress="137 MPa",
        joint_efficiency=1.0,
        inner_outside_radius="800 mm",
        inner_shell_thickness="12 mm",
        jacket_shell_thickness="6 mm",
    )
    one = _run("V-2502", jacket_pressure="0.4 MPa", jacket_space="40 mm", **ring)
    four = _run("V-2502", jacket_pressure="1.6 MPa", jacket_space="40 mm", **ring)
    assert four["required_closure_thickness"] == pytest.approx(2.0 * one["required_closure_thickness"])
    assert one["required_closure_thickness"] == pytest.approx(1.414 * math.sqrt(0.4 * 800 * 40 / 137))


def test_honeycomb_jacket_reduces_to_stayed_plate_and_cylinder():
    # V-2505: with no jacket-side bending term the inner shell tends to the plain cylinder p·D/(2·S); the jacket
    # plate is the stayed flat plate formula with K = 2.2.
    out = _run(
        "V-2505",
        jacket_pressure="0.000001 MPa",
        inner_pressure="1 MPa",
        inner_diameter="1000 mm",
        tube_outside_diameter="50 mm",
        circumferential_pitch="200 mm",
        axial_pitch="200 mm",
        allowable_stress_inner="100 MPa",
        allowable_stress_jacket="100 MPa",
    )
    assert out["inner_shell_thickness"] == pytest.approx(1.0 * 1000 / (2 * 100), rel=1e-3)
    assert out["jacket_plate_thickness"] == pytest.approx(200 * math.sqrt(1e-6 / (2.2 * 100)))


def test_gb_stay_load_scales_with_area_and_pressure():
    # V-2407: the stay load is pressure times supported area; the plate thickness goes with the pitch.
    base = dict(
        arrangement="regular",
        attachment="welded_stay",
        allowable_stress_plate="120 MPa",
        allowable_stress_stay="100 MPa",
    )
    one = _run("V-2407", pressure="0.5 MPa", horizontal_pitch="200 mm", vertical_pitch="200 mm", **base)
    two = _run("V-2407", pressure="0.5 MPa", horizontal_pitch="400 mm", vertical_pitch="400 mm", **base)
    assert one["stay_load"] == pytest.approx(0.5 * 200 * 200)
    assert two["stay_load"] == pytest.approx(4.0 * one["stay_load"])
    assert two["plate_thickness"] == pytest.approx(2.0 * one["plate_thickness"])
    assert one["stay_area"] == pytest.approx(1.1 * 20000 / 100)


def test_jacket_penetration_flexible_element_is_a_membrane_formula():
    # V-2503: at low pressure the flexible element tends to P·r/(φ·S).
    out = _run(
        "V-2503",
        closure_type="flexible_torus",
        jacket_shell_thickness="6 mm",
        jacket_pressure="0.001 MPa",
        allowable_stress="100 MPa",
        joint_efficiency=1.0,
        torus_radius="50 mm",
    )
    assert out["required_closure_thickness"] == pytest.approx(0.001 * 50 / 100, rel=1e-4)
    assert out["minimum_weld_a"] == pytest.approx(12.0)
