"""mechanical/B-29 — friction-type high-strength bolts to GB 50017."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from .._gb import GB_50017

_HOLE_FACTOR = {"standard": 1.0, "oversized": 0.85, "slot_across": 0.7, "slot_along": 0.6}


def _formula(v, ctx):
    preload, bolts = v["bolt_pretension"], v["bolts"]
    k = _HOLE_FACTOR[v["hole_type"]]
    shear = 0.9 * k * v["friction_planes"] * v["slip_coefficient"] * preload
    tension = 0.8 * preload
    out = {
        "shear_capacity_per_bolt": shear,
        "tension_capacity_per_bolt": tension,
        "shear_capacity": shear * bolts,
        "hole_factor": k,
    }
    ratios = []
    if v["shear_force"] is not None:
        out["shear_utilization"] = v["shear_force"] / (shear * bolts)
        ratios.append(out["shear_utilization"])
    if v["tension_force"] is not None:
        out["tension_utilization"] = v["tension_force"] / (tension * bolts)
        ratios.append(out["tension_utilization"])
    if len(ratios) == 2:
        out["combined_utilization"] = ratios[0] + ratios[1]
        ratios.append(out["combined_utilization"])
    if ratios and max(ratios) > 1.0:
        ctx.warn(
            "capacity_exceeded", f"The connection does not carry the forces given: largest ratio {max(ratios):.2f}."
        )
    return out


register(
    Calculation(
        id="mechanical/B-29",
        name="Friction-type high-strength bolts (GB 50017)",
        version="1.1.0",
        summary=(
            "Design capacity of high-strength bolts in a friction-type connection to the Chinese steel design "
            "standard GB 50017: shear carried by friction, tension, and the linear combined check, per bolt and "
            "for a group of bolts that share the load equally. The bolt pretension P and the slip coefficient μ "
            "of the faying surfaces come from the tables of the standard and are inputs."
        ),
        keywords=(
            "GB 50017",
            "钢结构设计标准",
            "摩擦型高强度螺栓",
            "抗滑移系数",
            "预拉力",
            "孔型系数",
            "friction type high strength bolt",
            "slip coefficient",
            "Chinese steel code",
        ),  # fmt: skip
        inputs=(
            Param(
                "bolt_pretension",
                "Design pretension P of one bolt, for its size and grade (8.8 or 10.9).",
                unit="N",
                symbol="P",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "slip_coefficient",
                "Slip coefficient μ of the faying surfaces for the surface treatment and steel grade. No default.",
                symbol="μ",
                hard_min=0.05,
                hard_max=1.0,
                soft_min=0.2,
                soft_max=0.5,
                range_reason="The standard gives values between about 0.25 and 0.45.",
            ),
            Param(
                "hole_type",
                "standard: standard holes. oversized: oversized round holes. slot_across: slotted holes with the "
                "force across the slot. slot_along: slotted holes with the force along the slot. No default.",
                kind="choice",
                choices=("standard", "oversized", "slot_across", "slot_along"),
            ),
            Param(
                "friction_planes",
                "Number of friction planes n_f.",
                symbol="n_f",
                default=1.0,
                default_reason="One friction plane, the lower capacity.",
                hard_min=1.0,
                hard_max=6.0,
                whole=True,
            ),
            Param(
                "bolts",
                "Number of bolts that share the load.",
                symbol="n",
                default=1.0,
                default_reason="Result for a single bolt.",
                hard_min=1.0,
                hard_max=1000.0,
                whole=True,
            ),
            Param(
                "shear_force",
                "Design shear force on the bolts given, in total.",
                unit="N",
                symbol="N_v",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "tension_force",
                "Design tension on the bolts given, in total.",
                unit="N",
                symbol="N_t",
                required=False,
                hard_min=0.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("shear_capacity", "Shear capacity of all bolts.", "N"),
            Output("shear_capacity_per_bolt", "N_v^b of one bolt.", "N", "N_vb"),
            Output("tension_capacity_per_bolt", "N_t^b = 0.8 · P.", "N", "N_tb"),
            Output("shear_utilization", "N_v / (n · N_v^b).", "1"),
            Output("tension_utilization", "N_t / (n · N_t^b).", "1"),
            Output(
                "combined_utilization",
                "N_v/N_v^b + N_t/N_t^b per bolt, the forces shared equally: shear_utilization + tension_utilization.",
                "1",
            ),
            Output("hole_factor", "Hole type factor k.", "1", "k", intermediate=True),
        ),
        formulas=(
            "N_vb = 0.9 · k · n_f · μ · P",
            "k = 1.0 (standard holes), 0.85 (oversized), 0.7 (slot across the force), 0.6 (slot along the force)",
            "N_tb = 0.8 · P",
            "N_v / N_vb + N_t / N_tb ≤ 1",
        ),
        assumptions=("All bolts are pretensioned to P and share shear and tension equally.",),
        limitations=(
            "The tables of pretension and slip coefficient are not built in.",
            "The reduction for long joints is not applied.",
            "The net section of the plates (with the allowance for force transferred ahead of the hole) is not "
            "checked.",
        ),
        sources=(GB_50017,),
        related=("mechanical/B-28", "mechanical/B-19", "mechanical/B-24"),
        formula=_formula,
    )
)
