"""mechanical/M-6005 — initial tension of a friction belt and load on the shaft."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import BELT_MASS, EYTELWEIN, FRICTION, positive, tension_ratio

CALC_ID = "mechanical/M-6005"

SUM = Source(
    title="Initial tension of a belt with fixed centre distance",
    license_status="own_derivation",
    note="With fixed centres and a linear elastic belt the sum of the two tensions stays that of the belt at rest: "
    "T_1 + T_2 = 2·F_0. The centrifugal share does not press on the pulley, so the running shaft load is the resultant "
    "of T_1 − T_c and T_2 − T_c.",
)


def _formula(v, ctx):
    _, ratio = tension_ratio(v)
    if v["wrap_angle"] > 180.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the arc of contact is {v['wrap_angle']:g}°.",
            hint="Give the arc on the small pulley of an open drive, at most 180°. For crossed belts and idlers add the "
            "span forces as vectors.",
        )
    speed = v["belt_speed"]
    pull = 1000.0 * v["power"] / speed
    centrifugal = v["mass_per_length"] * speed**2
    needed = centrifugal + 0.5 * pull * (ratio + 1.0) / (ratio - 1.0)
    installed = v["initial_tension"] if v["initial_tension"] is not None else needed * v["tension_factor"]
    capacity = max(0.0, 2.0 * (installed - centrifugal) * (ratio - 1.0) / (ratio + 1.0))
    if capacity < pull * (1.0 - 1e-9):
        ctx.warn(
            "belt_slips",
            f"With an initial tension of {installed:.4g} N the belt can pull {capacity:.4g} N, less than the {pull:.4g} N "
            f"needed. It takes at least {needed:.4g} N.",
        )
    arc = math.radians(v["wrap_angle"])
    tight, slack = installed + 0.5 * pull - centrifugal, max(0.0, installed - 0.5 * pull - centrifugal)
    return {
        "required_initial_tension": needed,
        "installed_tension": installed,
        "shaft_load_at_rest": 2.0 * installed * math.sin(arc / 2.0),
        "shaft_load_running": math.sqrt(tight**2 + slack**2 - 2.0 * tight * slack * math.cos(arc)),
        "tight_side_tension": installed + 0.5 * pull,
        "slip_safety": capacity / pull,
        "effective_pull": pull,
        "centrifugal_tension": centrifugal,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Initial belt tension and shaft load",
        version="1.0.0",
        summary=(
            "Initial tension a flat belt or V-belt drive with fixed centres needs so that it does not slip, the safety "
            "against slipping of a given tension, and the load on the shaft at rest and running."
        ),
        keywords=(
            "belt pretension",
            "initial tension",
            "belt tensioning",
            "shaft load",
            "bearing load from belt",
            "belt slip",
            "overhung load",
            "初拉力",
            "张紧力",
            "轴压力",
            "压轴力",
            "带传动",
            "皮带张紧",
        ),
        inputs=(
            positive("power", "Power to transmit, with the service factor if one applies.", "kW", "P"),
            positive("belt_speed", "Speed of the belt.", "m/s", "v"),
            *FRICTION,
            BELT_MASS,
            positive(
                "initial_tension",
                "Tension in each span at rest, if it is known. Left out, the tension needed is used.",
                "N",
                "F_0",
                required=False,
            ),
            Param(
                "tension_factor",
                "Factor on the tension needed, for belts that lose tension as they run in. Used only without a given "
                "initial tension.",
                symbol="k",
                default=1.0,
                default_reason="exactly the tension that is needed",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("required_initial_tension", "Tension in each span at rest needed against slipping.", "N", "F_0,min"),
            Output("installed_tension", "Tension in each span at rest used below.", "N", "F_0"),
            Output("shaft_load_at_rest", "Load on the shaft at rest.", "N", "F_s0"),
            Output("shaft_load_running", "Load on the shaft at the given power.", "N", "F_s"),
            Output("tight_side_tension", "Tension on the tight side.", "N", "T_1"),
            Output("slip_safety", "Pull at which the belt slips over the pull needed.", "1", "S"),
            Output("effective_pull", "Effective pull.", "N", "F_u"),
            Output("centrifugal_tension", "Centrifugal tension.", "N", "T_c"),
        ),
        formulas=(
            "F_u = P/v, T_c = q·v², m = e^(μ'·β)",
            "F_0,min = T_c + F_u/2·(m + 1)/(m − 1)",
            "S = 2·(F_0 − T_c)/F_u·(m − 1)/(m + 1)",
            "T_1 = F_0 + F_u/2",
            "F_s0 = 2·F_0·sin(β/2)",
            "F_s = √(T_1'² + T_2'² − 2·T_1'·T_2'·cos β), T' = T − T_c",
        ),
        assumptions=(
            "Fixed centre distance and a linear elastic belt: the sum of the two tensions does not change with the load.",
            "Tensions are for all belts of the drive together, like the mass per length.",
        ),
        limitations=(
            "With a spring or weight tensioner on the slack side the slack tension is constant; use mechanical/M-6003.",
            "V-belts stretch and wear in; follow the retensioning rules of the belt maker.",
            "The weight of the pulley is not included in the shaft load.",
        ),
        sources=(SUM, EYTELWEIN),
        related=("mechanical/M-6003", "mechanical/M-6007", "mechanical/M-2006", "mechanical/M-3107"),
        formula=_formula,
    )
)
