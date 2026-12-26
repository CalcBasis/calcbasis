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
