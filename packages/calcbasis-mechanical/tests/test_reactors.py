"""Laws that the reactor calculations must keep, beyond the single verification cases."""

import calcbasis_mechanical  # noqa: F401
import pytest
from calcbasis import api


def _run(calc, **inputs):
    result = api.run_calculation(f"mechanical/{calc}", inputs)
    assert result["status"] == "ok", result
    return {name: item["value"] for name, item in result["results"].items()}


FIRST = {"order": 1, "rate_constant": "0.1 1/min", "concentration": "2 mol/L"}
SECOND = {"order": 2, "rate_constant_second": "0.05 L/(mol*min)", "concentration": "2 mol/L"}
REVERSIBLE = {
    "kinetics": "reversible",
    "rate_constant": "0.1 1/min",
    "equilibrium_constant": 3,
    "concentration": "2 mol/L",
}
TWO = {
    "kinetics": "two_reactants",
    "rate_constant_second": "0.05 L/(mol*min)",
    "concentration": "2 mol/L",
    "reactant_ratio": 1.2,
}
LAWS = [FIRST, SECOND, REVERSIBLE, TWO]


@pytest.mark.parametrize("law", LAWS)
def test_batch_time_is_the_space_time_of_plug_flow(law):
    batch = _run("U-3001", **law, conversion=0.6)
    tube = _run("U-3201", **law, conversion=0.6, flow="6 m**3/h")
    assert tube["space_time"] == pytest.approx(batch["time_result"])


@pytest.mark.parametrize("law", LAWS)
@pytest.mark.parametrize("calc", ["U-3101", "U-3201"])
def test_volume_and_conversion_give_each_other(law, calc):
    there = _run(calc, **law, conversion=0.55, flow="6 m**3/h")
    volume = f"{there['volume_result']!r} m**3"
    assert _run(calc, **law, volume=volume, flow="6 m**3/h")["conversion_result"] == pytest.approx(0.55)


@pytest.mark.parametrize("law", LAWS)
def test_more_tanks_come_closer_to_plug_flow(law):
    totals = [_run("U-3102", **law, tanks=n, conversion=0.6, flow="6 m**3/h")["total_volume"] for n in (1, 2, 5, 60)]
    plug = _run("U-3201", **law, conversion=0.6, flow="6 m**3/h")["volume_result"]
    assert totals == sorted(totals, reverse=True)
    assert plug < totals[-1] < 1.03 * plug


def test_gas_without_change_of_moles_acts_like_a_liquid():
    gas = _run("U-3202", **SECOND, conversion=0.7, flow="6 m**3/h", feed_fraction=0.5, mole_change=0)
    liquid = _run("U-3201", **SECOND, conversion=0.7, flow="6 m**3/h")
    assert gas["volume_result"] == pytest.approx(liquid["volume_result"])


def test_very_slow_dosing_leaves_nothing_unreacted_and_fast_dosing_is_a_batch():
    vessel = {
        "initial_volume": "1000 L",
        "concentration": "3 mol/L",
        "feed_concentration": "3000 mol/L",
        "equivalents": 1,
        "rate_constant_second": "0.02 L/(mol*min)",
    }
    slow = _run("U-3005", **vessel, dosing_time="100000 min")
    fast = _run("U-3005", **vessel, dosing_time="0.01 min", time="50 min")
    batch = _run(
        "U-3001",
        kinetics="two_reactants",
        rate_constant_second="0.02 L/(mol*min)",
        concentration="3 mol/L",
        reactant_ratio=1,
        time="50 min",
    )
    assert slow["accumulation_max"] < 0.03
    assert fast["conversion_a"] == pytest.approx(batch["conversion_result"], rel=2e-3)


@pytest.mark.parametrize("variance", [2, 6.1, 15])
def test_models_of_a_real_reactor_lie_between_the_ideal_ones(variance):
    curve = {"mean_time": "5 min", "variance": f"{variance} min**2"}
    tanks = _run("U-4101", **curve, rate_constant="0.4 1/min")
    peclet = _run("U-4102", **curve)["peclet"]
    axial = _run("U-4103", peclet=peclet, rate_constant="0.4 1/min", space_time="5 min")
    for value in (tanks["conversion"], axial["conversion_result"]):
        assert tanks["conversion_stirred_tank"] < value < tanks["conversion_plug_flow"]
    assert axial["conversion_result"] == pytest.approx(tanks["conversion"], abs=0.02)


def test_unit_of_the_molar_flow_does_not_matter():
    law = {"order": 1, "inlet_rate": "0.5 mol/(kg*min)", "conversion": 0.8, "pressure_parameter": "0.004 1/kg"}
    small = _run("U-3206", **law, molar_flow="20 mol/min")
    same = _run("U-3206", **law, molar_flow="1.2 kmol/h")
    assert small["catalyst_mass_result"] == pytest.approx(same["catalyst_mass_result"])


HOT = {
    "order": 1,
    "rate_constant": "0.05 1/min",
    "reference_temperature": "60 degC",
    "activation_energy": "90 kJ/mol",
    "concentration": "3 mol/L",
    "density": "1000 kg/m**3",
    "specific_heat": "2.5 kJ/(kg*K)",
}
AMMONIA = {
    "species_1": "N2",
    "coefficient_1": -1,
    "species_2": "H2",
    "coefficient_2": -3,
    "species_3": "NH3",
    "coefficient_3": 2,
}


def test_almost_no_heat_gives_the_isothermal_reactors():
    law = {**HOT, "reaction_enthalpy": "-0.001 kJ/mol"}
    cold = {"rate_constant": "0.05 1/min", "order": 1, "concentration": "3 mol/L"}
    tank = _run("U-5002", **law, flow="10 m**3/h", feed_temperature="60 degC", conversion=0.8)
    tube = _run("U-5101", **law, flow="10 m**3/h", feed_temperature="60 degC", conversion=0.8)
    batch = _run("U-5006", **law, start_temperature="60 degC", conversion=0.8)
    flow = {**cold, "flow": "10 m**3/h", "conversion": 0.8}
    assert tank["volume_result"] == pytest.approx(_run("U-3101", **flow)["volume_result"], rel=1e-3)
    assert tube["volume_result"] == pytest.approx(_run("U-3201", **flow)["volume_result"], rel=1e-3)
    assert batch["time_result"] == pytest.approx(_run("U-3001", **cold, conversion=0.8)["time_result"], rel=1e-3)


def test_adiabatic_batch_time_is_the_space_time_of_the_adiabatic_tube():
    law = {**HOT, "reaction_enthalpy": "-90 kJ/mol", "conversion": 0.9}
    batch = _run("U-5006", **law, start_temperature="50 degC")
    tube = _run("U-5101", **law, flow="10 m**3/h", feed_temperature="50 degC")
    assert tube["space_time"] == pytest.approx(batch["time_result"], rel=1e-5)


@pytest.mark.parametrize("temperature", ["25 degC", "200 degC", "700 degC"])
def test_vant_hoff_with_the_local_heat_follows_the_gibbs_energies(temperature):
    here = _run("U-1201", **AMMONIA, temperature=temperature)
    near = float(temperature.split()[0]) + 1
    there = _run("U-1201", **AMMONIA, temperature=f"{near} degC")
    line = _run(
        "U-1202",
        equilibrium_constant=here["equilibrium_constant"],
        reference_temperature=temperature,
        temperature=f"{near} degC",
        reaction_enthalpy=f"{here['reaction_heat']!r} kJ/mol",
    )
    assert line["constant_result"] == pytest.approx(there["equilibrium_constant"], rel=1e-3)


def test_one_bed_to_equilibrium_is_the_adiabatic_equilibrium():
    gas = {
        "species": [
            {"coefficient": -2, "feed": "10 kmol/h", "heat_capacity": "48 J/(mol*K)"},
            {"coefficient": -1, "feed": "11 kmol/h", "heat_capacity": "32 J/(mol*K)"},
            {"coefficient": 2, "feed": "0 kmol/h", "heat_capacity": "70 J/(mol*K)"},
            {"coefficient": 0, "feed": "79 kmol/h", "heat_capacity": "30.5 J/(mol*K)"},
        ],
        "equilibrium_constant": 2400.0,
        "reference_temperature": "500 degC",
        "reaction_enthalpy": "-196 kJ/mol",
        "pressure": "1 bar",
        "inlet_temperature": "420 degC",
    }
    end = _run("U-1205", **gas)
    beds = [_run("U-5103", **gas, approach=1, beds=n)["conversion_result"] for n in (1, 2, 3, 4)]
    assert beds[0] == pytest.approx(end["conversion"], rel=1e-6)
    assert beds == sorted(beds)


def test_steady_states_of_a_tank_are_found_again_as_adiabatic_tanks():
    law = {**HOT, "reaction_enthalpy": "-90 kJ/mol", "flow": "10 m**3/h", "feed_temperature": "20 degC"}
    states = _run("U-5004", **law, volume="3 m**3")
    assert states["steady_states"] == 3
    for i in (1, 2, 3):
        again = _run("U-5002", **law, conversion=states[f"conversion_{i}"])
        assert again["volume_result"] == pytest.approx(3, rel=1e-4)


@pytest.mark.parametrize("shape", ["sphere", "cylinder", "slab"])
@pytest.mark.parametrize("order", [0, 1, 1.0001, 2, 3])
def test_effectiveness_falls_smoothly_with_the_size(shape, order):
    """Also across the change to the series for large moduli."""
    last = 1.0 + 1e-9
    for size in ("0.01 mm", "1 mm", "3 mm", "10 mm", "199.9 mm", "200.1 mm", "1000 mm"):
        r = _run(
            "U-6003",
            shape=shape,
            size=size,
            order=order,
            diffusivity="0.01 cm**2/s",
            intrinsic_rate="1 mol/(m**3*s)",
            surface_concentration="1 mol/m**3",
        )
        assert 0.0 < r["effectiveness"] <= last
        last = r["effectiveness"]
        if size == "199.9 mm":
            before = r["effectiveness"] * r["modulus"]
        if size == "200.1 mm":
            assert r["effectiveness"] * r["modulus"] == pytest.approx(before, rel=2e-4)


def test_true_rate_gives_the_measured_rate_again():
    common = {"diffusivity": "0.005 cm**2/s", "surface_concentration": "10 mol/m**3"}
    seen = _run("U-6008", observed_rate="0.01 mol/(kg*s)", particle_density="1200 kg/m**3", radius="1.5 mm", **common)
    again = _run("U-6003", size="1.5 mm", intrinsic_rate=f"{1200 * seen['true_rate']!r} mol/(m**3*s)", **common)
    assert again["rate"] == pytest.approx(12.0, rel=1e-9)


def test_quench_mass_and_temperature_give_each_other():
    common = {
        "mass": "4000 kg",
        "specific_heat": "2 kJ/(kg*K)",
        "temperature": "120 degC",
        "quench_temperature": "20 degC",
        "evaporated_share": 0.1,
        "evaporation_heat": "2257 kJ/kg",
    }
    mass = _run("U-8108", wanted_temperature="60 degC", **common)["quench_result"]
    assert _run("U-8108", quench_mass=f"{mass!r} kg", **common)["mixture_temperature"] == pytest.approx(60.0)


def test_time_at_the_limit_temperature_is_the_wanted_time():
    common = {
        "heat_rate": "10 W/kg",
        "reference_temperature": "150 degC",
        "activation_energy": "120 kJ/mol",
        "specific_heat": "2 kJ/(kg*K)",
    }
    limit = _run("U-8101", **common)["limit_temperature"]
    assert _run("U-8101", temperature=f"{limit!r} degC", **common)["time"] == pytest.approx(24.0, rel=1e-9)
