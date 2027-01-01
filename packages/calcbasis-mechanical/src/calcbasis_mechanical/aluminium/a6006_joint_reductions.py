"""mechanical/A-6006 — reductions for long, packed and one-sided bolted joints in aluminium (GB 50429-2007)."""

from __future__ import annotations

from math import ceil

from calcbasis import Calculation, Output, register

from ._gb50429 import EPS, GB_NOTE, bad, choice, gb50429, load, need, passes, positive

CALC_ID = "mechanical/A-6006"


def _formula(v, ctx):
    rivet, hole = v["fastener"] == "rivet", v["hole_diameter"]
    if rivet:
        size = hole
        if v["one_sided"] == "yes":
            raise bad("Rivets are not allowed in a joint with a plate on one side only.", "Use bolts with washers.")
    else:
        size = need(v, "bolt_diameter", "A bolt")
        if size > hole * (1.0 + EPS):
            raise bad("The bolt is thicker than its hole.", "Check the diameters.")
    relative = v["joint_length"] / hole
    long = 1.0 if relative <= 15.0 else max(0.7, 1.1 - relative / 150.0)
    pack = v["packing_thickness"]
    packed = 9.0 * size / (8.0 * size + 3.0 * pack) if pack > size / 3.0 else 1.0
    extra = 1.1 if v["one_sided"] == "yes" else 1.0
    each = long * packed * v["resistance"]
    needed = max(2, ceil(extra * v["force"] / each - 1.0e-9))
    out = {
        "reduced_resistance": each,
        "needed_count": float(needed),
        "length_factor": long,
        "packing_factor": packed,
        "count_factor": extra,
        "relative_length": relative,
    }
    if v["count"] is not None:
        use = extra * v["force"] / (v["count"] * each)
        out["utilization"] = use
        passes(ctx, use, "The joint")
        if v["count"] < 2:
            ctx.warn("one_fastener", "The code asks for at least two fasteners at each end.")
    if v["grip"] is not None:
        out["grip_ratio"] = v["grip"] / size
        if v["grip"] > 4.5 * size * (1.0 + EPS):
            ctx.warn("grip_too_long", "The parts are thicker together than 4.5 times the fastener: it bends too much.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Long, packed and one-sided joints in aluminium (GB 50429)",
        version="1.0.0",
        summary=(
            "Reduced resistance of a bolt or rivet in a long aluminium joint, with packing plates, or with a plate on "
            "one side only, and the number of fasteners needed, by GB 50429-2007."
        ),
        keywords=(
            "long joint reduction factor aluminium",
            "packing plate bolt reduction aluminum",
            "single lap joint extra bolts aluminium",
            "铝合金 螺栓 长连接 折减系数",
            "铝合金 填板 螺栓 折减",
            "单面连接 螺栓数量 增加",
        ),
        inputs=(
            choice("fastener", "Bolt or aluminium rivet.", "bolt", "rivet"),
            load("force", "Force of the joint along its length.", "kN", "N"),
            positive("resistance", "Shear resistance of one fastener without reductions (A-6001).", "kN", "N_R"),
            load("joint_length", "Distance between the first and the last fastener along the force.", "mm", "l_1"),
            positive("hole_diameter", "Diameter of the hole.", "mm", "d_0"),
            positive("bolt_diameter", "Diameter of the bolt.", "mm", "d", required=False, metric_thread=True),
            load(
                "packing_thickness",
                "Thickness of the packing plate between the parts.",
                "mm",
                "t_p",
                default=0.0,
                default_reason="No packing plate.",
            ),
            choice("one_sided", "yes for a lap joint or a splice plate on one side only.", "no", "yes"),
            positive("count", "Number of fasteners at this end.", "1", "n", whole=True, required=False),
            positive("grip", "Total thickness that the fastener holds together.", "mm", "t_g", required=False),
        ),
        outputs=(
            Output("reduced_resistance", "Resistance of one fastener with reductions.", "kN", "N_Rr"),
            Output("needed_count", "Number of fasteners needed, at least 2.", "1", "n_req"),
            Output("utilization", "Utilization with the number given.", "1", "U"),
            Output("length_factor", "Factor for a long joint.", "1", "β_l", intermediate=True),
            Output("packing_factor", "Factor for the packing plate.", "1", "β_p", intermediate=True),
            Output("count_factor", "Factor on the number for a joint on one side.", "1", "k_1", intermediate=True),
            Output("relative_length", "Length of the joint over the hole diameter.", "1", "r_l", intermediate=True),
            Output("grip_ratio", "Grip over the diameter of the fastener.", "1", "r_g", intermediate=True),
        ),
        formulas=(
            "r_l = l_1/d_0; β_l = 1 for r_l ≤ 15, 1.1 − r_l/150 ≥ 0.7 above",
            "β_p = 9·d_f/(8·d_f + 3·t_p) for t_p > d_f/3, otherwise 1; d_f = d (bolt), d_0 (rivet)",
            "N_Rr = β_l·β_p·N_R",
            "n_req = k_1·N/N_Rr, rounded up, at least 2; k_1 = 1.1 on one side, 1 otherwise",
            "U = k_1·N/(n·N_Rr); r_g = t_g/d_f ≤ 4.5",
        ),
        assumptions=("Both factors apply together if the joint is long and packed.",),
        limitations=(
            GB_NOTE,
            "The factor for the length does not apply where the force enters evenly along the joint, such as between "
            "the flange and web of a beam.",
            "Joints on one side need washers under the head and the nut.",
        ),
        sources=(gb50429("9.1.4 to 9.1.7 and 10.2.4, with commentary", "Long joints, packing, one side, grip."),),
        related=("mechanical/A-6001", "mechanical/A-6005", "mechanical/A-6007"),
        formula=_formula,
    )
)
