"""mechanical/A-9002 — bending of aluminium roof panels, point load included (GB 50429-2007)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Source, register

from ._gb50429 import GB_NOTE, STRENGTH, choice, gb50429, load, need, passes, positive

CALC_ID = "mechanical/A-9002"
# Equal spans from elastic statics. Even load on all spans: largest moment in a span and at a support, over q·l².
# Point load at the middle of an end span: moment under it and at the next support, over P·l.
SPANS = {
    "one": (1.0 / 8.0, 0.0, 1.0 / 4.0, 0.0),
    "two": (9.0 / 128.0, 1.0 / 8.0, 13.0 / 64.0, 3.0 / 32.0),
    "three": (2.0 / 25.0, 1.0 / 10.0, 1.0 / 5.0, 1.0 / 10.0),
}


def _formula(v, ctx):
    pitch, span = v["pitch"] / 1.0e3, v["span"]
    span_even, support_even, span_point, support_point = SPANS[v["spans"]]
    line = v["point_factor"] * v["point_load"] / pitch  # kN/m across the panel
    force = line * pitch
    even, own = v["design_load"] * pitch * span**2, v["self_weight"] * pitch * span**2
    mid = {"even": span_even * even, "point": span_even * own + span_point * force * span}
    hold = {"even": support_even * even, "point": support_even * own + support_point * force * span}
    strength = v["design_strength"]
    in_span = v["modulus_span"] * strength / 1.0e6
    out = {
        "equivalent_line_load": line,
        "span_moment_even": mid["even"],
        "span_moment_point": mid["point"],
        "span_resistance": in_span,
        "span_utilization": max(mid.values()) / in_span,
    }
    use = out["span_utilization"]
    if v["spans"] != "one":
        at_support = need(v, "modulus_support", "A panel over several spans") * strength / 1.0e6
        out |= {
            "support_moment_even": hold["even"],
            "support_moment_point": hold["point"],
            "support_resistance": at_support,
            "support_utilization": max(hold.values()) / at_support,
        }
        use = max(use, out["support_utilization"])
    passes(ctx, use, "The panel")
    return {"utilization": use, **out}


register(
    Calculation(
        id=CALC_ID,
        name="Bending of aluminium roof panels (GB 50429)",
        version="1.0.0",
        summary=(
            "Bending of one pitch of an aluminium roof or wall panel over one, two or three equal spans by "
            "GB 50429-2007, under an even load and under a point load such as a person on the roof."
        ),
        keywords=(
            "aluminium roof panel bending strength",
            "aluminum standing seam panel load capacity",
            "man load on aluminium roof sheet",
            "铝合金面板 强度 弯矩",
            "铝合金屋面板 集中荷载 折算",
            "直立锁边铝板 承载力",
        ),
        inputs=(
            choice("spans", "Number of equal spans.", "one", "two", "three"),
            positive("span", "Distance between purlins or clips.", "m", "l"),
            positive("pitch", "Pitch of the panel: the width that one rib or seam serves.", "mm", "B"),
            load("design_load", "Design even load, all load factors and the self weight included.", "kPa", "q"),
            load("self_weight", "Design self weight, which acts together with the point load.", "kPa", "g"),
            load("point_load", "Point load on the panel, such as 1.0 kN for work on the roof.", "kN", "F"),
            positive(
                "point_factor",
                "Share of the point load that one pitch carries, from tests.",
                "1",
                "η_F",
                hard_max=1.0,
                default=0.5,
                default_reason="Value of the code without tests: two ribs share the load.",
            ),
            positive("modulus_span", "Effective section modulus of one pitch for the span moment.", "mm**3", "W_e"),
            positive(
                "modulus_support",
                "Effective section modulus of one pitch for the support moment.",
                "mm**3",
                "W_es",
                required=False,
            ),
            STRENGTH,
        ),
        outputs=(
            Output("utilization", "Largest utilization.", "1", "U"),
            Output("span_utilization", "Utilization in the span.", "1", "U_m"),
            Output("support_utilization", "Utilization at the support.", "1", "U_s"),
            Output("equivalent_line_load", "Line load across the panel that replaces the point load.", "kN/m", "q_re"),
            Output("span_resistance", "Bending resistance in the span.", "kN*m", "M_u"),
            Output("support_resistance", "Bending resistance at the support.", "kN*m", "M_us"),
            Output("span_moment_even", "Span moment, even load.", "kN*m", "M_mq", intermediate=True),
            Output("span_moment_point", "Span moment, self weight and point load.", "kN*m", "M_mF", intermediate=True),
            Output("support_moment_even", "Support moment, even load.", "kN*m", "M_sq", intermediate=True),
            Output(
                "support_moment_point", "Support moment, self weight and point load.", "kN*m", "M_sF", intermediate=True
            ),
        ),
        formulas=(
            "q_re = η_F·F/B, P = q_re·B",
            "M_mq = a_1·q·B·l², M_mF = a_1·g·B·l² + a_3·P·l",
            "M_sq = a_2·q·B·l², M_sF = a_2·g·B·l² + a_4·P·l",
            "a_1 = 1/8, 9/128, 2/25; a_2 = 0, 1/8, 1/10 for one, two, three spans",
            "a_3 = 1/4, 13/64, 1/5; a_4 = 0, 3/32, 1/10",
            "M_u = W_e·f, M_us = W_es·f, U = max(M_mq, M_mF)/M_u or max(M_sq, M_sF)/M_us",
        ),
        assumptions=(
            "Equal spans, elastic, even load on all spans. The point load stands at the middle of an end span.",
            "The largest span moments of the self weight and of the point load are added, which is on the safe side.",
        ),
        limitations=(
            GB_NOTE,
            "Enter even loads that press on the panel. Wind that lifts turns the moments round and also loads the seams "
            "and clips.",
            "Check the webs (A-9003, A-9004), moment with support force (A-9006) and the deflection as well.",
        ),
        sources=(
            gb50429("11.2.1 and 11.2.2, with commentary", "Replacement of the point load and bending resistance."),
            Source(
                title="Continuous beams with equal spans",
                publisher="CalcBasis",
                license_status="own_derivation",
                note="Moment coefficients from the three-moment equation.",
            ),
        ),
        related=("mechanical/A-9001", "mechanical/A-9003", "mechanical/A-9006"),
        formula=_formula,
    )
)
