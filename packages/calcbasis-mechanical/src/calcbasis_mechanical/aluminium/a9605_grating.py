"""mechanical/A-9605 — aluminium gratings and planks (mechanics)."""

from __future__ import annotations

from math import floor

from calcbasis import Calculation, Output, Source, register

from ._en1999 import EPS, bad, load, need, passes, positive

CALC_ID = "mechanical/A-9605"


def _formula(v, ctx):
    span, pitch = v["span"], v["pitch"]
    section, inertia, young = v["bar_modulus"], v["bar_inertia"], v["youngs_modulus"]
    even = v["even_load"] / 1.0e3 * pitch
    point = v["point_load"] * 1.0e3
    if point > 0.0:
        bars = max(1.0, floor(need(v, "load_width", "A single load") / pitch * (1.0 + EPS)))
        point /= bars
    elif even == 0.0:
        raise bad("There is no load.", "Enter an even load, a single load or both.")

    def demands(length):
        moment = v["load_factor"] * (even * length**2 / 8.0 + point * length / 4.0)
        sag = (5.0 * even * length**4 / 384.0 + point * length**3 / 48.0) / (young * inertia)
        allowed = [length / v["deflection_ratio"]] if v["deflection_ratio"] is not None else []
        if v["deflection_limit"] is not None:
            allowed.append(v["deflection_limit"])
        return moment / section / v["design_strength"], sag, min(allowed) if allowed else None

    strength, sag, limit = demands(span)
    uses = [strength] + ([sag / limit] if limit else [])
    low, high = 0.0, 100.0 * span
    for _ in range(100):
        middle = 0.5 * (low + high)
        first, second, limit_there = demands(middle)
        if max(first, second / limit_there if limit_there else 0.0) <= 1.0:
            low = middle
        else:
            high = middle
    limits = [8.0 * v["design_strength"] * section / (v["load_factor"] * span**2 * pitch)]
    if limit:
        limits.append(384.0 * young * inertia * limit / (5.0 * span**4 * pitch))
    out = {
        "utilization": max(uses),
        "stress": strength * v["design_strength"],
        "deflection": sag,
        "strength_utilization": strength,
        "largest_even_load": min(limits) * 1.0e3,
        "largest_span": low,
    }
    if point > 0.0:
        out["bars_loaded"] = bars
    if limit:
        out["deflection_utilization"] = sag / limit
    passes(ctx, out["utilization"], "The grating")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium gratings and planks: stress, deflection and largest span",
        version="1.0.0",
        summary=(
            "Checks the bearing bars of an aluminium grating or the ribs of an aluminium plank under even "
            "and single loads, and gives the largest load and the largest span."
        ),
        keywords=(
            "aluminium grating load span",
            "aluminum bar grating I-bar deflection",
            "aluminium plank walkway maximum span",
            "铝格栅板 承载 挠度",
            "铝合金 走道板 最大跨度",
        ),
        inputs=(
            positive("span", "Clear span of the bearing bars plus half a bearing at each end.", "mm", "L"),
            positive("pitch", "Distance between bearing bars or ribs.", "mm", "s"),
            positive(
                "bar_modulus", "Section modulus of one bar, or of one rib with its part of the plate.", "mm**3", "W"
            ),
            positive("bar_inertia", "Second moment of area of the same.", "mm**4", "I"),
            load(
                "even_load",
                "Even load with the weight of the grating.",
                "kPa",
                "q",
                default=0.0,
                default_reason="Single load only.",
            ),
            load("point_load", "Single load at midspan.", "kN", "P", default=0.0, default_reason="Even load only."),
            positive(
                "load_width", "Width of the single load across the bars; needed with it.", "mm", "b_P", required=False
            ),
            positive(
                "design_strength",
                "Design strength of the bars, or the allowed stress if load_factor is 1.",
                "MPa",
                "f_d",
            ),
            positive(
                "load_factor",
                "Factor on the loads for the stress.",
                "1",
                "γ",
                hard_min=1.0,
                hard_min_exclusive=False,
                hard_max=5.0,
                default=1.0,
                default_reason="Allowed stress with the real loads.",
            ),
            positive(
                "deflection_ratio",
                "Deflection limit as a part of the span: 200 stands for L/200.",
                "1",
                "n_d",
                required=False,
            ),
            positive("deflection_limit", "Deflection limit as a length.", "mm", "w_lim", required=False),
            positive(
                "youngs_modulus",
                "Elastic modulus of the aluminium.",
                "MPa",
                "E",
                default=70000.0,
                default_reason="Value of GB 50429 and EN 1999-1-1 for all wrought alloys.",
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization; at most 1.", "1", "U"),
            Output("stress", "Bending stress in one bar.", "MPa", "σ"),
            Output("deflection", "Deflection at midspan.", "mm", "w"),
            Output("strength_utilization", "Stress over strength.", "1", "U_σ"),
            Output("deflection_utilization", "Deflection over limit.", "1", "U_w"),
            Output("bars_loaded", "Bars that carry the single load.", "1", "n_b"),
            Output("largest_even_load", "Largest even load on this span without a single load.", "kPa", "q_max"),
            Output("largest_span", "Largest span for the given loads.", "mm", "L_max"),
        ),
        formulas=(
            "n_b = b_P/s, rounded down, at least 1",
            "M = γ·(q·s·L²/8 + P·L/(4·n_b)), σ = M/W",
            "w = 5·q·s·L⁴/(384·E·I) + P·L³/(48·E·I·n_b)",
            "U_σ = σ/f_d, U_w = w/min(L/n_d; w_lim), U = max(U_σ; U_w)",
            "q_max = min(8·f_d·W/(γ·s·L²); 384·E·I·min(L/n_d; w_lim)/(5·s·L⁴))",
            "L_max: span at which U = 1",
        ),
        assumptions=(
            "Each bar is a beam on two supports.",
            ("Only bars that lie fully in the load width count. Cross bars share the load further, which is left out."),
        ),
        limitations=(
            ("Thin bars can tip over sideways. The cross bars must hold them, or lower the strength (A-3102)."),
            "Clips at the supports must stop the grating from moving and lifting.",
            "A flat tread plate without ribs is covered by A-5005.",
        ),
        sources=(
            Source(
                title="Beam on two supports for each bearing bar (own derivation)",
                license_status="own_derivation",
                note=(
                    "Bending moment and deflection of a beam under an even load and a load at midspan; the largest "
                    "span follows by trial."
                ),
            ),
        ),
        related=(
            "mechanical/G-9201",
            "mechanical/A-5005",
            "mechanical/A-3704",
        ),
        formula=_formula,
    )
)
