"""Laws that the heat transfer calculations must keep, beyond the single verification cases."""

import math

import calcbasis_mechanical  # noqa: F401
import pytest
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


STEEL = {"conductivity": "40 W/(m*K)", "density": "7800 kg/m**3", "specific_heat": "600 J/(kg*K)"}
QUENCH = {
    **STEEL,
    "initial_temperature": "850 degC",
    "fluid_temperature": "40 degC",
    "coefficient": "300 W/(m**2*K)",
}


@pytest.mark.parametrize(
    ("calc", "shape", "size"),
    [("H-2004", "plate", "thickness"), ("H-2005", "cylinder", "diameter"), ("H-2006", "sphere", "diameter")],
)
def test_time_to_a_temperature_and_temperature_after_the_time_agree(calc, shape, size):
    for place in ("middle", "surface", "mean"):
        time = _run("H-2008", shape=shape, size="80 mm", place=place, target_temperature="300 degC", **QUENCH)
        after = _run(calc, time=f"{time['time']:.12g} s", **{size: "80 mm"}, **QUENCH)
        assert after[f"{place}_temperature"] == pytest.approx(300.0, abs=1e-6)
    heat = _run("H-2009", shape=shape, size="80 mm", time=f"{time['time']:.12g} s", **QUENCH)
    assert heat["progress"] == pytest.approx(after["progress"])
    assert heat["heat_flux"] == pytest.approx(after["heat_flux"])


def test_very_wide_bar_cools_like_a_plate():
    bar = _run("H-2007", shape="bar", width="2 m", height="40 mm", time="60 s", **QUENCH)
    plate = _run("H-2004", thickness="40 mm", time="60 s", **QUENCH)
    assert bar["middle_temperature"] == pytest.approx(plate["middle_temperature"])


def test_plate_is_thick_at_first():
    plate = _run("H-2004", thickness="400 mm", time="60 s", depth="20 mm", **QUENCH)
    thick = _run(
        "H-2101",
        condition="convection",
        initial_temperature="850 degC",
        outer_temperature="40 degC",
        coefficient="300 W/(m**2*K)",
        time="60 s",
        depth="20 mm",
        **STEEL,
    )
    assert plate["place_temperature"] == pytest.approx(thick["temperature"], rel=1e-6)
    assert plate["surface_temperature"] == pytest.approx(thick["surface_temperature"], rel=1e-6)


def test_ground_wave_agrees_in_both_calculations():
    soil = {"conductivity": "1.5 W/(m*K)", "density": "1800 kg/m**3", "specific_heat": "1100 J/(kg*K)"}
    state = {"mean_temperature": "8 degC", "amplitude": "13 delta_degC", "depth": "1.2 m", **soil}
    wave = _run("H-2103", period="365 day", **state)
    ground = _run("H-2104", **state)
    for name in ("highest_temperature", "lowest_temperature"):
        assert ground[name] == pytest.approx(wave[name])
    assert ground["damping_depth"] * 1000.0 == pytest.approx(wave["damping_depth"])


def test_frozen_layers_agree_where_their_limits_meet():
    ice = {"density": "917 kg/m**3", "latent_heat": "334 kJ/kg", "melting_temperature": "0 degC"}
    slow = _run("H-2201", conductivity="2.2 W/(m*K)", outer_temperature="-0.1 degC", thickness="20 mm", **ice)
    exact = _run(
        "H-2202",
        conductivity_new="2.2 W/(m*K)",
        specific_heat_new="2050 J/(kg*K)",
        surface_temperature="-0.1 degC",
        thickness="20 mm",
        **ice,
    )
    assert exact["time_to_thickness"] == pytest.approx(slow["time_to_thickness"], rel=1e-3)
    for shape in ("cylinder", "sphere"):
        for direction in ("outward", "inward"):
            bent = _run(
                "H-2207",
                shape=shape,
                direction=direction,
                diameter="1 km",
                conductivity="2.2 W/(m*K)",
                outer_temperature="-0.1 degC",
                thickness="20 mm",
                **ice,
            )
            assert bent["time_to_thickness"] == pytest.approx(slow["time_to_thickness"], rel=1e-3)


def test_enclosure_agrees_with_the_reradiating_walls():
    pair = {"temperature_1": "1200 degC", "temperature_2": "600 degC", "area_1": "2 m**2", "area_2": "3 m**2"}
    simple = _run("H-4005", emissivity_1=0.9, emissivity_2=0.7, view_factor=0.35, **pair)
    to_wall_1, to_wall_2 = 0.65, 1.0 - 0.35 * 2.0 / 3.0
    walls = 8.0
    back_1, back_2 = 2.0 * to_wall_1 / walls, 3.0 * to_wall_2 / walls
    general = _run(
        "H-4004",
        surfaces=[
            {"area": "2 m**2", "emissivity": 0.9, "temperature": "1200 degC", "to_2": 0.35, "to_3": to_wall_1},
            {"area": "3 m**2", "emissivity": 0.7, "temperature": "600 degC", "to_1": 0.35 * 2 / 3, "to_3": to_wall_2},
            {"area": "8 m**2", "emissivity": 0.5, "to_1": back_1, "to_2": back_2, "to_3": 1.0 - back_1 - back_2},
        ],
    )
    assert general["heat_flow_1"] == pytest.approx(simple["heat_flow"])
    assert general["temperature_3"] == pytest.approx(simple["wall_temperature"])


@pytest.mark.parametrize("sides", [(1.0, 1.0, 1.0), (3.0, 2.0, 1.5), (0.2, 4.0, 1.0)])
def test_view_factors_of_a_room_add_up_to_one(sides):
    a, b, c = (f"{x} m" for x in sides)
    total = _run("H-4101", arrangement="parallel", width=a, length=b, distance=c)["view_factor"]
    total += 2.0 * _run("H-4101", arrangement="perpendicular", width=a, length=b, height=c)["view_factor"]
    total += 2.0 * _run("H-4101", arrangement="perpendicular", width=b, length=a, height=c)["view_factor"]
    assert total == pytest.approx(1.0)


def test_long_rectangles_tend_to_the_crossed_strings():
    long = _run("H-4101", arrangement="parallel", width="1 m", length="900 m", distance="2.4 m")
    ends = {"x_1a": 0, "y_1a": 0, "x_1b": 1, "y_1b": 0, "x_2a": 0, "y_2a": 2.4, "x_2b": 1, "y_2b": 2.4}
    strips = _run("H-4104", **{name: f"{value} m" for name, value in ends.items()})
    assert long["view_factor"] == pytest.approx(strips["view_factor"], rel=5e-3)


def test_surface_without_sun_is_the_surface_at_night():
    night = _run("H-4304", air_temperature="20 degC", dew_point="10 degC", coefficient="6 W/(m**2*K)", emissivity=0.9)
    day = _run(
        "H-4303",
        irradiance="0 W/m**2",
        absorptance=0.5,
        emissivity=0.9,
        air_temperature="20 degC",
        sky_temperature=f"{night['sky_temperature']:.12g} degC",
        coefficient="6 W/(m**2*K)",
    )
    assert day["surface_temperature"] == pytest.approx(night["surface_temperature"])


AIR = {
    "density": "1.2 kg/m**3",
    "dynamic_viscosity": "0.018 mPa*s",
    "specific_heat": "1007 J/(kg*K)",
    "conductivity": "0.026 W/(m*K)",
}


def test_plate_is_laminar_far_below_the_transition():
    stream = {
        "heating": "temperature",
        "velocity": "1 m/s",
        "fluid_temperature": "20 degC",
        "surface_temperature": "50 degC",
    }
    whole = _run("H-3001", length="150 mm", transition_reynolds=500000, **stream, **AIR)
    laminar = _run("H-3002", unheated_length="0 mm", heated_length="150 mm", **stream, **AIR)
    assert whole["mean_coefficient"] == pytest.approx(laminar["mean_coefficient"], rel=1e-3)


def test_wire_speed_returns_the_heat_loss():
    wire = {"diameter": "0.5 mm", "surface_temperature": "80 degC", "fluid_temperature": "20 degC", **AIR}
    loss = _run("H-3003", velocity="7 m/s", **wire)["loss_per_length"]
    assert _run("H-3003", heat_loss=f"{loss:.12g} W/m", **wire)["stream_velocity"] == pytest.approx(7.0)


def test_laminar_tube_and_duct_balance_agree():
    tube = {"heating": "temperature", "inlet_temperature": "80 degC", "length": "2 m"}
    flow = _run("H-3101", diameter="10 mm", velocity="1 m/s", wall_temperature="20 degC", **tube, **AIR)
    duct = _run(
        "H-3107",
        mass_flow=f"{1.2 * math.pi * 0.01**2 / 4:.12g} kg/s",
        specific_heat=AIR["specific_heat"],
        heated_perimeter=f"{math.pi * 10:.12g} mm",
        coefficient=f"{flow['mean_coefficient']:.12g} W/(m**2*K)",
        outer_temperature="20 degC",
        **tube,
    )
    assert duct["outlet_temperature"] == pytest.approx(flow["outlet_temperature"])
    assert duct["heat_flow"] == pytest.approx(flow["heat_flow"])


def test_cabinet_temperature_returns_its_heat():
    box = {"width": "500 mm", "depth": "300 mm", "height": "800 mm", "air_temperature": "25 degC", "emissivity": 0.9}
    surface = _run("H-3208", heat_input="150 W", **box)["surface"]
    assert _run("H-3208", surface_temperature=f"{surface:.12g} degC", **box)["heat_flow"] == pytest.approx(150.0)


@pytest.mark.parametrize("shape", ["straight", "triangular"])
def test_best_fin_loses_heat_when_its_length_changes(shape):
    material = {
        "coefficient": "40 W/(m**2*K)",
        "conductivity": "200 W/(m*K)",
        "temperature_difference": "50 delta_degC",
    }
    best = _run("H-1305", profile=shape, section_area="80 mm**2", **material)
    x = best["fin_parameter"]
    # At constant volume the parameter goes with the length to the power 3/2, the heat flow with efficiency times length.
    for change in (0.9, 1.1):
        length = best["length"] * change
        if shape == "straight":
            y = x * change**1.5
            efficiency = math.tanh(y) / y
        else:
            efficiency = _run(
                "H-1304",
                profile="triangular",
                base_thickness=f"{best['thickness'] / change:.12g} mm",
                length=f"{length:.12g} mm",
                base_temperature="70 degC",
                fluid_temperature="20 degC",
                coefficient=material["coefficient"],
                conductivity=material["conductivity"],
            )["efficiency"]
        assert efficiency * change < best["efficiency"]


def test_forced_heat_sink_does_not_jump_between_laminar_and_turbulent_flow():
    sink = {
        "width": "121 mm",
        "length": "200 mm",
        "fin_height": "50 mm",
        "fin_thickness": "1 mm",
        "fins": 13,
        "conductivity": "200 W/(m*K)",
        "heat": "1 W",
        "air_temperature": "25 degC",
    }
    base = _run("H-9102", **sink, air_flow="40 m**3/h")["reynolds"] / 40.0
    for edge in (2300.0, 4000.0):
        below, above = (_run("H-9102", **sink, air_flow=f"{edge / base * x} m**3/h") for x in (0.9999, 1.0001))
        for name in ("resistance", "pressure_loss", "coefficient"):
            assert above[name] == pytest.approx(below[name], rel=2e-3), (edge, name)


def test_vapor_cooled_support_meets_the_closed_solution_for_a_constant_conductivity():
    """Between 280 K and 281 K the conductivity of steel is nearly constant."""
    got = _run(
        "H-9009",
        material="stainless_304",
        section_area="300 mm**2",
        length="500 mm",
        cold_temperature="280 K",
        warm_temperature="281 K",
        vapor_specific_heat="5000 J/(kg*K)",
        latent_heat="1 kJ/kg",
    )
    assert got["ratio"] == pytest.approx(math.log(6.0) / 5.0, rel=1e-3)


def test_closed_cabinet_and_cooling_power_agree():
    """At the temperature the cabinet reaches by itself no cooling unit is needed."""
    cabinet = {
        "height": "1.2 m",
        "width": "0.8 m",
        "depth": "0.4 m",
        "heat": "200 W",
        "ambient_temperature": "25 degC",
        "emissivity": 0.9,
        "sun_heat": "150 W",
    }
    inside = _run("H-9107", **cabinet)["inside"]
    assert _run("H-9107", **cabinet, permitted_temperature=f"{inside} degC")["wall_flow"] == pytest.approx(
        200, rel=1e-4
    )
