"""mechanical/G-1005 — fundamental, accidental and serviceability load combinations, GB 50068-2018 and GB 55001-2021."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._en1990 import worst

CALC_ID = "mechanical/G-1005"
# GB 55001 3.1.13 and GB 50068 table 8.2.9
GAMMA_G, GAMMA_Q, GAMMA_Q_HEAVY = 1.3, 1.5, 1.4
# ψc, ψf, ψq
ROOF = (0.7, 0.5, 0.0)
SNOW = {"zone_1": (0.7, 0.6, 0.5), "zone_2": (0.7, 0.6, 0.2), "zone_3": (0.7, 0.6, 0.0)}
WIND = (0.6, 0.4, 0.0)
TEMPERATURE = (0.6, 0.5, 0.4)
LIVE = ("live_combination_factor", "live_frequent_factor", "live_quasi_permanent_factor")
CODES = {"none": 0, "live": 1, "roof": 2, "snow": 3, "wind": 4, "temperature": 5}
CODE_TEXT = "1 floor live load, 2 roof live load, 3 snow, 4 wind, 5 temperature, 0 none"
C, F, Q = 0, 1, 2
# combination -> index of ψ for the leading and for the other variable loads; None is the characteristic value
SERVICE = {"standard": (None, C), "frequent": (F, Q), "quasi_permanent": (Q, Q)}


def _variables(v):
    """(name, γQ·γL, ψ, possible effects) of each variable load that was given."""
    out = []
    life = v["life_factor"]
    if v["live_effect"] is not None:
        psi = tuple(v[n] for n in LIVE)
        if None in psi:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: live_effect needs its three ψ factors. No result is returned.",
                hint="Take them from the live load table, GB 55001 table 4.2.2; L-1209 gives them for roofs.",
            )
        if not psi[C] >= psi[F] >= psi[Q]:
            raise CalcError(
                "invalid_input",
                f"{CALC_ID}: the live load factors must fall from ψ_c to ψ_f to ψ_q. No result is returned.",
                hint="Check the order of the three factors.",
            )
        heavy = v["live_load_type"] == "industrial_floor_over_4_kpa"
        out.append(("live", life * (GAMMA_Q_HEAVY if heavy else GAMMA_Q), psi, (v["live_effect"],)))
    if v["roof_live_effect"] is not None:
        out.append(("roof", life * GAMMA_Q, ROOF, (v["roof_live_effect"],)))
    if v["snow_effect"] is not None:
        if v["snow_zone"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: snow_effect needs snow_zone, which sets ψ_q. No result is returned.",
                hint="Enter the snow load zone of GB 50009 appendix E.",
            )
        out.append(("snow", GAMMA_Q, SNOW[v["snow_zone"]], (v["snow_effect"],)))
    for name, psi in (("wind", WIND), ("temperature", TEMPERATURE)):
        values = tuple(x for x in (v[f"{name}_effect"], v[f"{name}_effect_reverse"]) if x is not None)
        if values:
            out.append((name, GAMMA_Q, psi, values))
    return out


def _alternatives(actions):
    """Sets that act together: the live load of an inaccessible roof goes with neither snow nor wind (5.3.3)."""
    names = {a[0] for a in actions}
    if "roof" in names and names & {"snow", "wind"}:
        return [[a for a in actions if a[0] != "roof"], [a for a in actions if a[0] not in ("snow", "wind")]]
    return [actions]


def _variable_part(actions, sign, lead, other, factored=False):
    """(largest sum in the direction of sign, leading load) over all leading loads."""
    best = (0.0, "none")
    for together in _alternatives(actions):
        for leader, *_ in together:
            total = 0.0
            for name, gamma, psi, values in together:
                index = lead if name == leader else other
                total += (gamma if factored else 1.0) * (1.0 if index is None else psi[index]) * worst(values, sign)
            relieves = next(worst(a[3], sign) for a in together if a[0] == leader) == 0.0
            if total > best[0] and not relieves:
                best = (total, leader)
    return best


def _formula(v, ctx):
    permanent = [g for g in (v["permanent_effect"], v["second_permanent_effect"]) if g is not None]
    actions = _variables(v)
    k = v["importance_factor"]
    dead = sum(permanent)
    out = {}
    for sign, side in ((1.0, "maximum"), (-1.0, "minimum")):
        moving, leader = _variable_part(actions, sign, None, C, factored=True)
        static = sum(max(GAMMA_G * sign * g, v["permanent_factor_favourable"] * sign * g) for g in permanent)
        out[f"design_{side}"] = sign * k * (static + moving) + 0.0
        out[f"design_{side}_leading_load"] = CODES[leader]
        for kind, (lead, other) in SERVICE.items():
            out[f"{kind}_{side}"] = dead + sign * _variable_part(actions, sign, lead, other)[0]
        if v["accidental_effect"] is not None:
            lead = F if v["accidental_main_value"] == "frequent" else Q
            out[f"accidental_{side}"] = dead + v["accidental_effect"] + sign * _variable_part(actions, sign, lead, Q)[0]
    if not actions:
        ctx.warn("permanent_only", "No variable load was given; only permanent loads are combined.")
    values = [v["permanent_effect"], out["design_maximum"], out["design_minimum"]]
    if min(values) < 0.0 < max(values):
        ctx.warn("sign_reversal", "The effect changes sign between combinations; check the member for both directions.")
    return out


def _effect(name, description, symbol):
    return Param(name, description, symbol=symbol, required=False)


def _source(title, section, note):
    return Source(
        title=title,
        publisher="Ministry of Housing and Urban-Rural Development of the PRC",
        license_status="method_cited",
        section=section,
        note=note + " Read from a public full-text copy (yuanlin8.com building code library) on 2026-12-22.",
    )


register(
    Calculation(
        id=CALC_ID,
        name="Chinese load combinations, ULS and SLS (GB 50068)",
        version="1.0.0",
        summary=(
            "Largest and smallest value of a member effect in the fundamental, accidental, standard, frequent and "
            "quasi-permanent combinations of GB 50068-2018 and GB 50009, with the factors 1.3 and 1.5 of GB 55001-2021, "
            "trying every variable load as the leading one. Effects of one kind in any consistent unit."
        ),
        keywords=(
            "GB 50068 load combination",
            "GB 55001 partial factors 1.3 1.5",
            "Chinese code load combination",
            "fundamental combination",
            "standard frequent quasi-permanent combination GB 50009",
            "荷载组合 国标",
            "基本组合 标准组合",
            "频遇组合 准永久组合",
            "分项系数 1.3 1.5",
            "荷载效应组合设计值",
        ),
        inputs=(
            Param("permanent_effect", "Effect of self-weight and other permanent loads, with its sign.", symbol="S_G1"),
            _effect(
                "second_permanent_effect", "Effect of another permanent load that may act against the first.", "S_G2"
            ),
            _effect("live_effect", "Effect of the floor live load, or of an accessible roof.", "S_L"),
            *(
                Param(name, text, symbol=symbol, required=False, hard_min=0.0, hard_max=1.0)
                for name, text, symbol in (
                    (LIVE[C], "Combination value factor of that live load.", "ψ_c"),
                    (LIVE[F], "Frequent value factor of that live load.", "ψ_f"),
                    (LIVE[Q], "Quasi-permanent value factor of that live load.", "ψ_q"),
                )
            ),
            Param(
                "live_load_type",
                "Industrial floors with a live load above 4 kN/m² take the factor 1.4 in place of 1.5.",
                kind="choice",
                choices=("general", "industrial_floor_over_4_kpa"),
                default="general",
                default_reason="The larger factor.",
            ),
            _effect("roof_live_effect", "Effect of the live load of an inaccessible roof.", "S_R"),
            _effect("snow_effect", "Effect of snow.", "S_S"),
            Param(
                "snow_zone",
                "Snow load zone I, II or III, for the quasi-permanent factor.",
                kind="choice",
                choices=tuple(SNOW),
                required=False,
            ),
            _effect("wind_effect", "Effect of wind.", "S_W"),
            _effect("wind_effect_reverse", "Effect of wind from the opposite side or of uplift.", "S_W2"),
            _effect("temperature_effect", "Effect of a rise in temperature.", "S_T"),
            _effect("temperature_effect_reverse", "Effect of a fall in temperature.", "S_T2"),
            Param(
                "life_factor",
                "Design-life factor of the floor and roof live loads, see L-1003.",
                symbol="γ_L",
                default=1.0,
                default_reason="Design working life of 50 years.",
                hard_min=0.9,
                hard_max=1.1,
            ),
            Param(
                "importance_factor",
                "Importance factor of the structure, applied to the fundamental combination only.",
                symbol="γ_0",
                default=1.0,
                default_reason="Safety class 2.",
                hard_min=0.9,
            ),
            Param(
                "permanent_factor_favourable",
                "Partial factor of a permanent load that relieves; at most 1.0.",
                symbol="γ_Ginf",
                default=1.0,
                default_reason="The upper limit in the code.",
                hard_min=0.0,
                hard_max=1.0,
            ),
            _effect("accidental_effect", "Design effect of an accidental load, with its sign.", "S_Ad"),
            Param(
                "accidental_main_value",
                "Value of the main variable load with the accident; the design code of the structure chooses.",
                kind="choice",
                choices=("frequent", "quasi_permanent"),
                default="frequent",
                default_reason="The larger one.",
            ),
        ),
        outputs=(
            Output("design_maximum", "Fundamental combination with γ_0, largest.", "1", "S_d1"),
            Output("design_minimum", "Fundamental combination with γ_0, smallest.", "1", "S_d2"),
            Output("standard_maximum", "Standard combination, largest.", "1", "S_k1"),
            Output("standard_minimum", "Standard combination, smallest.", "1", "S_k2"),
            Output("frequent_maximum", "Frequent combination, largest.", "1", "S_f1"),
            Output("frequent_minimum", "Frequent combination, smallest.", "1", "S_f2"),
            Output("quasi_permanent_maximum", "Quasi-permanent combination, largest.", "1", "S_q1"),
            Output("quasi_permanent_minimum", "Quasi-permanent combination, smallest.", "1", "S_q2"),
            Output("accidental_maximum", "Accidental combination, largest.", "1", "S_a1"),
            Output("accidental_minimum", "Accidental combination, smallest.", "1", "S_a2"),
            Output("design_maximum_leading_load", f"Leading load: {CODE_TEXT}.", "1", "L_1", intermediate=True),
            Output("design_minimum_leading_load", f"Leading load: {CODE_TEXT}.", "1", "L_2", intermediate=True),
        ),
        formulas=(
            "fundamental: γ_0·(Σγ_G·S_G + γ_Q·γ_L·S_1 + Σγ_Q·γ_L·ψ_c·S_j)",
            "accidental: ΣS_G + S_Ad + (ψ_f or ψ_q)·S_1 + Σψ_q·S_j",
            "standard: ΣS_G + S_1 + Σψ_c·S_j",
            "frequent: ΣS_G + ψ_f·S_1 + Σψ_q·S_j",
            "quasi-permanent: ΣS_G + Σψ_q·S_j",
        ),
        assumptions=(
            "Effects are linear in the loads, so they can be added.",
            "γ_G is 1.3 when a permanent load is unfavourable; γ_Q is 1.5, and 0 when a variable load relieves.",
            "The live load of an inaccessible roof does not act together with snow or wind (GB 50009 5.3.3).",
            "γ_L is 1 for snow, wind and temperature; choose the return period of snow and wind by the design working life.",
        ),
        limitations=(
            "The factors 1.2, 1.35 and 1.4 of GB 50009-2012 are no longer used; GB 55001 replaced them in 2022.",
            "Prestress, crane and dust loads are not covered. The seismic combination is in L-8107.",
            "Overturning, sliding and flotation take the factors of the design code of the structure.",
        ),
        sources=(
            _source(
                "GB 50068-2018, Unified standard for reliability design of building structures",
                "8.2.4, 8.2.5, 8.2.8 to 8.2.10, 8.3.2; formulas (8.2.4-2), (8.2.5-2), (8.3.2-2), (8.3.2-4), (8.3.2-6)",
                "Combinations and table 8.2.9 of partial factors.",
            ),
            _source(
                "GB 55001-2021, General code for engineering structures",
                "3.1.13, 3.1.16, 4.2.8, 4.5.7, 4.6.10, 4.7.7",
                "Least partial factors 1.3, 1.5 and 1.4; ψ factors of inaccessible roofs, snow, wind and temperature.",
            ),
            _source(
                "GB 50009-2012, Load code for the design of building structures",
                "3.2.3 to 3.2.10, 5.3.3",
                "Load of an inaccessible roof need not act together with snow or wind.",
            ),
        ),
        related=("mechanical/L-8107", "mechanical/L-1003", "mechanical/L-1209"),
        formula=_formula,
    )
)
