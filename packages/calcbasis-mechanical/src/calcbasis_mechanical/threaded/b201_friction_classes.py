"""mechanical/B-201 — friction coefficient classes A to E for threads and bearing faces (VDI 2230 data)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._tightening import VDI_2230_TIGHTENING, WUERTH_DINO

CALC_ID = "mechanical/B-201"

# class: (μ low, μ high or None when open-ended)
CLASSES: dict[str, tuple[float, float | None]] = {
    "A": (0.04, 0.10),
    "B": (0.08, 0.16),
    "C": (0.14, 0.24),
    "D": (0.20, 0.35),
    "E": (0.30, None),
}


def _formula(v, ctx):
    low, high = CLASSES[v["friction_class"]]
    out = {"friction_low": low}
    if high is None:
        ctx.warn("open_upper_limit", "Class E has no upper limit: measure the friction before tightening by torque.")
    else:
        out["friction_high"] = high
        out["friction_mid"] = (low + high) / 2.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Friction coefficient classes A to E (VDI 2230 data)",
        version="1.0.0",
        summary=(
            "Gives the range of the thread and bearing-face friction coefficients μG and μK for the VDI 2230 "
            "friction classes: A 0.04 to 0.10 (solid lubricants, waxes), B 0.08 to 0.16 (most oiled or greased "
            "steel and zinc surfaces, the usual design class), C 0.14 to 0.24 (lightly oiled as delivered, "
            "austenitic steel with paste), D 0.20 to 0.35 and E 0.30 or more (dry zinc, austenitic steel or light "
            "alloys)."
        ),
        keywords=(
            "friction class",
            "friction coefficient",
            "μG",
            "μK",
            "摩擦系数",
            "摩擦等级",
            "lubrication",
            "VDI 2230",
        ),
        inputs=(
            Param(
                "friction_class",
                "Friction class: A (solid lubricants such as MoS2, graphite or PTFE, or wax on bright, black oxide, "
                "phosphated or plated steel); B (oils, greases or the same lubricants, also on aluminium and "
                "magnesium alloys); C (bright or phosphated steel as delivered and lightly oiled, austenitic steel "
                "with wax or paste); D (austenitic steel with oil, dry zinc-plated or hot-dip galvanized); E (dry "
                "zinc-iron or zinc-nickel, dry austenitic steel or light alloys). No default: it depends on the "
                "surface and lubricant.",
                kind="choice",
                choices=tuple(CLASSES),
            ),
        ),
        outputs=(
            Output("friction_low", "Lower end of the friction range.", "1", "μ_{low}"),
            Output(
                "friction_high",
                "Upper end of the friction range (not returned for class E, which has none).",
                "1",
                "μ_{high}",
            ),
            Output("friction_mid", "Middle of the range (not returned for class E).", "1", "μ_{mid}"),
        ),
        formulas=("μ_mid = (μ_low + μ_high)/2",),
        assumptions=(
            "The same class applies to the thread and the bearing face unless the two differ in surface or lubricant.",
        ),
        limitations=(
            "The ranges overlap; the surface and lubricant examples are a guide only. Measure the friction "
            "(mechanical/B-51) where the preload matters.",
            "Values were compared with supplier summaries of the guideline, not with the guideline itself.",
        ),
        sources=(VDI_2230_TIGHTENING, WUERTH_DINO),
        related=("mechanical/B-200", "mechanical/B-202", "mechanical/B-51", "mechanical/B-03"),
        formula=_formula,
    )
)
