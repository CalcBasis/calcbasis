"""mechanical/L-1215 — forklift axle loads, EN 1991-1-1 6.3.2.3, Tables 6.5 and 6.6."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb_live_sources import en1991_1_1

CALC_ID = "mechanical/L-1215"
FL = {  # net weight kN, hoisting load kN, axle load Qk kN, width a m, width b m, length l m
    "FL1": (21.0, 10.0, 26.0, 0.85, 1.00, 2.60),
    "FL2": (31.0, 15.0, 40.0, 0.95, 1.10, 3.00),
    "FL3": (44.0, 25.0, 63.0, 1.00, 1.20, 3.30),
    "FL4": (60.0, 40.0, 90.0, 1.20, 1.40, 4.00),
    "FL5": (90.0, 60.0, 140.0, 1.50, 1.90, 4.60),
    "FL6": (110.0, 80.0, 170.0, 1.80, 2.30, 5.10),
}
PHI = {"pneumatic": 1.40, "solid": 2.00}


def _formula(v, ctx):
    w, lift, q, a, b, length = FL[v["forklift_class"]]
    phi = PHI[v["tyres"]]
    ctx.warn(
        "layout", "Arrange Qk and Qk,dyn as in Figure 6.1; no dynamic factor on the horizontal load (6.3.2.3(7) note)."
    )
    return {"axle_load": q, "dynamic_factor": phi, "dynamic_axle_load": phi * q, "wheel_load": phi * q / 2,
            "horizontal_load": 0.3 * q, "net_weight": w, "hoisting_load": lift, "axle_track": a,
            "overall_width": b, "overall_length": length}  # fmt: skip


register(
    Calculation(
        id=CALC_ID,
        name="Forklift axle loads, classes FL1 to FL6 (EN 1991-1-1)",
        version="1.0.0",
        summary=(
            "Characteristic axle load Qk for forklift classes FL1 to FL6 (EN 1991-1-1 Tables 6.5 and 6.6), "
            "the dynamic axle load φQk with φ = 1.40 for pneumatic and 2.00 for solid tyres, and the horizontal "
            "load of 30 % of Qk from acceleration and braking (6.3.2.3)."
        ),
        keywords=("EN 1991-1-1", "forklift", "FL1", "axle load", "叉车荷载", "叉车轴荷载", "工业楼面", "活荷载"),
        inputs=(
            Param(
                "forklift_class",
                "FL1 to FL6 by net weight 21, 31, 44, 60, 90, 110 kN.",
                kind="choice",
                choices=tuple(FL),
            ),  # fmt: skip
            Param("tyres", "pneumatic or solid tyres.", kind="choice", choices=tuple(PHI)),
        ),
        outputs=(
            Output("dynamic_axle_load", "Dynamic characteristic axle load.", "kN", "Q_{k,dyn}"),
            Output("wheel_load", "Dynamic load per wheel.", "kN", "Q_{k,dyn}/2"),
            Output("horizontal_load", "Horizontal load from acceleration and braking.", "kN", "0.3 Q_k"),
            Output("axle_load", "Static axle load.", "kN", "Q_k", intermediate=True),
            Output("dynamic_factor", "Dynamic magnification factor.", "1", "φ", intermediate=True),
            Output("net_weight", "Net weight of the class.", "kN", "W", intermediate=True),
            Output("hoisting_load", "Hoisting load of the class.", "kN", "Q_h", intermediate=True),
            Output("axle_track", "Width of axle a.", "m", "a", intermediate=True),
            Output("overall_width", "Overall width b.", "m", "b", intermediate=True),
            Output("overall_length", "Overall length l.", "m", "l", intermediate=True),
        ),
        formulas=("Q_{k,dyn} = φ Q_k, φ = 1.40 (pneumatic), 2.00 (solid)", "H = 0.30 Q_k"),
        assumptions=("Distributed loads in storage areas are taken per category E (L-1202).",),
        limitations=("Forklifts above 110 kN net weight need a more accurate analysis (6.3.2.3(5)).",),
        sources=(
            en1991_1_1(
                "6.3.2.3, Tables 6.5 and 6.6, expression (6.3), 6.3.2.3(7)",
                "FL1 to FL6: net weight 21/31/44/60/90/110 kN, hoisting load 10/15/25/40/60/80 kN, a "
                "0.85/0.95/1.00/1.20/1.50/1.80 m, b 1.00/1.10/1.20/1.40/1.90/2.30 m, l 2.60/3.00/3.30/4.00/"
                "4.60/5.10 m; Qk 26/40/63/90/140/170 kN; φ 1.40 pneumatic, 2.00 solid; horizontal 30 % of "
                "Qk. Read from a public PDF copy.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-1202", "mechanical/L-1217"),
        formula=_formula,
    )
)
