"""mechanical/D-2107 — effect of vapour bled from an evaporator on its steam use."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BLEEDING, positive, scope_error

CALC_ID = "mechanical/D-2107"


def _formula(v, ctx):
    n, w = int(v["effects"]), v["evaporation"]
    bleeds = []
    for flow, effect in (("bleed_flow", "bleed_effect"), ("second_bleed_flow", "second_bleed_effect")):
        if (v[flow] is None) != (v[effect] is None):
            raise CalcError("missing_input", f"{CALC_ID}: {flow} and {effect} belong together.", hint="Give both.")
        if v[flow] is None:
            continue
        i = int(v[effect])
        if i > n:
            raise scope_error(CALC_ID, f"there is no effect {i} of {n}.", "Count from the steam end.")
        bleeds.append((v[flow], i))
    total = sum(b for b, _ in bleeds)
    extra = sum(b * (n - i) for b, i in bleeds) / n
    plain = w / n
    steam = plain + extra
    vapor = steam
    for i in range(1, n + 1):
        if i > 1:
            vapor -= sum(b for b, k in bleeds if k == i - 1)
        if vapor < 0.0:
            break
    last = vapor - sum(b for b, k in bleeds if k == n)
    if vapor < 0.0 or last < -1e-9 * w:
        raise scope_error(
            CALC_ID, "more vapour is bled off than the effects give.", "Lower the bleeding or raise the evaporation."
        )
    return {
        "steam_flow": steam,
        "steam_without_bleeding": plain,
        "extra_steam": extra,
        "steam_saved_outside": total - extra,
        "saved_share": (total - extra) / total,
        "economy": w / steam,
        "economy_without_bleeding": float(n),
        "condenser_vapor": max(last, 0.0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Vapour bleeding from a multiple effect evaporator",
        version="1.0.0",
        summary=(
            "Heating steam of a multiple effect evaporator when vapour is bled from one or two effects to heat "
            "something else, and the live steam that this saves in the whole plant."
        ),
        keywords=(
            "vapor bleeding",
            "extra steam",
            "steam economy with bleeding",
            "multiple effect evaporator",
            "sugar juice heating",
            "额外蒸汽",
            "引出二次蒸汽",
            "抽汽",
            "多效蒸发节能",
            "蒸汽经济性",
        ),
        inputs=(
            positive("evaporation", "Water evaporated in all effects together.", "kg/h", "W"),
            Param("effects", "Number of effects.", unit="1", symbol="n", whole=True, hard_min=1, hard_max=20),
            positive("bleed_flow", "Vapour bled off for heating elsewhere.", "kg/h", "B_1"),
            Param(
                "bleed_effect",
                "Effect it comes from, counted from the steam end.",
                unit="1",
                symbol="i_1",
                whole=True,
                hard_min=1,
                hard_max=20,
            ),
            positive("second_bleed_flow", "Vapour bled from a second place.", "kg/h", "B_2", required=False),
            Param(
                "second_bleed_effect",
                "Effect of the second place.",
                unit="1",
                symbol="i_2",
                required=False,
                whole=True,
                hard_min=1,
                hard_max=20,
            ),
        ),
        outputs=(
            Output("steam_flow", "Heating steam of the evaporator.", "kg/h", "S"),
            Output("steam_without_bleeding", "Heating steam for the same evaporation without bleeding.", "kg/h", "S_0"),
            Output("extra_steam", "More steam because of the bleeding.", "kg/h", "S_x"),
            Output("steam_saved_outside", "Live steam that the plant saves, after the extra steam.", "kg/h", "S_n"),
            Output("saved_share", "Saved steam over the vapour bled off.", "1", "y_s"),
            Output("economy", "Water evaporated per kg of steam.", "1", "R_S"),
            Output("economy_without_bleeding", "The same without bleeding.", "1", "R_0"),
            Output("condenser_vapor", "Vapour left for the condenser.", "kg/h", "V_c"),
        ),
        formulas=(
            "S_0 = W/n",
            "S_x = [B_1·(n − i_1) + B_2·(n − i_2)]/n",
            "S = S_0 + S_x, R_S = W/S, R_0 = n",
            "S_n = B_1 + B_2 − S_x = (B_1·i_1 + B_2·i_2)/n, y_s = S_n/(B_1 + B_2)",
            "V_c = S − B_1 − B_2",
        ),
        assumptions=(
            (
                "One kg of vapour evaporates one kg of water in the next effect: equal latent heats, feed at its "
                "boiling point, no loss."
            ),
            ("The bled vapour replaces the same mass of live steam."),
        ),
        limitations=(
            (
                "Vapour from a late effect saves more but is colder. Check that it is hot enough for its purpose "
                "with mechanical/D-2101."
            ),
            ("Bleeding changes the load of each effect, so the heating surfaces are no longer equal."),
        ),
        sources=(BLEEDING,),
        related=(
            "mechanical/D-2106",
            "mechanical/D-2101",
            "mechanical/D-2109",
        ),
        formula=_formula,
    )
)
