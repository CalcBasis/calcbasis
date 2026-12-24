"""mechanical/R-8506 — Beam strengthened with an added support (GB 50367)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import not_negative, positive, zero
from ._beam import (
    statics,
)
from ._strengthen import (
    SCOPE_STRENGTHEN,
    gb50367,
    root,
)

CALC_ID = "mechanical/R-8506"


def _formula(v, ctx):
    span, near, stiff = v["span"], v["position"], v["beam_stiffness"]
    if near >= span:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the prop must stand inside the span.",
            hint="position is the distance from the left support.",
        )
    far = span - near
    first, more, push = v["first_load"], v["added_load"], v["preload"]
    # sag at the prop from 1 kN there, and from the load that comes later
    unit = near**2 * far**2 / (3.0 * stiff * span)
    sag = more * near * (span**3 - 2.0 * span * near**2 + near**3) / (24.0 * stiff)
    give = 1.0 / v["prop_stiffness"] if v["prop_stiffness"] is not None else 0.0
    reaction = push + sag / (unit + give)

    def forces(load, lift):
        """largest sagging moment, moment at the prop, support forces"""
        left = load * span / 2.0 - lift * far / span
        right = load * span / 2.0 - lift * near / span
        here = left * near - load * near**2 / 2.0
        most = max(here, 0.0)
        for force, length in ((left, near), (right, far)):
            if 0.0 < force and load > 0.0 and force / load < length:
                most = max(most, force**2 / (2.0 * load))
        return most, here, left, right

    load = first + more
    most, here, left, right = forces(load, reaction)
    early = forces(first, push)
    shear = max(abs(left), abs(right), abs(left - load * near), abs(right - load * far))
    hogging = max(-here, -early[1], 0.0)
    if min(left, right, early[2], early[3]) < 0.0:
        ctx.warn("uplift", "The beam lifts off at one end. Lower the preload or hold the end down.")
    most_free = forces(load, 0.0)[0]
    result = {
        "reaction": reaction,
        "span_moment": most,
        "old_moment": most_free,
        "prop_moment": here,
        "hogging_moment": hogging,
        "shear": shear,
        "left_reaction": left,
        "right_reaction": right,
        "prop_movement": 1000.0 * (reaction - push) * give,
    }
    strong = v["sagging_strength"]
    if strong is not None:
        # more prop force always lowers the sagging moment until the moment at the prop is zero
        lift = 0.0 if most_free <= strong else root(lambda lift: strong - forces(load, lift)[0], 0.0, load * span)
        rigid = push + sag / unit
        result["needed_reaction"] = lift
        result["span_utilization"] = 100.0 * most / strong
        if lift > push and more > 0.0:
            left_over = sag / (lift - push) - unit
            if left_over > 0.0:
                result["needed_stiffness"] = 1.0 / left_over
        if lift > rigid * (1.0 + 1e-9):
            ctx.warn("more_preload", "Even a rigid prop takes too little load. Raise the preload.")
        if most > strong * (1.0 + 1e-9):
            ctx.warn("span_too_weak", "The span is still too weak. Raise the preload or take a stiffer prop.")
    if v["hogging_strength"] is not None:
        result["prop_utilization"] = 100.0 * hogging / v["hogging_strength"]
        if hogging > v["hogging_strength"] * (1.0 + 1e-9):
            ctx.warn(
                "prop_section_too_weak",
                "The beam is too weak over the prop. Lower the preload or strengthen the top face.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Beam strengthened with an added support (GB 50367)",
        version="1.0.0",
        summary="Reaction, moments and shear forces of a simply supported beam that gets a rigid or an elastic prop, with a preload if wanted, and the reaction and stiffness that the prop needs so that the beam is strong enough, for the steps of GB 50367.",
        keywords=(
            "strengthening",
            "added support",
            "prop",
            "beam",
            "elastic support",
            "preload",
            "reaction",
            "增设支点加固",
            "刚性支点",
            "弹性支点",
            "预加力",
            "支点反力",
            "卸荷",
            "GB 50367",
        ),
        inputs=(
            positive("span", "Span of the old beam, simply supported.", "m", "l_0"),
            positive("position", "Distance from the left support to the prop.", "m", "a"),
            positive("first_load", "Load that is on the beam while the prop is put in.", "kN/m", "q_1"),
            not_negative("added_load", "Load that comes on after that.", "kN/m", "q_2"),
            zero(
                "preload", "Force with which the prop is pressed against the beam.", "kN", "P", "the prop just touches"
            ),
            positive("beam_stiffness", "Bending stiffness of the cracked beam.", "kN*m**2", "B"),
            positive(
                "prop_stiffness", "Force of the prop for 1 m of sinking. Left out: a rigid prop.", "kN/m", "k", False
            ),
            positive("sagging_strength", "Bending strength of the old beam in the span.", "kN*m", "M_us", False),
            positive(
                "hogging_strength",
                "Bending strength of the old beam for tension at the top, at the prop.",
                "kN*m",
                "M_uh",
                False,
            ),
        ),
        outputs=(
            Output("reaction", "Force in the prop.", "kN", "R"),
            Output("span_moment", "Largest sagging moment.", "kN*m", "M_s"),
            Output("old_moment", "Sagging moment without the prop.", "kN*m", "M_0"),
            Output("prop_moment", "Moment at the prop, sagging positive.", "kN*m", "M_p"),
            Output(
                "hogging_moment",
                "Largest moment with tension at the top, before or after the load is added.",
                "kN*m",
                "M_h",
            ),
            Output("shear", "Largest shear force.", "kN", "V"),
            Output("left_reaction", "Force at the left support.", "kN", "R_l"),
            Output("right_reaction", "Force at the right support.", "kN", "R_r"),
            Output("prop_movement", "Sinking of the prop from the added load.", "mm", "Δ_k"),
            Output("needed_reaction", "Prop force from which on the span is strong enough.", "kN", "R_n"),
            Output("needed_stiffness", "Stiffness that the prop needs for this force.", "kN/m", "k_n"),
            Output("span_utilization", "Sagging moment against the strength.", "percent", "η_s"),
            Output("prop_utilization", "Moment at the prop against the strength.", "percent", "η_h"),
        ),
        formulas=(
            "R = P + Δ_q/(δ + 1/k), rigid prop: 1/k = 0",
            "δ = a²·(l_0 − a)²/(3·B·l_0)",
            "Δ_q = q_2·a·(l_0³ − 2·l_0·a² + a³)/(24·B)",
            "R_l = (q_1 + q_2)·l_0/2 − R·(l_0 − a)/l_0, R_r = (q_1 + q_2)·l_0/2 − R·a/l_0",
            "M_p = R_l·a − (q_1 + q_2)·a²/2",
            "M_s = R_l²/(2·(q_1 + q_2)), the same with R_r, or M_p, the largest",
            "M_h = max(−M_p, −(q_1·a·(l_0 − a)/2 − P·a·(l_0 − a)/l_0))",
            "1/k_n = Δ_q/(R_n − P) − δ",
            "M_0 = (q_1 + q_2)·l_0²/8",
        ),
        assumptions=(
            "The beam has the same stiffness from end to end and rests freely on both supports.",
            "The preload stays constant until the load is added.",
            "Loads are design loads for the strength. For the movement use characteristic loads.",
        ),
        limitations=(
            SCOPE_STRENGTHEN,
            "The rule names the steps and gives no formulas. These come from beam theory.",
            "The code asks that the preload causes no cracks at the prop and needs no new bars there (12.1.3). Check it with the hogging moment.",
            "The bars of the old beam at the prop often do not suit a hogging moment. Check cut-off bars and shear as well.",
            "The prop and its foundation are designed for the reaction. The settling of the foundation is not counted.",
            "Continuous beams are not covered.",
        ),
        sources=(
            gb50367("12.1.1 to 12.1.3, 12.2.1, 12.2.2", "Steps for beams with an added rigid or elastic support."),
            statics,
        ),
        related=(
            "mechanical/R-8601",
            "mechanical/R-8602",
            "mechanical/R-8603",
            "mechanical/R-2001",
        ),
        formula=_formula,
    )
)
