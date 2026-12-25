"""mechanical/Q-4201 — liquid jet pump: head ratio, efficiency, size and cavitation limit."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import JET_PUMP, scope_error

CALC_ID = "mechanical/Q-4201"


def _formula(v, ctx):
    p1, p2, steam = v["drive_pressure"], v["suction_pressure"], v["vapour_pressure"]
    ratio, flow = v["area_ratio"], v["flow_ratio"]
    if p1 <= p2:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the drive pressure must be above the suction pressure.",
            hint="Give total pressures.",
        )
    if p2 <= steam:
        raise scope_error(CALC_ID, "the liquid boils in the suction line.", "Give absolute pressures.")
    nozzle, entry = 1.0 + v["nozzle_loss"], 1.0 + v["entry_loss"]
    mixed = 1.0 + v["throat_loss"] + v["diffuser_loss"]

    def head(m):
        inflow = 2.0 * (ratio * m) ** 2 / (1.0 - ratio)
        leaving = mixed * (ratio * (1.0 + m)) ** 2
        top = 2.0 * ratio + inflow - leaving - entry * (ratio * m / (1.0 - ratio)) ** 2
        return top / (nozzle - 2.0 * ratio - inflow + leaving)

    share = flow * ratio / (1.0 - ratio)  # suction velocity over jet velocity at the throat entrance
    room = nozzle - entry * share**2
    if room <= 0.05:
        raise scope_error(CALC_ID, "the flow ratio is far too large for this area ratio.", "Take a smaller area ratio.")
    number = head(flow)
    if number <= 0.0:
        raise scope_error(
            CALC_ID, "the pump gives no head at this flow ratio.", "Reduce the flow ratio or the area ratio."
        )
    jet = math.sqrt(2000.0 * (p1 - p2) / v["density"] / room)
    cavitation = v["cavitation_number"]
    need = steam + cavitation * v["density"] / 2000.0 * (share * jet) ** 2
    over = p2 - steam
    limit = math.sqrt(over * nozzle / (cavitation * (p1 - p2) + entry * over)) * (1.0 - ratio) / ratio
    # the efficiency M·N(M) rises to one top and falls to zero at the largest flow
    low, high = 0.0, flow
    while head(high) > 0.0 and high < 1e4:
        high *= 1.5
    for _ in range(200):
        a, b = low + (high - low) / 3.0, high - (high - low) / 3.0
        if a * head(a) < b * head(b):
            low = a
        else:
            high = b
    best = 0.5 * (low + high)
    out = {
        "head_ratio": number,
        "efficiency": flow * number,
        "discharge_pressure": (number * p1 + p2) / (1.0 + number),
        "needed_suction_pressure": need,
        "limiting_flow_ratio": limit,
        "best_flow_ratio": best,
        "best_efficiency": best * head(best),
        "nozzle_velocity": jet,
    }
    if p2 < need * (1.0 - 1e-12):
        ctx.warn("cavitation", "The suction pressure is too low: the pump cavitates and cannot draw this flow.")
    if v["suction_flow"] is not None:
        drive = v["suction_flow"] / flow
        area = drive / 3600.0 / jet
        out["drive_flow"] = drive
        out["nozzle_diameter"] = 1000.0 * math.sqrt(4.0 * area / math.pi)
        out["throat_diameter"] = out["nozzle_diameter"] / math.sqrt(ratio)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Liquid jet pump: head ratio, efficiency, size and cavitation limit",
        version="1.0.0",
        summary="Head ratio, efficiency and discharge pressure of a liquid jet pump (eductor) from the area ratio and the flow ratio by the NASA equations, with the drive flow, the bores of nozzle and throat, the least suction pressure without cavitation and the best flow ratio.",
        keywords=(
            "jet pump",
            "eductor",
            "liquid ejector",
            "area ratio",
            "flow ratio",
            "射流泵",
            "喷射泵",
            "喷射器",
            "面积比",
            "流量比",
        ),
        inputs=(
            Param(
                "drive_pressure",
                "Total absolute pressure of the drive liquid before the nozzle.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "suction_pressure",
                "Total absolute pressure of the liquid that is drawn in.",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "area_ratio", "Area of the nozzle over that of the throat.", symbol="R", hard_min=0.005, hard_max=0.8
            ),
            Param(
                "flow_ratio",
                "Flow drawn in over the drive flow.",
                symbol="M",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
            ),
            Param(
                "suction_flow",
                "Flow drawn in, for the size.",
                unit="m**3/h",
                symbol="Q_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density", "Density of both liquids.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("vapour_pressure", "Vapour pressure.", unit="kPa", symbol="p_v", hard_min=0.0),
            Param(
                "nozzle_loss",
                "Loss factor of the nozzle.",
                symbol="K_p",
                required=False,
                default=0.03,
                default_reason="estimate of the sample problems of the source",
                hard_min=0.0,
                hard_max=2.0,
            ),
            Param(
                "entry_loss",
                "Loss factor of the suction entry.",
                symbol="K_s",
                required=False,
                default=0.1,
                default_reason="estimate of the sample problems of the source",
                hard_min=0.0,
                hard_max=2.0,
            ),
            Param(
                "throat_loss",
                "Loss factor of the throat.",
                symbol="K_t",
                required=False,
                default=0.1,
                default_reason="estimate of the sample problems of the source",
                hard_min=0.0,
                hard_max=2.0,
            ),
            Param(
                "diffuser_loss",
                "Loss factor of the diffuser.",
                symbol="K_d",
                required=False,
                default=0.1,
                default_reason="estimate of the sample problems of the source",
                hard_min=0.0,
                hard_max=2.0,
            ),
            Param(
                "cavitation_number",
                "Cavitation parameter at the limit: 1.0 to 1.1 with a good entry.",
                symbol="σ_L",
                required=False,
                default=1.35,
                default_reason="conservative design value of the source",
                hard_min=0.5,
                hard_max=5.0,
            ),
        ),
        outputs=(
            Output("head_ratio", "Rise of the pressure of the suction flow over the fall of the drive flow.", "1", "N"),
            Output("efficiency", "Power given to the suction flow over that of the drive flow.", "1", "η"),
            Output("discharge_pressure", "Total pressure at the outlet.", "kPa", "p_D"),
            Output("needed_suction_pressure", "Least suction pressure without cavitation.", "kPa", "p_2r"),
            Output("limiting_flow_ratio", "Flow ratio at which cavitation stops the rise of the flow.", "1", "M_L"),
            Output("best_flow_ratio", "Flow ratio of the best efficiency for this area ratio.", "1", "M_b"),
            Output("best_efficiency", "Best efficiency for this area ratio.", "1", "η_b"),
            Output("nozzle_velocity", "Velocity of the drive jet.", "m/s", "c_n"),
            Output("drive_flow", "Drive flow.", "m**3/h", "Q_1"),
            Output("nozzle_diameter", "Bore of the nozzle.", "mm", "d_n"),
            Output("throat_diameter", "Bore of the throat.", "mm", "d_t"),
        ),
        formulas=(
            "m = M·R/(1 − R), B = (1 + K_t + K_d)·R²·(1 + M)²",
            "N = [2·R + 2·R²·M²/(1 − R) − B − (1 + K_s)·m²]/[1 + K_p − 2·R − 2·R²·M²/(1 − R) + B]",
            "η = M·N, p_D = (N·p_1 + p_2)/(1 + N)",
            "c_n = √{2·(p_1 − p_2)/ρ/[(1 + K_p) − (1 + K_s)·m²]}",
            "p_2r = p_v + σ_L·ρ/2·(m·c_n)²",
        ),
        assumptions=(
            "Both liquids have one density and one temperature and do not compress.",
            "The nozzle ends at the entrance of the throat and its wall is thin.",
            "The streams are fully mixed at the end of the throat.",
        ),
        limitations=(
            "The loss factors decide the efficiency; calibrate them on a similar pump when you can.",
            "Gas in the suction flow and unequal densities are not covered.",
            "The length of the throat, commonly several diameters, is not computed.",
        ),
        sources=(JET_PUMP,),
        related=(
            "mechanical/F-9505",
            "mechanical/P-337",
            "mechanical/Q-4005",
        ),
        formula=_formula,
    )
)
