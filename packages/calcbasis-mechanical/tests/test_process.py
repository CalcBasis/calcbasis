import math

import calcbasis_mechanical  # noqa: F401
import pytest
from calcbasis import api


def _run(calc, **inputs):
    result = api.run_calculation(f"mechanical/{calc}", inputs)
    assert result["status"] == "ok", result
    return {k: v["value"] for k, v in {**result["results"], **result["intermediates"]}.items()}


GAS = {"liquid_density": "800 kg/m**3", "gas_density": "20 kg/m**3"}


def test_droplet_and_velocity_are_inverse():
    fall = _run(
        "S-1001",
        particle_diameter="250 um",
        particle_density="800 kg/m**3",
        fluid_density="20 kg/m**3",
        fluid_viscosity="0.012 mPa*s",
    )
    back = _run("S-1005", gas_velocity=f"{fall['terminal_velocity']} m/s", gas_viscosity="0.012 mPa*s", **GAS)
    assert back["droplet_diameter"] == pytest.approx(250.0, rel=1e-9)
    assert back["reynolds"] == pytest.approx(fall["reynolds"], rel=1e-9)


def test_drag_joins_stokes_and_newton():
    def velocity(d, mu):
        return _run(
            "S-1001",
            particle_diameter=f"{d} um",
            particle_density="7800 kg/m**3",
            fluid_density="1000 kg/m**3",
            fluid_viscosity=f"{mu} mPa*s",
        )

    assert velocity(10, 1000)["stokes_ratio"] == pytest.approx(1.0, abs=1e-3)
    # a steel ball of 20 mm in water: the drag coefficient is nearly constant at 0.4 to 0.5
    assert 0.38 < velocity(20000, 1)["drag_coefficient"] < 0.5


def test_separator_diameter_uses_the_souders_brown_velocity():
    k = _run("S-1003", absolute_pressure="20 bar", **GAS)
    vessel = _run("S-2001", gas_flow="5000 m**3/h", k_factor=f"{k['k_value']} m/s", **GAS)
    assert vessel["allowable_velocity"] == pytest.approx(k["allowable_velocity"], rel=1e-9)
    area = math.pi / 4 * (vessel["minimum_diameter"] / 1000) ** 2
    assert area * k["allowable_velocity"] * 3600 == pytest.approx(5000.0, rel=1e-9)


@pytest.mark.parametrize("psi", (15.0, 40.0))
def test_york_curve_has_only_small_steps(psi):
    below = _run("S-1003", absolute_pressure=f"{psi * 0.9999} psi", **GAS)["k_value"]
    above = _run("S-1003", absolute_pressure=f"{psi * 1.0001} psi", **GAS)["k_value"]
    assert above == pytest.approx(below, rel=0.02)


def test_smallest_droplet_just_settles_in_the_horizontal_vessel():
    vessel = {
        "gas_flow": "20000 m**3/h",
        "gas_viscosity": "0.012 mPa*s",
        "vessel_diameter": "2500 mm",
        "liquid_level": "800 mm",
        "settling_length": "6000 mm",
        **GAS,
    }
    first = _run("S-2101", droplet_diameter="500 um", **vessel)
    again = _run("S-2101", droplet_diameter=f"{first['smallest_droplet']} um", **vessel)
    assert again["time_ratio"] == pytest.approx(1.0, rel=1e-6)
    assert again["length_needed"] == pytest.approx(6000.0, rel=1e-6)


def test_level_and_residence_time_are_inverse():
    vessel = {
        "vessel_diameter": "1500 mm",
        "vessel_length": "4500 mm",
        "liquid_flow": "40 m**3/h",
        "gas_flow": "3000 m**3/h",
    }
    first = _run("S-2102", liquid_level="600 mm", **vessel)
    back = _run("S-2102", residence_time=f"{first['liquid_residence_time']} min", **vessel)
    assert back["level"] == pytest.approx(600.0, rel=1e-9)


def test_decanter_with_its_own_diameter_gives_the_same_length():
    flows = {
        "continuous_flow": "25 m**3/h",
        "dispersed_flow": "5 m**3/h",
        "continuous_density": "1000 kg/m**3",
        "dispersed_density": "900 kg/m**3",
        "continuous_viscosity": "1 mPa*s",
    }
    free = _run("S-3002", **flows)
    fixed = _run("S-3002", vessel_diameter=f"{free['diameter']} mm", **flows)
    assert fixed["length"] == pytest.approx(free["length"], rel=1e-9)
    volume = math.pi / 4 * (free["diameter"] / 1000) ** 2 * free["length"] / 1000
    held = free["continuous_residence_time"] * 25 / 60 + free["dispersed_residence_time"] * 5 / 60
    assert held == pytest.approx(volume, rel=1e-9)


def test_scale_up_agrees_with_the_power_of_both_tanks():
    def power(diameter, speed):
        return _run(
            "S-5001",
            power_number=1.27,
            impeller_diameter=f"{diameter} mm",
            speed=f"{speed} rpm",
            density="1000 kg/m**3",
            viscosity="1 mPa*s",
        )["power"]

    scaled = _run(
        "S-5011",
        impeller_diameter_1="300 mm",
        impeller_diameter_2="1200 mm",
        speed_1="300 rpm",
        power_1=f"{power(300, 300)} kW",
    )
    assert scaled["specific_power_ratio"] == pytest.approx(1.0, rel=1e-12)
    assert scaled["power_2"] == pytest.approx(power(1200, scaled["speed_2"]), rel=1e-9)


def test_solids_scale_up_follows_zwietering():
    def suspended(diameter):
        return _run(
            "S-5006",
            suspension_constant=6,
            impeller_diameter=f"{diameter} mm",
            particle_diameter="200 um",
            solid_density="2650 kg/m**3",
            liquid_density="1000 kg/m**3",
            viscosity="1 mPa*s",
            solids_ratio=0.1,
        )["just_suspended_speed"]

    scaled = _run(
        "S-5011",
        impeller_diameter_1="300 mm",
        impeller_diameter_2="1200 mm",
        speed_1=f"{suspended(300)} rpm",
        criterion="solids_suspension",
    )
    assert scaled["speed_2"] == pytest.approx(suspended(1200), rel=1e-9)


def test_bed_floats_when_its_pressure_loss_carries_it():
    """Ergun and Wen-Yu are different correlations, but they must agree to about a third for round grains."""
    grain = {"particle_diameter": "0.5 mm", "particle_density": "2650 kg/m**3"}
    speed = _run("S-6302", fluid_density="998 kg/m**3", fluid_viscosity="1 mPa*s", **grain)["minimum_velocity"]
    bed = _run(
        "S-6301",
        superficial_velocity=f"{speed} m/s",
        bed_length="1 m",
        void_fraction=0.42,
        density="998 kg/m**3",
        viscosity="1 mPa*s",
        **grain,
    )
    assert bed["lift_ratio"] == pytest.approx(1.0, rel=0.35)


def test_surge_volume_does_not_depend_on_the_starting_period():
    rows = [(30, 60, 24), (45, 0, 24), (20, 30, 10), (20, 4, 24)]

    def volume(order):
        table = [{"duration": f"{t} min", "inflow": f"{i} m**3/h", "outflow": f"{o} m**3/h"} for t, i, o in order]
        return _run("S-7001", schedule=table)

    first = volume(rows)
    assert first["net_change"] == pytest.approx(0.0, abs=1e-9)
    for shift in range(1, 4):
        assert volume(rows[shift:] + rows[:shift])["working_volume"] == pytest.approx(first["working_volume"])


def test_air_cushion_tank_is_larger_than_a_diaphragm_tank():
    system = {
        "system_volume": "500 L",
        "fill_pressure": "1.5 bar",
        "maximum_pressure": "2.7 bar",
        "cold_temperature": "10 degC",
        "hot_temperature": "80 degC",
    }
    diaphragm = _run("S-7002", **system)
    cushion = _run("S-7002", tank_type="air_cushion", **system)
    assert cushion["expansion_volume"] == pytest.approx(diaphragm["expansion_volume"])
    # p·V of the gas: the plain tank has already lost the share p_a/p_1 of its air space when cold
    ratio = (1.5 + 1.01325) / 1.01325
    assert cushion["tank_volume"] / diaphragm["tank_volume"] == pytest.approx(ratio, rel=1e-9)


def test_transfer_units_and_ideal_stages_agree():
    duty = {
        "gas_flow": "100 kmol/h",
        "liquid_flow": "180 kmol/h",
        "equilibrium_slope": 1.2,
        "inlet": 0.02,
        "outlet": 0.0008,
        "other_inlet": 0.0001,
    }
    stages = _run("S-4108", **duty)["ideal_stages"]
    assert _run("S-4107", own_film_height="0.6 m", **duty)["ideal_stages"] == pytest.approx(stages, rel=1e-9)


def test_shortcut_and_stepped_column_have_the_same_minimum():
    stepped = _run("S-4012", relative_volatility=2.5, feed=0.5, distillate=0.95, bottoms=0.05, reflux_factor=1.4)
    shortcut = _run(
        "S-4011",
        components=[{"volatility": 2.5, "feed_share": 0.5}, {"volatility": 1, "feed_share": 0.5}],
        light_key=1,
        heavy_key=2,
        light_recovery=0.95,
        heavy_recovery=0.95,
        reflux_factor=1.4,
    )
    for name in ("minimum_reflux", "minimum_stages", "distillate_share"):
        assert shortcut[name] == pytest.approx(stepped[name], rel=1e-6)
    # Gilliland's correlation is only a fit: it comes within two stages of the exact count
    assert abs(shortcut["ideal_stages"] - stepped["stages_exact"]) < 2


def test_filter_volume_and_time_are_inverse():
    cake = {
        "filter_area": "12 m**2",
        "pressure_drop": "3 bar",
        "viscosity": "1.1 mPa*s",
        "solids_per_filtrate": "60 kg/m**3",
        "cake_resistance": "5e10 m/kg",
        "medium_resistance": "4e10 1/m",
    }
    minutes = _run("S-6201", filtrate_volume="6 m**3", **cake)["time"]
    assert _run("S-6201", filtration_time=f"{minutes} min", **cake)["volume"] == pytest.approx(6, rel=1e-9)


def test_standard_cyclone_matches_the_cut_size_calculation():
    gas = {"gas_flow": "9000 m**3/h", "body_diameter": "1 m", "particle_density": "1500 kg/m**3"}
    air = {"gas_density": "1.2 kg/m**3", "gas_viscosity": "0.018 mPa*s"}
    cut = _run("S-6001", **gas, **air)["cut_diameter"]
    assert _run("S-6003", **gas)["cut_diameter"] == pytest.approx(cut, rel=1e-9)


def test_filtration_test_feeds_the_filter_calculation():
    cake = {
        "filter_area": "0.05 m**2",
        "pressure_drop": "2 bar",
        "viscosity": "1 mPa*s",
        "solids_per_filtrate": "40 kg/m**3",
    }
    known = {"cake_resistance": "2e11 m/kg", "medium_resistance": "3e10 1/m"}
    readings = [
        {
            "time": f"{_run('S-6201', filtrate_volume=f'{volume} L', **cake, **known)['time']} min",
            "filtrate": f"{volume} L",
        }
        for volume in (0.5, 1, 2, 4)
    ]
    found = _run("S-6202", readings=readings, **cake)
    assert found["cake_resistance"] == pytest.approx(2e11, rel=1e-6)
    assert found["medium_resistance"] == pytest.approx(3e10, rel=1e-6)


def test_flash_tank_matches_the_flash_steam_calculation():
    tank = _run("S-2304", water_flow="1000 kg/h", inlet_pressure="800 kPa", tank_pressure="120 kPa")
    flash = _run("P-415", condensate_flow="1000 kg/h", upstream_pressure="800 kPa", flash_pressure="120 kPa")
    assert tank["steam_flow"] == pytest.approx(flash["flash_steam_flow"], rel=1e-9)
    assert tank["steam_volume_flow"] == pytest.approx(flash["flash_steam_volume_flow"], rel=1e-9)
