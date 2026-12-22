"""mechanical/F-2018 — case drain flow and case pressure of a pump or motor."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._common import DISPLACEMENT_HINT, MECHANICS, pressure, speed
from ._heat import HEAT_CAPACITY
from ._lines import ESPOSITO_FRICTION, IOWA_BLASIUS, line_loss
from ._oil import positive

DANFOSS_CASE = Source(
    title="Axial piston pumps, technical information BC152886484177",
    publisher="Danfoss Power Solutions",
    license_status="method_cited",
    section="Operating parameters; case drain",
    url="https://assets.danfoss.com/documents/latest/203160/BC152886484177en-000307.pdf",
    note="Read for the case pressure: 3 bar rated, which must not be exceeded in normal service, and 5 bar at most.",
)

CALC_ID = "mechanical/F-2018"


def _formula(v, ctx):
    ideal = v["displacement"] * v["speed"] / 1000.0
    share = v["volumetric_efficiency"]
    # a pump loses part of its ideal flow, a motor takes in more than its ideal flow
    leak = ideal * (1.0 - share) if v["machine"] == "pump" else ideal * (1.0 / share - 1.0)
    drain = leak * v["case_share"] + v["flushing_flow"]
    heat = v["pressure_difference"] * leak * v["case_share"] / 600.0
    out = {
        "leakage_flow": leak,
        "case_drain_flow": drain,
        "leakage_heat": heat,
        "leakage_temperature_rise": 1e5 * v["pressure_difference"] / (v["density"] * v["specific_heat"]),
    }
    if v["bore"] is not None and v["length"] is not None and v["kinematic_viscosity"] is not None and drain > 0.0:
        line = line_loss({**v, "flow": drain}, ctx)
        case = v["tank_back_pressure"] + line["friction"] + line["fittings"]
        out["drain_line_loss"] = line["friction"] + line["fittings"]
        out["case_pressure"] = case
        out["use_of_limit"] = case / v["case_pressure_limit"]
        if case > v["case_pressure_limit"] * (1.0 + 1e-9):
            ctx.warn(
                "case_pressure_too_high", "The case pressure is above the limit: take a wider or shorter drain line."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Case drain flow and case pressure of a pump or motor",
        version="1.0.0",
        summary=(
            "Oil that leaks into the case of a piston pump or motor, the heat it brings along, and the pressure "
            "in the case from the resistance of the drain line, against the limit of the shaft seal."
        ),
        keywords=(
            "case drain flow",
            "case pressure hydraulic motor",
            "drain line size pump",
            "leakage oil line",
            "shaft seal case pressure limit",
            "泄油流量",
            "壳体压力",
            "泄油管 管径",
            "泵 壳体泄油",
            "马达 泄油背压",
        ),
        inputs=(
            Param("machine", "Pump or motor.", kind="choice", choices=("pump", "motor")),
            Param(
                "displacement",
                f"Geometric displacement per revolution. {DISPLACEMENT_HINT}",
                unit="cm**3/rev",
                symbol="V_g",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            speed("machine"),
            pressure("pressure_difference", "Pressure difference over the pump or motor.", "Δp"),
            Param(
                "volumetric_efficiency",
                "Volumetric efficiency at this point; an old machine has less. Between 0 and 1, or "
                "in percent with the unit %.",
                symbol="η_v",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "case_share",
                "Share of the leakage that goes into the case and not to the low pressure side.",
                symbol="x",
                required=False,
                default=1.0,
                default_reason="all leakage goes into the case, the unfavourable side",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "flushing_flow",
                "Oil led through the case on purpose, to cool it.",
                unit="L/min",
                symbol="Q_f",
                required=False,
                default=0.0,
                default_reason="case is not flushed",
                hard_min=0.0,
            ),
            positive("bore", "Inside diameter of the drain line.", "mm", "d", required=False),
            Param("length", "Length of the drain line.", unit="m", symbol="L", required=False, hard_min=0.0),
            Param(
                "kinematic_viscosity",
                "Kinematic viscosity of the oil in the drain line, for a cold start too.",
                unit="mm**2/s",
                symbol="ν",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fittings_k",
                "Sum of the loss coefficients of the fittings.",
                symbol="ΣK",
                required=False,
                default=0.0,
                default_reason="straight line without fittings",
                hard_min=0.0,
            ),
            Param(
                "tank_back_pressure",
                "Pressure at the end of the line: filter, height of the tank.",
                unit="bar",
                symbol="p_T",
                required=False,
                default=0.0,
                default_reason="open tank at the same height",
                hard_min=0.0,
            ),
            positive(
                "case_pressure_limit",
                "Largest case pressure the maker allows.",
                "bar",
                "p_max",
                required=False,
                default=3.0,
                default_reason="rated case pressure of a Danfoss axial piston pump",
            ),
            positive(
                "density",
                "Density of the oil.",
                "kg/m**3",
                "ρ",
                required=False,
                default=870.0,
                default_reason="mineral oil",
            ),
            HEAT_CAPACITY,
        ),
        outputs=(
            Output("leakage_flow", "Leakage of the machine.", "L/min", "Q_L"),
            Output("case_drain_flow", "Flow through the drain line.", "L/min", "Q_D"),
            Output("leakage_heat", "Heat the leakage brings into the case.", "kW", "P_L"),
            Output(
                "leakage_temperature_rise",
                "Rise of the oil temperature on its way through the gaps.",
                "delta_degC",
                "ΔT",
            ),
            Output("drain_line_loss", "Pressure drop of the drain line.", "bar", "Δp_D"),
            Output("case_pressure", "Pressure in the case.", "bar", "p_C"),
            Output("use_of_limit", "Case pressure over the allowed one.", "1", "x_C"),
        ),
        formulas=(
            "pump: Q_L = V_g·n·(1 − η_v)",
            "motor: Q_L = V_g·n·(1/η_v − 1)",
            "Q_D = x·Q_L + Q_f",
            "P_L = Δp·x·Q_L, ΔT = Δp/(ρ·c)",
            "Δp_D = (λ·L/d + ΣK)·ρ·v²/2, v = 4·Q_D/(π·d²)",
            "λ = 64/Re up to Re = 2300, 0.316/Re^0.25 above",
            "p_C = p_T + Δp_D, x_C = p_C/p_max",
        ),
        assumptions=(
            (
                "All heat of the leakage goes into the oil. The leakage follows from the volumetric efficiency, "
                "which also takes in the compression of the oil."
            ),
        ),
        limitations=(
            ("When a motor stops or a pump is switched to neutral, short peaks of the case pressure come on top."),
            (
                "Lead the line from the highest port of the case back to the tank below the oil level, so that "
                "the case stays full."
            ),
            ("Gear and vane pumps mostly lead their leakage back to the inlet and have no drain line."),
        ),
        sources=(
            MECHANICS,
            ESPOSITO_FRICTION,
            IOWA_BLASIUS,
            DANFOSS_CASE,
        ),
        related=(
            "mechanical/F-2002",
            "mechanical/F-2202",
            "mechanical/F-5003",
            "mechanical/F-7101",
        ),
        formula=_formula,
    )
)
