"""mechanical/A-6107 — long, packed and single lap bolted joints in aluminium (EN 1999-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import (
    EN_NOTE,
    GAMMA_2,
    ULTIMATE,
    between,
    choice,
    en1999,
    load,
    need,
    optional,
    passes,
    positive,
)

CALC_ID = "mechanical/A-6107"


def _formula(v, ctx):
    count, size = v["bolts"], v["diameter"]
    long = between(1.0 - (v["joint_length"] - 15.0 * size) / (200.0 * size), 0.75, 1.0)
    pack = v["packing"]
    packed = min(1.0, 9.0 * size / (8.0 * size + 3.0 * pack)) if pack > size / 3.0 else 1.0
    shear, bearing = long * packed * v["shear_resistance"], v["bearing_resistance"]
    out = {}
    if v["single_lap_one_row"] == "yes":
        cap = (
            1.5
            * need(v, "ultimate_strength", "A single lap joint")
            * size
            * need(v, "thickness", "A single lap joint")
            / v["gamma_m2"]
            / 1.0e3
        )
        out["bearing_cap"] = cap
        bearing = min(bearing, cap)
    total = count * min(shear, bearing)
    use = v["force"] / total
    passes(ctx, use, "The joint")
    return {
        "utilization": use,
        "resistance": total,
        "long_joint_factor": long,
        "packing_factor": packed,
        "reduced_shear": shear,
        "bearing_used": bearing,
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Long, packed and single lap bolted joints in aluminium (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Resistance of a group of bolts in an aluminium joint with the reductions of Eurocode 9 for "
            "long joints, thick packing plates and single lap joints with one bolt row."
        ),
        keywords=(
            "long joint reduction bolts aluminium",
            "packing plate shear reduction bolts aluminum",
            "single lap joint one bolt row bearing EN 1999 8.5.12",
            "铝合金 螺栓 长接头 折减",
            "欧标 铝合金 填板 单剪搭接 螺栓群",
        ),
        inputs=(
            load("force", "Design force on the joint.", "kN", "F_Ed"),
            positive("bolts", "Number of bolts that share the force.", "1", "n", whole=True),
            positive("diameter", "Bolt diameter.", "mm", "d", metric_thread=True),
            load("joint_length", "Distance between the centres of the end bolts along the force.", "mm", "L_j"),
            load(
                "packing",
                "Total thickness of the packing plates.",
                "mm",
                "t_p",
                default=0.0,
                default_reason="No packing.",
            ),
            positive("shear_resistance", "Shear resistance of one bolt (A-6101).", "kN", "F_v,Rd"),
            positive("bearing_resistance", "Bearing resistance of one bolt (A-6101).", "kN", "F_b,Rd"),
            choice(
                "single_lap_one_row",
                "yes for flats joined on one side only with one row of bolts across the force.",
                "no",
                "yes",
                default="no",
                default_reason="More rows or two shear planes.",
            ),
            positive("thickness", "Single lap: thickness of the thinner part.", "mm", "t", required=False),
            optional(ULTIMATE),
            GAMMA_2,
        ),
        outputs=(
            Output("utilization", "Load over resistance; at most 1.", "1", "U"),
            Output("resistance", "Resistance of the group.", "kN", "F_Rd"),
            Output("long_joint_factor", "Factor for the length of the joint.", "1", "β_Lf"),
            Output("packing_factor", "Factor for packing.", "1", "β_p"),
            Output("reduced_shear", "Shear resistance of one bolt with both factors.", "kN", "F_v,red"),
            Output("bearing_used", "Bearing resistance of one bolt that counts.", "kN", "F_b"),
            Output("bearing_cap", "Bearing limit in a single lap joint.", "kN", "F_b,1"),
        ),
        formulas=(
            "β_Lf = 1 − (L_j − 15·d)/(200·d), between 0.75 and 1",
            "β_p = 9·d/(8·d + 3·t_p) for t_p > d/3, otherwise 1",
            "F_v,red = β_Lf·β_p·F_v,Rd",
            "single lap with one row: F_b ≤ F_b,1 = 1.5·f_u·d·t/γ_M2",
            "F_Rd = n·min(F_v,red; F_b), U = F_Ed/F_Rd",
        ),
        assumptions=("All bolts are alike and carry the same force.",),
        limitations=(
            EN_NOTE,
            (
                "In a single lap joint with one row the bolts need washers under head and nut, and single "
                "rivets are not allowed."
            ),
            "For double shear with packing on both sides enter the thickness of the thicker packing.",
            (
                "The length reduction does not apply where the force enters evenly along the joint, such as web "
                "to flange."
            ),
        ),
        sources=(en1999("8.5.11 to 8.5.13", "Long joints, single lap joints and fasteners through packings."),),
        related=(
            "mechanical/A-6101",
            "mechanical/A-6105",
            "mechanical/A-6106",
        ),
        formula=_formula,
    )
)
