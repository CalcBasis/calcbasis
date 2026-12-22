"""mechanical/F-2020 — side load on the shaft of a pump or motor from a gear or belt."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import MECHANICS
from ._oil import positive

DANFOSS_SHAFT = Source(
    title="Axial piston pumps, technical information BC152886484177",
    publisher="Danfoss Power Solutions",
    license_status="method_cited",
    section="Bearing life and external shaft loading",
    url="https://assets.danfoss.com/documents/latest/203160/BC152886484177en-000307.pdf",
    note="Read for the relation R_e = M_e/L between the allowed force and the moment about the flange, for the moments of "
    "three sizes (101, 118 and 126 N·m) and for the request to ask the maker when a steady load reaches 25 % of the limit.",
)
ASK_MAKER = 0.25

CALC_ID = "mechanical/F-2020"


def _formula(v, ctx):
    tangential = 2000.0 * v["torque"] / v["pitch_diameter"]
    if v["drive"] == "gear":
        if v["belt_factor"] is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the belt factor belongs to a belt or chain, not to a gear.",
                hint="Choose drive = belt, or leave belt_factor out.",
            )
        factor = 1.0 / math.cos(math.radians(v["pressure_angle"]))
    elif v["belt_factor"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: for a belt or chain the shaft force over the tangential force is needed.",
            hint="belt_factor is the force on the shaft over 2·T/d, from the maker of the drive.",
        )
    else:
        factor = v["belt_factor"]
    force = factor * tangential
    arm, allowed = v["distance_from_flange"], v["allowed_moment"]
    moment = force * arm / 1000.0
    out = {"tangential_force": tangential, "side_force": force, "moment_at_flange": moment}
    if allowed is not None:
        out["allowed_force"] = 1000.0 * allowed / arm
        out["use_of_limit"] = moment / allowed
        out["smallest_pitch_diameter"] = v["pitch_diameter"] * moment / allowed
        out["largest_distance"] = 1000.0 * allowed / force
        if moment > allowed * (1.0 + 1e-9):
            ctx.warn(
                "side_load_too_high",
                "The side load is above the limit: take a larger wheel, sit it closer to the "
                "flange, or carry it on bearings of its own.",
            )
        elif moment >= ASK_MAKER * allowed:
            ctx.warn(
                "ask_for_bearing_life",
                "A steady side load above a quarter of the limit shortens the bearing life: ask the maker of the pump.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Side load on a pump or motor shaft from a gear or belt",
        version="1.0.0",
        summary=(
            "Radial force a gear, belt or chain wheel puts on the shaft of a hydraulic pump or motor, its moment "
            "about the mounting flange against the limit of the maker, and the smallest wheel or the largest "
            "distance that is still allowed."
        ),
        keywords=(
            "pump shaft side load",
            "radial load on pump shaft",
            "overhung load hydraulic motor",
            "external shaft load moment",
            "belt drive hydraulic pump",
            "泵轴 径向载荷",
            "皮带轮 液压泵",
            "马达轴 径向力",
            "悬臂载荷 泵",
            "齿轮传动 泵轴",
        ),
        inputs=(
            positive("torque", "Torque on the shaft.", "N*m", "T"),
            positive("pitch_diameter", "Pitch diameter of the gear, pulley or sprocket on the shaft.", "mm", "d"),
            positive(
                "distance_from_flange", "Distance from the mounting flange to the middle of the wheel.", "mm", "L"
            ),
            Param(
                "drive",
                "What drives the shaft.",
                kind="choice",
                choices=("gear", "belt"),
                required=False,
                default="gear",
                default_reason="spur gear",
            ),
            Param(
                "pressure_angle",
                "Pressure angle of a spur gear.",
                unit="deg",
                symbol="α",
                required=False,
                default=20.0,
                default_reason="usual pressure angle",
                hard_min=0.0,
                hard_max=45.0,
            ),
            Param(
                "belt_factor",
                "Belt or chain: force on the shaft over the tangential force 2·T/d.",
                symbol="k",
                required=False,
                hard_min=1.0,
                hard_max=10.0,
            ),
            positive(
                "allowed_moment", "Largest moment about the flange the maker allows.", "N*m", "M_e", required=False
            ),
        ),
        outputs=(
            Output("tangential_force", "Tangential force at the pitch diameter.", "N", "F_t"),
            Output("side_force", "Force across the shaft.", "N", "F_r"),
            Output("moment_at_flange", "Moment of this force about the mounting flange.", "N*m", "M"),
            Output("allowed_force", "Largest side force at this distance.", "N", "R_e"),
            Output("use_of_limit", "Moment over the allowed one.", "1", "x"),
            Output("smallest_pitch_diameter", "Smallest wheel that keeps the limit.", "mm", "d_min"),
            Output("largest_distance", "Largest distance from the flange that keeps the limit.", "mm", "L_max"),
        ),
        formulas=(
            "F_t = 2·T/d",
            "gear: F_r = F_t/cos α, belt: F_r = k·F_t",
            "M = F_r·L",
            "R_e = M_e/L, x = M/M_e",
            "d_min = d·M/M_e, L_max = M_e/F_r",
        ),
        assumptions=(("The force acts in one plane in the middle of the wheel; the weight of the wheel is left out."),),
        limitations=(
            (
                "The bearings also carry the forces of the pistons or gears inside: where the outer force points "
                "matters, and only the maker can give the bearing life."
            ),
            ("Helical gears push along the shaft as well, which this calculation leaves out."),
        ),
        sources=(
            MECHANICS,
            DANFOSS_SHAFT,
        ),
        related=(
            "mechanical/F-2002",
            "mechanical/F-2202",
            "mechanical/F-2303",
        ),
        formula=_formula,
    )
)
