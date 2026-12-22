"""mechanical/F-1108 — viscosity of two oils mixed."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

D7152 = Source(
    title="ASTM D7152-23: Calculating viscosity of a blend of petroleum products (official preview)",
    publisher="ASTM International",
    license_status="method_cited",
    year=2023,
    section="Equations 2 and 3, procedures C and D (ASTM blending method)",
    url="https://cdn.standards.iteh.ai/samples/116312/40bb8b49813a43f5bb7233977b64cf7a/ASTM-D7152-23.pdf",
    note="The free preview was read for the function W = lg lg Z, for the rule that W of the blend is the mean of the W of "
    "the parts weighted with their shares, and for its inverse. The examples of the appendix are not in the preview.",
)

CALC_ID = "mechanical/F-1108"


def _shift(viscosity: float) -> float:
    return viscosity + 0.7 + math.exp(-1.47 - 1.84 * viscosity - 0.51 * viscosity**2)


def _w(viscosity: float) -> float:
    return math.log10(math.log10(_shift(viscosity)))


def _viscosity(w: float, low: float, high: float) -> float:
    for _ in range(200):
        middle = 0.5 * (low + high)
        if _w(middle) < w:
            low = middle
        else:
            high = middle
    return 0.5 * (low + high)


def _formula(v, ctx):
    a, b, share, target = v["viscosity_a"], v["viscosity_b"], v["share_b"], v["target_viscosity"]
    if (share is None) == (target is None):
        raise CalcError(
            "missing_input" if share is None else "invalid_value",
            f"{CALC_ID}: give either the share of oil B or the viscosity you want.",
            hint="share_b returns the viscosity of the blend; target_viscosity returns the share of oil B.",
        )
    wa, wb = _w(a), _w(b)
    if share is None:
        if not min(a, b) <= target <= max(a, b) or a == b:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: a blend of these oils cannot have {target:g} mm²/s. No result is returned.",
                hint="The wanted viscosity must lie between those of two different oils.",
            )
        share = (_w(target) - wa) / (wb - wa)
        blend = target
    else:
        blend = _viscosity(wa + share * (wb - wa), min(a, b), max(a, b))
    out = {
        "blend_viscosity": blend,
        "share_of_b": share,
        "linear_mean": a + share * (b - a),
        "blend_function": wa + share * (wb - wa),
    }
    if v["volume_a"] is not None and share < 1.0:
        out["volume_b"] = v["volume_a"] * share / (1.0 - share)
        out["total_volume"] = v["volume_a"] / (1.0 - share)
    if max(a, b) > 20.0 * min(a, b):
        ctx.warn("oils_far_apart", "The oils differ by more than 20 times in viscosity; measure a sample of the blend.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Viscosity of two oils mixed, and the share for a wanted viscosity",
        version="1.0.0",
        summary=(
            "Kinematic viscosity of a blend of two oils from their viscosities at the same temperature and the "
            "share of the second one, or the share that gives a wanted viscosity, with the volume to add to the "
            "oil in the tank."
        ),
        keywords=(
            "oil blend viscosity",
            "mixing two hydraulic oils",
            "mix two oil grades",
            "ASTM D7152",
            "viscosity of oil mixture",
            "how much oil to add to change viscosity",
            "混合油粘度",
            "两种油混合",
            "调合粘度",
            "掺油比例",
            "混油 加多少",
        ),
        inputs=(
            Param(
                "viscosity_a",
                "Kinematic viscosity of oil A, at the temperature of interest.",
                unit="mm**2/s",
                symbol="ν_A",
                hard_min=0.21,
                hard_max=1.0e6,
            ),
            Param(
                "viscosity_b",
                "Kinematic viscosity of oil B at the same temperature.",
                unit="mm**2/s",
                symbol="ν_B",
                hard_min=0.21,
                hard_max=1.0e6,
            ),
            Param(
                "share_b",
                "Share of oil B in the volume of the blend. Between 0 and 1, or in percent with the unit %.",
                symbol="x",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "target_viscosity",
                "Wanted viscosity of the blend.",
                unit="mm**2/s",
                symbol="ν_t",
                hard_min=0.21,
                required=False,
            ),
            positive("volume_a", "Volume of oil A, for example the oil in the tank.", "L", "V_A", required=False),
        ),
        outputs=(
            Output("blend_viscosity", "Viscosity of the blend.", "mm**2/s", "ν"),
            Output("share_of_b", "Share of oil B in the volume.", "1", "x_B"),
            Output(
                "linear_mean", "Plain mean of the two viscosities, for comparison: it is too high.", "mm**2/s", "ν_l"
            ),
            Output("blend_function", "Value of W for the blend.", "1", "W", intermediate=True),
            Output("volume_b", "Volume of oil B to add.", "L", "V_B"),
            Output("total_volume", "Volume of the blend.", "L", "V"),
        ),
        formulas=(
            "Z(ν) = ν + 0.7 + exp(−1.47 − 1.84·ν − 0.51·ν²), W(ν) = lg lg Z(ν)",
            "W(ν) = (1 − x)·W(ν_A) + x·W(ν_B)",
            "x_B = [W(ν_t) − W(ν_A)]/[W(ν_B) − W(ν_A)]",
            "ν_l = (1 − x)·ν_A + x·ν_B",
            "V_B = V_A·x/(1 − x), V = V_A/(1 − x)",
        ),
        assumptions=(("Both oils mix completely and keep the sum of their volumes."),),
        limitations=(
            ("Made for petroleum oils without viscosity improvers. Measure the blend where the viscosity matters."),
            (
                "Mixing oils can spoil them: additives may react with each other. Ask the makers before you mix "
                "two brands."
            ),
        ),
        sources=(D7152,),
        related=(
            "mechanical/F-1103",
            "mechanical/F-1102",
            "mechanical/F-1107",
        ),
        formula=_formula,
    )
)
