"""mechanical/C-6401 — Bored piles and mini-piles in rock (Hong Kong)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import hk_foundations, positive

CALC_ID = "mechanical/C-6401"

# Category: allowable bearing, bond in compression, bond in permanent tension (kPa), least socket (m).
_ROCK = {
    "1a": (10000.0, 700.0, 350.0, 0.5),
    "1b": (7500.0, 700.0, 350.0, 0.5),
    "1c": (5000.0, 700.0, 350.0, 0.3),
    "1d": (3000.0, 300.0, 150.0, 0.3),
    "2": (3000.0, 300.0, 150.0, 0.3),
}
SCOPE = "Follows the Code of Practice for Foundations 2017 of Hong Kong."


def _formula(v, ctx):
    kind, size, socket = v["pile_type"], v["socket_diameter"], v["socket_length"]
    bearing, press, pull, least = _ROCK[v["rock"]]
    if socket < least * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: this rock needs a socket of at least {least:g} m.",
            hint="Note 3 of Table 2.1. Make the socket longer.",
        )
    if (kind == "belled") != (v["base_diameter"] is not None):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: base_diameter belongs to a belled pile, and it needs it.",
            hint="A straight pile rests on the socket diameter.",
        )
    result = {}
    if kind == "mini":
        lost = [n for n in ("bar_count", "bar_diameter", "bar_strength") if v[n] is None]
        if lost:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a mini-pile also needs {', '.join(lost)}.",
                hint="Its bars carry the whole load.",
            )
        count, bar = v["bar_count"], v["bar_diameter"]
        if count > 5 or bar > 50.0 or size > 0.45:
            ctx.warn(
                "special_mini_pile",
                "The rules are for up to five bars of up to 50 mm and a casing of up to 450 mm. Others need their own study and trial piles.",
            )
        counted = socket - least
        steel = 0.475 * v["bar_strength"] * count * math.pi * bar**2 / 4.0 / 1000.0
        rim = v["bar_perimeter"] if v["bar_perimeter"] is not None else (math.pi * bar if count == 1 else None)
        if rim is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: several bars need bar_perimeter.",
                hint="Four bars: 4·a + π·d with a between bar axes. Five bars: the circle around them.",
            )
        grout = 0.8 * rim * counted
        side = math.pi * size * counted
        bond, tied = press * side, pull * side
        capacity = min(steel, bond, grout)
        result = {"steel_load": steel, "grout_load": grout}
        if capacity > 2350.0 * (1.0 + 1e-9):
            ctx.warn("large_load", "A mini-pile usually carries no more than 2350 kN without wind.")
        uplift = min(steel, tied, grout)
        base = 0.0
    else:
        shaft = v["shaft_diameter"] if v["shaft_diameter"] is not None else size
        if shaft <= 0.75:
            ctx.warn("small_shaft", "Large diameter bored piles are wider than 750 mm.")
        foot = v["base_diameter"] if kind == "belled" else size
        if kind == "belled" and not size <= foot <= 1.65 * shaft * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the bell-out must be wider than the socket and no more than 1.65 shaft diameters.",
                hint=f"The largest base here is {1.65 * shaft:.4g} m wide.",
            )
        base = bearing * math.pi * foot**2 / 4.0
        counted = max(socket - (0.75 if kind == "belled" else least), 0.0)
        with_base = min(counted, size, 3.0) if kind == "belled" else min(counted, 2.0 * size, 6.0)
        bond = press * math.pi * size * with_base
        capacity = (
            base + bond if v["count"] == "both" else base if v["count"] == "base" else press * math.pi * size * counted
        )
        uplift = pull * math.pi * size * counted
        result = {"base_load": base, "length_with_base": with_base}
    result = {
        "allowable_load": capacity,
        "bond_load": bond,
        "allowable_uplift": uplift,
        **result,
        "counted_length": counted,
    }
    uses = []
    if v["load"] is not None:
        uses.append(v["load"] / capacity if capacity > 0.0 else math.inf)
    if v["uplift"] is not None:
        uses.append(v["uplift"] / uplift if uplift > 0.0 else math.inf)
    if uses:
        if max(uses) == math.inf:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: no length of the socket counts, so it takes no load by bond.",
                hint="Make the socket longer.",
            )
        result["utilization"] = use = 100.0 * max(uses)
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is {use:.4g} % of the resistance.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bored piles and mini-piles in rock (Hong Kong)",
        version="1.0.0",
        summary="Allowable load of a large diameter bored pile, with or without a bell-out, or of a mini-pile in a rock socket, from the presumed values of the Hong Kong foundation code.",
        keywords=(
            "Hong Kong",
            "bored pile",
            "mini-pile",
            "rock socket",
            "bell-out",
            "presumed bearing pressure",
            "bond friction",
            "large diameter bored pile",
            "香港地基守则",
            "大直径钻孔桩",
            "嵌岩桩",
            "扩底桩",
            "微型桩",
            "岩石承压力",
            "粘结力",
        ),
        inputs=(
            Param(
                "pile_type",
                "Straight bored pile, bored pile with a bell-out, or mini-pile.",
                kind="choice",
                choices=("bored", "belled", "mini"),
            ),
            Param(
                "rock",
                "Category of the rock in Table 2.1: granite and volcanic rock 1a (100 % recovery, 75 MPa), 1b (95 %, 50 MPa), 1c (85 %, 25 MPa), 1d (50 %); 2: meta-sedimentary rock (85 %).",
                kind="choice",
                choices=("1a", "1b", "1c", "1d", "2"),
            ),
            positive("socket_diameter", "Diameter of the rock socket.", "m", "D_s"),
            positive("socket_length", "Length of the socket in this rock.", "m", "L_s"),
            positive(
                "shaft_diameter", "Bored pile: diameter of the shaft. Without it, the socket diameter.", "m", "D", False
            ),
            positive("base_diameter", "Belled pile: diameter of the bell-out.", "m", "D_b", False),
            Param(
                "count",
                "Bored pile: what carries the load.",
                kind="choice",
                choices=("base", "bond", "both"),
                default="base",
                default_reason="both together need settlements that fit",
            ),
            Param(
                "bar_count",
                "Mini-pile: number of bars.",
                unit="1",
                symbol="n",
                whole=True,
                required=False,
                hard_min=1.0,
            ),
            positive("bar_diameter", "Mini-pile: diameter of the bars.", "mm", "d", False),
            positive("bar_strength", "Mini-pile: yield strength of the bars.", "MPa", "f_y", False),
            positive(
                "bar_perimeter",
                "Mini-pile: smallest line around all bars, for the bond of the grout.",
                "mm",
                "u_b",
                False,
            ),
            positive("load", "Load in compression, unfactored, without wind.", "kN", "N", False),
            positive("uplift", "Permanent uplift, unfactored.", "kN", "T", False),
        ),
        outputs=(
            Output("allowable_load", "Allowable load in compression.", "kN", "P_a"),
            Output("utilization", "Largest use in compression and uplift.", "percent", "η"),
            Output(
                "allowable_uplift", "Allowable permanent uplift by bond, without the weight of the pile.", "kN", "T_a"
            ),
            Output("base_load", "Load that the base may take.", "kN", "P_b"),
            Output(
                "bond_load",
                "Load that the bond in the socket may take, for a bored pile together with the base.",
                "kN",
                "P_s",
            ),
            Output("steel_load", "Mini-pile: load that the bars may take.", "kN", "P_st"),
            Output("grout_load", "Mini-pile: load that the bond of bars and grout may take.", "kN", "P_g"),
            Output("counted_length", "Length of the socket that counts for bond.", "m", "L_1"),
            Output("length_with_base", "Length that counts together with the base.", "m", "L_2"),
        ),
        formulas=(
            "P_b = q_a·π·D_b²/4 (straight pile: D_s)",
            "P_s = τ_a·π·D_s·L_2, L_2 ≤ 2·D_s and 6 m; bell-out: L_2 ≤ D_s and 3 m",
            "P_a = P_b, P_b + P_s, or τ_a·π·D_s·L_1",
            "mini-pile: P_a = min(P_st, τ_a·π·D_s·L_1, P_g)",
            "P_st = 0.475·f_y·n·π·d²/4",
            "P_g = 0.8 MPa·u_b·L_1",
            "T_a = τ_t·π·D_s·L_1; mini-pile: also P_st and P_g",
            "η = max(N/P_a, T/T_a)",
        ),
        assumptions=(
            "The least socket of Table 2.1 (0.5 m in 1a and 1b, 0.3 m in the others) does not count for bond. Above a bell-out the first 0.75 m does not count instead.",
            "Concrete and grout have a characteristic strength of at least 30 MPa.",
            "The weight of the pile in the ground need not be added (note 2 of Table 2.1).",
        ),
        limitations=(
            SCOPE,
            "The rock must show the wanted core recovery for 5 m below the socket. Marble needs its own study.",
            "The strength of the pile, buckling of mini-piles, the soil and rock cone against uplift, and groups need their own checks.",
            "Bond for wind uplift may use the values for compression; this calculation uses those for permanent tension.",
        ),
        sources=(
            hk_foundations(
                "Tables 2.1 and 2.2, 5.3.2, 5.4.7, 5.4.8",
                "Presumed values, lengths that count and rules for mini-piles.",
            ),
        ),
        related=(
            "mechanical/C-6105",
            "mechanical/C-6303",
            "mechanical/C-6402",
            "mechanical/C-6308",
        ),
        formula=_formula,
    )
)
