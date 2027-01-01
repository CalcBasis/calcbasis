"""mechanical/A-6204 — bolted aluminium joints: bolt shear, bearing and block shear (Aluminum Design Manual 2020)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Source, register

from ._adm2020 import (
    ADM_NOTE,
    METHOD,
    TENSILE_ULTIMATE,
    TENSION_FACTOR,
    available,
    errata_may,
    lecture_basis,
    optional_load,
)
from ._en1999 import EPS, bad, need, outside, passes, positive

CALC_ID = "mechanical/A-6204"
SHEAR = 0.6  # shear over tensile strength
ROUND_HOLE = 2.0
STATES = ("bolt_shear", "bearing", "block_shear")


def _formula(v, ctx):
    size, count, method = v["diameter"], v["bolts"], v["method"]
    edge = v["edge_distance"]
    if edge < 2.0 * size * (1.0 - EPS):
        raise outside(
            CALC_ID,
            "the bearing strength holds for an edge distance of at least two bolt diameters.",
            "Move the bolts further from the edge, or take the reduced strength from your copy of the manual.",
        )
    tensile = v["tensile_ultimate"]
    shear_area = v["shear_area"]
    nominal = {
        "bolt_shear": count * v["shear_planes"] * shear_area * v["bolt_shear_ultimate"],
        "bearing": count * ROUND_HOLE * size * v["thickness"] * tensile,
    }
    ready = {
        "bolt_shear": available(nominal["bolt_shear"], "fastener", method) / 1.0e3,
        "bearing": available(nominal["bearing"], "rupture", method) / 1.0e3,
    }
    out = {"bolt_shear": ready["bolt_shear"], "bearing": ready["bearing"]}
    if v["gross_shear_area"] is not None:
        why = "Block shear"
        net, pull = need(v, "net_shear_area", why), need(v, "net_tension_area", why)
        gross = v["gross_shear_area"]
        if net > gross * (1.0 + EPS):
            raise bad("The net shear area is above the gross one.", "Check the two areas.")
        mean = (net + gross) / 2.0
        block = SHEAR * tensile * mean + tensile * pull / v["tension_factor"]
        ready["block_shear"] = available(block, "rupture", method) / 1.0e3
        out |= {"mean_shear_area": mean, "block_shear": ready["block_shear"]}
    else:
        ctx.warn("block_shear_open", "Block shear is not checked. Enter the three areas of the block.")
    governing = min(ready, key=ready.get)
    out |= {
        "available_strength": ready[governing],
        "governing": 1 + STATES.index(governing),
        "bolt_strength": min(ready["bolt_shear"], ready["bearing"]) / count,
    }
    if v["force"] is not None:
        out["utilization"] = v["force"] / ready[governing]
        passes(ctx, out["utilization"], "The joint")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bolted aluminium joint: bolt shear, bearing and block shear (US manual 2020)",
        version="1.0.0",
        summary=(
            "Available strength of a bolted joint in aluminium for shear of the bolts, bearing on the holes and tearing out of "
            "a block, by the Aluminum Design Manual 2020."
        ),
        keywords=(
            "ADM 2020 block shear aluminum average net gross shear area",
            "aluminum bolted joint allowable strength US",
            "aluminum bolt bearing 2 D t Ftu",
            "美标 铝合金 螺栓连接 承压",
            "美标 铝合金 块状剪切 ADM 2020",
        ),
        inputs=(
            METHOD,
            positive("diameter", "Nominal diameter of the bolts.", "mm", "D", metric_thread=True),
            positive("bolts", "Number of bolts in the joint.", "1", "n", whole=True),
            positive(
                "shear_planes",
                "Shear planes of one bolt.",
                "1",
                "n_s",
                whole=True,
                hard_max=2.0,
                default=1,
                default_reason="A simple lap joint.",
            ),
            positive(
                "shear_area",
                "Area of one bolt in the shear plane: root area if the thread lies there, otherwise the shank.",
                "mm**2",
                "A_b",
            ),
            positive("bolt_shear_ultimate", "Shear strength of the bolt metal.", "MPa", "F_sb"),
            positive("thickness", "Thickness of the part that bears on the bolts, the weaker side.", "mm", "t"),
            TENSILE_ULTIMATE,
            positive("edge_distance", "Bolt centre to the edge in the direction of the force.", "mm", "d_e"),
            positive("gross_shear_area", "Block: gross area along the shear lines.", "mm**2", "A_gv", required=False),
            positive(
                "net_shear_area", "Block: the same area after taking off the holes.", "mm**2", "A_nv", required=False
            ),
            positive(
                "net_tension_area", "Block: net area of the line that is pulled apart.", "mm**2", "A_nt", required=False
            ),
            TENSION_FACTOR,
            optional_load("force", "Force on the joint: service load for asd, factored load for lrfd.", "kN", "P"),
        ),
        outputs=(
            Output("available_strength", "Available strength of the joint.", "kN", "R_a"),
            Output("governing", "What decides: 1 bolt shear, 2 bearing, 3 block shear.", "1", "g"),
            Output("bolt_shear", "Available strength for shear of all bolts.", "kN", "R_1"),
            Output("bearing", "Available strength for bearing on all holes.", "kN", "R_2"),
            Output("block_shear", "Available strength for tearing out of the block.", "kN", "R_3"),
            Output("bolt_strength", "Available strength of one bolt without block shear.", "kN", "r_a"),
            Output("utilization", "Force over available strength.", "1", "U"),
            Output("mean_shear_area", "Mean of the gross and net shear areas.", "mm**2", "A_v", intermediate=True),
        ),
        formulas=(
            "R_1 = n·n_s·A_b·F_sb/2.34 (asd), 0.65·n·n_s·A_b·F_sb (lrfd)",
            "R_2 = n·2·D·t·F_tu/1.95 (asd), 0.75·n·2·D·t·F_tu (lrfd), for d_e ≥ 2·D",
            "A_v = (A_gv + A_nv)/2",
            "R_3 = (0.6·F_tu·A_v + F_tu·A_nt/k_t)/1.95 (asd), 0.75·(…) (lrfd)",
            "R_a = min(R_1, R_2, R_3), r_a = min(R_1, R_2)/n",
            "U = P/R_a",
        ),
        assumptions=(
            ADM_NOTE,
            "All bolts carry the same force.",
            "Bearing of 2·F_tu follows from the allowable stresses printed for two alloys.",
            "Dividing the pulled part of the block by k_t is on the safe side. The article does not name this factor.",
        ),
        limitations=(
            "The text of the bolt section itself was not available. The rules come from the sources below.",
            "Check the net section of the member as well, with A-2302 or A-2003.",
            "Spacing of the bolts, slotted holes, thick packing and bolts in tension are not covered.",
            "Within 25 mm of a weld use the welded strengths.",
        ),
        sources=(
            Source(
                title="The 2020 Aluminum Design Manual (J. R. Kissell), on the Aluminum Design Manual 2020",
                publisher="STRUCTURE magazine",
                url="https://www.structuremag.org/article/the-2020-aluminum-design-manual/",
                license_status="method_cited",
                section="Block shear strength",
                note="The block shear rule. Method cited; text not reproduced. Read online on 2026-12-25.",
            ),
            lecture_basis("Slides 51 and 67", "Shear strength, safety and resistance factors."),
            errata_may("Tables 2-23 and 2-24", "Allowable bearing stresses for 6351-T6 and 7005-T53."),
        ),
        related=("mechanical/A-1112", "mechanical/A-6205", "mechanical/A-6106"),
        formula=_formula,
    )
)
