"""mechanical/G-7126 — bearing stiffeners of cold-formed beams, AISI S100-16 F5 and S240-20 B2.5.1."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import E_STEEL, available, basis_param, s100, s240

CALC_ID = "mechanical/G-7126"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
FITTED = (0.85, 2.00, 0.80)
STUD = (0.90, 1.70, 0.80)
CLIP = (0.85, 1.80, 0.70)
NEEDS = {
    "fitted": ("position", "web_thickness", "web_yield", "column_stress", "stiffener_length"),
    "stud_or_track": ("joist_web_crippling", "web_depth", "stiffener_length"),
    "clip_angle": ("joist_web_crippling", "track_web_crippling", "web_depth", "stiffener_length"),
}


def _fitted(v):
    t, area, inside = v["web_thickness"], v["stiffener_area"], v["position"] == "interior"
    slender = v["stiffener_length"] / t
    if inside:
        width = 25.0 * t * min(0.0024 * slender + 0.72, 1.0)
    else:
        width = 12.0 * t * min(0.0044 * slender + 0.83, 1.0)
    crushing = min(v["web_yield"], v["stiffener_yield"]) * ((18.0 if inside else 10.0) * t**2 + area)
    column = v["column_stress"] * (width * t + area)
    root = math.sqrt(E_STEEL / v["stiffener_yield"])
    return min(crushing, column), {
        "crushing_strength": crushing / 1e3,
        "column_strength": column / 1e3,
        "web_width": width,
        "stiffened_limit": 1.28 * root,
        "unstiffened_limit": 0.42 * root,
    }


def _formula(v, ctx):
    kind = v["stiffener"]
    for name in NEEDS[kind]:
        if v[name] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: {name} is needed for this stiffener. No result is returned.",
                hint=f"Enter {name}.",
            )
    area, fys = v["stiffener_area"], v["stiffener_yield"]
    if kind == "fitted":
        if v["column_stress"] > fys:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: column_stress is above the yield strength. No result is returned.",
                hint="Take F_n from mechanical/G-7118 for the stiffener with its strip of web.",
            )
        nominal, out = _fitted(v)
        factors = FITTED
    else:
        if v["stiffener_length"] < v["web_depth"] - 9.6:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the stiffener is more than 9.5 mm shorter than the beam depth. No result is returned.",
                hint="Use a longer stiffener.",
            )
        web = v["joist_web_crippling"] * 1e3
        if kind == "stud_or_track":
            nominal, factors = max(0.7 * (web + area * fys), web), STUD
            if v["full_bearing"] == "no":
                nominal *= 0.5
        else:
            nominal = 0.9 * (web + v["track_web_crippling"] * 1e3 + 0.5 * area * fys)
            factors = CLIP
        out = {}
    strength = available(nominal, v["design_basis"], factors)
    use = v["load"] * 1e3 / strength
    out |= {"nominal_strength": nominal / 1e3, "available_strength": strength / 1e3, "utilisation": use}
    if use > 1.0 and not math.isclose(use, 1.0, rel_tol=1e-9):
        ctx.warn("strength_exceeded", f"The utilisation is {use:.2f}. The stiffener is not strong enough.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bearing stiffener of a cold-formed steel beam or joist (AISI S100, S240)",
        version="1.0.0",
        summary=(
            "Strength of a bearing stiffener at a support or load of a cold-formed beam: a fitted stiffener, a piece of "
            "stud or track, or a clip angle at a rim track."
        ),
        keywords=(
            "bearing stiffener cold-formed steel",
            "web stiffener joist support AISI S100 F5",
            "stud piece web stiffener C-joist",
            "clip angle bearing stiffener rim track",
            "0.7 Pwc + Ae Fys",
            "冷弯型钢 支承加劲肋",
            "轻钢 楼盖梁 支座加劲件 AISI",
            "格栅 腹板加劲 短柱",
        ),
        inputs=(
            basis_param(),
            Param(
                "stiffener",
                "Stiffener that is fitted or loaded directly (F5.1), a piece of stud or track screwed to a C-joist (F5.2), "
                "or a clip angle to a rim track (S240 B2.5.1).",
                kind="choice",
                choices=tuple(NEEDS),
            ),
            Param(
                "stiffener_area",
                "Area of the stiffener. For stud or track, the effective area at yield.",
                unit="mm^2",
                symbol="A_s",
                **_POS,
            ),
            Param(
                "stiffener_yield", "Yield strength of the stiffener.", unit="MPa", symbol="F_ys", hard_max=552.0, **_POS
            ),
            Param("stiffener_length", "Length of the stiffener.", unit="mm", symbol="L_st", required=False, **_POS),
            Param(
                "position",
                "Interior support or load, or end support. For a fitted stiffener.",
                kind="choice",
                choices=("interior", "end"),
                required=False,
            ),
            Param("web_thickness", "Thickness of the beam web.", unit="mm", symbol="t", required=False, **_POS),
            Param("web_yield", "Yield strength of the beam web.", unit="MPa", symbol="F_yw", required=False, **_POS),
            Param(
                "column_stress",
                "Column stress F_n of the stiffener with its strip of web, from mechanical/G-7118.",
                unit="MPa",
                symbol="F_n",
                required=False,
                **_POS,
            ),
            Param("web_depth", "Overall depth of the joist.", unit="mm", symbol="d", required=False, **_POS),
            Param(
                "joist_web_crippling",
                "Nominal web crippling strength of the joist without stiffener. For a clip angle, end two-flange loading.",
                unit="kN",
                symbol="P_wc",
                required=False,
                **_POS,
            ),
            Param(
                "track_web_crippling",
                "Nominal web crippling strength of the rim track, interior two-flange loading.",
                unit="kN",
                symbol="P_t",
                required=False,
                **_POS,
            ),
            Param(
                "full_bearing",
                "Whether the bearing is wide enough for both flanges of the stud or track piece.",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="Half the strength, on the safe side.",
            ),
            Param(
                "load",
                "Required load or reaction.",
                unit="kN",
                symbol="P",
                default=0.0,
                default_reason="Only the strength is asked for.",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("available_strength", "Available strength.", "kN", "P_a"),
            Output("nominal_strength", "Nominal strength.", "kN", "P_n"),
            Output("utilisation", "Load over the available strength.", "1", "U"),
            Output("crushing_strength", "Nominal strength in bearing on the web and stiffener.", "kN", "P_n1"),
            Output("column_strength", "Nominal strength as a column.", "kN", "P_n2"),
            Output("stiffened_limit", "Largest w/t of a stiffened part of the stiffener.", "1", "w/t_s"),
            Output("unstiffened_limit", "Largest w/t of an unstiffened part of the stiffener.", "1", "w/t_u"),
            Output("web_width", "Strip of the web that acts with the stiffener.", "mm", "b_w", intermediate=True),
        ),
        formulas=(
            "P_n1 = min(F_yw, F_ys)·(18·t² + A_s) (interior), 10·t² at an end",
            "P_n2 = F_n·(b_w·t + A_s)",
            "b_w = 25·t·(0.0024·L_st/t + 0.72) ≤ 25·t (interior)",
            "b_w = 12·t·(0.0044·L_st/t + 0.83) ≤ 12·t (end)",
            "w/t_s = 1.28·√(E/F_ys), w/t_u = 0.42·√(E/F_ys)",
            "P_n = 0.7·(P_wc + A_s·F_ys) ≥ P_wc (stud or track)",
            "P_n = 0.9·(P_wc + P_t + 0.5·A_s·F_ys) (clip angle)",
            "P_a = φ·P_n or P_n/Ω",
        ),
        assumptions=(
            "Fitted: φ = 0.85, 0.80 (LSD), Ω = 2.00. Stud or track: 0.90, 0.80, 1.70. Clip angle: 0.85, 0.70, 1.80.",
            "Stud or track: web depth of 88.9 mm and 0.836 mm thickness or more, three screws or bolts, bearing of 38.1 mm "
            "or more, two-flange loading.",
            "Clip angle: 38 × 38 mm, 0.79 to 1.81 mm thick, three screws to the joist and three to the track, joist depth "
            "203 to 305 mm, joist and track 1.146 to 2.583 mm thick.",
        ),
        limitations=(
            "The screws or welds between the stiffener and the web are a separate check.",
            "Stamped or rolled-in stiffeners need tests.",
        ),
        sources=(s100("F5.1, F5.2"), s240("B2.5.1, table B2.5.1-1")),
        related=("mechanical/G-7116", "mechanical/G-7118", "mechanical/G-7115", "mechanical/G-7120"),
        formula=_formula,
    )
)
