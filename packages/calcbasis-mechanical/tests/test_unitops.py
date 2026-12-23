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
