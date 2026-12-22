import calcbasis_mechanical  # noqa: F401
import pytest
from calcbasis import api

CYL = {"bore_diameter": "100 mm", "rod_diameter": "70 mm"}


def _values(result):
    assert result["status"] == "ok", result
    return {k: v["value"] for k, v in {**result["results"], **result["intermediates"]}.items()}


def _run(calc, **inputs):
    return _values(api.run_calculation(f"mechanical/{calc}", inputs))


@pytest.mark.parametrize("text", ["28 cm3/rev", "28 cc/rev", "28 mL/rev", "1.70866 in3/rev", "28 cm3"])
def test_displacement_spellings_give_the_same_flow(text):
    got = _run("F-2001", displacement=text, speed="1450 rpm", volumetric_efficiency=1)
    assert got["actual_flow"] == pytest.approx(40.6, rel=1e-5)


@pytest.mark.parametrize("text", ["1450 rpm", "1450 1/min", "1450 r/min", "1450 min-1"])
def test_shaft_speed_spellings_give_the_same_flow(text):
    got = _run("F-2001", displacement="28 cc/rev", speed=text, volumetric_efficiency=1)
    assert got["actual_flow"] == pytest.approx(40.6)


def test_pump_efficiencies_come_back_from_the_torque_and_flow():
    pump = {"displacement": "45 cm3/rev", "speed": "1500 rpm", "pressure_difference": "210 bar"}
    drive = _run("F-2003", volumetric_efficiency=0.93, hydromechanical_efficiency=0.91, **pump)
    test = _run("F-2002", actual_flow=f"{drive['flow']} L/min", input_torque=f"{drive['drive_torque']} N*m", **pump)
    assert test["volumetric_efficiency"] == pytest.approx(0.93)
    assert test["hydromechanical_efficiency"] == pytest.approx(0.91)
    assert test["input_power"] == pytest.approx(drive["input_power"])


def test_pump_and_motor_of_the_same_size_balance():
    size = {"displacement": "80 cm3/rev", "pressure_difference": "200 bar", "speed": "1200 rpm"}
    pump = _run("F-2003", volumetric_efficiency=1, hydromechanical_efficiency=1, **size)
    motor = _run("F-2202", hydromechanical_efficiency=1, **size)
    assert motor["output_torque"] == pytest.approx(pump["drive_torque"])
    assert motor["output_power"] == pytest.approx(pump["input_power"])
    speed = _run("F-2201", flow=f"{pump['flow']} L/min", displacement="80 cm3/rev", volumetric_efficiency=1)
    assert speed["speed"] == pytest.approx(1200.0)


@pytest.mark.parametrize("back", ["0 bar", "15 bar"])
def test_cylinder_force_and_pressure_are_inverse(back):
    force = _run("F-3002", working_pressure="180 bar", back_pressure=back, cylinder_efficiency=0.93, **CYL)
    for side in ("push", "pull"):
        need = _run("F-3002", load=f"{force[side + '_force']} kN", back_pressure=back, cylinder_efficiency=0.93, **CYL)
        assert need[f"{side}_pressure"] == pytest.approx(180.0)


def test_cylinder_power_equals_hydraulic_power():
    speed = _run("F-3003", flow="75 L/min", **CYL)
    force = _run("F-3002", working_pressure="180 bar", **CYL)
    power = _run("F-1003", pressure_difference="180 bar", flow="75 L/min")["power"]
    assert force["push_force"] * speed["extend_speed"] == pytest.approx(power)
    assert force["pull_force"] * speed["retract_speed"] == pytest.approx(power)
    regen = _run("F-3005", flow="75 L/min", working_pressure="180 bar", **CYL)
    assert regen["regenerative_force"] * regen["regenerative_speed"] == pytest.approx(power)


def test_regenerative_loop_balances_and_matches_the_return_flow():
    regen = _run("F-3005", flow="60 L/min", working_pressure="100 bar", **CYL)
    assert regen["cap_end_flow"] - regen["rod_end_flow"] == pytest.approx(60.0)
    back = _run("F-3004", flow=f"{regen['cap_end_flow']} L/min", **CYL)
    assert back["return_flow_extending"] == pytest.approx(regen["rod_end_flow"])


def test_single_acting_cylinder_uses_less_air_and_count_multiplies():
    air = {
        "bore_diameter": "50 mm",
        "rod_diameter": "20 mm",
        "stroke": "100 mm",
        "supply_pressure": "6 bar",
        "cycles_per_minute": "20 1/min",
        "tube_length": "2 m",
        "tube_inside_diameter": "6 mm",
    }
    double, single = _run("F-9103", **air), _run("F-9103", action="single_acting", **air)
    assert single["air_consumption"] < double["air_consumption"]
    assert single["tube_air_per_cycle"] == pytest.approx(double["tube_air_per_cycle"] / 2.0)
    assert _run("F-9103", cylinder_count=4, **air)["air_consumption"] == pytest.approx(4 * double["air_consumption"])
