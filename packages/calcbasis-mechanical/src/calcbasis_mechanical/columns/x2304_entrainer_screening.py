"""mechanical/X-2304 — screening of an entrainer."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._antoine import ANTOINE, BASIS, antoine, constants
from ._common import bisect, inner_fraction, own, positive
from ._mixture import NRTL, WILSON, activity, boil, pair_table, unstable

CALC_ID = "mechanical/X-2304"


ENTRAINER = own(
    "Relative volatility in a third component",
    "Equilibrium of a boiling liquid at the given pressure along a line with a fixed share of the two components.",
)


def _formula(v, ctx):
    rows, pressure = v["components"], v["pressure"]
    curves = [antoine(CALC_ID, v, row) for row in rows]
    logs, missing = activity(CALC_ID, v, 3)
    boils = [f.temperature(pressure) for f in curves]

    def look(share, solvent):
        x = [share * (1.0 - solvent), (1.0 - share) * (1.0 - solvent), solvent]
        guess = sum(z * t for z, t in zip(x, boils, strict=True))
        t, y = boil(CALC_ID, logs, curves, x, pressure, guess)
        strong = [log + f.log_pressure(t) for log, f in zip(logs(x), curves, strict=True)]
        return strong[0] - strong[1], strong[2] - min(strong[:2]), t, x

    def find(share, log):
        """Smallest amount of solvent with the given logarithm of the relative volatility."""
        old, before = 0.0, look(share, 0.0)[0] - log
        for i in range(1, 201):
            new = i / 200.0 * (1.0 - 1e-9)
            now = look(share, new)[0] - log
            if before * now < 0.0:
                sign = 1.0 if now > 0.0 else -1.0
                return bisect(lambda s, sign=sign: sign * (look(share, s)[0] - log), old, new, 60)
            old, before = new, now
        return None

    share, solvent = v["light_share"], v["solvent_fraction"]
    bare, used, much = look(share, 0.0), look(share, solvent), look(share, 1.0 - 1e-9)
    out = {
        "original_volatility": math.exp(bare[0]),
        "volatility": math.exp(used[0]),
        "limit_volatility": math.exp(much[0]),
        "solvent_volatility": math.exp(used[1]),
        "temperature": used[2],
        "original_temperature": bare[2],
    }
    for name, part in (("equal_solvent", share), ("equal_solvent_1", 1.0 - 1e-9), ("equal_solvent_2", 1e-9)):
        found = find(part, 0.0)
        if found is not None:
            out[name] = found
    if v["wanted_volatility"] is not None:
        found = find(share, math.log(v["wanted_volatility"]))
        if found is None:
            ctx.warn("not_reached", "No amount of this solvent brings the wanted volatility at this share.")
        else:
            out["needed_solvent"], out["needed_ratio"] = found, found / (1.0 - found)
    if used[1] > math.log(0.5):
        ctx.warn(
            "light_solvent",
            "The solvent is nearly as volatile as one of the components: it will be found in the distillate.",
        )
    if abs(used[0]) < math.log(1.2):
        ctx.warn("weak", "Relative volatility below 1.2 with this amount: look for more solvent or for another one.")
    if unstable(logs, used[3]):
        ctx.warn("two_liquids", "With these constants the liquid splits in two layers.")
    if missing:
        ctx.warn("missing_pairs", f"{missing} pairs have no constants and count as ideal.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Entrainer for an azeotrope: how a solvent changes the relative volatility, and how much of it is needed"
        ),
        version="1.0.0",
        summary=(
            "Relative volatility of two components without a solvent, with a given amount of it and with very "
            "much of it, the solvent that breaks an azeotrope or reaches a wanted volatility, and the ends of the "
            "line of equal volatility."
        ),
        keywords=(
            "entrainer selection",
            "isovolatility curve",
            "equivolatility curve",
            "solvent for extractive distillation",
            "break an azeotrope with a solvent",
            "relative volatility with solvent",
            "等挥发度线",
            "夹带剂筛选",
            "萃取剂 选择",
            "溶剂 打破共沸",
        ),
        inputs=(
            Param("components", "The three components.", kind="table", min_rows=3, max_rows=3, fields=(*constants(),)),
            Param(
                "model",
                "Equation for the activity coefficients. constant_ij and constant_ji are τ_ij and τ_ji for nrtl, Λ_ij and Λ_ji for wilson.",
                kind="choice",
                choices=("nrtl", "wilson"),
                default="nrtl",
                default_reason="without pairs both mean an ideal liquid",
            ),
            pair_table(3, required=False),
            *BASIS,
            positive("pressure", "Pressure of the boiling liquid.", "kPa", "P"),
            inner_fraction(
                "light_share",
                "Share of component 1 in components 1 and 2, without the solvent.",
                "x_s",
                default=0.5,
                default_reason="equal parts",
            ),
            inner_fraction("solvent_fraction", "Mole fraction of the solvent (component 3) in the liquid.", "x_3"),
            Param(
                "wanted_volatility",
                "Relative volatility that the solvent shall bring; below 1 if component 2 shall go to the top.",
                symbol="α_w",
                hard_min=0.001,
                hard_max=1000.0,
                required=False,
            ),
        ),
        outputs=(
            Output("original_volatility", "Relative volatility of 1 to 2 without solvent.", "1", "α_0"),
            Output("volatility", "The same with the solvent.", "1", "α_S"),
            Output("limit_volatility", "The same with very much solvent.", "1", "α_L"),
            Output(
                "solvent_volatility",
                "Volatility of the solvent over the smaller one of components 1 and 2.",
                "1",
                "α_3",
            ),
            Output("temperature", "Boiling temperature with the solvent.", "degC", "t_S"),
            Output("original_temperature", "Boiling temperature without solvent.", "degC", "t_0"),
            Output("needed_solvent", "Mole fraction of solvent that gives the wanted volatility.", "1", "x_w"),
            Output("needed_ratio", "The same as solvent over components 1 and 2.", "1", "r_w"),
            Output(
                "equal_solvent",
                "Mole fraction of solvent at which both components are equally volatile, for this share.",
                "1",
                "x_e",
            ),
            Output(
                "equal_solvent_1",
                "The same with hardly any of component 2: end of the line of equal volatility on the edge 1-3.",
                "1",
                "x_e1",
            ),
            Output(
                "equal_solvent_2",
                "The same with hardly any of component 1: end of the line on the edge 2-3.",
                "1",
                "x_e2",
            ),
        ),
        formulas=(
            "x_1 = x_s·(1 − x_3), x_2 = (1 − x_s)·(1 − x_3)",
            "Σ γ_i·x_i·p_i(t) = P",
            "α = γ_1·p_1(t)/[γ_2·p_2(t)]",
            "α(x_w) = α_w, r_w = x_w/(1 − x_w)",
            "α(x_e) = 1",
            "α_3 = γ_3·p_3(t)/min[γ_1·p_1(t), γ_2·p_2(t)]",
        ),
        assumptions=(
            "The vapour is an ideal gas; one liquid phase.",
            "The constants of the activity coefficients do not change with temperature.",
        ),
        limitations=(
            (
                "The line of equal volatility that ends on the edge 1-3 or 2-3 tells which component leaves at the "
                "top of an extractive column: the one whose edge the line meets."
            ),
            ("A good solvent is also cheap, stable, harmless and easy to separate; this looks only at the volatility."),
            "Constants estimated or fitted elsewhere are good for a ranking, not for the design.",
        ),
        sources=(
            ENTRAINER,
            ANTOINE,
            NRTL,
            WILSON,
        ),
        related=(
            "mechanical/X-2306",
            "mechanical/X-1213",
            "mechanical/X-2303",
            "mechanical/X-1204",
        ),
        formula=_formula,
    )
)
