"""mechanical/M-5103 — solid, shortest and free length of a compression spring."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive
from ._spring import IS_7906_1, active, coil, index, wire

CALC_ID = "mechanical/M-5103"

IS_7906_5 = Source(
    title="IS 7906 (Part 5):2004, Helical compression springs — Hot coiled springs made from circular section bars",
    publisher="Bureau of Indian Standards, 2004",
    license_status="cite_only",
    section="4.4 and 7.7",
    url="https://law.resource.org/pub/in/bis/S13/is.7906.5.2004.pdf",
    note="Read for the end coils and the solid length of hot coiled springs with closed and ground ends.",
)
COLD = Source(
    title="Schraubenfeder berechnen nach DIN EN 13906-1, table of cold formed compression springs",
    publisher="dswerk.de",
    license_status="cite_only",
    url="https://dswerk.de/schraubenfeder-berechnen-din-en-13906/",
    note="Secondary source for the least gaps S_a = (0.0015·D²/d + 0.1·d)·n and the solid length with unground ends, "
    "(n_t + 1.5)·d_max. IS 7906 (Part 1) prints equation (13a) as 0.015·D_2/d, which has the wrong unit and does not fit "
    "its own examples; IS 7906 (Part 2):1975 has (n_t + 1)·d_max for unground ends, which is shorter.",
)

# end form: inactive coils, added coils in the solid length, wire diameters in the pitch formula
ENDS = {
    "cold_closed_ground": (2.0, 0.0, 1.0),
    "cold_closed_unground": (2.0, 1.5, 2.5),
    "hot_closed_ground_rolled": (1.5, -0.3, 1.0),
    "hot_closed_ground_machined": (1.5, -0.4, 1.0),
}


def _formula(v, ctx):
    d, big_d, n = v["wire_diameter"], v["coil_diameter"], v["active_coils"]
    given = exactly_one(CALC_ID, v, "free_length", "deflection")
    index(CALC_ID, ctx, d, big_d)
    thick = d if v["largest_wire_diameter"] is None else v["largest_wire_diameter"]
    if thick < d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the largest wire diameter of {thick:g} mm is below the nominal one of {d:g} mm.",
            hint="Give the nominal diameter plus its tolerance, or leave largest_wire_diameter out.",
        )
    inactive, extra, seat = ENDS[v["ends"]]
    hot = v["ends"].startswith("hot")
    moving = v["loading"] == "dynamic"
    total = n + inactive if v["total_coils"] is None else v["total_coils"]
    if total < n:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: {total:g} coils in total are fewer than the {n:g} active ones.",
            hint="total_coils includes the end coils; leave it out for the usual number.",
        )
    solid = (total + extra) * thick
    if hot:
        gap = 0.02 * (big_d + d) * n * (2.0 if moving else 1.0)
    else:
        gap = (0.0015 * big_d**2 / d + 0.1 * d) * n * (1.5 if moving else 1.0)
    least = solid + gap
    free = v["free_length"] if given == "free_length" else least + v["deflection"]
    if free <= least:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the shortest allowed length is {least:.4g} mm, so a spring of {free:g} mm cannot move.",
            hint="Use a longer spring, fewer coils or a thinner wire.",
        )
    pitch = (free - seat * d) / n
    if pitch < d:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: with {free:g} mm free length the coils would have a pitch of {pitch:.4g} mm, less than the wire.",
            hint="Use a longer spring or fewer coils.",
        )
    growth = 0.1 * (pitch**2 - 0.8 * pitch * d - 0.2 * d**2) / big_d
    return {
        "coils_total": total,
        "solid_length": solid,
        "gap_sum": gap,
        "shortest_length": least,
        "length_free": free,
        "usable_deflection": free - least,
        "solid_deflection": free - solid,
        "coil_pitch": pitch,
        "diameter_growth": growth,
        "largest_outside_diameter": big_d + d + growth,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Compression spring lengths",
        version="1.0.0",
        summary=(
            "Total coils, solid length, shortest allowed length, free length and pitch of a compression spring, and how much the "
            "coil grows when the spring is pressed together."
        ),
        keywords=(
            "solid length",
            "block length",
            "free length of a spring",
            "spring pitch",
            "total coils",
            "spring end coils",
            "gap between coils",
            "并紧高度",
            "自由高度",
            "弹簧节距",
            "总圈数",
        ),
        inputs=(
            wire(),
            coil(),
            active(),
            Param(
                "ends",
                "How the spring is made and how its ends look. Ground ends stand flat and straight.",
                kind="choice",
                choices=tuple(ENDS),
                default="cold_closed_ground",
                default_reason="the usual form",
            ),
            Param(
                "loading",
                "static, or dynamic for a spring that moves often. A moving spring needs larger gaps.",
                kind="choice",
                choices=("static", "dynamic"),
                default="static",
                default_reason="resting load",
            ),
            positive("free_length", "Length without load. Give this or deflection.", "mm", "L_0", required=False),
            positive("deflection", "Largest deflection in use.", "mm", "s_n", required=False),
            positive(
                "total_coils",
                "All coils with the end coils. Leave out for 2 (cold) or 1.5 (hot) more than the active ones.",
                None,
                "n_t",
                required=False,
            ),
            positive(
                "largest_wire_diameter",
                "Wire diameter with its tolerance, for the solid length. Leave out for the nominal one.",
                "mm",
                "d_max",
                required=False,
            ),
        ),
        outputs=(
            Output("solid_length", "Length with all coils in contact.", "mm", "L_c"),
            Output("shortest_length", "Shortest length allowed in use.", "mm", "L_n"),
            Output("length_free", "Length without load.", "mm", "L_0"),
            Output("usable_deflection", "Deflection down to the shortest allowed length.", "mm", "s_n"),
            Output("solid_deflection", "Deflection down to the solid length.", "mm", "s_c"),
            Output("coils_total", "All coils with the end coils.", "1", "n_t"),
            Output("gap_sum", "Sum of the gaps that have to stay between the coils.", "mm", "S_a"),
            Output("coil_pitch", "Pitch of the active coils without load.", "mm", "m"),
            Output("diameter_growth", "Growth of the coil diameter up to the solid length.", "mm", "ΔD_e"),
            Output("largest_outside_diameter", "Outside diameter of the solid spring.", "mm", "D_c"),
        ),
        formulas=(
            "cold: n_t = n + 2, L_c = n_t·d_max (ground) or L_c = (n_t + 1.5)·d_max (unground)",
            "hot: n_t = n + 1.5, L_c = (n_t − 0.3)·d_max (rolled bar) or (n_t − 0.4)·d_max (machined)",
            "cold: S_a = (0.0015·D²/d + 0.1·d)·n, 1.5 times that for a moving spring",
            "hot: S_a = 0.02·(D + d)·n, twice that for a moving spring",
            "L_n = L_c + S_a, L_0 = L_n + s_n, s_c = L_0 − L_c",
            "m = (L_0 − d)/n (ground) or m = (L_0 − 2.5·d)/n (unground)",
            "ΔD_e = 0.1·(m² − 0.8·m·d − 0.2·d²)/D",
        ),
        assumptions=("Constant pitch, and ends that can turn freely on their seats for the growth of the diameter.",),
        limitations=(
            "The solid lengths are the largest ones the standards allow; a real spring can be a little shorter.",
            "Tolerances of the free length are not included.",
        ),
        sources=(IS_7906_1, IS_7906_5, COLD),
        related=("mechanical/M-5101", "mechanical/M-5102", "mechanical/M-5104"),
        formula=_formula,
    )
)
