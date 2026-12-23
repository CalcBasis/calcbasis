"""mechanical/A-8303 — anodic coating classes for aluminium structures (GB 50429-2007)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._gb50429 import EPS, GB_NOTE, choice, gb50429, load

CALC_ID = "mechanical/A-8303"
CLASS = {"AA15": (15.0, 12.0), "AA20": (20.0, 16.0), "AA25": (25.0, 20.0)}  # table 10.5.3: mean, local, µm


def _formula(v, ctx):
    mean, local = CLASS[v["coating_class"]]
    out = {"least_mean": mean, "least_local": local}
    if v["environment"] != "normal" and v["coating_class"] == "AA15":
        ctx.warn("class_too_low", "Heavily polluted air or wear calls for class AA20 or AA25.")
    measured, spot = v["measured_mean"], v["measured_local"]
    reached = [number for number, _ in CLASS.values()]
    if measured is not None:
        out["mean_ratio"] = measured / mean
        reached = [a for a, _ in CLASS.values() if a in reached and measured >= a * (1.0 - EPS)]
    if spot is not None:
        out["local_ratio"] = spot / local
        reached = [a for a, b in CLASS.values() if a in reached and spot >= b * (1.0 - EPS)]
    if measured is not None and spot is not None:
        out["class_reached"] = max(reached, default=0.0)
    if min(out.get("mean_ratio", 1.0), out.get("local_ratio", 1.0)) < 1.0 - EPS:
        ctx.warn("coating_too_thin", f"The coating does not reach class {v['coating_class']}.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Anodic coating thickness for aluminium structures (GB 50429)",
        version="1.0.0",
        summary=(
            "Least mean and local thickness of the anodic coating classes AA15, AA20 and AA25 by GB 50429-2007, the "
            "class to choose for the surroundings, and a check of measured values."
        ),
        keywords=(
            "anodizing thickness aluminium structure",
            "AA15 AA20 AA25 anodic coating",
            "anodised aluminum outdoor class",
            "铝合金 阳极氧化膜 厚度",
            "氧化膜厚度级别 AA15",
            "铝型材 氧化膜 微米",
        ),
        inputs=(
            choice(
                "environment",
                "Surroundings: normal, heavily polluted air, or a surface that must stand wear.",
                "normal",
                "polluted",
                "wear",
            ),
            choice("coating_class", "Class of the anodic coating.", *CLASS),
            load("measured_mean", "Measured mean thickness.", "um", "s_a", required=False),
            load("measured_local", "Smallest measured local thickness.", "um", "s_l", required=False),
        ),
        outputs=(
            Output("least_mean", "Least mean thickness of the class.", "um", "s_am"),
            Output("least_local", "Least local thickness of the class.", "um", "s_lm"),
            Output("class_reached", "Number of the class reached: 15, 20, 25, or 0 for none.", "1", "n_AA"),
            Output("mean_ratio", "Measured over least mean thickness.", "1", "r_a", intermediate=True),
            Output("local_ratio", "Measured over least local thickness.", "1", "r_l", intermediate=True),
        ),
        formulas=(
            "(s_am, s_lm) = (15, 12) for AA15, (20, 16) for AA20, (25, 20) for AA25, in µm",
            "r_a = s_a/s_am ≥ 1, r_l = s_l/s_lm ≥ 1",
            "n_AA = largest class with s_a ≥ s_am and s_l ≥ s_lm",
        ),
        assumptions=("The thickness is measured on the visible faces of the finished part.",),
        limitations=(
            GB_NOTE,
            "Class AA15 is the least one for structural members. Colour, sealing and corrosion tests follow GB 5237.",
            "Aluminium that touches other metals, except stainless steel, or damp mortar also needs a separating layer.",
        ),
        sources=(gb50429("10.5.1 to 10.5.3 and table 10.5.3", "Classes and choice of the anodic coating."),),
        related=("mechanical/A-1001",),
        formula=_formula,
    )
)
