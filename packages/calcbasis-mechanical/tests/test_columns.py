"""Laws that the distillation and absorption calculations must keep, beyond the single verification cases."""

import calcbasis_mechanical  # noqa: F401
import pytest
from calcbasis import api

WATER = {"antoine_a": 8.07131, "antoine_b": 1730.63, "antoine_c": 233.426}
MMHG = {"pressure_basis": "mmHg", "logarithm": "log10", "temperature_basis": "degC"}
ETHANOL_WATER = {"model": "van_laar", "constant_12": 1.6798, "constant_21": 0.9227}
PAIR = {
    "antoine_a_1": 8.20417,
    "antoine_b_1": 1642.89,
    "antoine_c_1": 230.3,
    "antoine_a_2": 8.07131,
    "antoine_b_2": 1730.63,
    "antoine_c_2": 233.426,
    **MMHG,
}


def _run(calc, **inputs):
    result = api.run_calculation(f"mechanical/{calc}", inputs)
    assert result["status"] == "ok", result
    return {name: item["value"] for name, item in result["results"].items()}


def test_boiling_point_and_vapor_pressure_are_inverse():
    pressure = _run("X-1001", **WATER, **MMHG, temperature="60 degC")["vapor_pressure"]
    back = _run("X-1001", **WATER, **MMHG, pressure=f"{pressure} kPa")
    assert back["boiling_temperature"] == pytest.approx(60)


def test_azeotrope_gives_its_own_constants_back():
    found = _run("X-1213", **ETHANOL_WATER, **PAIR, pressure="101.325 kPa")
    t = f"{found['azeotrope_temperature']} degC"
    p = [
        _run("X-1001", **{f"antoine_{k}": PAIR[f"antoine_{k}_{i}"] for k in "abc"}, **MMHG, temperature=t)[
            "vapor_pressure"
        ]
        for i in (1, 2)
    ]
    back = _run(
        "X-1207",
        liquid_fraction=found["azeotrope_fraction"],
        pressure="101.325 kPa",
        vapor_pressure_1=f"{p[0]} kPa",
        vapor_pressure_2=f"{p[1]} kPa",
    )
    assert back["van_laar_12"] == pytest.approx(1.6798, rel=1e-6)
    assert back["van_laar_21"] == pytest.approx(0.9227, rel=1e-6)


def test_more_reflux_never_makes_the_product_worse():
    base = {"relative_volatility": 2.5, "feed": 0.45, "stages": 12, "feed_stage": 6, "distillate_share": 0.45}
    purity = [_run("X-2012", **base, reflux_ratio=r)["distillate"] for r in (1, 1.5, 2.2, 4, 10)]
    assert purity == sorted(purity)


def test_split_keeps_the_feed():
    rows = [{"feed": f"{f} kmol/h", "volatility": a} for f, a in ((20, 4.2), (30, 2.1), (30, 1), (20, 0.45))]
    out = _run("X-2101", components=rows, light_key=2, heavy_key=3, light_recovery=0.98, heavy_recovery=0.97)
    assert out["distillate"] + out["bottoms"] == pytest.approx(100)
    for i, row in enumerate((20, 30, 30, 20), 1):
        assert out[f"distillate_{i}"] + out[f"bottoms_{i}"] == pytest.approx(row)


def test_swapping_both_components_mirrors_the_mixture():
    there = _run("X-1203", **ETHANOL_WATER, liquid_fraction=0.3)
    back = _run("X-1203", model="van_laar", constant_12=0.9227, constant_21=1.6798, liquid_fraction=0.7)
    assert back["gamma_1"] == pytest.approx(there["gamma_2"])
    assert back["excess_energy"] == pytest.approx(there["excess_energy"])


def test_enhancement_stays_between_one_and_its_limits():
    last = 1.0
    for k in (1e-6, 1e-3, 0.05, 1, 100, 1e4):
        out = _run(
            "X-5203",
            rate_constant=f"{k} m**3/(mol*s)",
            reactant="1000 mol/m**3",
            interface_concentration="20 mol/m**3",
            gas_diffusivity="1.5e-9 m**2/s",
            reactant_diffusivity="1e-9 m**2/s",
            film_coefficient="1e-4 m/s",
        )
        assert last <= out["enhancement"] <= min(out["fast_factor"], out["instant_factor"]) * (1 + 1e-9)
        last = out["enhancement"]
