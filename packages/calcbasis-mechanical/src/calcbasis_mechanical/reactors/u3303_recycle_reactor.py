"""mechanical/U-3303 — tubular reactor with recycle."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import DESIGN_EQUATIONS, missing, nonnegative, own, positive, scope_error
from ._kinetics import CONCENTRATION, ORDER, RATE_CONSTANTS, RateLaw
from ._thermal import highest

CALC_ID = "mechanical/U-3303"


def _formula(v, ctx):
    end, own_product = v["conversion"], v["kinetics"] == "autocatalytic"
    if own_product:
        if v["rate_constant_second"] is None or v["rate_constant"] is not None or v["initial_rate"] is not None:
            raise missing(CALC_ID, "an autocatalytic reaction needs one constant.", "Give rate_constant_second only.")
        s, seed = v["rate_constant_second"] * v["concentration"], v["product_ratio"]

        def area(a, b):
            """Integral of dX/((1 − X)·(M + X))."""
            return (math.log1p((b - a) / (seed + a)) - math.log1p(-(b - a) / (1.0 - a))) / (1.0 + seed)

        shape = (1.0 - end) * (seed + end)
    else:
        law = RateLaw(CALC_ID, v)
        s, n = law.speed, law.order

        def area(a, b):
            rest = -math.log1p(-(b - a) / (1.0 - a))
            return rest if n == 1.0 else (1.0 - a) ** (1.0 - n) * math.expm1((n - 1.0) * rest) / (n - 1.0)

        shape = (1.0 - end) ** n

    def space(share):
        """Space time where share = R/(R + 1) of the flow in the tube is recycle."""
        return area(share * end, end) / ((1.0 - share) * s)

    out = {"space_stirred": end / (s * shape)}
    if not own_product or seed > 0.0:
        out["space_plug"] = space(0.0)
    best = None
    if own_product:
        low = 0.0 if seed > 0.0 else 1e-9
        best = highest(lambda u: -space(u), low, 0.9999)
        if best >= 0.9998:
            ctx.warn("stirred_is_best", "The volume falls up to very high recycle: a stirred tank is as good.")
        else:
            out |= {"best_ratio": best / (1.0 - best) if best > low else 0.0, "space_best": space(best)}
    ratio = v["recycle_ratio"]
    if ratio is None:
        ratio = best / (1.0 - best) if own_product else 0.0
    if own_product and seed == 0.0 and ratio == 0.0:
        raise scope_error(CALC_ID, "without product in the feed the reaction never starts.", "Give product or recycle.")
    share = ratio / (1.0 + ratio)
    if share > 1.0 - 1e-6:
        raise scope_error(CALC_ID, "this is practically a stirred tank.", "Use a recycle ratio below a million.")
    out |= {"space_time": space(share), "inlet_conversion": share * end, "ratio_used": ratio}
    if v["flow"] is not None:
        out["volume"] = v["flow"] * out["space_time"] / 60.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tubular reactor with recycle: volume and best recycle ratio",
        version="1.0.0",
        summary=(
            "Space time of a plug flow reactor whose outlet is partly led back to the inlet, for a power law or "
            "an autocatalytic reaction, compared with plug flow and a stirred tank, and the recycle ratio with "
            "the smallest volume for the autocatalytic one."
        ),
        keywords=(
            "recycle reactor",
            "recycle ratio",
            "autocatalytic reaction",
            "optimum recycle",
            "plug flow with recycle",
            "循环反应器",
            "循环比",
            "自催化反应",
            "最佳循环比",
            "管式反应器循环",
        ),
        inputs=(
            Param(
                "kinetics",
                "Rate law: power of the concentration of A, or autocatalytic, first order in A and in the product.",
                kind="choice",
                choices=("power", "autocatalytic"),
                default="power",
                default_reason="usual form for one reactant",
            ),
            ORDER,
            *RATE_CONSTANTS,
            CONCENTRATION,
            nonnegative(
                "product_ratio",
                "Moles of the product per mole of A in the feed, for autocatalytic.",
                "1",
                "M_P",
                required=False,
                default=0.0,
                default_reason="feed without product",
            ),
            Param(
                "conversion",
                "Conversion of A at the outlet.",
                unit="1",
                symbol="X",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.9999,
            ),
            nonnegative(
                "recycle_ratio",
                "Flow led back over flow that leaves.",
                "1",
                "R_c",
                required=False,
                default_reason="the best ratio of an autocatalytic reaction, else 0",
            ),
            positive("flow", "Volume flow of the fresh feed, for the volume.", "m**3/h", "q", required=False),
        ),
        outputs=(
            Output("space_time", "Volume over flow of the fresh feed.", "min", "τ"),
            Output("inlet_conversion", "Conversion at the inlet of the tube, after mixing.", "1", "X_i"),
            Output("ratio_used", "Recycle ratio.", "1", "R"),
            Output("best_ratio", "Recycle ratio with the smallest volume, for autocatalytic.", "1", "R_o"),
            Output("space_best", "Space time at this ratio.", "min", "τ_o"),
            Output("space_plug", "Space time without recycle.", "min", "τ_p"),
            Output("space_stirred", "Space time of a stirred tank.", "min", "τ_s"),
            Output("volume", "Volume.", "m**3", "V"),
        ),
        formulas=(
            "power: g = (1 − X)^n, s = k·C_A0^(n−1); autocatalytic: g = (1 − X)·(M_P + X), s = k_2·C_A0",
            "X_i = R·X/(R + 1), τ = (R + 1)/s·∫dX/g from X_i to X",
            "τ_p = ∫dX/(s·g) from 0 to X, τ_s = X/(s·g(X))",
            "τ_o = min τ(R)",
        ),
        assumptions=("Constant density and temperature, plug flow in the tube, no reaction in the loop.",),
        limitations=(
            (
                "For a power law with an order above 0 recycle always needs more volume; it may still pay for the "
                "heat removal or the wall velocity."
            ),
            "An autocatalytic reaction does not start in plug flow without product in the feed.",
        ),
        sources=(
            own(
                "Plug flow between the mixed inlet and the outlet",
                "Mole balance around the mixing point, with the rate law integrated in closed form or by Gauss points.",
            ),
            DESIGN_EQUATIONS,
        ),
        related=(
            "mechanical/U-3201",
            "mechanical/U-3101",
            "mechanical/U-3203",
        ),
        formula=_formula,
    )
)
