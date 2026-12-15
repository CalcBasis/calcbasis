import math

import calcbasis_mechanical  # noqa: F401
import pytest
from calcbasis import api
from calcbasis_mechanical.piping import p101_steel_pipe_dimensions as p101
from calcbasis_mechanical.piping import p102_stainless_pipe_dimensions as p102
from calcbasis_mechanical.piping import p122_water_properties as water


def _values(result):
    assert result["status"] == "ok", result
    return {k: v["value"] for k, v in {**result["results"], **result["intermediates"]}.items()}


@pytest.mark.parametrize("walls", [p101.WALLS, p102.WALLS])
def test_every_table_entry_is_a_known_size_and_leaves_a_bore(walls):
    for nps, row in walls.items():
        od = p101.SIZES[nps][1]
        for schedule, wall in row.items():
            assert 0.0 < 2.0 * wall < od, (nps, schedule)


def test_walls_grow_with_schedule_number_and_weight_class():
    for nps, row in p101.WALLS.items():
        numbered = [row[s] for s in sorted((s for s in row if s.isdigit()), key=int)]
        assert numbered == sorted(numbered), nps
        classes = [row[s] for s in ("STD", "XS", "XXS") if s in row]
        assert classes == sorted(classes), nps
    for nps, row in p102.WALLS.items():
        ordered = [row[s] for s in ("5S", "10S", "40S", "80S") if s in row]
        assert ordered == sorted(ordered), nps


def test_stainless_40s_and_80s_equal_std_and_xs():
    for nps, row in p102.WALLS.items():
        if "40S" in row:
            assert row["40S"] == p101.WALLS[nps]["STD"], nps
        if "80S" in row:
            assert row["80S"] == p101.WALLS[nps]["XS"], nps


def test_dn_and_nps_designations_give_the_same_pipe():
    for nps, (dn, _) in p101.SIZES.items():
        a = _values(api.run_calculation("mechanical/P-101", {"nominal_size": nps, "schedule": "STD"}))
        b = _values(api.run_calculation("mechanical/P-101", {"nominal_size": f"DN{dn}", "schedule": "STD"}))
        assert a == b and a["dn"] == dn


def test_table_mass_agrees_with_section_properties():
    dims = _values(api.run_calculation("mechanical/P-101", {"nominal_size": "10", "schedule": "80"}))
    section = _values(
        api.run_calculation(
            "mechanical/P-105",
            {"outside_diameter": f"{dims['outside_diameter']} mm", "wall_thickness": f"{dims['wall_thickness']} mm"},
        )
    )
    assert section["pipe_mass_per_length"] == pytest.approx(dims["mass_per_length"], rel=1e-12)
    assert section["flow_area"] == pytest.approx(dims["flow_area"], rel=1e-12)
    assert section["section_modulus"] * dims["outside_diameter"] / 2 == pytest.approx(section["moment_of_inertia"])


def test_roughness_has_no_default_material():
    result = api.run_calculation("mechanical/P-106", {"inside_diameter": "100 mm"})
    assert result["status"] == "error" and result["error"]["code"] == "missing_input"


def test_water_properties_are_smooth_and_monotonic_where_they_should_be():
    temps = [i * 0.5 for i in range(0, 301)]
    mu = [water.viscosity(t) for t in temps]
    pv = [water.vapour_pressure(t) for t in temps]
    assert all(a > b for a, b in zip(mu, mu[1:], strict=False))
    assert all(a < b for a, b in zip(pv, pv[1:], strict=False))
    rho = [water.density(t) for t in temps]
    assert temps[rho.index(max(rho))] == 4.0  # density maximum of water
    assert all(a > b for a, b in zip(rho[8:], rho[9:], strict=False))


def test_vapour_pressure_matches_the_if97_verification_values_beyond_the_calculation_range():
    assert water.vapour_pressure(500.0 - 273.15) / 1000 == pytest.approx(0.263889776e1, rel=1e-8)
    assert water.vapour_pressure(600.0 - 273.15) / 1000 == pytest.approx(0.123443146e2, rel=1e-8)
    assert math.isclose(water.vapour_pressure(26.85), 3.53658941, rel_tol=1e-8)


def test_explicit_friction_formulas_stay_close_to_colebrook():
    from calcbasis_mechanical.piping import p303_friction_factor as ff

    limits = {"churchill": 0.035, "swamee_jain": 0.03, "haaland": 0.02, "serghides": 0.001}
    for re in (5.0e3, 1.0e4, 1.0e5, 1.0e6, 1.0e7, 1.0e8):
        for rr in (1.0e-6, 1.0e-5, 1.0e-4, 1.0e-3, 1.0e-2):
            exact = ff.colebrook(re, rr)
            x = exact**-0.5
            assert x == pytest.approx(-2.0 * math.log10(rr / 3.7 + 2.51 * x / re), rel=1e-12)
            for name, limit in limits.items():
                assert ff.TURBULENT[name](re, rr) == pytest.approx(exact, rel=limit), (name, re, rr)


def test_pressure_drop_flow_and_diameter_are_inverses():
    fluid = {"density": "870 kg/m**3", "dynamic_viscosity": "4.2 mPa*s", "roughness": "0.046 mm"}
    for flow, bore in ((3.0, 26.64), (40.0, 77.92), (900.0, 303.2), (0.05, 15.8)):
        line = {"inside_diameter": f"{bore} mm", "length": "250 m"}
        drop = _values(api.run_calculation("mechanical/P-304", {**line, **fluid, "volumetric_flow": f"{flow} m**3/h"}))
        back = _values(
            api.run_calculation(
                "mechanical/P-305", {**line, **fluid, "pressure_drop": f"{drop['pressure_drop']!r} kPa"}
            )
        )
        assert back["volumetric_flow"] == pytest.approx(flow, rel=1e-9)
        size = _values(
            api.run_calculation(
                "mechanical/P-306",
                {
                    "length": "250 m",
                    **fluid,
                    "volumetric_flow": f"{flow} m**3/h",
                    "allowable_pressure_drop": f"{drop['pressure_drop']!r} kPa",
                },
            )
        )
        assert size["inside_diameter"] == pytest.approx(bore, rel=1e-9)


def test_line_pressure_drop_adds_up_and_needs_roughness():
    inputs = {
        "inside_diameter": "52.5 mm",
        "length": "80 m",
        "volumetric_flow": "12 m**3/h",
        "density": "998.2 kg/m**3",
        "dynamic_viscosity": "1.002 mPa*s",
        "roughness": "0.046 mm",
        "fittings_k": 7.5,
        "elevation_change": "-3 m",
    }
    out = _values(api.run_calculation("mechanical/P-320", inputs))
    parts = out["pipe_friction_drop"] + out["fittings_drop"] + out["static_drop"]
    assert out["total_pressure_drop"] == pytest.approx(parts, rel=1e-12)
    straight = {k: v for k, v in inputs.items() if k not in ("fittings_k", "elevation_change")}
    assert _values(api.run_calculation("mechanical/P-304", straight))["pressure_drop"] == pytest.approx(
        out["pipe_friction_drop"], rel=1e-12
    )
    del inputs["roughness"]
    result = api.run_calculation("mechanical/P-320", inputs)
    assert result["status"] == "error" and result["error"]["code"] == "missing_input"
