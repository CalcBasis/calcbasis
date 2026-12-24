import math

import calcbasis_mechanical  # noqa: F401
import pytest
from calcbasis import api


def _run(calc, **inputs):
    result = api.run_calculation(f"mechanical/{calc}", inputs)
    assert result["status"] == "ok", result
    return {k: v["value"] for k, v in {**result["results"], **result["intermediates"]}.items()}


@pytest.mark.parametrize("system", ("nq", "china_ns", "us_ns", "japan_ns", "type_number"))
def test_specific_speed_survives_a_round_trip(system):
    there = _run("Q-1005", specific_speed=40.0, system="nq")
    back = _run("Q-1005", specific_speed=there[system], system=system)
    assert back["nq"] == pytest.approx(40.0, rel=1e-9)


def test_speed_and_flow_are_inverse_on_a_system_curve():
    pump = {
        "static_head": "20 m",
        "shutoff_head": "50 m",
        "full_flow": "200 m**3/h",
        "full_head": "40 m",
        "full_speed": "1450 rpm",
    }
    for flow in (5.0, 30.0, 120.0, 200.0, 230.0):
        speed = _run("Q-2003", flow=f"{flow} m**3/h", **pump)["speed_needed"]
        assert _run("Q-2003", speed=f"{speed:.15g} rpm", **pump)["flow_delivered"] == pytest.approx(flow, abs=1e-3)


@pytest.mark.parametrize("ratio", (1.05, 2.0, 6.0))
def test_two_efficiencies_agree_between_calculations(ratio):
    work = _run(
        "Q-7001",
        suction_pressure="100 kPa",
        discharge_pressure=f"{100 * ratio} kPa",
        suction_temperature="20 degC",
        molar_mass="28.96 g/mol",
        heat_capacity_ratio=1.4,
        polytropic_efficiency=0.78,
    )
    both = _run(
        "Q-7002",
        pressure_ratio=ratio,
        heat_capacity_ratio=1.4,
        suction_temperature="20 degC",
        discharge_temperature=f"{work['discharge_temperature']:.15g} degC",
    )
    assert both["polytropic_result"] == pytest.approx(0.78, rel=1e-6)
    assert both["isentropic_result"] == pytest.approx(work["isentropic_result"], rel=1e-6)
    assert work["isothermal_work"] < work["isentropic_work"] < work["polytropic_work"] < work["work"]


def test_stages_add_up_to_the_pressure_ratio():
    given = {
        "suction_pressure": "100 kPa",
        "discharge_pressure": "4000 kPa",
        "suction_temperature": "15 degC",
        "intercooled_temperature": "40 degC",
        "molar_mass": "28.96 g/mol",
        "heat_capacity_ratio": 1.4,
        "polytropic_efficiency": 0.8,
        "cooler_loss": 0.03,
    }
    for n in (2, 3, 5):
        r = _run("Q-7009", stages=n, **given)
        total = r["first_stage_ratio"] * r["later_stage_ratio"] ** (n - 1) * 0.97 ** (n - 1)
        assert total == pytest.approx(40.0, rel=1e-9)
    # The stages found for a temperature limit are the fewest that hold it.
    found = _run("Q-7009", temperature_limit="160 degC", **given)
    assert found["discharge_temperature"] <= 160.0
    fewer = _run("Q-7009", stages=found["stage_count"] - 1, **given)
    assert fewer["discharge_temperature"] > 160.0


@pytest.mark.parametrize("basis", ("normal", "standard_15c", "standard_20c", "standard_60f"))
def test_gas_flow_round_trip(basis):
    state = {"suction_pressure": "95 kPa", "suction_temperature": "30 degC", "relative_humidity": 0.7}
    out = {"normal": "normal_flow", "standard_15c": "standard_flow_15c"}
    out |= {"standard_20c": "standard_flow_20c", "standard_60f": "standard_flow_60f"}
    there = _run("Q-7008", flow="500 m**3/h", basis="actual", **state)
    back = _run("Q-7008", flow=f"{there[out[basis]]:.15g} m**3/h", basis=basis, **state)
    assert back["actual_flow"] == pytest.approx(500.0, rel=1e-9)


def test_inflow_of_half_the_pump_flow_gives_the_most_starts():
    def starts(inflow):
        return _run("Q-5001", pump_flow="100 m**3/h", active_volume="3 m**3", inflow=f"{inflow} m**3/h")[
            "starts_at_inflow"
        ]

    assert max(range(10, 100, 10), key=starts) == 50


def test_ripple_of_plunger_pumps_matches_the_summed_flow():
    for cylinders in (1, 2, 3, 4, 5, 6, 7):
        flows = [
            sum(max(0.0, math.sin(2.0 * math.pi * (i / 5040 + j / cylinders))) for j in range(cylinders))
            for i in range(5040)
        ]
        mean = sum(flows) / len(flows)
        r = _run("Q-4001", bore="50 mm", stroke="80 mm", cylinders=cylinders, speed="300 rpm")
        assert r["peak_ratio"] == pytest.approx(max(flows) / mean, rel=1e-5)
        assert r["flow_ripple"] == pytest.approx((max(flows) - min(flows)) / mean, rel=1e-5)


@pytest.mark.parametrize("static", (0.0, 10.0, 25.0))
@pytest.mark.parametrize("share", (0.4, 0.6, 0.8, 0.95))
def test_speed_control_never_takes_more_than_throttling(static, share):
    r = _run(
        "Q-1105",
        static_head=f"{static} m",
        shutoff_head="50 m",
        full_flow="200 m**3/h",
        full_head="40 m",
        full_efficiency=0.8,
        flow=f"{200 * share} m**3/h",
        density="1000 kg/m**3",
    )
    assert r["speed_power"] < r["throttle_power"]
    assert r["bypass_pump_flow"] > 200.0


def test_cylinder_size_and_capacity_are_inverse():
    gas = {"suction_pressure": "120 kPa", "discharge_pressure": "420 kPa", "suction_temperature": "35 degC"}
    machine = {"stroke": "200 mm", "speed": "600 rpm", "rod_diameter": "50 mm", "acting": "double", "cylinders": 2}
    loss = {"clearance": 0.12, "expansion_exponent": 1.3, "other_losses": 0.04}
    bore = _run("Q-8003", normal_flow="900 m**3/h", **gas, **machine, **loss)["bore"]
    back = _run("Q-8002", bore=f"{bore:.15g} mm", heat_capacity_ratio=1.4, **gas, **machine, **loss)
    assert back["normal_flow"] == pytest.approx(900.0, rel=1e-9)


def test_volume_ratio_of_one_is_a_lobe_blower():
    r = _run("Q-8103", suction_pressure="100 kPa", discharge_pressure="160 kPa", volume_ratio=1, exponent=1.4)
    assert r["work_factor"] == pytest.approx(0.6, rel=1e-12)
    best = _run(
        "Q-8103",
        suction_pressure="100 kPa",
        discharge_pressure="160 kPa",
        volume_ratio=r["matching_ratio"],
        exponent=1.4,
    )
    assert best["adiabatic_share"] == pytest.approx(1.0, rel=1e-9)


def test_expander_gives_back_the_work_of_the_compressor():
    gas = {"molar_mass": "28.9647 g/mol", "heat_capacity_ratio": 1.4, "isentropic_efficiency": 1.0}
    up = _run("Q-7001", suction_pressure="100 kPa", discharge_pressure="500 kPa", suction_temperature="20 degC", **gas)
    down = _run(
        "Q-9001",
        mass_flow="1000 kg/hour",
        inlet_pressure="500 kPa",
        outlet_pressure="100 kPa",
        inlet_temperature=f"{up['discharge_temperature']:.15g} degC",
        **gas,
    )
    assert down["work"] == pytest.approx(up["work"], rel=1e-9)
    assert down["outlet_temperature"] == pytest.approx(20.0, abs=1e-6)


def test_duct_of_a_square_section_is_wider_than_none():
    flow = {"flow": "3000 m**3/h", "friction_rate": "0.8 Pa/m", "roughness": "0.15 mm"}
    round_duct = _run("Q-6105", **flow)
    width = _run("Q-6105", height=f"{round_duct['diameter']:.12g} mm", **flow)["width"]
    # A square of the same hydraulic diameter has more area, so less width is enough.
    assert width < round_duct["diameter"]
