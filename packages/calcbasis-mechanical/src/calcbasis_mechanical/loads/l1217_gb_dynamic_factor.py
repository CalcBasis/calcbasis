"""mechanical/L-1217 — dynamic factor on live loads, GB 55001-2021 4.2.16 and GB 50009-2012 5.6."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb_live_sources import gb50009, gb55001

CALC_ID = "mechanical/L-1217"
MINIMUM = 1.1
HANDLING = (1.1, 1.3)
HELICOPTER = 1.4


def _formula(v, ctx):
    case = v["load_case"]
    mu = v["dynamic_factor"]
    if case == "helicopter":
        mu = HELICOPTER if mu is None else mu
    elif case == "handling":
        if mu is None:
            mu = HANDLING[1]
            ctx.warn("upper_value", "GB 50009 5.6.2 gives 1.1 to 1.3 for handling, vehicles starting and braking; "
                     "1.3 is used.")  # fmt: skip
        elif not HANDLING[0] <= mu <= HANDLING[1]:
            ctx.warn("outside_range", f"μ = {mu:g} is outside the 1.1 to 1.3 range of GB 50009 5.6.2.")
    else:
        if mu is None:
            raise CalcError("missing_input", f"{CALC_ID}: other dynamic loads need a dynamic factor.",
                            hint="Give dynamic_factor from the machine data; GB 55001 4.2.16 sets at least 1.1.")  # fmt: skip
    if mu < MINIMUM:
        raise CalcError("out_of_scope", f"{CALC_ID}: dynamic factor {mu:g} is below 1.1.",
                        hint="GB 55001 4.2.16: the dynamic factor is not less than 1.1.")  # fmt: skip
    if case in ("handling", "helicopter"):
        ctx.warn("slab_and_beams", "The dynamic part goes to slabs and beams only, not to columns and foundations.")
    out = {"dynamic_factor_used": mu}
    if v["static_load"] is not None:
        out["dynamic_load"] = mu * v["static_load"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Dynamic factor on live loads (GB 55001, GB 50009)",
        version="1.0.0",
        summary=(
            "Dynamic factor applied to a live load or equipment weight treated as static: not less than 1.1 (GB "
            "55001-2021 4.2.16), 1.1 to 1.3 for handling and vehicle starting and braking and 1.4 for "
            "helicopters with hydraulic gear, to slabs and beams only (GB 50009-2012 5.6.2, 5.6.3)."
        ),
        keywords=(
            "GB 55001",
            "dynamic factor",
            "impact factor",
            "动力系数",
            "冲击系数",
            "动力荷载",
            "搬运装卸",
            "活荷载",
        ),  # fmt: skip
        inputs=(
            Param(
                "load_case",
                "handling (handling goods, vehicles starting and braking), helicopter or other.",
                kind="choice",
                choices=("handling", "helicopter", "other"),
            ),  # fmt: skip
            Param(
                "dynamic_factor",
                "Dynamic factor, if chosen by the designer.",
                unit="1",
                symbol="μ",
                required=False,
                hard_min=0.0,
            ),  # fmt: skip
            Param(
                "static_load", "Static live load or weight.", unit="kN", symbol="Q", required=False, hard_min=0.0
            ),  # fmt: skip
        ),
        outputs=(
            Output("dynamic_factor_used", "Dynamic factor used.", "1", "μ_d"),
            Output("dynamic_load", "Load with the dynamic factor.", "kN", "μ_d Q"),
        ),
        formulas=("Q_d = μ Q, μ ≥ 1.1; 1.1–1.3 handling and vehicles; 1.4 helicopters (hydraulic gear)",),
        assumptions=("Handling without a chosen factor takes the upper value 1.3.",),
        limitations=("A full dynamic analysis of vibrating machinery is outside this simplification.",),
        sources=(
            gb55001(
                "4.2.16",
                "Dynamic loads simplified to static loads on floors and beams are multiplied by a "
                "dynamic factor not less than 1.1.",
            ),  # fmt: skip
            gb50009(
                "5.6.1 to 5.6.3",
                "Handling and loading goods and vehicle starting and braking 1.1 to 1.3; helicopters with "
                "hydraulic tyred landing gear 1.4; dynamic loads go to slabs and beams only.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-1216",),
        formula=_formula,
    )
)
