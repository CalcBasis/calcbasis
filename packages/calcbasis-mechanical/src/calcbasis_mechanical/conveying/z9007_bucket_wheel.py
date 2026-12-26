"""mechanical/Z-9007 — bucket wheel: capacity, digging force and loads."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import YARD_LOADS, G

CALC_ID = "mechanical/Z-9007"


def _formula(v, ctx):
    shots = v["buckets"] * v["wheel_speed"]
    nominal = 0.06 * v["bucket_volume"] * shots
    design = v["fill_factor"] * nominal
    cut = math.pi * v["wheel_diameter"] * v["wheel_speed"] / 60.0
    lift = design / 3600.0 * v["bulk_density"] * G * v["lift_height"] / 1000.0
    out = {
        "discharges": shots,
        "nominal_flow": nominal,
        "design_flow": design,
        "design_mass_flow": design * v["bulk_density"] / 1000.0,
        "cutting_speed": cut,
        "lifting_power": lift,
        "wheel_load": v["buckets"] * v["bucket_volume"] * v["bulk_density"] / 4000.0,
        "dirt_mass": 0.05 * v["bulk_density"] * math.pi * v["wheel_diameter"] ** 2 / 4.0,
    }
    spare = v["motor_power"] * v["efficiency"] - lift
    if spare <= 0.0:
        ctx.warn("motor_too_small", "The motor cannot even lift the design flow: no power is left for digging.")
        return out
    out["digging_force"] = spare / cut
    out["lateral_force"] = 0.3 * spare / cut
    out["specific_cut"] = spare / design
    speed_limit = math.sqrt(G * v["wheel_diameter"] / 2.0)
    if cut >= speed_limit:
        ctx.warn("no_emptying", "At this speed the centrifugal force holds the material in the buckets at the top.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bucket wheel: capacity, digging force and loads",
        version="1.0.0",
        summary="Nominal and design capacity of a bucket wheel, its cutting speed, the digging and lateral force that its motor can give after lifting the material, and the mass in the buckets, after ISO 5049-1.",
        keywords=(
            "bucket wheel",
            "reclaimer",
            "digging force",
            "cutting speed",
            "bucket discharges",
            "斗轮",
            "取料机",
            "斗轮挖掘机",
            "挖掘力",
            "切削速度",
            "卸斗次数",
        ),
        inputs=(
            Param(
                "bucket_volume",
                "Nominal volume of one bucket.",
                unit="L",
                symbol="V_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("buckets", "Number of buckets on the wheel.", symbol="z", hard_min=1.0, whole=True, hard_max=100.0),
            Param("wheel_speed", "Speed of the wheel.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "wheel_diameter",
                "Diameter of the cutting circle.",
                unit="m",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bulk_density",
                "Bulk density of the material.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fill_factor",
                "Design filling over the nominal one, with the material heaped and in the ring space.",
                symbol="k_f",
                required=False,
                default=1.5,
                default_reason="ISO 5049-1, clause 3.1.2.1.2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
            Param(
                "motor_power",
                "Rated power of the wheel motor.",
                unit="kW",
                symbol="P",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "efficiency",
                "Efficiency of the wheel gear.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param("lift_height", "Height by which the wheel lifts the material.", unit="m", symbol="h", hard_min=0.0),
        ),
        outputs=(
            Output("discharges", "Bucket discharges per minute.", "1", "z_s"),
            Output("nominal_flow", "Volume flow with nominal filling.", "m**3/h", "Q_n"),
            Output("design_flow", "Volume flow for the design of the machine.", "m**3/h", "Q_d"),
            Output("design_mass_flow", "The same as mass.", "t/h", "Q_m"),
            Output("cutting_speed", "Speed on the cutting circle.", "m/s", "v_c"),
            Output("lifting_power", "Power that lifts the design flow.", "kW", "P_h"),
            Output("digging_force", "Normal digging force on the cutting circle.", "kN", "F_u"),
            Output("lateral_force", "Normal lateral force.", "kN", "F_s"),
            Output("specific_cut", "Digging energy per volume.", "kWh/m**3", "w_c"),
            Output("wheel_load", "Mass in the buckets for the design: a quarter of them full.", "kg", "m_w"),
            Output("dirt_mass", "Mass of 5 cm of material stuck on the wheel disc.", "kg", "m_i"),
        ),
        formulas=(
            "z_s = z·n, Q_n = 0.06·V_b·z_s, Q_d = k_f·Q_n",
            "F_u = (P·η − P_h)/v_c, P_h = Q_d·ρ·g·h/(3.6·10⁶)",
            "F_s = 0.3·F_u, v_c = π·D·n/60",
            "m_w = z·V_b·ρ/4000, m_i = 0.05·ρ·π·D²/4",
        ),
        assumptions=(
            "The rated power of the motor is fully used for lifting and digging, as the standard asks for the design of the structure.",
            "Every bucket cuts and empties once per turn.",
        ),
        limitations=(
            "The digging force is what the motor can give, not what the material needs: the latter comes from cutting tests.",
            "The abnormal digging force follows from the starting torque or the safety coupling and needs its own check.",
            "The mean capacity over a slice is well below the design flow.",
        ),
        sources=(YARD_LOADS,),
        related=(
            "mechanical/Z-9005",
            "mechanical/Z-9012",
            "mechanical/Z-1102",
        ),
        formula=_formula,
    )
)
