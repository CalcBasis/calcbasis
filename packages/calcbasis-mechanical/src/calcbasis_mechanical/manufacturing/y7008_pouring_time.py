"""mechanical/Y-7008 — pouring time of a sand casting."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GATING_DESIGN, GRAVITY, POURING_TIME, scope_error

CALC_ID = "mechanical/Y-7008"


COPPER = {"copper_top_gating": 1.30, "copper_bottom_gating": 1.80, "brass": 1.90, "tin_bronze": 2.80}
THIN = ((2.5, 1.62), (3.5, 1.68), (8.0, 1.85), (15.0, 2.2))
THICK = ((10.0, 1.0), (20.0, 1.35), (40.0, 1.5), (math.inf, 1.7))


def _formula(v, ctx):
    rule, mass, wall = v["rule"], v["mass"], v["thickness"]
    if wall is None and rule in ("grey_iron", "shell_ductile_iron", "thin_intricate"):
        raise CalcError("missing_input", f"{CALC_ID}: this rule needs the wall thickness.", "Give thickness.")
    power, root = 1.0 / 3.0, mass
    if rule == "grey_iron":
        light = mass <= 450.0
        factor = v["fluidity"] / 40.0 * (1.41 + wall / 14.59 if light else 1.236 + wall / 16.65)
        power = 0.5 if light else power
        if 300.0 < mass < 700.0:
            ctx.warn(
                "rules_meet",
                "The two rules for grey iron do not meet at 450 kg: the lighter casting gets nearly three times the time. "
                "Compare both sides before you choose.",
            )
    elif rule == "steel":
        factor, power = 2.4335 - 0.3953 * math.log10(mass), 0.5
        if factor < 0.4:
            raise scope_error(CALC_ID, "the rule for steel fails for so heavy a casting.", "Stay below about 100 t.")
    elif rule == "shell_ductile_iron":
        factor, power = 2.080 if wall < 10.0 else 2.670 if wall <= 25.0 else 2.970, 0.5
    elif rule == "thin_intricate":
        if mass > 1000.0:
            raise scope_error(
                CALC_ID, "the rule for intricate castings ends at 1000 kg.", "Take the rule of the metal."
            )
        if mass <= 450.0 and not 1.5 <= wall <= 15.0:
            raise scope_error(
                CALC_ID, "up to 450 kg the rule covers walls of 1.5 to 15 mm.", "Take the rule of the metal."
            )
        factor = next(k for limit, k in (THIN if mass <= 450.0 else THICK) if wall <= limit)
        if mass > 450.0:
            root = mass * wall
    else:
        factor = COPPER[rule]
    time = factor * root**power
    out = {"pouring_time": time, "pour_rate": mass / time, "coefficient": factor}
    if v["head"] is not None:
        speed = math.sqrt(2.0 * GRAVITY * v["head"] / 1000.0)
        out["choke_area"] = 1.0e6 * mass / (v["density"] * time * v["efficiency"] * speed)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pouring time of a sand casting",
        version="1.0.1",
        summary="Pouring time of a casting from its mass and wall thickness with rules for grey iron, steel, ductile iron in shell moulds, copper alloys and intricate thin castings, and the choke area that gives this time.",
        keywords=(
            "pouring time",
            "casting",
            "gating system",
            "grey cast iron",
            "steel casting",
            "choke area",
            "浇注时间",
            "浇注系统",
            "铸铁",
            "铸钢",
            "铜合金铸件",
        ),
        inputs=(
            Param(
                "rule",
                "Metal or kind of casting: grey_iron; steel; shell_ductile_iron (shell moulds poured on edge); copper_top_gating; copper_bottom_gating; brass; tin_bronze; thin_intricate (intricate castings, mass with gates and risers, up to 1000 kg).",
                kind="choice",
                choices=(
                    "grey_iron",
                    "steel",
                    "shell_ductile_iron",
                    "copper_top_gating",
                    "copper_bottom_gating",
                    "brass",
                    "tin_bronze",
                    "thin_intricate",
                ),
            ),
            Param(
                "mass",
                "Mass of the casting; for thin_intricate with its gates and risers.",
                unit="kg",
                symbol="W",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thickness",
                "Average wall thickness; needed for grey iron, shell moulds and thin castings.",
                unit="mm",
                symbol="T",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fluidity",
                "Length of the fluidity spiral of the iron, for grey_iron.",
                unit="inch",
                symbol="L_f",
                required=False,
                default=40.0,
                default_reason="fluidity factor 1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "head",
                "Effective height of the metal above the choke.",
                unit="mm",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Density of the liquid metal.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=7000.0,
                default_reason="liquid iron or steel, rounded",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "efficiency",
                "Discharge factor of the gating system.",
                symbol="C",
                required=False,
                default=0.8,
                default_reason="tapered sprue with few turns",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("pouring_time", "Pouring time.", "s", "t"),
            Output("pour_rate", "Mean mass flow.", "kg/s", "q"),
            Output("coefficient", "Factor in front of the root of the mass.", "1", "k", intermediate=True),
            Output("choke_area", "Choke area for this time.", "mm**2", "A_c"),
        ),
        formulas=(
            "Grey iron up to 450 kg: t = (L_f/40)·(1.41 + T/14.59)·√W",
            "Grey iron above 450 kg: t = (L_f/40)·(1.236 + T/16.65)·∛W",
            "Steel: t = (2.4335 − 0.3953·log₁₀W)·√W",
            "Shell moulded ductile iron: t = k·√W; other rules: t = k·∛W",
            "Intricate castings above 450 kg: t = k·∛(W·T)",
            "A_c = W/(ρ·t·C·√(2·g·H))",
        ),
        assumptions=(
            "The mass is poured at an even rate.",
            "The head over the choke stays constant; with a casting that rises above the gate use the effective head of Y-7007.",
        ),
        limitations=(
            "Rules of thumb: foundries correct them by trials. The rules of different metals do not agree with each other.",
            "The source gives no thickness limit for a thin wall in a shell mould; below 10 mm is assumed here.",
            "The density has to be changed for copper alloys.",
        ),
        sources=(POURING_TIME, GATING_DESIGN),
        related=(
            "mechanical/Y-7006",
            "mechanical/Y-7007",
            "mechanical/Y-7012",
            "mechanical/Y-7001",
        ),
        formula=_formula,
    )
)
