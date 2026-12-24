"""mechanical/Q-4101 — flow and slip of a gear, lobe or screw pump."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SLIP_FLOW, scope_error

CALC_ID = "mechanical/Q-4101"


def _formula(v, ctx):
    ratio = v["pressure_rise"] / v["test_pressure_rise"]
    if v["slip_flow"] == "laminar":
        slip = v["test_slip"] * ratio * v["test_viscosity"] / v["viscosity"]
    else:
        slip = v["test_slip"] * math.sqrt(ratio)
    theoretical = 0.06 * v["displacement"] * v["speed"]
    flow = theoretical - slip
    if flow <= 0.0:
        raise scope_error(
            CALC_ID,
            "the slip is as large as the displacement, so nothing is delivered.",
            "Raise the speed or lower the pressure.",
        )
    if flow < 0.5 * theoretical:
        ctx.warn("mostly_slip", "More than half of the flow slips back and heats the liquid.")
    out = {
        "flow": flow,
        "theoretical_flow": theoretical,
        "slip": slip,
        "volumetric_efficiency": flow / theoretical,
        "hydraulic_power": v["pressure_rise"] * flow / 3600.0,
        "no_flow_speed": slip / (0.06 * v["displacement"]),
    }
    if v["mechanical_efficiency"] is not None:
        out["shaft_power"] = v["pressure_rise"] * theoretical / 3600.0 / v["mechanical_efficiency"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flow and slip of a gear, lobe or screw pump",
        version="1.0.0",
        summary="Flow of a rotary displacement pump at another speed, pressure and viscosity from its displacement and one test of the slip, with volumetric efficiency, power and the speed at which it stops delivering.",
        keywords=(
            "gear pump flow",
            "lobe pump slip",
            "rotary pump volumetric efficiency",
            "screw pump flow",
            "viscosity effect on slip",
            "齿轮泵流量",
            "凸轮泵",
            "转子泵",
            "滑漏",
            "容积效率",
        ),
        inputs=(
            Param("displacement", "Volume per turn.", unit="L", symbol="V_g", hard_min=0.0, hard_min_exclusive=True),
            Param("speed", "Speed.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "pressure_rise", "Pressure difference.", unit="kPa", symbol="Δp", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "viscosity",
                "Dynamic viscosity of the liquid.",
                unit="mPa*s",
                symbol="μ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "test_slip",
                "Slip in a test: displacement times speed less the measured flow.",
                unit="m**3/h",
                symbol="Q_s0",
                hard_min=0.0,
            ),
            Param(
                "test_pressure_rise",
                "Pressure difference in that test.",
                unit="kPa",
                symbol="Δp_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "test_viscosity",
                "Dynamic viscosity in that test.",
                unit="mPa*s",
                symbol="μ_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "slip_flow",
                "Kind of flow in the gaps: laminar for oils and syrups, turbulent for water and solvents.",
                kind="choice",
                choices=("laminar", "turbulent"),
                required=False,
                default="laminar",
                default_reason="viscous liquid",
            ),
            Param(
                "mechanical_efficiency",
                "Mechanical efficiency of the pump.",
                symbol="η_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("flow", "Flow delivered.", "m**3/h", "Q"),
            Output("theoretical_flow", "Displacement times speed.", "m**3/h", "Q_th"),
            Output("slip", "Flow back through the gaps.", "m**3/h", "Q_s"),
            Output("volumetric_efficiency", "Flow over displacement times speed.", "1", "η_v"),
            Output("hydraulic_power", "Power in the liquid.", "kW", "P_h"),
            Output("shaft_power", "Power at the shaft.", "kW", "P"),
            Output("no_flow_speed", "Speed at which the slip takes the whole flow.", "rpm", "N_0"),
        ),
        formulas=(
            "Q_th = V_g·N, Q = Q_th − Q_s, η_v = Q/Q_th",
            "laminar: Q_s = Q_s0·(Δp/Δp_0)·(μ_0/μ)",
            "turbulent: Q_s = Q_s0·√(Δp/Δp_0)",
            "P_h = Δp·Q, P = Δp·Q_th/η_m, N_0 = Q_s/V_g",
        ),
        assumptions=(
            "The slip does not depend on the speed.",
            "The gaps stay as in the test: same temperature, wear and clearance.",
        ),
        limitations=(
            "At high speed a thick liquid may not fill the chambers; this is not covered.",
            "The change of the mechanical efficiency with viscosity is not covered.",
        ),
        sources=(SLIP_FLOW,),
        related=(
            "mechanical/F-2101",
            "mechanical/Q-4001",
        ),
        formula=_formula,
    )
)
