"""Laws that the distillation and absorption calculations must keep, beyond the single verification cases."""

import math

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


def test_equilibrium_curve_agrees_with_the_bubble_point():
    curve = _run("X-1201", **PAIR, pressure="101.325 kPa", liquid_fraction=0.3)
    parts = [
        {"fraction": x, "antoine_a": a, "antoine_b": b, "antoine_c": c}
        for x, a, b, c in ((0.3, 8.20417, 1642.89, 230.3), (0.7, 8.07131, 1730.63, 233.426))
    ]
    bubble = _run("X-1401", components=parts, **MMHG, pressure="101.325 kPa")
    assert curve["temperature"] == pytest.approx(bubble["bubble_temperature"], abs=1e-6)
    assert curve["vapor_fraction"] == pytest.approx(bubble["vapor_1"], rel=1e-7)


def test_henry_constants_come_back_through_another_definition():
    state = {"temperature": "25 degC", "solvent_density": "997 kg/m**3", "solvent_molar_mass": "18.015 g/mol"}
    first = _run("X-1501", **state, pressure="101.325 kPa", dimensionless_constant=0.8)
    again = _run("X-1501", **state, pressure="101.325 kPa", slope=first["converted_slope"])
    for name in ("converted_dimensionless", "converted_solubility", "converted_mole_fraction"):
        assert again[name] == pytest.approx(first[name], rel=1e-9)


def test_overall_coefficients_meet_the_same_flux():
    out = _run(
        "X-5101",
        slope=1.7,
        gas_film="2 mol/(m**2*s)",
        liquid_film="5 mol/(m**2*s)",
        gas_fraction=0.08,
        liquid_fraction=0.01,
    )
    assert out["flux"] == pytest.approx(2 * (0.08 - out["interface_gas"]), rel=1e-9)
    assert out["flux"] == pytest.approx(5 * (out["interface_liquid"] - 0.01), rel=1e-9)
    assert out["interface_gas"] == pytest.approx(1.7 * out["interface_liquid"], rel=1e-9)
    assert out["overall_gas"] * 1.7 == pytest.approx(out["overall_liquid"], rel=1e-9)


def test_drift_only_adds_to_the_flux_and_vanishes_for_a_dilute_vapor():
    base = {"temperature": "25 degC", "pressure": "101.325 kPa", "diffusivity": "2.5e-5 m**2/s", "thickness": "50 mm"}
    for p1 in (0.01, 3, 30, 80):
        ends = {"partial_pressure_1": f"{p1} kPa", "partial_pressure_2": "0 kPa"}
        still = _run("X-5106", mode="stagnant", **base, **ends)["flux"]
        counter = _run("X-5106", mode="counterflow", **base, **ends)["flux"]
        assert still > counter
    ends = {"partial_pressure_1": "0.01 kPa", "partial_pressure_2": "0 kPa"}
    still = _run("X-5106", mode="stagnant", **base, **ends)["flux"]
    assert still == pytest.approx(_run("X-5106", mode="counterflow", **base, **ends)["flux"], rel=1e-4)


def test_one_substance_in_a_mixture_keeps_its_density():
    parts = [
        {"fraction": f, "density": "870 kg/m**3", "viscosity": "0.6 mPa*s", "molar_mass": f"{m} g/mol"}
        for f, m in ((0.4, 92.14), (0.6, 78.11))
    ]
    assert _run("X-1101", basis="mass", components=parts)["density"] == pytest.approx(870)


def test_two_equal_feeds_count_like_one():
    base = {"relative_volatility": 2.5, "top_fraction": 0.95, "bottom_fraction": 0.05, "reflux_ratio": 1.8}
    whole = _run("X-2004", **base, streams=[{"flow": "100 kmol/h", "fraction": 0.5}])
    feed = {"fraction": 0.5, "flow": "50 kmol/h"}
    cold = _run("X-2004", **base, streams=[{**feed, "quality": 1.001}, feed])
    assert whole["minimum_reflux"] == pytest.approx((0.95 / 0.5 - 2.5 * 0.05 / 0.5) / 1.5)
    assert cold["stages"] == pytest.approx(whole["stages"], rel=1e-3)


def test_reflux_far_above_the_least_gives_the_stages_of_total_reflux():
    column = _run(
        "X-2004",
        relative_volatility=2.5,
        streams=[{"flow": "100 kmol/h", "fraction": 0.5}],
        top_fraction=0.95,
        bottom_fraction=0.05,
        reflux_ratio=5000,
    )
    fewest = math.log((0.95 / 0.05) ** 2) / math.log(2.5)
    assert fewest <= column["stages"] < fewest + 0.2


def test_batch_still_from_a_table_agrees_with_a_constant_volatility():
    table = [{"liquid": i / 25, "vapor": 2.4 * i / 25 / (1 + 1.4 * i / 25)} for i in range(26)]
    data = _run("X-2202", equilibrium=table, initial_fraction=0.5, final_fraction=0.3)
    formula = _run("X-2201", relative_volatility=2.4, initial_fraction=0.5, final_fraction=0.3)
    for name in ("distilled", "average_distillate"):
        assert data[name] == pytest.approx(formula[name], rel=2e-3)


def test_warm_absorber_never_needs_less_solvent():
    base = {"gas_in": 0.05, "removal": 0.95, "slope": 0.8, "excess": 1.4, "liquid_temperature": "20 degC"}
    last = 0.0
    for heat in (1, 10, 20, 35, 50):
        out = _run("X-5301", **base, heat_of_absorption=f"{heat} kJ/mol", heat_capacity="75.4 J/(mol*K)")
        assert out["minimum_ratio"] >= out["isothermal_minimum"]
        assert out["minimum_ratio"] > last
        last = out["minimum_ratio"]


def test_direct_sequence_wins_when_the_lightest_dominates():
    names = ("flow", "volatility")
    many_light = [dict(zip(names, (f"{f} kmol/h", a), strict=True)) for f, a in ((80, 4), (10, 2), (10, 1))]
    many_heavy = [dict(zip(names, (f"{f} kmol/h", a), strict=True)) for f, a in ((5, 4), (5, 2), (90, 1))]
    assert _run("X-2110", components=many_light)["best_first_cut"] == 1
    assert _run("X-2110", components=many_heavy)["best_first_cut"] == 2


def test_real_trays_approach_the_ideal_ones():
    base = {"relative_volatility": 2.5, "feed_fraction": 0.5, "top_fraction": 0.95, "bottom_fraction": 0.05}
    last = math.inf
    for share in (0.4, 0.6, 0.8, 1.0):
        out = _run("X-2008", **base, reflux_ratio=1.8, efficiency=share)
        assert out["trays"] < last
        last = out["trays"]
    assert last == pytest.approx(out["ideal_trays"])
    # the reboiler is one more ideal stage in X-2004
    column = _run(
        "X-2004",
        relative_volatility=2.5,
        streams=[{"flow": "100 kmol/h", "fraction": 0.5}],
        top_fraction=0.95,
        bottom_fraction=0.05,
        reflux_ratio=1.8,
    )
    assert math.ceil(column["stages"]) == math.ceil(last) + 1


def test_mixing_lies_between_the_mixed_tray_and_plug_flow():
    base = {"gas_units": 2, "liquid_units": 6, "stripping_factor": 1.2}
    low = _run("X-3203", **base, mixing="mixed")["tray_efficiency"]
    high = _run("X-3203", **base, mixing="plug")["tray_efficiency"]
    last = low
    for peclet in (0.1, 1, 10, 100, 1000):
        value = _run("X-3203", **base, mixing="partly", peclet=peclet)["tray_efficiency"]
        assert last < value < high
        last = value
    assert last == pytest.approx(high, rel=2e-3)


def test_packing_methods_share_their_hold_up():
    liquid = {
        "liquid_flow": "15000 kg/h",
        "liquid_density": "998 kg/m**3",
        "liquid_viscosity": "1 mPa*s",
        "column_diameter": "1000 mm",
        "packing_area": "190 1/m",
        "void_share": 0.68,
        "holdup_constant": 0.577,
    }
    gas = {"gas_flow": "2000 kg/h", "gas_density": "1.2 kg/m**3", "gas_viscosity": "0.018 mPa*s"}
    held = _run("X-4001", **liquid)["holdup"]
    assert _run("X-4003", **liquid, **gas, pressure_constant=1.329)["holdup"] == pytest.approx(held)


def test_sulfur_balance_of_the_limestone_scrubber():
    out = _run("X-6103", sulfur_dioxide="1000 kg/h", removal=0.9, evaporation="20000 kg/h")
    gas = out["removed"] + out["limestone"] + out["oxidation_air"] * 0.2314 + out["makeup_water"] - 20000
    solid = out["byproduct"] + out["carbon_dioxide"]
    assert gas == pytest.approx(solid, rel=1e-4)


def test_saturated_gas_and_dew_point_are_inverse():
    for t in (20, 45, 90):
        wet = _run("X-6201", pressure="6000 kPa", temperature=f"{t} degC")["saturated_content"]
        back = _run("X-6201", pressure="6000 kPa", water_content=f"{wet} mg/m**3")
        assert back["dew_point"] == pytest.approx(t, abs=1e-6)


def test_glycol_strength_and_dew_point_are_inverse():
    base = {"temperature": "38 degC", "activity_coefficient": 0.55}
    dew = _run("X-6203", **base, glycol_fraction=0.985)["real_dew_point"]
    back = _run("X-6203", **base, wanted_dew_point=f"{dew} degC")
    assert back["glycol_fraction_used"] == pytest.approx(0.985)


def test_onda_gives_the_same_tower_in_both_calculations():
    packing = {"packing_area": "157 1/m", "packing_material": "polyethylene", "packing_size": "50.8 mm"}
    fluid = {
        "gas_density": "1.2 kg/m**3",
        "gas_viscosity": "0.018 mPa*s",
        "liquid_density": "1000 kg/m**3",
        "liquid_viscosity": "1 mPa*s",
        "surface_tension": "72.8 mN/m",
        "gas_diffusivity": "9e-6 m**2/s",
        "liquid_diffusivity": "9e-10 m**2/s",
        "column_diameter": "1000 mm",
        "henry_constant": 0.3,
    }
    part = _run("X-4101", **packing, **fluid, gas_flow="1200 kg/h", liquid_flow="50000 kg/h")
    contents = {"inlet_concentration": "1 mg/L", "outlet_concentration": "0.05 mg/L"}
    tower = _run("X-6301", **packing, **fluid, **contents, air_flow="1000 m**3/h", water_flow="50 m**3/h")
    assert tower["transfer_unit"] == pytest.approx(part["transfer_unit"])
    ratio = _run("X-6303", **contents, henry_constant=0.3, air_flow="1000 m**3/h", water_flow="50 m**3/h")
    assert tower["transfer_units"] == pytest.approx(ratio["transfer_units"])


def test_least_vapor_agrees_with_the_least_reflux_of_the_pinch():
    top = 0.95
    feed, share = 0.4, 0.9  # recovery of the light component
    heavy = share * feed * (1 - top) / top / (1 - feed)
    out = _run("X-7107", relative_volatility=2.2, feed_fraction=feed, light_recovery=share, heavy_recovery=heavy)
    y = 2.2 * feed / (1 + 1.2 * feed)
    assert out["distillate_fraction"] == pytest.approx(top)
    assert out["minimum_reflux"] == pytest.approx((top - y) / (y - feed))


def test_closed_form_reaches_the_least_stages_and_matches_the_trace_formula():
    column = {"relative_volatility": 1.5, "feed_fraction": 0.5, "distillate_fraction": 0.99, "bottoms_fraction": 1e-6}
    out = _run("X-2003", **column, reflux_ratio=1e5)
    assert out["stages"] == pytest.approx(out["least_stages"], rel=1e-3)
    pure = {"relative_volatility": 1.5, "feed_fraction": 0.5, "distillate_fraction": 0.99, "reflux_ratio": 6}
    more = _run("X-2003", **pure, bottoms_fraction=1e-8)["lower_stages"]
    less = _run("X-2003", **pure, bottoms_fraction=1e-6)["lower_stages"]
    ratio = (6 + 0.99 / 0.5) / 7  # liquid over vapour below the feed with a boiling feed
    ends = {"start_content": 1e-3, "relative_volatility": 1.5, "flow_ratio": ratio}
    trace = [_run("X-2011", end="bottom", **ends, end_content=x)["stages"] for x in (1e-8, 1e-6)]
    assert more - less == pytest.approx(trace[0] - trace[1], abs=0.02)


def test_simple_distillation_of_two_components_agrees_with_the_binary_formula():
    rows = [{"fraction": 0.5, "volatility": 2.5}, {"fraction": 0.5, "volatility": 1.0}]
    out = _run("X-2203", components=rows, distilled_share=0.4)
    x = out["residue_1"]
    left = (x * 0.5 / (0.5 * (1 - x))) ** (1 / 1.5) * (1 - 0.5) / (1 - x)
    assert left == pytest.approx(0.6, rel=1e-6)


def test_one_component_absorbs_as_by_kremser():
    lean = {"gas_flow": "100 kmol/h", "stages": 6}
    rows = [{"fraction": 1e-6, "equilibrium_ratio": 1.2}, {"fraction": 1 - 1e-6, "equilibrium_ratio": 1e9}]
    out = _run("X-5008", **lean, solvent_flow="150 kmol/h", components=rows)
    series = {"gas_flow": "100 kmol/h", "liquid_flow": "150 kmol/h", "slope": 1.2}
    kremser = _run("X-5006", **series, stages_1=6, stages_2=1)["single_rest"]
    assert 1 - out["recovery_1"] == pytest.approx(kremser, rel=1e-4)
