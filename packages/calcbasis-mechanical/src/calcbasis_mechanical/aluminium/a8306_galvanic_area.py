"""mechanical/A-8306 — effect of the area ratio on galvanic corrosion of aluminium."""

from __future__ import annotations

from calcbasis import Calculation, Output, Source, register

from ._en1999 import passes, positive

CALC_ID = "mechanical/A-8306"


def _formula(v, ctx):
    ratio = v["cathode_area"] / v["aluminium_area"]
    known = v["measured_ratio"]
    constant = v["measured_rate"] / (1.0 + known)
    rate = constant * (1.0 + ratio)
    if not known / 10.0 <= ratio <= known * 10.0:
        ctx.warn("far_from_measurement", "The area ratio is far from the measured one. Use the result only as a trend.")
    if ratio > 1.0:
        ctx.warn(
            "large_cathode",
            "The other metal is larger than the aluminium. Paint the other metal or insulate the joint.",
        )
    out = {"corrosion_rate": rate, "area_ratio": ratio, "constant": constant, "rate_ratio": rate / v["measured_rate"]}
    if v["time"] is not None:
        out["metal_loss"] = rate * v["time"]
        if v["allowed_loss"] is not None:
            out["utilization"] = out["metal_loss"] / v["allowed_loss"]
            passes(ctx, out["utilization"], "The loss of metal")
    if v["allowed_loss"] is not None:
        out["service_time"] = v["allowed_loss"] / rate
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Galvanic corrosion of aluminium: effect of the area ratio",
        version="1.0.0",
        summary=(
            "Corrosion rate of aluminium in contact with steel or another nobler metal for a new ratio of the two areas, from "
            "one measured rate, with the loss of metal over time."
        ),
        keywords=(
            "galvanic corrosion aluminium steel area ratio",
            "cathode to anode area ratio corrosion rate",
            "bimetallic corrosion aluminium stainless steel fastener",
            "catchment principle Mansfeld Kenkel",
            "铝 钢 接触 电偶腐蚀 面积比",
            "阴阳极面积比 铝合金 腐蚀速率",
            "不锈钢螺栓 铝板 电偶腐蚀",
        ),
        inputs=(
            positive("cathode_area", "Wetted area of the nobler metal in contact.", "mm**2", "A_C"),
            positive("aluminium_area", "Wetted area of the aluminium that corrodes.", "mm**2", "A_A"),
            positive("measured_rate", "Known corrosion rate of this pair in the same surroundings.", "mm/year", "r_1"),
            positive("measured_ratio", "Area ratio (nobler metal to aluminium) for that rate.", "1", "a_1"),
            positive("time", "Time of exposure.", "year", "t", required=False),
            positive("allowed_loss", "Loss of thickness that you allow.", "mm", "s", required=False),
        ),
        outputs=(
            Output("corrosion_rate", "Corrosion rate of the aluminium for the new areas.", "mm/year", "r"),
            Output("rate_ratio", "New rate over the measured one.", "1", "g"),
            Output("area_ratio", "Area of the nobler metal over that of the aluminium.", "1", "a", intermediate=True),
            Output("constant", "Rate without the nobler metal.", "mm/year", "K", intermediate=True),
            Output("metal_loss", "Mean loss of thickness in that time.", "mm", "d"),
            Output("service_time", "Time until the allowed loss.", "year", "t_s"),
            Output("utilization", "Loss over the allowed loss.", "1", "U"),
        ),
        formulas=(
            "a = A_C/A_A",
            "K = r_1/(1 + a_1)",
            "r = K·(1 + a)",
            "g = r/r_1",
            "d = r·t, t_s = s/r, U = d/s",
        ),
        assumptions=(
            "The reaction at the nobler metal sets the pace, and all of its wetted area takes part.",
            "Water, temperature and the pair of metals are the same as in the measurement.",
        ),
        limitations=(
            "A mean loss over the surface. Near the contact line and in pits the attack goes deeper.",
            "In thin films of water only a strip beside the joint takes part. Count only the area that works together.",
            "Insulate the metals from each other where you can. For protection see A-8301.",
        ),
        sources=(
            Source(
                title="Effect of Ratio of Surface Area on the Corrosion Rate (D. Prayitno, M. Irsyad), with the area rule of "
                "Mansfeld and Kenkel",
                publisher="Sinergi 22 (1)",
                year=2018,
                license_status="method_cited",
                section="Equation (3), tables 3, 5 and 6",
                note="Method cited; text not reproduced. Read online on 2026-12-25.",
            ),
        ),
        related=("mechanical/A-8301", "mechanical/A-8305", "mechanical/A-8302"),
        formula=_formula,
    )
)
