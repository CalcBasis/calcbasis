"""mechanical/K-1312 — earthquake force on a crane by the static coefficient."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, INDIAN, STATICS, is807, optional_zero, positive

CALC_ID = "mechanical/K-1312"


def _formula(v, ctx):
    rows = [(r["mass"], r["height"], r["lever"]) for r in v["parts"]]
    base, load, k = v["base"], v["load_mass"], v["coefficient"]
    own = sum(m for m, _, _ in rows)
    place = v["load_lever"] if v["load_lever"] is not None else base / 2.0
    push = k * own * GRAVITY
    moment = k * GRAVITY * sum(m * h for m, h, _ in rows)
    total = own + load
    far = (sum(m * x for m, _, x in rows) + load * place) * GRAVITY / base
    near = total * GRAVITY - far
    change = moment / base
    low = min(near, far)
    out = {
        "horizontal_force": push,
        "moment": moment,
        "force_height": moment / push,
        "own_mass": own,
        "near_support": near,
        "far_support": far,
        "support_change": change,
        "largest_support": max(near, far) + change,
        "smallest_support": low - change,
        "tipping_coefficient": max(k * low / change, 0.0) if change > 0.0 else None,
        "needed_friction": push / (total * GRAVITY),
    }
    if low < 0.0:
        ctx.warn("not_stable", "The weights alone tip the crane. One support line lifts off without an earthquake.")
    elif out["smallest_support"] < 0.0:
        ctx.warn("uplift", "One support line lifts off. The crane needs tie-downs, ballast or a wider base.")
    if v["friction"] is not None:
        out["sliding_safety"] = v["friction"] / out["needed_friction"]
        if out["sliding_safety"] < 1.0:
            ctx.warn("slides", "Friction alone does not hold the crane. Wheel flanges or anchors must take the force.")
    return {key: value for key, value in out.items() if value is not None}


def _field(name, text, unit, symbol, **more):
    return Param(name, text, unit=unit, symbol=symbol, **more)


register(
    Calculation(
        id=CALC_ID,
        name="Earthquake force on a crane (IS 807)",
        version="1.0.0",
        summary="Horizontal earthquake force and moment of a crane from its parts, the change of the support loads, and the checks against tipping and sliding, with the 20 percent of the self weight from IS 807.",
        keywords=(
            "crane earthquake load",
            "seismic coefficient crane self weight",
            "crane tipping in an earthquake",
            "起重机 地震力",
            "起重机 地震 水平力 倾覆",
            "地震载荷 自重 20%",
        ),
        inputs=(
            Param(
                "parts",
                "Parts of the crane: girder, legs, trolley, cab, ballast and others.",
                kind="table",
                min_rows=1,
                max_rows=30,
                fields=(
                    _field("mass", "Mass of the part.", "t", "m_i", hard_min=0.0, hard_min_exclusive=True),
                    _field("height", "Its centre above the rail or ground.", "m", "h_i", hard_min=0.0),
                    _field("lever", "Its centre from the first support line, toward the second one.", "m", "x_i"),
                ),
            ),
            positive("base", "Distance between the two support lines, such as span or wheel base.", "m", "B"),
            optional_zero("load_mass", "Load on the rope. It counts with its weight only.", "t", "m_Q", "no load"),
            Param(
                "load_lever",
                "Load from the first support line, toward the second one. Empty: in the middle.",
                unit="m",
                symbol="x_Q",
                required=False,
            ),
            positive(
                "coefficient",
                "Horizontal force over self weight.",
                None,
                "k",
                default=0.2,
                default_reason="clause 8.2 of IS 807",
                hard_max=2.0,
            ),
            positive(
                "friction",
                "Friction between crane and rail or ground, times the share of the weight on braked wheels.",
                None,
                "μ",
                required=False,
            ),
        ),
        outputs=(
            Output("horizontal_force", "Horizontal earthquake force of the crane.", "kN", "H"),
            Output("moment", "Moment of this force about the rail or ground level.", "kN*m", "M"),
            Output("force_height", "Height at which the force acts.", "m", "h_s"),
            Output("own_mass", "Mass of the crane without load.", "t", "m_G"),
            Output("near_support", "Load on the first support line at rest.", "kN", "V_1"),
            Output("far_support", "Load on the second support line at rest.", "kN", "V_2"),
            Output("support_change", "Load that moves from one line to the other.", "kN", "ΔV"),
            Output("largest_support", "Largest load on a support line in the earthquake.", "kN", "V_max"),
            Output("smallest_support", "Smallest load on a support line. Negative: it lifts off.", "kN", "V_min"),
            Output(
                "tipping_coefficient",
                "Coefficient at which the first support line lifts off.",
                "1",
                "k_t",
            ),
            Output("needed_friction", "Friction that keeps the crane from sliding.", "1", "μ_0"),
            Output("sliding_safety", "Safety against sliding.", "1", "ν_s"),
        ),
        formulas=(
            "m_G = Σ m_i, H = k·m_G·g, M = k·g·Σ m_i·h_i, h_s = M/H",
            "V_2 = g·(Σ m_i·x_i + m_Q·x_Q)/B, V_1 = (m_G + m_Q)·g − V_2",
            "ΔV = M/B, V_max = max(V_1, V_2) + ΔV, V_min = min(V_1, V_2) − ΔV",
            "k_t = k·min(V_1, V_2)/ΔV",
            "μ_0 = H/[(m_G + m_Q)·g], ν_s = μ/μ_0",
        ),
        assumptions=(
            "The crane is stiff, so every part gets the same acceleration as the ground.",
            "The load hangs on a long rope and stays behind, so it adds no horizontal force.",
            "The earthquake acts straight from one support line toward the other, in either direction.",
        ),
        limitations=(
            INDIAN,
            "Tall and slender cranes sway and can get much more than the ground acceleration. They need a study with their natural period.",
            "A crane on a runway or a quay feels the movement of that structure, which can be stronger than the ground.",
            "The vertical shaking is left out. It can lower the weight that holds the crane down.",
            "Your country can ask for another coefficient. IS 807 points to IS 1893 for important towns.",
        ),
        sources=(
            is807(
                "clause 8.2",
                "20 percent of the self weight as horizontal load. The hoisted load on ropes may be left out.",
            ),
            STATICS,
        ),
        related=("mechanical/K-7001", "mechanical/K-7101", "mechanical/K-7106", "mechanical/K-1201"),
        formula=_formula,
    )
)
