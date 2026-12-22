"""mechanical/F-6116 — largest flow of an accumulator."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import MECHANICS
from ._oil import positive

HYDAC_PISTON = Source(
    title="Piston accumulators, series SK",
    publisher="HYDAC",
    license_status="method_cited",
    url="https://www.hydac.com/media/local_resources_usa/downloads/catalog/accumulators/accumulators-pdfs/"
    "piston-accumulators_sk.pdf",
    note="Read for the highest continuous piston speeds: 3 ft/s for one piston design, 12 ft/s for a low-friction one, and 15 ft/s in short bursts.",
)
HYDAC_GUIDE_FLOWS = Source(
    title="Accumulator application guide",
    publisher="HYDAC",
    license_status="method_cited",
    url="https://betterfit-us.hydac.com/wp-content/uploads/Accumulator-Application-Guide.pdf",
    note="Read for the largest flows of the three types: bladder up to 480 gpm (1820 L/min), diaphragm up to 60 gpm "
    "(227 L/min), piston up to 2000 gpm (7570 L/min), and for the upright position preferred for bladder and piston types.",
)

CALC_ID = "mechanical/F-6116"


def _formula(v, ctx):
    if v["flow"] is not None:
        flow = v["flow"]
    elif v["volume"] is not None and v["time"] is not None:
        flow = v["peak_factor"] * v["volume"] / v["time"] * 60.0
    else:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give the flow, or the volume and the time.",
            hint="flow in L/min or L/s; or volume in L and time in s.",
        )
    count = v["accumulators"]
    each = flow / count
    out = {"total_flow": flow, "flow_each": each}
    needed = []
    if v["allowed_flow"] is not None:
        out["use_of_flow"] = each / v["allowed_flow"]
        needed.append(flow / v["allowed_flow"])
        if out["use_of_flow"] > 1.0 + 1e-9:
            ctx.warn(
                "flow_too_high",
                "Each accumulator gives more than its maker allows; a bladder can be drawn into the oil valve.",
            )
    if v["piston_bore"] is not None:
        area = math.pi * v["piston_bore"] ** 2 / 400.0  # cm²
        out["piston_speed"] = each / (6.0 * area)
        out["flow_at_piston_limit"] = 6.0 * area * v["allowed_piston_speed"]
        needed.append(flow / out["flow_at_piston_limit"])
        if out["piston_speed"] > v["allowed_piston_speed"] * (1.0 + 1e-9):
            ctx.warn("piston_too_fast", "The piston runs faster than its seals allow.")
    if v["port_bore"] is not None:
        out["port_velocity"] = each / 6.0e4 / (math.pi * v["port_bore"] ** 2 / 4.0e6)
        speed = out["port_velocity"]
        out["port_loss"] = v["port_loss_coefficient"] * v["density"] * speed**2 / 2.0e5
    if needed:
        out["accumulators_needed"] = float(math.ceil(max(needed) - 1e-9))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Accumulator discharge flow: valve, port and piston speed limits",
        version="1.0.0",
        summary=(
            "Checks whether an accumulator can give its oil fast enough: flow from volume and time, share of the "
            "largest flow of a bladder accumulator, speed of the piston, velocity and loss in the port, and how "
            "many accumulators are needed side by side."
        ),
        keywords=(
            "accumulator maximum discharge flow",
            "most flow a bladder accumulator can deliver",
            "piston accumulator speed limit",
            "accumulator port velocity",
            "number of accumulators for flow",
            "蓄能器 最大流量",
            "蓄能器 排油速度",
            "活塞式蓄能器 速度",
            "皮囊蓄能器 最大排油流量",
            "蓄能器 接口流速",
        ),
        inputs=(
            positive("flow", "Largest flow the system draws from the accumulators.", "L/min", "Q", required=False),
            positive("volume", "Or: oil given in one stroke.", "L", "ΔV", required=False),
            positive("time", "Time in which it is given.", "s", "t", required=False),
            Param(
                "peak_factor",
                "Largest flow over the mean one; the flow is highest at the start.",
                symbol="k",
                required=False,
                default=1.0,
                default_reason="steady flow, held by a valve",
                hard_min=1.0,
            ),
            Param(
                "accumulators",
                "Accumulators side by side.",
                symbol="z",
                required=False,
                default=1,
                default_reason="one accumulator",
                whole=True,
                hard_min=1,
            ),
            positive(
                "allowed_flow", "Largest flow of one accumulator from its data sheet.", "L/min", "Q_a", required=False
            ),
            positive("piston_bore", "Bore of a piston accumulator.", "mm", "D", required=False),
            positive(
                "allowed_piston_speed",
                "Highest piston speed.",
                "m/s",
                "v_a",
                required=False,
                default=0.9,
                default_reason="3 ft/s of HYDAC; low-friction pistons run up to 3.6 m/s",
            ),
            positive("port_bore", "Bore of the oil port.", "mm", "d", required=False),
            positive(
                "port_loss_coefficient",
                "Loss coefficient of the port with its valve.",
                "1",
                "K",
                required=False,
                default=1.5,
                default_reason="sharp entry and exit, 0.5 + 1",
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
        outputs=(
            Output("total_flow", "Largest flow of all accumulators.", "L/min", "Q_1"),
            Output("flow_each", "Flow of each accumulator.", "L/min", "Q_z"),
            Output("use_of_flow", "Flow over the allowed one.", "1", "x"),
            Output("piston_speed", "Speed of the piston.", "m/s", "v_p"),
            Output("flow_at_piston_limit", "Flow at the highest piston speed.", "L/min", "Q_p"),
            Output("port_velocity", "Velocity in the oil port.", "m/s", "v"),
            Output("port_loss", "Pressure lost in the port.", "bar", "Δp_1"),
            Output("accumulators_needed", "Accumulators needed side by side.", "1", "z_n"),
        ),
        formulas=(
            "Q_1 = Q, or Q_1 = k·ΔV/t",
            "Q_z = Q_1/z, x = Q_z/Q_a",
            "v_p = 4·Q_z/(π·D²), Q_p = π·D²/4·v_a",
            "v = 4·Q_z/(π·d²), Δp_1 = K·ρ·v²/2",
            "z_n ≥ max(Q_1/Q_a, Q_1/Q_p)",
        ),
        assumptions=(("The accumulators are alike and share the flow evenly."),),
        limitations=(
            (
                "The largest flow depends on the size and the oil valve: take it from the data sheet. As a guide, "
                "large bladder types reach 1820 L/min, diaphragm types 227 L/min and piston types 7570 L/min."
            ),
            ("Whether the gas still pushes hard enough at the end is in mechanical/F-6101 and mechanical/F-6111."),
        ),
        sources=(
            HYDAC_GUIDE_FLOWS,
            HYDAC_PISTON,
            MECHANICS,
        ),
        related=(
            "mechanical/F-6101",
            "mechanical/F-6111",
            "mechanical/F-5002",
        ),
        formula=_formula,
    )
)
