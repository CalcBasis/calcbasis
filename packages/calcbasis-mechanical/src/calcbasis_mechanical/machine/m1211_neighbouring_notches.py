"""mechanical/M-1211 — two notches close to each other: do they add up?"""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._drive import positive
from ._notch_factors import FKM
from ._strength import optional

CALC_ID = "mechanical/M-1211"
BOUND = Source(
    title="Small notch in the stress field of a large one",
    license_status="own_derivation",
    note="A very small notch at the root of a large one sees the peak stress of the large one as its nominal stress, so the factors "
    "multiply. K_1·K_2 is always at least K_1 + K_2 − 1, the difference being (K_1 − 1)·(K_2 − 1).",
)


def _notch(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, symbol=symbol, hard_min=1.0, hard_max=20.0)


def _formula(v, ctx):
    one, two = v["first_factor"], v["second_factor"]
    clear = 2.0 * max(v["first_radius"], v["second_radius"])
    apart = v["distance"] >= clear * (1.0 - 1e-12)
    both = one + two - 1.0
    worst = max(one, two) if apart else both
    out = {"combined_factor": worst, "superposed_factor": both, "product_factor": one * two, "clear_distance": clear}
    if v["nominal_stress"] is not None:
        out["peak_stress"] = worst * v["nominal_stress"]
    if not apart:
        ctx.warn(
            "notches_interact",
            f"The notches are closer than {clear:.3g} mm, so their effects add up. Move them apart if possible.",
        )
        if v["distance"] == 0.0:
            ctx.warn(
                "same_place",
                f"The notches lie at the same place. If one is much smaller than the other, the factor comes closer to the product, "
                f"{one * two:.3g}.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Two notches close to each other",
        version="1.0.0",
        summary="Combined fatigue notch factor of two neighbouring notches, such as a cross hole near a shoulder, and the distance "
        "from which each notch acts alone, by the rule of the FKM guideline.",
        keywords=(
            "superposition of notches",
            "interacting notches",
            "multiple notches",
            "combined notch factor",
            "notch distance",
            "hole near shoulder",
            "stress concentration interaction",
            "缺口叠加",
            "相邻缺口",
            "缺口间距",
            "双重应力集中",
            "复合缺口系数",
        ),
        inputs=(
            _notch("first_factor", "Fatigue notch factor of the first notch alone.", "K_1"),
            _notch("second_factor", "Fatigue notch factor of the second notch alone.", "K_2"),
            positive("first_radius", "Radius of the first notch.", "mm", "r_1"),
            positive("second_radius", "Radius of the second notch.", "mm", "r_2"),
            Param(
                "distance",
                "Clear distance between the notches; 0 at the same place.",
                unit="mm",
                symbol="a",
                hard_min=0.0,
            ),
            optional("nominal_stress", "Nominal stress, the same for both notches.", "MPa", "σ_n"),
        ),
        outputs=(
            Output("combined_factor", "Notch factor to use.", "1", "K"),
            Output("clear_distance", "Distance from which each notch acts alone.", "mm", "a_min"),
            Output("superposed_factor", "Factor when the effects add up.", "1", "K_s"),
            Output("product_factor", "Upper bound: a tiny notch at the root of a large one.", "1", "K_p"),
            Output("peak_stress", "Factor times nominal stress.", "MPa", "σ_max"),
        ),
        formulas=(
            "a_min = 2·max(r_1, r_2)",
            "a ≥ a_min: K = max(K_1, K_2)",
            "a < a_min: K = K_s = 1 + (K_1 − 1) + (K_2 − 1)",
            "K_p = K_1·K_2, σ_max = K·σ_n",
        ),
        assumptions=(
            "Both factors belong to the same kind of load and the same nominal stress.",
            "The rule of the guideline was written for fatigue notch factors; for stress concentration factors it is an estimate.",
        ),
        limitations=(
            "Several equal notches in a row along the load relieve each other; this gain is not counted.",
            "The rule steps at the distance a_min. Near it, or when the result decides the design, use a finite element model.",
        ),
        sources=(FKM, BOUND),
        related=("mechanical/M-1209", "mechanical/M-1208", "mechanical/M-1203"),
        formula=_formula,
    )
)
