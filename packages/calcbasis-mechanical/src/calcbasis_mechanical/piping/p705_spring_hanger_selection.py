"""mechanical/P-705 — variable spring hanger load variation and constant support check."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-705"

DIRECTIONS = ("up", "down")

VARIABILITY = Source(
    title="Load variation of a variable spring support between the cold and hot positions",
    license_status="own_derivation",
    note="A spring of rate k that travels Δ changes its load by k·Δ. With the spring set to carry the "
    "operating load, the installed (cold) load is the hot load plus k·Δ when the pipe moves up and minus "
    "k·Δ when it moves down. Variability is k·Δ divided by the hot load.",
)
MSS_SP58 = Source(
    title="MSS SP-58, Pipe Hangers and Supports: Materials, Design, Manufacture, Selection, Application and "
    "Installation",
    license_status="method_cited",
    note="Source of the customary 25 % limit on load variation of variable spring hangers, above which a "
    "constant support is used. Quoted from general knowledge of the standard, not read. Lines to sensitive "
    "equipment are often held to a tighter figure set by the project.",
)


def _formula(v, ctx):
    hot, move, limit = v["hot_load"], v["vertical_movement"], v["allowable_variability"]
    out = {"maximum_spring_rate": limit / 100.0 * hot / move}
    rate = v["spring_rate"]
    if rate is None:
        return out
    change = rate * move
    cold = hot + change if v["movement_direction"] == "up" else hot - change
    if cold <= 0.0:
        raise CalcError(
            "out_of_scope",
            "The spring would be fully unloaded in the cold position.",
            hint="Choose a softer spring or a constant support.",
        )
    out["load_variation"] = change
    out["variability"] = change / hot * 100.0
    out["cold_load"] = cold
    if out["variability"] > limit:
        ctx.warn(
            "constant_support_needed",
            f"Variability {out['variability']:.1f} % is above the {limit:g} % limit: use a softer spring or a "
            "constant support.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Variable spring hanger load variation",
        version="1.0.0",
        summary=(
            "Load change k·Δ of a variable spring hanger as the pipe moves from cold to hot, the variability "
            "as a percentage of the operating load, the cold (installed) load, and the stiffest spring that "
            "stays within the allowed variability; flags when a constant support is needed."
        ),
        keywords=(
            "variable spring hanger",
            "spring hanger variability",
            "constant support hanger",
            "hot load cold load",
            "MSS SP-58 25 percent",
            "弹簧支吊架选型",
            "荷载变化率",
            "恒力吊架",
        ),
        inputs=(
            Param(
                "hot_load",
                "Load the support carries in the operating (hot) position, from the weight balance.",
                unit="N",
                symbol="W_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "vertical_movement",
                "Vertical travel of the pipe at the support between cold and hot, as a positive length.",
                unit="mm",
                symbol="Δ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "movement_direction",
                "Which way the pipe moves at the support going from cold to hot. No default.",
                kind="choice",
                choices=DIRECTIONS,
            ),
            Param(
                "spring_rate",
                "Spring rate of the candidate hanger from the maker's table. Optional: without it only the "
                "maximum spring rate is returned.",
                unit="N/mm",
                symbol="k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_variability",
                "Largest load variation allowed, as a percentage of the hot load.",
                unit="percent",
                symbol="V_allow",
                default=25.0,
                default_reason="25 % is the customary limit for variable springs in MSS SP-58; projects often "
                "ask for less near rotating equipment",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
        ),
        outputs=(
            Output("variability", "Load variation as a percentage of the hot load.", "percent", "V"),
            Output("cold_load", "Installed load in the cold position.", "N", "W_c"),
            Output("load_variation", "Change of spring load over the travel.", "N", "ΔF"),
            Output("maximum_spring_rate", "Stiffest spring within the allowed variability.", "N/mm", "k_max"),
        ),
        formulas=(
            "ΔF = k·Δ",
            "V = ΔF/W_h",
            "W_c = W_h ± ΔF",
            "k_max = V_allow·W_h/Δ",
        ),
        assumptions=(
            "The spring is set to carry the operating load in the hot position (hot balanced).",
            "The spring rate is constant over the travel and the travel stays inside the working range.",
            "Plus applies when the pipe moves up from cold to hot, minus when it moves down.",
        ),
        limitations=(
            "The working travel range and the load range of the hanger size must be checked in the maker's "
            "table; they are not checked here.",
            "The cold load differs from the hot load, so the weight is redistributed to neighbouring "
            "supports and nozzles in the cold position; that needs a pipe stress analysis.",
            "Constant supports, sway braces and snubbers are not sized.",
        ),
        sources=(VARIABILITY, MSS_SP58),
        related=("mechanical/P-704", "mechanical/P-601", "mechanical/P-701"),
        formula=_formula,
    )
)
