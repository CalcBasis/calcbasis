"""mechanical/C-5105 — Punching and shear of the slab of a raft with beams (GB 50007)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50007, gb55003, jgj6, positive, punching_depth_factor, shear_depth_factor
from ._raft_slab import depth_in_metres

CALC_ID = "mechanical/C-5105"
SCOPE = "Follows GB 50007-2011, 8.4.12, and JGJ 6-2011, 6.2.5."


def _formula(v, ctx):
    short, long, p = v["short_span"], v["long_span"], v["net_pressure"]
    if short > long:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: short_span must not be above long_span.",
            hint="Both run between the faces of the beams.",
        )
    h, h0 = depth_in_metres(v, CALC_ID)
    two_way = v["panel"] == "two_way"
    if h0 >= short / 2.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the slab is as deep as half of its span, so no section lies between the beams.",
            hint="Sizes of the panel are in m, thickness in mm.",
        )
    ft = 1000.0 * v["tensile_strength"]
    by_depth = shear_depth_factor(v["effective_depth"])
    result = {}
    if two_way:
        by_height = punching_depth_factor(v["height"])
        unit = 0.7 * by_height * ft
        force = p * (short - 2.0 * h0) * (long - 2.0 * h0)
        perimeter = 2.0 * (short + long - 2.0 * h0)
        most = unit * perimeter * h0
        both = short + long
        needed = (both - math.sqrt(both**2 - 4.0 * p * short * long / (p + unit))) / 4.0
        area = (short / 2.0 - h0) * ((long - 2.0 * h0) + (long - short)) / 2.0
        shear, resist = p * area, 0.7 * by_depth * ft * (long - 2.0 * h0) * h0
        punching = 100.0 * force / most
        result = {
            "punching_utilization": punching,
            "punching_force": force,
            "punching_capacity": most,
            "perimeter": perimeter,
            "needed_depth": 1000.0 * needed,
            "punching_factor": by_height,
        }
        least = max(400.0, 1000.0 * short / 14.0)
    else:
        shear, resist, punching, least = p * short / 2.0, 0.7 * by_depth * ft * h0, 0.0, 400.0
    in_shear = 100.0 * shear / resist
    if punching > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "punching_exceeded",
            f"Punching uses {punching:.4g} % of the capacity. The effective depth must be {result['needed_depth']:.4g} mm.",
        )
    if in_shear > 100.0 * (1.0 + 1e-9):
        ctx.warn("shear_too_high", f"The shear uses {in_shear:.4g} % of the capacity: make the slab thicker.")
    if 1000.0 * h < least * (1.0 - 1e-9):
        ctx.warn("slab_too_thin", f"The slab must be at least {least:.4g} mm thick (8.4.12).")
    return {
        "utilization": max(punching, in_shear),
        "shear_utilization": in_shear,
        "shear": shear,
        "shear_capacity": resist,
        "shear_factor": by_depth,
        "least_height": least,
        **result,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Punching and shear of the slab of a raft with beams (GB 50007)",
        version="1.0.0",
        summary="Punching and shear of the slab between the beams of a raft, the effective depth that punching needs, and the smallest thickness, to GB 50007-2011, 8.4.12.",
        keywords=(
            "beam and slab raft",
            "raft slab punching",
            "slab between beams",
            "slab shear",
            "needed depth",
            "梁板式筏基",
            "底板冲切",
            "底板受剪",
            "双向板",
            "单向板",
            "板厚",
            "GB 50007",
        ),
        inputs=(
            Param(
                "panel",
                "two_way: the slab spans both ways between the beams. one_way: it spans the short way.",
                kind="choice",
                choices=("two_way", "one_way"),
                default="two_way",
                default_reason="panels of a raft usually span both ways",
            ),
            positive(
                "net_pressure",
                "Net design pressure of the ground, without the weight of the raft and of the fill on it.",
                "kPa",
                "p_n",
            ),
            positive("short_span", "Clear short side of the panel, between the faces of the beams.", "m", "l_n1"),
            positive("long_span", "Clear long side of the panel.", "m", "l_n2"),
            positive("height", "Thickness of the raft.", "mm", "h"),
            positive("effective_depth", "Effective depth of the raft.", "mm", "h_0"),
            positive("tensile_strength", "Design tensile strength of the concrete (GB/T 50010).", "MPa", "f_t"),
        ),
        outputs=(
            Output("utilization", "Larger one of both utilizations.", "percent", "η"),
            Output("shear_utilization", "Shear over the capacity.", "percent", "η_s"),
            Output("punching_utilization", "Punching force over the capacity.", "percent", "η_p"),
            Output("punching_force", "Pressure inside the cone at 45 degrees.", "kN", "F_l"),
            Output("punching_capacity", "Punching capacity.", "kN", "R_p"),
            Output("perimeter", "Length of the critical section at h_0/2 from the beams.", "m", "u_m"),
            Output("needed_depth", "Effective depth that punching needs.", "mm", "h_0n"),
            Output("shear", "Design shear on the section beside the long beam; for one_way per metre.", "kN", "V_s"),
            Output("shear_capacity", "Shear that this section carries.", "kN", "V_R"),
            Output("least_height", "Smallest thickness of the slab.", "mm", "h_min"),
            Output("punching_factor", "Factor for thick slabs in punching.", "1", "β_hp"),
            Output("shear_factor", "Factor for thick slabs in shear.", "1", "β_hs"),
        ),
        formulas=(
            "F_l = p_n·(l_n1 − 2·h_0)·(l_n2 − 2·h_0)",
            "R_p = 0.7·β_hp·f_t·u_m·h_0, u_m = 2·(l_n1 + l_n2 − 2·h_0)",
            "h_0n = (s − √(s² − 4·p_n·l_n1·l_n2/(p_n + 0.7·β_hp·f_t)))/4, s = l_n1 + l_n2",
            "two_way: V_s = p_n·(l_n1/2 − h_0)·(2·l_n2 − l_n1 − 2·h_0)/2",
            "two_way: V_R = 0.7·β_hs·f_t·(l_n2 − 2·h_0)·h_0",
            "one_way: V_s = p_n·l_n1/2, V_R = 0.7·β_hs·f_t·h_0 per metre",
            "β_hs = (800/h_0)^(1/4), 800 mm ≤ h_0 ≤ 2000 mm",
            "two_way: h_min = max(400 mm, l_n1/14); one_way: h_min = 400 mm",
            "η = max(F_l/R_p, V_s/V_R)",
        ),
        assumptions=(
            "The beams are stiff and hold the slab on all four sides.",
            "The mean net pressure acts everywhere on the panel.",
        ),
        limitations=(
            SCOPE,
            "The bending of the slab and the beams needs its own check.",
            "One panel at a time. Take the largest one of each thickness.",
        ),
        sources=(
            gb50007("8.4.12 and 8.2.9, 8.2.10", "Punching, shear and thickness of the slab."),
            jgj6("6.2.5", "The same smallest thickness."),
            gb55003("6.3.3", "The slab must resist bending, punching and shear."),
        ),
        related=(
            "mechanical/C-5106",
            "mechanical/C-5104",
            "mechanical/C-4408",
            "mechanical/C-1403",
        ),
        formula=_formula,
    )
)
