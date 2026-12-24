"""Laws that the heat transfer calculations must keep, beyond the single verification cases."""

import math

import pytest

import calcbasis_mechanical  # noqa: F401
from calcbasis import api


def _run(calc, **inputs):
    result = api.run_calculation(f"mechanical/{calc}", inputs)
    assert result["status"] == "ok", result
    return {name: item["value"] for name, item in result["results"].items()}


def _layers(*rows):
    return [{"thickness": f"{d} mm", "conductivity": f"{k} W/(m*K)"} for d, k in rows]


FIN = {
    "section": "pin",
    "diameter": "10 mm",
    "length": "80 mm",
    "conductivity": "50 W/(m*K)",
    "coefficient": "40 W/(m**2*K)",
    "fluid_temperature": "20 degC",
}


def test_reversed_wall_gives_the_opposite_flow():
    layers = _layers((230, 1.1), (100, 0.05), (10, 45))
    there = _run("H-1001", temperature_1="300 degC", temperature_2="20 degC", layers=layers)
    back = _run("H-1001", temperature_1="20 degC", temperature_2="300 degC", layers=layers[::-1])
    assert back["heat_flux"] == pytest.approx(-there["heat_flux"])
    assert back["interface_1"] == pytest.approx(there["interface_2"])


@pytest.mark.parametrize("calc", ["H-1002", "H-1003"])
def test_large_radius_tends_to_the_plane_wall(calc):
    layers = _layers((50, 0.04), (20, 1))
    films = {"inner_coefficient": "100 W/(m**2*K)", "outer_coefficient": "10 W/(m**2*K)"}
    bent = _run(
        calc, inner_temperature="90 degC", outer_temperature="10 degC", inner_diameter="2000 m", layers=layers, **films
    )
    flat = _run(
        "H-1001",
        temperature_1="90 degC",
        temperature_2="10 degC",
        layers=layers,
        coefficient_1="100 W/(m**2*K)",
        coefficient_2="10 W/(m**2*K)",
    )
    assert bent["outer_flux"] == pytest.approx(flat["heat_flux"], rel=2e-4)


def test_constant_conductivity_agrees_with_the_layered_wall():
    sphere = _run(
        "H-1004",
        shape="sphere",
        temperature_1="90 degC",
        temperature_2="10 degC",
        thickness="50 mm",
        conductivity_0="0.04 W/(m*K)",
        inner_diameter="1 m",
    )
    layers = _run(
        "H-1003",
        inner_temperature="90 degC",
        outer_temperature="10 degC",
        inner_diameter="1 m",
        layers=_layers((50, 0.04)),
    )
    assert sphere["heat_flow"] == pytest.approx(layers["heat_flow"])


def test_plate_between_equal_coolants_agrees_with_the_simple_plate():
    plate = {"thickness": "40 mm", "heat_source": "2e5 W/m**3", "conductivity": "2 W/(m*K)"}
    simple = _run("H-1101", cooled_sides="both", fluid_temperature="30 degC", coefficient="80 W/(m**2*K)", **plate)
    general = _run(
        "H-1105",
        temperature_1="30 degC",
        temperature_2="30 degC",
        coefficient_1="80 W/(m**2*K)",
        coefficient_2="80 W/(m**2*K)",
        **plate,
    )
    assert general["highest_temperature"] == pytest.approx(simple["highest_temperature"])


def test_middle_rises_as_plate_rod_sphere():
    """The rise inside of a plate, a rod and a sphere of the same width is as 1/2 : 1/4 : 1/6."""
    body = {"heat_source": "1e6 W/m**3", "conductivity": "10 W/(m*K)", "fluid_temperature": "0 degC"}
    plate = _run("H-1101", cooled_sides="both", thickness="20 mm", **body)["inner_rise"]
    rod = _run("H-1102", outer_diameter="20 mm", **body)["inner_rise"]
    sphere = _run("H-1103", outer_diameter="20 mm", **body)["inner_rise"]
    assert [plate / sphere, rod / sphere] == pytest.approx([3.0, 1.5])


def test_fin_with_its_tip_held_agrees_with_the_rod_between_two_temperatures():
    fin = _run("H-1301", tip="temperature", root_temperature="120 degC", tip_temperature="60 degC", **FIN)
    rod = _run("H-1306", temperature_1="120 degC", temperature_2="60 degC", **FIN)
    assert fin["heat_flow"] == pytest.approx(rod["heat_in_1"])


def test_fin_with_an_insulated_tip_is_half_of_a_symmetric_rod():
    fin = _run("H-1301", tip="insulated", root_temperature="120 degC", **{**FIN, "length": "40 mm"})
    rod = _run("H-1306", temperature_1="120 degC", temperature_2="120 degC", **FIN)
    assert fin["heat_flow"] == pytest.approx(rod["heat_in_1"])
    assert fin["end_temperature"] == pytest.approx(rod["extreme_temperature"])


def test_fin_effectiveness_is_the_same_in_both_calculations():
    fin = _run("H-1301", tip="convective", root_temperature="120 degC", **FIN)
    inputs = {k: v for k, v in FIN.items() if k != "fluid_temperature"}
    judged = _run("H-1302", **inputs)
    assert judged["effectiveness"] == pytest.approx(fin["effectiveness"])


def test_least_resistance_brings_the_surface_to_the_dew_point():
    least = _run("H-7101", element="wall", criterion="condensation", outdoor_temperature="-20 degC")
    surface = _run("H-7301", outdoor_temperature="-20 degC", resistance=f"{least['least_resistance']:.12g} m**2*K/W")
    assert surface["margin"] == pytest.approx(0.0, abs=1e-6)
    assert surface["least_resistance"] == pytest.approx(least["least_resistance"])


def test_vapour_resistance_needed_leaves_the_allowed_moisture():
    """With an inner resistance of just H_q the insulation gains the allowed moisture, once the units agree."""
    layers = [
        {"thickness": "80 mm", "conductivity": "0.039 W/(m*K)", "permeability": "1.62e-5 g/(m*hour*Pa)"},
        {"thickness": "200 mm", "conductivity": "1.74 W/(m*K)", "permeability": "1.58e-5 g/(m*hour*Pa)"},
    ]
    state = {
        "insulation_density": "20 kg/m**3",
        "allowed_increase": "15 percent",
        "heating_days": "120 day",
        "outdoor_temperature": "-5 degC",
        "outdoor_humidity": 0.6,
    }
    bare = _run("H-7303", layers=layers, insulation_layer=1, **state)
    missing = bare["required_resistance"] - bare["inner_resistance"]
    assert missing > 0.0
    film = {
        "thickness": "0.01 mm",
        "conductivity": "1000 W/(m*K)",
        "permeability": f"{1e-5 / missing:.12g} g/(m*hour*Pa)",
    }
    tight = _run("H-7303", layers=[film, *layers], insulation_layer=2, **state)
    assert tight["utilization"] == pytest.approx(1.0, rel=1e-6)
    assert not math.isclose(bare["utilization"], 1.0)
