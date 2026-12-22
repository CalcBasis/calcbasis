"""mechanical/M-6109 — static or dynamic balancing of a belt pulley (ISO 254)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-6109"
ISO_254 = Source(
    title="ISO 254:1998, Belt drives — Pulleys — Quality, finish and balance (as IS 15147:2002)",
    publisher="ISO, 1998; Bureau of Indian Standards, 2002",
    license_status="cite_only",
    section="5.6 to 5.8",
    url="https://law.resource.org/pub/in/bis/S01/is.15147.2002.pdf",
    note="Read in the identical Indian Standard: residual mass, limiting speed and quality grade.",
)


def _formula(v, ctx):
    limit = math.sqrt(1.58e11 / (v["face_width"] * v["diameter"]))
    mass = v["equivalent_mass"]
    residual = max(5.0, 2.0 * mass)
    speed = math.pi * v["diameter"] * v["speed"] / 60000.0
    omega = math.pi * v["speed"] / 30.0
    second = 5.0 * speed / mass
    grade = max(6.3, second)
    out = {
        "limiting_speed": limit,
        "balancing_planes": 1 if v["speed"] <= limit else 2,
        "residual_mass": residual,
        "static_unbalance": residual * v["diameter"] / 2.0,
        "belt_speed": speed,
        "quality_grade": grade,
        "dynamic_unbalance": 1000.0 * grade * mass / omega,
        "grade_from_mass": second,
    }
    if v["measured_mass"] is not None:
        out["utilization"] = 100.0 * v["measured_mass"] / residual
        if out["utilization"] > 100.0:
            ctx.warn("not_balanced", "The remaining mass is larger than permitted. Balance the pulley again.")
    if out["balancing_planes"] == 2:
        ctx.warn(
            "dynamic_balancing",
            "The pulley turns faster than the limiting speed. Balancing in two planes may be necessary.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Belt pulley balancing: one or two planes (ISO 254)",
        version="1.0.0",
        summary="Whether a belt pulley needs balancing in one plane or in two, how much mass may remain out of balance at its rim, and the balance "
        "quality grade for two-plane balancing, by ISO 254.",
        keywords=(
            "pulley balancing",
            "sheave balance",
            "static balancing pulley",
            "dynamic balancing pulley",
            "ISO 254",
            "residual unbalance pulley",
            "limiting speed pulley balance",
            "带轮 平衡",
            "皮带轮 动平衡",
            "皮带轮 静平衡",
            "带轮 不平衡量",
            "单面平衡 双面平衡",
        ),
        inputs=(
            positive("diameter", "Datum or effective diameter of the pulley.", "mm", "d"),
            positive("face_width", "Width of the rim.", "mm", "l"),
            positive("speed", "Speed of the pulley.", "rpm", "n"),
            positive(
                "equivalent_mass", "Mass that a cast iron pulley of the same shape has, with its bush.", "kg", "M"
            ),
            optional("measured_mass", "Mass out of balance found at the rim, to check it.", "g", "m_r"),
        ),
        outputs=(
            Output("balancing_planes", "Planes for balancing: 1 static, 2 dynamic.", "1", "k"),
            Output("limiting_speed", "Speed above which two planes may be necessary.", "rpm", "n_1"),
            Output("residual_mass", "Largest mass that may remain out of balance, at the diameter d.", "g", "m_zul"),
            Output("static_unbalance", "The same as an unbalance.", "g*mm", "U_s"),
            Output("quality_grade", "Quality grade for two-plane balancing.", "mm/s", "G"),
            Output("dynamic_unbalance", "Permissible unbalance of the pulley for this grade.", "g*mm", "U_per"),
            Output("utilization", "Measured over permissible mass.", "percent", "η"),
            Output("belt_speed", "Speed at the diameter d.", "m/s", "v", intermediate=True),
            Output("grade_from_mass", "Grade that belongs to 5 g at the rim.", "mm/s", "G_2", intermediate=True),
        ),
        formulas=(
            "n_1 = √(1.58·10¹¹/(l·d)), k = 1 if n ≤ n_1, else 2",
            "m_zul = max(5 g, 0.002·M), U_s = m_zul·d/2, η = m_r/m_zul",
            "v = π·d·n/60000, G_2 = 5·v/M, G = max(6.3, G_2)",
            "U_per = 1000·G·M/Ω, Ω = π·n/30",
        ),
        assumptions=("The pulley sits on its shaft without play and runs true.",),
        limitations=(
            "The limit of 5 g assumes that there is enough material to drill balancing holes. Light pulleys often have none.",
            "Pulleys of variable speed drives with moving flanges are not covered.",
            "Check the strength of the rim at high speed as well.",
        ),
        sources=(ISO_254,),
        related=("mechanical/M-2112", "mechanical/M-2113", "mechanical/M-6009", "mechanical/M-7310"),
        formula=_formula,
    )
)
