"""mechanical/J-7212 — spacing, end and edge distances of fasteners (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, FASTENER_D, GRAIN_ANGLE, en1995, missing

CALC_ID = "mechanical/J-7212"


def _nail(v, diameter, cosine, sine):
    thick = diameter >= 5.0
    if v["predrilled"] == "yes":
        return 4.0 + cosine, 3.0 + sine, 7.0 + 5.0 * cosine, 7.0, 3.0 + (4.0 if thick else 2.0) * sine, 3.0
    if v["density"] is None:
        raise missing(CALC_ID, "nails without predrilled holes need density.", "Give the characteristic density.")
    edge = (5.0 if thick else 2.0) * sine
    if v["density"] <= 420.0:
        return 5.0 + (7.0 if thick else 5.0) * cosine, 5.0, 10.0 + 5.0 * cosine, 10.0, 5.0 + edge, 5.0
    return 7.0 + 8.0 * cosine, 7.0, 15.0 + 5.0 * cosine, 15.0, 7.0 + edge, 7.0


def _formula(v, ctx):
    diameter, turn = v["diameter"], math.radians(v["angle"])
    cosine, sine = math.cos(turn), math.sin(turn)
    if v["fastener"] == "nail":
        values = _nail(v, diameter, cosine, sine)
        closer = {"timber": 1.0, "panel": 0.85, "steel": 0.7}[v["other_member"]]
        values = (closer * values[0], closer * values[1], *values[2:])
    elif v["fastener"] == "axial_screw":
        values = 7.0, 5.0, 10.0, 10.0, 4.0, 4.0
    else:
        end, edge = max(7.0, 80.0 / diameter), max(2.0 + 2.0 * sine, 3.0)
        if v["fastener"] == "bolt":
            values = 4.0 + cosine, 4.0, end, max(4.0, 1.0 + 6.0 * sine), edge, 3.0
        else:
            values = 3.0 + 2.0 * cosine, 3.0, end, max(end * sine, 3.0), edge, 3.0
    names = ("spacing_along", "spacing_across", "loaded_end", "unloaded_end", "loaded_edge", "unloaded_edge")
    return {name: diameter * value for name, value in zip(names, values, strict=True)}


register(
    Calculation(
        id=CALC_ID,
        name="Spacing, end and edge distances of fasteners (Eurocode 5)",
        version="1.0.0",
        summary="Least spacing and end and edge distances of nails, bolts, dowels and axially loaded screws in timber at any angle to the grain.",
        keywords=(
            "spacing",
            "end distance",
            "edge distance",
            "nail",
            "bolt",
            "dowel",
            "screw",
            "间距",
            "端距",
            "边距",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "connection",
            "木结构",
            "连接",
        ),
        inputs=(
            Param(
                "fastener",
                "nail: also screws of up to 6 mm in shear. bolt: also thicker screws in shear. dowel. axial_screw: screws under pull.",
                kind="choice",
                choices=("nail", "bolt", "dowel", "axial_screw"),
            ),
            FASTENER_D,
            GRAIN_ANGLE,
            Param(
                "density",
                "Characteristic density of the timber. Needed for nails without predrilled holes.",
                unit="kg/m**3",
                symbol="ρ_k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=500.0,
            ),
            Param(
                "predrilled",
                "yes: the holes for nails are drilled first.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="nails driven into full timber",
            ),
            Param(
                "other_member",
                "What the nails join to the timber: timber, panel or steel. Panels and steel allow a closer spacing.",
                kind="choice",
                choices=("timber", "panel", "steel"),
                required=False,
                default="timber",
                default_reason="timber to timber",
            ),
        ),
        outputs=(
            Output("spacing_along", "Least spacing along the grain.", "mm", "a_1"),
            Output("spacing_across", "Least spacing across the grain.", "mm", "a_2"),
            Output("loaded_end", "Least distance to a loaded end.", "mm", "a_3t"),
            Output("unloaded_end", "Least distance to an unloaded end.", "mm", "a_3c"),
            Output("loaded_edge", "Least distance to a loaded edge.", "mm", "a_4t"),
            Output("unloaded_edge", "Least distance to an unloaded edge.", "mm", "a_4c"),
        ),
        formulas=(
            "nails, ρ_k ≤ 420: a_1 = (5 + 5·cos α)·d, from 5 mm (5 + 7·cos α)·d, a_2 = 5·d",
            "a_3t = (10 + 5·cos α)·d, a_3c = 10·d, a_4c = 5·d",
            "a_4t = (5 + 2·sin α)·d, from 5 mm (5 + 5·sin α)·d",
            "nails, ρ_k > 420: a_1 = (7 + 8·cos α)·d, a_2 = 7·d, a_3t = (15 + 5·cos α)·d",
            "a_3c = 15·d, a_4t = (7 + 2·sin α)·d, from 5 mm (7 + 5·sin α)·d, a_4c = 7·d",
            "nails, predrilled: a_1 = (4 + cos α)·d, a_2 = (3 + sin α)·d, a_3t = (7 + 5·cos α)·d",
            "a_3c = 7·d, a_4t = (3 + 2·sin α)·d, from 5 mm (3 + 4·sin α)·d, a_4c = 3·d",
            "bolts: a_1 = (4 + cos α)·d, a_2 = 4·d, a_3c = max(4, 1 + 6·sin α)·d",
            "dowels: a_1 = (3 + 2·cos α)·d, a_2 = 3·d, a_3c = max(a_3t·sin α, 3·d)",
            "both: a_3t = max(7·d, 80 mm), a_4t = max(3, 2 + 2·sin α)·d, a_4c = 3·d",
            "screws under pull: a_1 = 7·d, a_2 = 5·d, ends 10·d, edges 4·d",
        ),
        assumptions=(
            "The angle is the acute one between the force and the grain; the end or edge that the force points to is the loaded one.",
            "For screws under pull the end and edge distances go to the centre of the thread.",
        ),
        limitations=(
            EC5_SCOPE,
            "Plywood has smaller edges for nails (8.3.1.3).",
            "Timber above 500 kg/m³ always needs predrilled holes.",
        ),
        sources=(en1995("8.3.1, 8.5.1, 8.6, 8.7.2, Tables 8.2, 8.4, 8.5 and 8.6", "Least distances."),),
        related=(
            "mechanical/J-7201",
            "mechanical/J-7203",
            "mechanical/J-7206",
            "mechanical/J-7207",
            "mechanical/J-7208",
        ),
        formula=_formula,
    )
)
