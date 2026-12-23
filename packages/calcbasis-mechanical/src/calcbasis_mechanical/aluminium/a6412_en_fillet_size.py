"""mechanical/A-6412 — size of fillet welds (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, GAMMA_W, choice, en1999, load, passes, positive

CALC_ID = "mechanical/A-6412"


def _formula(v, ctx):
    sides = 2.0 if v["sides"] == "both" else 1.0
    haz, metal = v["haz_strength"] / v["gamma_mw"], v["weld_strength"] / v["gamma_mw"]
    pull, slide = v["tension"], v["shear"]
    if pull is None and slide is None:
        full = v["thickness"] * haz
        pull, slide = (full, 0.0) if v["direction"] == "across" else (0.0, full / sqrt(3.0))
    pull, slide = pull or 0.0, slide or 0.0
    demand = sqrt(pull**2 + 3.0 * slide**2)
    throat = sqrt(2.0 * pull**2 + 3.0 * slide**2) / (sides * metal)
    fusion = demand / (sides * haz)
    leg = max(sqrt(2.0) * throat, fusion)
    out = {
        "leg": leg,
        "throat": leg / sqrt(2.0),
        "throat_weld_metal": throat,
        "leg_fusion_face": fusion,
        "plate_utilization": demand / (v["thickness"] * haz),
        "throat_ratio": leg / sqrt(2.0) / v["thickness"],
        "tension_used": pull,
        "shear_used": slide,
    }
    passes(ctx, out["plate_utilization"], "The plate beside the weld")
    if v["sides"] == "one" and pull > 0.0:
        ctx.warn("one_sided", "A weld on one side bends under a pull across it. Weld both sides or hold the parts.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Size of aluminium fillet welds as strong as the plate beside them (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Leg and throat of fillet welds that carry a given force, or all that the softened aluminium "
            "plate beside them can carry, by Eurocode 9."
        ),
        keywords=(
            "required fillet weld size aluminium",
            "full strength fillet weld aluminum T joint",
            "weld leg equal strength heat affected zone",
            "铝合金 角焊缝 焊脚尺寸",
            "铝合金 等强 角焊缝 热影响区",
        ),
        inputs=(
            positive("thickness", "Thickness of the plate that is welded on.", "mm", "t"),
            positive("haz_strength", "Tensile strength in the soft zone beside the weld.", "MPa", "f_u,haz"),
            positive(
                "weld_strength",
                "Strength of the weld metal, table 8.8 of the code or from the wire maker.",
                "MPa",
                "f_w",
            ),
            choice(
                "direction",
                (
                    "Without forces the weld is sized for the full plate: across for tension across the weld, along "
                    "for shear along it."
                ),
                "across",
                "along",
                default="across",
                default_reason="It needs the larger weld.",
            ),
            choice(
                "sides",
                "Welds on both sides of the plate or on one.",
                "both",
                "one",
                default="both",
                default_reason="Usual T-joint.",
            ),
            load("tension", "Design tension across the weld per length.", "N/mm", "n_Ed", required=False),
            load("shear", "Design shear along the weld per length.", "N/mm", "v_Ed", required=False),
            GAMMA_W,
        ),
        outputs=(
            Output("leg", "Leg of each weld.", "mm", "g"),
            Output("throat", "Throat of each weld.", "mm", "a"),
            Output("throat_weld_metal", "Throat needed for the weld metal.", "mm", "a_w"),
            Output("leg_fusion_face", "Leg needed for the soft metal at the fusion face.", "mm", "g_h"),
            Output("throat_ratio", "Throat over plate thickness.", "1", "a/t"),
            Output("plate_utilization", "Use of the soft plate beside the weld.", "1", "U_p"),
            Output("tension_used", "Tension used.", "N/mm", "n_u"),
            Output("shear_used", "Shear used.", "N/mm", "v_u"),
        ),
        formulas=(
            "without forces: n_u = t·f_u,haz/γ_Mw (across) or v_u = t·f_u,haz/(√3·γ_Mw) (along)",
            "a_w = √(2·n_u² + 3·v_u²)·γ_Mw/(m·f_w), m = 2 or 1 welds",
            "g_h = √(n_u² + 3·v_u²)·γ_Mw/(m·f_u,haz)",
            "g = max(√2·a_w, g_h), a = g/√2",
            "U_p = √(n_u² + 3·v_u²)·γ_Mw/(t·f_u,haz)",
        ),
        assumptions=(
            "Both legs are equal, and the throat is at 45 degrees.",
            "The force spreads evenly over the length and over both welds.",
        ),
        limitations=(
            EN_NOTE,
            "Rounding up to a whole millimetre is usual. Rules for the smallest weld apply as well.",
            "The other plate has a soft zone too: check it with A-6407.",
            "Welds shorter than 8 throats do not count.",
        ),
        sources=(
            en1999("8.6.3.3 and 8.6.3.4", "Fillet welds and soft zone, solved for the weld size (own derivation)."),
        ),
        related=(
            "mechanical/A-6406",
            "mechanical/A-6407",
            "mechanical/A-1203",
        ),
        formula=_formula,
    )
)
