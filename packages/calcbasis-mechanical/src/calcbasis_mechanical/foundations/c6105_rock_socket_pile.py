"""mechanical/C-6105 — Capacity of a pile socketed into rock (JGJ 94)."""

from __future__ import annotations

from dataclasses import replace

from calcbasis import Calculation, Output, Param, register

from ._gb import gb50007, gb55003, jgj94, positive, zero
from ._piles import SAFETY, SCOPE, TESTS, layers, side_sum, solid

CALC_ID = "mechanical/C-6105"
# Table 5.3.9: depth ratio, soft rock (up to 15 MPa), hard rock (above 30 MPa)
_SOFT = (
    (0.0, 0.60),
    (0.5, 0.80),
    (1.0, 0.95),
    (2.0, 1.18),
    (3.0, 1.35),
    (4.0, 1.48),
    (5.0, 1.57),
    (6.0, 1.63),
    (7.0, 1.66),
    (8.0, 1.70),
)
_HARD = ((0.0, 0.45), (0.5, 0.65), (1.0, 0.81), (2.0, 0.90), (3.0, 1.00), (4.0, 1.04))


def _read(table, ratio):
    for (a, fa), (b, fb) in zip(table, table[1:], strict=False):
        if ratio <= b:
            return fa + (fb - fa) * (ratio - a) / (b - a)
    return table[-1][1]


def _formula(v, ctx):
    d, depth, strength = v["pile_diameter"], v["socket_depth"], v["rock_strength"]
    ratio = depth / d
    hard = min(max((strength - 15.0) / 15.0, 0.0), 1.0)
    if ratio > (8.0 if hard == 0.0 else 4.0) * (1.0 + 1e-9):
        ctx.warn(
            "deeper_than_table", "The socket is deeper than the table of the code. The last value of the table is used."
        )
    base = (1.0 - hard) * _read(_SOFT, ratio) + hard * _read(_HARD, ratio)
    factor = 1.2 * base if v["process"] == "dry_or_grouted" else base
    perimeter, area = solid("round", d)
    side = perimeter * side_sum(v["layers"]) if v.get("layers") else 0.0
    rock = factor * strength * 1000.0 * area
    total = side + rock
    capacity = total / v["safety_factor"]
    result = {}
    if v.get("load") is not None:
        use = 100.0 * v["load"] / capacity
        result["utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is {use:.4g} % of the characteristic capacity.")
    least = max(0.2 * d, 0.2) if v["rock_surface"] == "level" else max(0.4 * d, 0.5)
    if depth < least * (1.0 - 1e-9):
        ctx.warn("socket_too_short", f"The code asks for a socket of at least {least:.3g} m (3.3.3).")
    return {
        "capacity": capacity,
        "ultimate_capacity": total,
        **result,
        "soil_part": side,
        "rock_part": rock,
        "socket_factor": factor,
        "table_factor": base,
        "depth_ratio": ratio,
        "least_socket": least,
        "mean_tip_stress": rock / area / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Capacity of a pile socketed into rock (JGJ 94)",
        version="1.0.0",
        summary="Axial capacity of a bored pile in sound rock from the soil friction above and the resistance of the rock socket, with the factor ζ_r of JGJ 94-2008, 5.3.9.",
        keywords=(
            "rock socket",
            "socketed pile",
            "drilled shaft in rock",
            "rock strength",
            "嵌岩桩",
            "嵌岩段",
            "综合系数",
            "嵌岩深径比",
            "饱和单轴抗压强度",
            "JGJ 94",
        ),
        inputs=(
            positive("pile_diameter", "Diameter of the pile.", "m", "d"),
            zero(
                "socket_depth",
                "Depth of the pile in the rock. On sloping rock measure it on the low side.",
                "m",
                "h_r",
                "the pile stands on the rock",
            ),
            positive(
                "rock_strength",
                "Characteristic compressive strength of the wet rock. For claystone, at its natural water content.",
                "MPa",
                "f_rk",
            ),
            Param(
                "process",
                "How the pile is made: mud (drilled in mud), or dry_or_grouted (drilled dry with a clean base, or grouted afterwards).",
                kind="choice",
                choices=("mud", "dry_or_grouted"),
                default="mud",
                default_reason="the values of the table are for piles drilled in mud",
            ),
            Param(
                "rock_surface",
                "Surface of the rock, for the least depth: level, or sloping.",
                kind="choice",
                choices=("level", "sloping"),
                default="level",
                default_reason="a flat rock surface",
            ),
            replace(
                layers("Ultimate side resistance of this layer.", reach="above the rock, from the head down"),
                required=False,
            ),
            SAFETY,
            positive("load", "Characteristic load on the pile, for a check.", "kN", "N_k", False),
        ),
        outputs=(
            Output("capacity", "Characteristic capacity.", "kN", "R_a"),
            Output("ultimate_capacity", "Ultimate capacity.", "kN", "Q_uk"),
            Output("utilization", "Load over the characteristic capacity.", "percent", "η"),
            Output("soil_part", "Part of the soil above the rock.", "kN", "Q_sk"),
            Output("rock_part", "Part of the rock socket, side and tip together.", "kN", "Q_rk"),
            Output("socket_factor", "Factor of the socket with the way of making the pile.", "1", "ζ_r"),
            Output("table_factor", "Factor read from the table.", "1", "ζ_t"),
            Output("depth_ratio", "Depth of the socket over the diameter.", "1", "h_r/d"),
            Output("least_socket", "Least depth that the code asks for.", "m", "h_min"),
            Output("mean_tip_stress", "Rock part over the area of the pile.", "MPa", "σ_r"),
        ),
        formulas=(
            "Q_uk = Q_sk + Q_rk, R_a = Q_uk/K",
            "Q_sk = π·d·Σ q_si·l_i",
            "Q_rk = ζ_r·f_rk·A_p, A_p = π·d²/4",
            "mud: ζ_r = ζ_t; dry or grouted: ζ_r = 1.2·ζ_t",
            "ζ_t from Table 5.3.9 at h_r/d, linear between its values",
            "15 MPa < f_rk < 30 MPa: linear between soft and hard rock",
            "level rock: h_min = max(0.2·d, 0.2 m); sloping: max(0.4·d, 0.5 m)",
        ),
        assumptions=(
            "The rock is sound or nearly sound.",
            "ζ_r covers the side and the tip of the socket together.",
        ),
        limitations=(
            SCOPE,
            TESTS,
            "Broken or weathered rock needs C-6101 with tested resistances.",
            "The code gives no values for hard rock beyond h_r/d = 4 and for soft rock beyond 8. The last value is then used, which is on the safe side.",
            "The strength of the concrete often governs in hard rock. It is not checked here.",
            "No holes or weak seams may lie within three diameters and 5 m below the tip (GB 50007-2011, 8.5.6).",
        ),
        sources=(
            jgj94("5.3.9, Table 5.3.9, 3.3.3", "Socket factor; least depth in rock."),
            gb55003("5.2.4, 5.2.5", "Characteristic capacity; load tests."),
            gb50007("8.5.6", "Sound rock below the tip."),
        ),
        related=(
            "mechanical/C-6101",
            "mechanical/C-6103",
            "mechanical/C-2103",
            "mechanical/C-6002",
        ),
        formula=_formula,
    )
)
