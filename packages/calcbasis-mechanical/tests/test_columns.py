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


AROMATICS = [
    {"fraction": 0.5, "antoine_a": 6.90565, "antoine_b": 1211.033, "antoine_c": 220.79},
    {"fraction": 0.5, "antoine_a": 6.95464, "antoine_b": 1344.8, "antoine_c": 219.482},
]


def test_flash_ends_at_bubble_and_dew_point():
    base = {"components": AROMATICS, **MMHG, "pressure": "101.325 kPa"}
    ends = _run("X-1403", **base, temperature="95 degC")
    first = _run("X-1403", **base, temperature=f"{ends['bubble_temperature'] + 1e-6} degC")
    last = _run("X-1403", **base, temperature=f"{ends['dew_temperature'] - 1e-6} degC")
    assert first["vapor_share"] == pytest.approx(0, abs=1e-5)
    assert last["vapor_share"] == pytest.approx(1, abs=1e-5)


def test_flash_keeps_every_component():
    out = _run("X-1403", components=AROMATICS, **MMHG, pressure="101.325 kPa", temperature="95 degC")
    for i in (1, 2):
        share = out["vapor_share"]
        assert share * out[f"vapor_{i}"] + (1 - share) * out[f"liquid_{i}"] == pytest.approx(0.5)


def test_batch_column_of_one_stage_is_a_simple_still():
    base = {"relative_volatility": 2.4, "initial_fraction": 0.5, "final_fraction": 0.3}
    still = _run("X-2201", **base)
    for reflux in (0.5, 5):
        column = _run("X-2204", **base, stages=1, reflux_ratio=reflux)
        assert column["distilled"] == pytest.approx(still["distilled"], rel=1e-9)


def test_rising_reflux_needs_less_vapor_than_a_constant_one():
    base = {"relative_volatility": 2.4, "stages": 8, "initial_fraction": 0.5, "charge": "100 kmol"}
    rising = _run("X-2205", **base, distillate_fraction=0.95, final_fraction=0.1)
    constant = [_run("X-2204", **base, reflux_ratio=r, final_fraction=0.1) for r in (3, 4, 5, 6, 8, 12)]
    enough = [out["vapor"] for out in constant if out["average_distillate"] >= 0.95]
    assert enough and rising["vapor"] < min(enough)


def test_duties_agree_with_the_balance():
    flows = _run(
        "X-2001",
        basis="mole",
        light_molar_mass="78 g/mol",
        heavy_molar_mass="92 g/mol",
        feed_moles="100 kmol/h",
        feed_fraction=0.4,
        top_fraction=0.95,
        bottom_fraction=0.02,
        reflux_ratio=3,
        feed_quality=0.6,
    )
    heat = _run(
        "X-7001",
        distillate=f"{flows['distillate']} kmol/h",
        reflux_ratio=3,
        top_heat="31 kJ/mol",
        bottom_heat="34 kJ/mol",
        feed="100 kmol/h",
        feed_quality=0.6,
    )
    assert heat["boilup"] == pytest.approx(flows["bottom_vapor"])
