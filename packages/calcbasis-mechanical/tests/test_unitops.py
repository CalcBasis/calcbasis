import math

import calcbasis_mechanical  # noqa: F401
import pytest
from calcbasis import api
from calcbasis_mechanical.unitops._common import humidity_at_wet_bulb, saturated_humidity, vapor_pressure, wet_bulb
from calcbasis_mechanical.unitops.d3201_msmpr_crystallizer import undersize
from calcbasis_mechanical.unitops.d4006_diffusion_drying import _bessel_roots, moisture_left


def _run(calc, **inputs):
    result = api.run_calculation(f"mechanical/{calc}", inputs)
    assert result["status"] == "ok", result
    return {k: v["value"] for k, v in {**result["results"], **result["intermediates"]}.items()}


@pytest.mark.parametrize("t", (-20.0, 0.5, 25.0, 60.0, 120.0))
def test_every_humidity_input_leads_to_the_same_state(t):
    first = _run("D-1001", temperature=f"{t} degC", relative_humidity=0.4)
    for given in (
        {"wet_bulb": f"{first['wet_bulb_result']} degC"},
        {"dew_point": f"{first['dew_point_result']} degC"},
        {"humidity_ratio": first["humidity"]},
    ):
        again = _run("D-1001", temperature=f"{t} degC", **given)
        assert again["relative_humidity_result"] == pytest.approx(0.4, rel=1e-6)
        assert again["enthalpy"] == pytest.approx(first["enthalpy"], abs=1e-5)


def test_vapour_pressure_over_ice_and_liquid_join():
    assert vapor_pressure(0.0100001) == pytest.approx(vapor_pressure(0.01), rel=2e-3)


def test_wet_bulb_near_freezing_stays_ordered():
    pressure, last = 101.325, -100.0
    for i in range(60):
        w = saturated_humidity(3.0, pressure) * i / 59
        now = wet_bulb(3.0, w, pressure)
        assert now >= last
        last = now
    assert last == pytest.approx(3.0, abs=1e-6)
    assert humidity_at_wet_bulb(3.0, 3.0, pressure) == pytest.approx(saturated_humidity(3.0, pressure))


def test_heating_and_cooling_are_inverse():
    air = {"inlet_relative_humidity": 0.5, "dry_air_flow": "1000 kg/h"}
    hot = _run("D-1008", inlet_temperature="20 degC", outlet_temperature="70 degC", **air)
    cold = _run(
        "D-1009",
        inlet_temperature="70 degC",
        inlet_humidity_ratio=hot["humidity"],
        dry_air_flow="1000 kg/h",
        outlet_temperature="20 degC",
    )
    assert cold["cooling_duty"] == pytest.approx(hot["heat_duty"], rel=1e-9)


def test_water_at_the_wet_bulb_temperature_gives_adiabatic_saturation():
    inlet = {"inlet_temperature": "35 degC", "inlet_relative_humidity": 0.3, "dry_air_flow": "1000 kg/h"}
    pad = _run("D-1004", outlet_relative_humidity=0.9, **inlet)
    spray = _run(
        "D-1010",
        medium="water",
        water_temperature=f"{pad['saturation_temperature']} degC",
        outlet_relative_humidity=0.9,
        **inlet,
    )
    assert spray["outlet_temperature"] == pytest.approx(pad["outlet_temperature_result"], abs=0.02)
    assert spray["added_water"] == pytest.approx(pad["evaporated_water"], rel=2e-3)


def test_one_effect_of_the_temperature_split_gives_the_area_of_the_evaporator():
    single = _run(
        "D-2001",
        feed_flow="5000 kg/h",
        feed_fraction=0.1,
        product_fraction=0.4,
        feed_temperature="40 degC",
        absolute_pressure="20 kPa",
        steam_pressure="150 kPa",
        heat_transfer_coefficient="1800 W/(m**2*K)",
    )
    split = _run(
        "D-2101",
        steam_temperature=f"{single['steam_temperature']} degC",
        condenser_temperature=f"{single['boiling_temperature']} degC",
        coefficient_1="1800 W/(m**2*K)",
    )
    assert single["heat_duty"] / split["heat_flux"] == pytest.approx(single["area"], rel=1e-9)


def test_crystallizer_that_evaporates_its_adiabatic_share_needs_no_cooler():
    crystallizer = {
        "feed_flow": "10000 kg/h",
        "feed_heat": "3500 J/(kg*K)",
        "feed_temperature": "70 degC",
        "final_temperature": "40 degC",
        "crystal_flow": "2000 kg/h",
        "heat_of_crystallization": "50 kJ/kg",
    }
    share = _run("D-3301", **crystallizer)["adiabatic_evaporation"]
    assert _run("D-3301", water_evaporated=f"{share} kg/h", **crystallizer)["heat_removed"] == pytest.approx(
        0.0, abs=1e-6
    )


def test_crystal_size_distribution_joins_its_series():
    assert undersize(0.0499999) == pytest.approx(undersize(0.0500001), rel=1e-4)
    assert undersize(60.0) == pytest.approx(1.0)


@pytest.mark.parametrize("shape", ("slab", "cylinder", "sphere"))
def test_diffusion_series_joins_the_short_time_formula(shape):
    assert moisture_left(shape, 0.9999e-3) == pytest.approx(moisture_left(shape, 1.0001e-3), abs=2e-5)
    values = [moisture_left(shape, 10.0 ** (i / 4 - 6)) for i in range(26)]
    assert all(a > b for a, b in zip(values, values[1:], strict=False))


def test_roots_of_the_bessel_function():
    # scipy.special.jn_zeros(0, 3)
    assert _bessel_roots()[:3] == pytest.approx((2.4048255577, 5.5200781103, 8.6537279129), abs=1e-9)


def test_countercurrent_beats_crosscurrent_and_both_agree_for_one_stage():
    feed = {"feed_ratio": 0.2, "distribution": 1.5}
    cross = {"carrier_mass": "100 kg", **feed}
    counter = {"carrier_flow": "100 kg/h", "solvent_flow": "90 kg/h", **feed}
    one = _run("D-5102", solvent_per_stage="90 kg", stages=1, **cross)["raffinate"]
    assert _run("D-5103", stages=1, **counter)["raffinate"] == pytest.approx(one, rel=1e-9)
    three = _run("D-5102", solvent_per_stage="30 kg", stages=3, **cross)
    assert _run("D-5103", stages=3, **counter)["raffinate"] < three["raffinate"] < one
    assert three["endless_raffinate"] < three["raffinate"]


def test_stages_and_raffinate_of_countercurrent_extraction_are_inverse():
    ours = _run(
        "D-5103",
        carrier_flow="1000 kg/h",
        solvent_flow="800 kg/h",
        feed_ratio=0.15,
        distribution=2,
        raffinate_ratio=0.01,
    )
    again = _run(
        "D-5103",
        carrier_flow="1000 kg/h",
        solvent_flow="800 kg/h",
        feed_ratio=0.15,
        distribution=2,
        stages=ours["ideal_stages"],
    )
    assert again["raffinate"] == pytest.approx(0.01, rel=1e-9)


def test_steam_economy_of_the_estimate_is_near_the_heat_balance():
    data = {"feed_flow": "10000 kg/h", "feed_fraction": 0.1, "product_fraction": 0.5}
    exact = _run(
        "D-2001",
        feed_temperature="60 degC",
        absolute_pressure="20 kPa",
        steam_pressure="150 kPa",
        **data,
    )
    quick = _run("D-2106", effects=1, steam_temperature="111 degC", condenser_temperature="60 degC", **data)
    assert quick["steam_economy"] == pytest.approx(exact["steam_economy"], rel=0.25)


def test_more_return_air_saves_heat_and_dries_no_less():
    given = dict(
        evaporation="100 kg/h", fresh_temperature="20 degC", fresh_relative_humidity=0.5,
        dryer_inlet_temperature="90 degC", exhaust_temperature="55 degC",
    )  # fmt: skip
    runs = [_run("D-4103", return_share=r, **given) for r in (0.0, 0.3, 0.6)]
    assert runs[0]["saving"] == pytest.approx(0.0, abs=1e-9)
    assert runs[0]["heat_duty"] > runs[1]["heat_duty"] > runs[2]["heat_duty"]
    assert runs[0]["exhaust_humidity"] < runs[1]["exhaust_humidity"] < runs[2]["exhaust_humidity"]


def test_leaching_time_and_conversion_are_inverse():
    given = dict(
        particle_diameter="0.1 mm", solid_concentration="20000 mol/m**3", liquid_concentration="500 mol/m**3",
        film_coefficient="2e-5 m/s", layer_diffusivity="1e-10 m**2/s", reaction_constant="1e-6 m/s",
    )  # fmt: skip
    for x in (0.05, 0.5, 0.95):
        time = _run("D-6006", conversion=x, **given)["leaching_time"]
        assert _run("D-6006", time=f"{time} hour", **given)["conversion_result"] == pytest.approx(x, rel=1e-6)


def test_more_thickeners_or_wash_recover_more():
    given = dict(solid_flow="1000 kg/h", solution_retention=1, solute_flow="50 kg/h")
    by_stage = [_run("D-6002", wash_flow="3000 kg/h", stage_count=n, **given)["recovery"] for n in (1, 2, 4)]
    by_wash = [_run("D-6002", wash_flow=f"{s} kg/h", stage_count=3, **given)["recovery"] for s in (1500, 2000, 3000)]
    assert by_stage == sorted(by_stage) and by_wash == sorted(by_wash) and max(by_stage + by_wash) < 1


def test_batch_that_keeps_its_level_needs_the_heat_of_the_feed():
    given = dict(
        feed_mass="5000 kg", feed_solids=0.1, product_solids=0.4, area="20 m**2", steam_temperature="120 degC",
        feed_temperature="25 degC", start_boiling_temperature="60 degC", end_boiling_temperature="60 degC",
        start_coefficient="1500 W/(m**2*K)", specific_heat="3900 J/(kg*K)",
    )  # fmt: skip
    full, level = (_run("D-2004", charging=c, **given) for c in ("all_at_start", "level_kept"))
    assert level["boiling_time"] > full["boiling_time"] and level["heating_time"] < full["heating_time"]
    assert level["total_heat"] == pytest.approx(full["total_heat"], rel=1e-9)


def test_flash_chain_of_one_tank_equals_the_direct_flash_and_loses_no_mass():
    given = dict(condensate_flow="1000 kg/h", condensate_temperature="140 degC", flash_temperature_1="120 degC")
    one = _run("D-2108", **given)
    two = _run("D-2108", flash_temperature_2="90 degC", added_condensate="500 kg/h", **given)
    assert one["total_vapor"] == pytest.approx(one["direct_flash_vapor"])
    assert two["total_vapor"] + two["remaining_condensate"] == pytest.approx(1500.0)


def test_washes_follow_from_the_wanted_impurity_and_back():
    given = dict(solid_mass="1000 kg", liquor_retention=0.3, liquor_impurity=0.05, wash_ratio=0.6)
    planned = _run("D-3308", wanted_impurity=100, **given)
    fewer = _run("D-3308", wash_count=int(planned["washes"]) - 1, **given)
    assert planned["final_impurity"] <= 100 < fewer["final_impurity"]


def test_reheating_saves_heat_and_air():
    given = dict(
        evaporation="100 kg/h", fresh_temperature="20 degC", fresh_relative_humidity=0.5,
        stage_inlet_temperature="80 degC", stage_outlet_temperature="50 degC",
    )  # fmt: skip
    runs = [_run("D-4104", stages=n, **given) for n in (1, 2, 3)]
    assert runs[0]["heat_duty"] > runs[1]["heat_duty"] > runs[2]["heat_duty"]
    assert runs[0]["air_flow"] > runs[1]["air_flow"] > runs[2]["air_flow"]


def test_growth_orders_meet_for_a_fast_reaction():
    given = dict(
        bulk_concentration="310 kg/m**3", saturation_concentration="300 kg/m**3",
        mass_transfer_coefficient="5e-5 m/s", crystal_density="2000 kg/m**3",
    )  # fmt: skip
    first = _run("D-3104", surface_constant_1="1e6 m/s", **given)["growth_rate"]
    second = _run("D-3104", surface_constant_2="1e9 m**4/(kg*s)", **given)["growth_rate"]
    assert first == pytest.approx(second, rel=1e-5)


def test_solubility_line_goes_back_to_the_temperature():
    points = dict(temperature_1="20 degC", solubility_1=0.3, temperature_2="60 degC", solubility_2=0.8)
    at = _run("D-3005", temperature="45 degC", **points)["solubility"]
    assert _run("D-3005", wanted_solubility=at, **points)["solution_temperature"] == pytest.approx(45.0)


def test_diffusion_leaching_share_and_time_are_inverse():
    for shape in ("slab", "cylinder", "sphere"):
        for share in (0.05, 0.4, 0.95):
            given = dict(shape=shape, particle_size="2 mm", diffusivity="1e-10 m**2/s")
            time = _run("D-6005", wanted_share=share, **given)["leaching_time"]
            assert _run("D-6005", time=f"{time} hour", **given)["extracted_share"] == pytest.approx(share, rel=1e-6)


def test_fractional_extraction_treats_both_substances_alike_at_the_best_ratio():
    result = _run(
        "D-5108", feed_a="10 kg/h", feed_b="10 kg/h", distribution_a=4, distribution_b=1,
        solvent_flow="500 kg/h", scrub_flow="1000 kg/h", stages=9, feed_stage=5,
    )  # fmt: skip
    assert result["recovery_a"] == pytest.approx(result["recovery_b"])


def test_another_effect_saves_less_the_more_there_are():
    given = dict(
        evaporation="10000 kg/h", steam_flow="4000 kg/h", steam_temperature="120 degC",
        condenser_temperature="50 degC", loss_per_effect="3 delta_degC", coefficient="1500 W/(m**2*K)",
    )  # fmt: skip
    saved = [_run("D-2109", effects=n, **given)["saved_share"] for n in (3, 4, 5)]
    assert saved[0] > saved[1] > saved[2]


def test_curved_equilibrium_meets_the_formula_for_a_constant_ratio():
    """With a huge capacity the isotherm is straight: the raffinate that D-5103 gives must take as many stages."""
    given = dict(feed_flow="100 m**3/h", feed_concentration="3 kg/m**3", phase_ratio=1)
    for stages in (2, 4, 6):
        left = 3.0 * (2.0 - 1.0) / (2.0 ** (stages + 1) - 1.0)  # Kremser with an extraction factor of 2
        result = _run(
            "D-5106", raffinate_concentration=f"{left * (1 + 1e-6)} kg/m**3", greatest_loading="1e9 kg/m**3",
            equilibrium_constant="2e-9 m**3/kg", **given,
        )  # fmt: skip
        assert result["stages"] == stages


def test_seawater_boils_at_the_temperature_found_for_its_pressure():
    for salinity in (0.0, 0.035, 0.1):
        hot = _run("D-1202", salinity=salinity, boiling_pressure="30 kPa")
        again = _run("D-1202", salinity=salinity, temperature=f"{hot['seawater_temperature']} degC")
        assert again["boiling_point_rise"] == pytest.approx(hot["boiling_point_rise"])
        assert hot["seawater_temperature"] - hot["boiling_point_rise"] == pytest.approx(hot["pure_water_temperature"])


def test_salt_brine_lowers_the_vapour_pressure_steadily():
    activity = [_run("D-1206", temperature="60 degC", salt_fraction=x)["water_activity"] for x in (0, 0.05, 0.15, 0.25)]
    assert activity[0] == pytest.approx(1.0)
    assert activity == sorted(activity, reverse=True)


def test_counterflow_tunnel_ends_faster_than_parallel_flow():
    given = dict(
        air_temperature="90 degC", air_humidity_ratio=0.015, dry_air_flow="15000 kg/h", dry_solid_flow="300 kg/h",
        initial_moisture=1.0, critical_moisture=0.4, final_moisture=0.03, solid_per_area="8 kg/m**2",
        coefficient="30 W/(m**2*K)", solid_per_length="60 kg/m",
    )  # fmt: skip
    counter, parallel = (_run("D-4302", arrangement=x, **given) for x in ("counterflow", "parallel"))
    assert counter["falling_time"] < parallel["falling_time"]
    assert counter["constant_time"] > parallel["constant_time"]
    assert counter["air_outlet_temperature"] == pytest.approx(parallel["air_outlet_temperature"])


def test_recompression_takes_more_power_for_a_greater_lift():
    given = dict(vapor_flow="1000 kg/h", boiling_temperature="90 degC", isentropic_efficiency=0.75)
    power = [_run("D-2301", condensing_temperature=f"{t} degC", **given)["shaft_power"] for t in (95, 100, 110)]
    assert 0 < power[0] < power[1] < power[2]


def test_wood_holds_its_moisture_at_the_humidity_found_for_it():
    for t in (5, 40, 90):
        found = _run("D-1104", air_temperature=f"{t} degC", relative_humidity=0.5, wanted_moisture=0.12)
        again = _run("D-1104", air_temperature=f"{t} degC", relative_humidity=found["needed_humidity"])
        assert again["equilibrium_moisture"] == pytest.approx(0.12)


def test_nucleus_and_small_crystal_of_the_same_size_agree():
    solid = dict(temperature="30 degC", interfacial_energy="25 mJ/m**2", molar_volume="90 cm**3/mol", ion_count=2)
    nucleus = _run("D-3101", supersaturation_ratio=3, **solid)
    crystal = _run("D-3107", solubility_ratio=3, **solid)
    assert crystal["size_result"] == pytest.approx(2 * nucleus["critical_radius"] / 1000)


def test_sieve_analysis_gives_back_the_nucleation_of_the_mixed_crystallizer():
    known = _run(
        "D-3201", growth_rate="60 um/h", residence_time="1.5 h", nucleation_rate="2e6 1/(m**3*s)",
        crystal_density="1500 kg/m**3", volume_factor=0.7,
    )  # fmt: skip
    size, magma = 90e-6, known["magma_density_result"]
    edges = (100, 140, 200, 280, 400)
    shares = []
    for a, b in zip(edges, edges[1:], strict=False):
        middle = (a + b) / 2e6
        mass = known["nuclei_density"] * math.exp(-middle / size) * 1500 * 0.7 * middle**3 * (b - a) * 1e-6
        shares.append({"lower_size": f"{a} um", "upper_size": f"{b} um", "mass_share": mass / magma})
    fit = _run(
        "D-3202", fractions=shares, magma_density=f"{magma} kg/m**3", crystal_density="1500 kg/m**3",
        residence_time="1.5 h", volume_factor=0.7,
    )  # fmt: skip
    assert fit["growth_rate"] == pytest.approx(60, rel=1e-6)
    assert fit["nucleation"] == pytest.approx(2e6, rel=1e-6)


def test_fitted_thin_layer_model_gives_back_the_readings():
    readings = [{"time": f"{t} h", "moisture": x} for t, x in ((1, 0.62), (2, 0.4), (4, 0.17), (6, 0.08))]
    fit = _run("D-4008", readings=readings, initial_moisture=0.9)
    page = dict(model="page", constant_k=fit["page_k"], constant_n=fit["page_n"], initial_moisture=0.9)
    half = _run("D-4007", final_moisture=0.45, **page)
    assert half["time_needed"] == pytest.approx(fit["half_time"])
    assert _run("D-4007", drying_time="2 h", **page)["moisture"] == pytest.approx(0.4, rel=0.05)


def test_longer_mixing_raises_the_stage_efficiency():
    liquids = dict(
        continuous_density="1000 kg/m**3", dispersed_density="850 kg/m**3", continuous_viscosity="1 mPa*s",
        interfacial_tension="20 mN/m",
    )  # fmt: skip
    efficiency = []
    for minutes in (1, 3):
        tank = _run(
            "D-5201", continuous_flow="20 m**3/h", dispersed_flow="10 m**3/h", residence_time=f"{minutes} min",
            dispersed_viscosity="2 mPa*s", power_number=4, **liquids,
        )  # fmt: skip
        stage = _run(
            "D-5205", mixer_volume=f"{tank['mixer_volume']} m**3", dispersed_flow="10 m**3/h",
            dispersed_share=tank["dispersed_share_result"], drop_size=f"{tank['drop_size']} um",
            impeller_diameter=f"{tank['impeller_diameter']} mm", tank_diameter=f"{tank['tank_diameter']} mm",
            speed=f"{tank['speed_result']} rpm", continuous_diffusivity="1e-9 m**2/s",
            dispersed_diffusivity="1e-9 m**2/s", distribution_ratio=1, **liquids,
        )  # fmt: skip
        assert stage["interfacial_area"] == pytest.approx(tank["interfacial_area"])
        efficiency.append(stage["stage_efficiency"])
    assert 0 < efficiency[0] < efficiency[1] < 1


def test_grain_curve_goes_both_ways():
    for t in (5, 40, 90):
        found = _run("D-1103", air_temperature=f"{t} degC", relative_humidity=0.55)
        again = _run("D-1103", air_temperature=f"{t} degC", moisture=found["equilibrium_moisture"])
        assert again["equilibrium_humidity"] == pytest.approx(0.55)


def test_rotary_dryer_pages_agree_with_each_other():
    shell = _run(
        "D-4201", dry_gas_flow="10560 kg/h", gas_temperature="135 degC", humidity_ratio=0.015,
        largest_velocity="1.5 m/s", chosen_diameter="2 m",
    )  # fmt: skip
    heat = _run(
        "D-4202", gas_mass_velocity=f"{shell['mass_velocity']} kg/(m**2*hour)", diameter="2 m", mean_humidity=0.03,
        heat_duty="250 kW", mean_temperature_difference="50 delta_degC",
    )  # fmt: skip
    assert heat["length"] == pytest.approx(heat["transfer_units"] * heat["transfer_unit_length"])
    kiln = dict(length="14 m", diameter="2 m", dry_solid_flow="1200 kg/h")
    time = _run(
        "D-4204", slope=0.04, speed="3 rpm", particle_size="3000 um",
        gas_mass_velocity=f"{shell['mass_velocity']} kg/(m**2*hour)", **kiln,
    )["residence_time"]  # fmt: skip
    filled = _run("D-4205", bulk_density="700 kg/m**3", residence_time=f"{time} min", **kiln)
    assert filled["dry_holdup"] == pytest.approx(1200 * time / 60)
