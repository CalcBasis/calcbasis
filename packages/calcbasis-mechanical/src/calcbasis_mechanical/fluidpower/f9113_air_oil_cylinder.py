"""mechanical/F-9113 — air cylinder with an oil brake cylinder."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Check, Output, Param, Source, register

from ._air import gauge
from ._oil import SHARP_EDGE_CD, UFL_ORIFICE, positive
from ._pneumatic import AIR_BORE

CALC_ID = "mechanical/F-9113"

OIL_BRAKE = Source(
    title="CalcBasis derivation: air piston and oil piston on one rod",
    license_status="own_derivation",
    note="The part of the air force that the load does not need presses the oil through the throttle; the flow through the "
    "throttle sets the speed.",
)


def _formula(v, ctx):
    piston = math.pi / 4.0 * (v["bore_diameter"] ** 2 - v["air_rod_diameter"] ** 2)  # mm²
    back = math.pi / 4.0 * (v["bore_diameter"] ** 2 - v["back_rod_diameter"] ** 2)
    oil = math.pi / 4.0 * (v["oil_bore"] ** 2 - v["oil_rod"] ** 2)
    air_force = (v["supply_pressure"] * piston - v["exhaust_pressure"] * back) / 10.0  # N
    friction = v["friction_share"] * v["supply_pressure"] * piston / 10.0
    left = air_force - friction - v["load_force"]
    if left <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the air force does not move the load. No result is returned.",
            hint="Enter a larger bore, more pressure or a smaller load.",
        )
    factor = v["discharge_coefficient"] * math.sqrt(2e5 / v["density"])  # m/s per √bar

    def speed(force: float, area: float) -> float:
        return 1000.0 * factor * math.sqrt(10.0 * force / oil) * area / oil  # mm/s

    pressure = 10.0 * left / oil
    out = {"air_force": air_force, "braking_force": left, "oil_pressure": pressure}
    area = None if v["throttle_diameter"] is None else math.pi / 4.0 * v["throttle_diameter"] ** 2
    if v["speed"] is not None:
        needed = v["speed"] / 1000.0 / (factor * math.sqrt(pressure)) * oil
        out["needed_throttle_area"] = needed
        out["needed_throttle_diameter"] = math.sqrt(4.0 * needed / math.pi)
        area = needed if area is None else area
    if area is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give throttle_diameter or speed.",
            hint="The first returns the speed, the second the throttle for a wanted speed.",
        )
    now = speed(left, area)
    free = speed(left + v["load_force"], area)
    out["speed_reached"] = now
    out["speed_without_load"] = free
    out["speed_change"] = free / now - 1.0
    out["oil_flow"] = now * oil * 6e-5
    out["pressure_without_load"] = 10.0 * (left + v["load_force"]) / oil
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Air cylinder with oil brake: even speed and throttle",
        version="1.0.0",
        summary=(
            "Speed of a pneumatic cylinder that is braked by an oil cylinder on the same rod, with the oil "
            "pressure, the throttle for a wanted speed and the change of speed when the load goes away."
        ),
        keywords=(
            "air-oil cylinder",
            "hydro-pneumatic feed unit",
            "oil brake cylinder",
            "pneumatic cylinder with hydraulic check",
            "hydraulic speed control of an air cylinder",
            "气液阻尼缸",
            "气液联动缸",
            "气液缸 速度",
            "油阻尼 气缸 匀速",
            "气液进给",
        ),
        inputs=(
            AIR_BORE,
            Param(
                "air_rod_diameter",
                "Rod on the side of the driving air; 0 when the air pushes on the full piston.",
                unit="mm",
                symbol="d_1",
                required=False,
                default=0.0,
                default_reason="air on the full piston",
                hard_min=0.0,
            ),
            Param(
                "back_rod_diameter",
                "Rod on the exhaust side.",
                unit="mm",
                symbol="d_2",
                required=False,
                default=0.0,
                default_reason="rod left out",
                hard_min=0.0,
            ),
            gauge("supply_pressure", "Pressure of the driving air.", "p"),
            gauge(
                "exhaust_pressure",
                "Pressure on the exhaust side.",
                "p_b",
                required=False,
                default=0.0,
                default_reason="free exhaust",
            ),
            Param("load_force", "Load against the motion.", unit="N", symbol="F", hard_min=0.0),
            Param(
                "friction_share",
                "Friction of all seals as a share of pressure times piston area.",
                symbol="x_R",
                required=False,
                default=0.1,
                default_reason="assumed",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive("oil_bore", "Bore of the oil cylinder.", "mm", "D_O"),
            Param("oil_rod", "Rod in the oil cylinder.", unit="mm", symbol="d_O", hard_min=0.0),
            positive(
                "throttle_diameter", "Diameter of the open throttle, as a round hole.", "mm", "d_D", required=False
            ),
            positive("speed", "Wanted speed.", "mm/s", "v", required=False),
            Param(
                "discharge_coefficient",
                "Discharge coefficient of the opening.",
                symbol="C_d",
                required=False,
                default=SHARP_EDGE_CD,
                default_reason="sharp edge in turbulent flow",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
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
        ),
        checks=(
            Check(
                "rods_fit",
                "hard",
                "Each rod must be smaller than its bore.",
                lambda v: (
                    max(v["air_rod_diameter"], v["back_rod_diameter"]) < v["bore_diameter"]
                    and v["oil_rod"] < v["oil_bore"]
                ),
                hint="Check that bore and rod were not swapped.",
            ),
        ),
        outputs=(
            Output("air_force", "Force of the air on the piston, less that of the exhaust side.", "N", "F_L"),
            Output("braking_force", "Force left for the oil brake.", "N", "F_O"),
            Output("oil_pressure", "Pressure of the oil in front of the throttle.", "bar", "p_O"),
            Output("speed_reached", "Speed with the load.", "mm/s", "v_1"),
            Output("speed_without_load", "Speed without the load.", "mm/s", "v_0"),
            Output("speed_change", "Rise of the speed when the load goes away.", "1", "x_v"),
            Output("oil_flow", "Flow through the throttle.", "L/min", "Q_O"),
            Output("pressure_without_load", "Oil pressure without the load.", "bar", "p_O0"),
            Output("needed_throttle_area", "Throttle area for the wanted speed.", "mm**2", "A_w"),
            Output("needed_throttle_diameter", "Diameter of a round hole with that area.", "mm", "d_w"),
        ),
        formulas=(
            "A = π·(D² − d_1²)/4, A_b = π·(D² − d_2²)/4, A_O = π·(D_O² − d_O²)/4",
            "F_L = p·A − p_b·A_b",
            "F_O = F_L − x_R·p·A − F, p_O = F_O/A_O",
            "v_1 = C_d·(A_D/A_O)·√(2·p_O/ρ), A_D = π·d_D²/4 or A_w",
            "A_w = v·A_O/[C_d·√(2·p_O/ρ)], d_w = √(4·A_w/π)",
            "p_O0 = (F_O + F)/A_O, x_v = √(p_O0/p_O) − 1",
            "Q_O = v_1·A_O",
        ),
        assumptions=(
            ("Steady motion; the oil on the other side of the oil piston has no pressure."),
            ("Turbulent flow through a sharp-edged throttle."),
        ),
        limitations=(
            (
                "A needle valve with a long gap depends on the oil temperature; a flow control valve holds the "
                "speed better, see mechanical/F-4206."
            ),
            ("A gas or air bubble in the oil makes the start soft."),
            (
                "An air cylinder that drives a small oil piston for high pressure is a pressure booster: see "
                "mechanical/F-3013."
            ),
        ),
        sources=(
            OIL_BRAKE,
            UFL_ORIFICE,
        ),
        related=(
            "mechanical/F-9101",
            "mechanical/F-9215",
            "mechanical/F-4203",
            "mechanical/F-3013",
        ),
        formula=_formula,
    )
)
