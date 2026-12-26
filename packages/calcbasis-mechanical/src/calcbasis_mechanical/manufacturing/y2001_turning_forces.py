"""mechanical/Y-2001 — turning: the three cutting forces, power and torque."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import ISCAR, KC1, MC, NPTEL_FORCES, POWER, RAKE, WEAR, edge_angle, need, reject_unused, specific_force

CALC_ID = "mechanical/Y-2001"


TABLE = ("feed_unit_force", "feed_force_exponent", "passive_unit_force", "passive_force_exponent")


def _formula(v, ctx):
    kappa = math.radians(v["edge_angle"])
    h = v["feed_per_turn"] * math.sin(kappa)
    b = v["depth_of_cut"] / math.sin(kappa)
    kc = specific_force(v["unit_cutting_force"], v["thickness_exponent"], h, v["rake_angle"], v["force_factor"])
    force = kc * v["depth_of_cut"] * v["feed_per_turn"]
    out = {"chip_thickness": h, "specific_force": kc, "cutting_force": force}
    feed = None
    if v["thrust_ratio"] is not None:
        reject_unused(CALC_ID, v, TABLE, "a cut with thrust_ratio given")
        feed = v["thrust_ratio"] * force * math.sin(kappa)
        passive = v["thrust_ratio"] * force * math.cos(kappa) if v["edge_angle"] < 90.0 else 0.0
    elif any(v[k] is not None for k in TABLE):
        need(CALC_ID, v, TABLE, "the split of the forces")
        feed = v["feed_unit_force"] * b * h ** (1.0 - v["feed_force_exponent"]) * v["force_factor"]
        passive = v["passive_unit_force"] * b * h ** (1.0 - v["passive_force_exponent"]) * v["force_factor"]
    if feed is not None:
        out |= {"feed_force": feed, "passive_force": passive, "resultant": math.hypot(force, feed, passive)}
    power = force * v["cutting_speed"] / 60000.0
    out |= {"power": power, "torque": force * v["diameter"] / 2000.0}
    if v["efficiency"] is not None:
        out["motor_power"] = power / v["efficiency"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Turning: the three cutting forces, power and torque",
        version="1.0.0",
        summary="Main cutting force, feed force and passive force in turning and boring from depth, feed, entering angle and the specific cutting force of the material, with power, spindle torque and motor power.",
        keywords=(
            "turning force",
            "feed force",
            "passive force",
            "radial force turning",
            "turning power",
            "车削力",
            "进给力",
            "背向力",
            "车削功率",
            "三向切削力",
        ),
        inputs=(
            KC1,
            MC,
            Param(
                "depth_of_cut",
                "Depth of cut, on the radius.",
                unit="mm",
                symbol="a_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("feed_per_turn", "Feed per turn.", unit="mm", symbol="f", hard_min=0.0, hard_min_exclusive=True),
            edge_angle(),
            Param("cutting_speed", "Cutting speed.", unit="m/min", symbol="v_c", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "diameter",
                "Diameter at the cut, for the torque.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            RAKE,
            WEAR,
            Param(
                "thrust_ratio",
                "Force square to edge and cutting speed over the main cutting force, from tests or a table. Leave it out if you give the four table values below.",
                symbol="r_t",
                required=False,
                hard_min=0.0,
                hard_max=3.0,
            ),
            Param(
                "feed_unit_force",
                "Specific feed force of the material for a chip 1 mm thick.",
                unit="MPa",
                symbol="k_f1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "feed_force_exponent",
                "Exponent of the chip thickness for the feed force.",
                symbol="m_f",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "passive_unit_force",
                "Specific passive force of the material for a chip 1 mm thick.",
                unit="MPa",
                symbol="k_p1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "passive_force_exponent",
                "Exponent of the chip thickness for the passive force.",
                symbol="m_p",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "efficiency",
                "Efficiency from motor to spindle, for the motor power.",
                symbol="η",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("chip_thickness", "Uncut chip thickness.", "mm", "h"),
            Output("specific_force", "Specific cutting force at this thickness.", "MPa", "k_c"),
            Output("cutting_force", "Main cutting force, in the direction of the cutting speed.", "N", "F_c"),
            Output("feed_force", "Feed force, along the axis in longitudinal turning.", "N", "F_f"),
            Output("passive_force", "Passive force, square to the feed.", "N", "F_p"),
            Output("resultant", "Resultant of the three forces.", "N", "R"),
            Output("power", "Cutting power.", "kW", "P_c"),
            Output("torque", "Torque at the spindle.", "N*m", "M_c"),
            Output("motor_power", "Power that the motor must give.", "kW", "P_m"),
        ),
        formulas=(
            "h = f·sin κ, b = a_p/sin κ",
            "k_c = k_c1·h^(−m_c)·(1 − γ/100)·K",
            "F_c = k_c·a_p·f",
            "F_f = r_t·F_c·sin κ, F_p = r_t·F_c·cos κ",
            "F_f = k_f1·b·h^(1 − m_f)·K, F_p = k_p1·b·h^(1 − m_p)·K (with table values)",
            "P_c = F_c·v_c/60000, M_c = F_c·D/2000, P_m = P_c/η",
        ),
        assumptions=(
            "The straight edge cuts; the nose radius is small against the depth of cut.",
            "The feed motion needs next to no power.",
        ),
        limitations=(
            "With a depth close to the nose radius or below, the passive force is larger than the entering angle suggests.",
            "The rake correction is applied to the main cutting force only.",
        ),
        sources=(
            ISCAR,
            NPTEL_FORCES,
            POWER,
        ),
        related=(
            "mechanical/Y-1201",
            "mechanical/Y-1005",
            "mechanical/Y-2004",
            "mechanical/Y-2006",
            "mechanical/Y-2007",
        ),
        formula=_formula,
    )
)
