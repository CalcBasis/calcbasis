"""mechanical/K-6309 — launching girder that moves over to the next pier."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, positive

CALC_ID = "mechanical/K-6309"


def _formula(v, ctx):
    total, back, front = v["girder_length"], v["rear_support"], v["front_support"]
    if not 0.0 <= back < front <= total:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the supports must lie on the girder, the front one ahead of the rear one.",
            hint="Measure all places from the rear end of the girder.",
        )
    line = v["line_mass"] * GRAVITY  # kN/m
    points = [(p["mass"] * GRAVITY, p["place"]) for p in v["parts"] or ()]
    if any(x < 0.0 or x > total for _, x in points):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a mass lies outside the girder.",
            hint="Measure all places from the rear end of the girder.",
        )
    span, nose = front - back, total - front
    tip = line * nose**2 / 2.0 + sum(p * (x - front) for p, x in points if x > front)
    keep = line * front**2 / 2.0 + sum(p * (front - x) for p, x in points if x < front)
    weight = line * total + sum(p for p, _ in points)
    rear = (keep - tip) / span
    result = {
        "weight": weight,
        "tipping_moment": tip,
        "holding_moment": keep,
        "rear_force": rear,
        "front_force": weight - rear,
        "front_moment": tip,
    }
    if tip > 0.0:
        result["tipping_safety"] = keep / tip
        if keep / tip < v["safety"]:
            ctx.warn("too_little_safety", "The safety against tipping over the front support is below the asked value.")
    if front > 0.0:
        result["rear_ballast"] = max(0.0, v["safety"] * tip - keep) / front / GRAVITY
    if v["girder_inertia"] is not None and v["elastic_modulus"] is not None:
        stiff = v["elastic_modulus"] * v["girder_inertia"] * 0.01
        tail = line * back**2 / 2.0 + sum(p * (back - x) for p, x in points if x < back)
        turn = span * (2.0 * tip + tail) / 6.0 - line * span**3 / 24.0
        turn -= sum(
            p * (x - back) * (front - x) * (span + x - back) / (6.0 * span) for p, x in points if back < x < front
        )
        drop = turn * nose + line * nose**4 / 8.0
        drop += sum(p * (x - front) ** 2 * (3.0 * nose - (x - front)) / 6.0 for p, x in points if x > front)
        result["nose_drop"] = drop / stiff * 1000.0
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bridge launching girder: moving to the next pier",
        version="1.0.0",
        summary="Support forces, moment at the front support, safety against tipping and drop of the nose of a bridge launching girder that sticks out toward the next pier.",
        keywords=(
            "launching girder cantilever stage",
            "bridge erection gantry overhang tipping",
            "launching gantry nose deflection",
            "架桥机 悬臂过孔 稳定",
            "架桥机 主梁 前端挠度",
            "导梁 过孔 抗倾覆",
        ),
        inputs=(
            positive("girder_length", "Length of the girder with its nose.", "m", "L"),
            positive("line_mass", "Mass per metre.", "t/m", "w"),
            Param("rear_support", "Rear support from the rear end.", unit="m", symbol="x_1", hard_min=0.0),
            positive("front_support", "Front support from the rear end.", "m", "x_2"),
            Param(
                "parts",
                "Single masses on the girder: legs, trolleys, winches, ballast.",
                kind="table",
                required=False,
                min_rows=1,
                max_rows=30,
                fields=(
                    positive("mass", "Mass.", "t", "m_i"),
                    Param("place", "Its place from the rear end.", unit="m", symbol="x_i"),
                ),
            ),
            Param("safety", "Safety against tipping that your code asks for.", symbol="ν", hard_min=1.0, hard_max=5.0),
            positive("girder_inertia", "Second moment of area of the whole girder.", "cm**4", "I", required=False),
            positive("elastic_modulus", "Elastic modulus.", "GPa", "E", required=False),
        ),
        outputs=(
            Output("weight", "Weight of girder and masses.", "kN", "G"),
            Output("tipping_moment", "Moment of all parts ahead of the front support.", "kN*m", "M_K"),
            Output("holding_moment", "Moment of all parts behind it.", "kN*m", "M_S"),
            Output("tipping_safety", "Safety against tipping.", "1", "ν_K"),
            Output("rear_force", "Force of the rear support. Negative: it must hold down.", "kN", "R_1"),
            Output("front_force", "Force of the front support.", "kN", "R_2"),
            Output("front_moment", "Moment in the girder at the front support, tension at the top.", "kN*m", "M_2"),
            Output("rear_ballast", "Ballast at the rear end that is still missing.", "t", "m_B"),
            Output("nose_drop", "Drop of the front end. Negative: it rises.", "mm", "f"),
        ),
        formulas=(
            "c = L − x_2, l = x_2 − x_1, q = w·g, P_i = m_i·g",
            "M_K = M_2 = q·c²/2 + Σ P_i·(x_i − x_2) for x_i > x_2",
            "M_S = q·x_2²/2 + Σ P_i·(x_2 − x_i) for x_i < x_2, ν_K = M_S/M_K",
            "R_1 = (M_S − M_K)/l, R_2 = G − R_1, m_B = (ν·M_K − M_S)/(x_2·g)",
            "E·I·f = [l·(2·M_2 + M_1)/6 − q·l³/24 − Σ P_i·a·b·(l + a)/(6·l)]·c + q·c⁴/8 + Σ P_i·z²·(3·c − z)/6",
        ),
        assumptions=(
            "The girder rests on two supports that do not sink, and it has the same section over its whole length.",
            "M_1 is the moment of the part behind the rear support. In the span a = x_i − x_1 and b = x_2 − x_i, in the nose z = x_i − x_2.",
        ),
        limitations=(
            "Run several places of the supports. The last moment before the nose lands is the worst one.",
            "Wind along and across, a slope of the bridge and pushing forces are left out.",
            "Truss girders sink more than this, because their diagonals stretch as well.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-7001", "mechanical/K-3405", "mechanical/K-3004", "mechanical/K-7013"),
        formula=_formula,
    )
)
