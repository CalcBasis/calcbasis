"""mechanical/A-6203 — hollow-end rivets (US 1967)."""

from __future__ import annotations

from math import pi

from calcbasis import Calculation, Output, Param, register

from ._aa1967 import AA_NOTE, aa1967
from ._en1999 import EPS, load, outside, passes, positive

CALC_ID = "mechanical/A-6203"


def _formula(v, ctx):
    diameter, planes, count = v["diameter"], v["shear_planes"], v["rivets"]
    need_solid = 0.25 * diameter
    if v["cavity_distance"] < need_solid * (1.0 - EPS):
        raise outside(
            CALC_ID,
            "the hollow end begins too close to the shear plane.",
            "Use a longer solid part, or strength values from tests.",
        )
    if v["tension"] > 0.0:
        ctx.warn("tension", "Hollow-end rivets are not meant for places with noticeable tension.")
    edge = v["edge_distance"]
    if edge < 1.5 * diameter * (1.0 - EPS):
        raise outside(
            CALC_ID, "the edge distance is below 1.5 times the diameter.", "Move the rivets away from the edge."
        )
    share = min(1.0, edge / (2.0 * diameter))
    shear = v["shear_stress"] * pi / 4.0 * diameter**2 * planes / 1.0e3
    bearing = share * v["bearing_stress"] * diameter * v["thickness"] / 1.0e3
    single = min(shear, bearing)
    out = {
        "shear_load": shear,
        "bearing_load": bearing,
        "allowable_load": single * count,
        "least_solid_length": need_solid,
        "edge_factor": share,
    }
    out["utilization"] = v["force"] / out["allowable_load"]
    passes(ctx, out["utilization"], "The joint")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hollow-end aluminium rivets in shear (US specification 1967)",
        version="1.0.0",
        summary=(
            "Allowable load of semi-tubular rivets in aluminium, which count as solid if the cavity ends "
            "far enough from the shear plane, by the US specification of 1967."
        ),
        keywords=(
            "semi-tubular rivet aluminium shear strength",
            "hollow end rivet aluminum allowable load",
            "Aluminum Association 1967 5.1.13 rivets",
            "美标 1967 半空心铆钉 铝",
            "空心端铆钉 抗剪 剪切面 距离",
        ),
        inputs=(
            positive("diameter", "Diameter of the rivet hole.", "mm", "d"),
            positive(
                "cavity_distance",
                (
                    "Distance from the shear plane to the bottom of the cavity. With two shear planes take the "
                    "nearer one."
                ),
                "mm",
                "c",
            ),
            positive(
                "shear_stress", "Allowable shear stress of a solid rivet of this alloy, table 5.1.1b.", "MPa", "F_s"
            ),
            positive("bearing_stress", "Allowable bearing stress of the sheet, table 5.1.1a.", "MPa", "F_br"),
            positive("thickness", "Smaller total thickness of the sheets that push one way.", "mm", "t"),
            positive(
                "edge_distance",
                "Distance from the centre of the rivet to the edge in the direction of the force.",
                "mm",
                "e",
            ),
            Param(
                "shear_planes",
                "Number of shear planes.",
                kind="integer",
                symbol="m",
                hard_min=1,
                hard_max=2,
                default=1,
                default_reason="Single lap.",
            ),
            Param(
                "rivets",
                "Number of rivets.",
                kind="integer",
                symbol="n",
                hard_min=1,
                hard_max=1000,
                default=1,
                default_reason="Load of one rivet.",
            ),
            load("force", "Working load of the joint.", "kN", "P", default=0.0, default_reason="Allowable load only."),
            load("tension", "Tension along the rivets.", "kN", "P_t", default=0.0, default_reason="None."),
        ),
        outputs=(
            Output("allowable_load", "Allowable load of the joint.", "kN", "P_a"),
            Output("utilization", "Load over allowable load; at most 1.", "1", "U"),
            Output("shear_load", "Allowable load of one rivet in shear.", "kN", "P_s"),
            Output("bearing_load", "Allowable load of the sheet at one rivet.", "kN", "P_b"),
            Output("least_solid_length", "Least distance from the shear plane to the cavity.", "mm", "c_min"),
            Output("edge_factor", "Factor for a short edge distance.", "1", "k_e"),
        ),
        formulas=(
            "c ≥ c_min = 0.25·d: the rivet counts as solid",
            "P_s = F_s·π·d²/4·m",
            "P_b = k_e·F_br·d·t, k_e = e/(2·d) ≤ 1, e ≥ 1.5·d",
            "P_a = n·min(P_s, P_b)",
            "U = P/P_a",
        ),
        assumptions=("All rivets carry the same load.",),
        limitations=(
            AA_NOTE,
            (
                "Blind rivets need the values and hole sizes of their maker. Lockbolts count as bolts if the "
                "shank and the bearing areas are not smaller than those of a bolt."
            ),
            "The net section and block tearing of the sheets are separate checks.",
        ),
        sources=(aa1967("5.1.11 to 5.1.15", "Rivets with a hollow end and edge distances."),),
        related=(
            "mechanical/A-6201",
            "mechanical/A-6202",
        ),
        formula=_formula,
    )
)
