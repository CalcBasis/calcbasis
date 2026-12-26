"""mechanical/J-1004 — compressive strength of stone masonry (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    AREA,
    CEMENT_MORTAR,
    SCOPE,
    STAGE,
    WORKMANSHIP,
    adjustment,
    gb50003,
    gb55007,
    look_up,
    workmanship_factor,
)

CALC_ID = "mechanical/J-1004"


_MORTARS = ("M7.5", "M5", "M2.5", "fresh")


def _rows(rows: dict) -> dict:
    return {grade: dict(zip(_MORTARS, row, strict=True)) for grade, row in rows.items()}


_SQUARED = _rows(  # MPa, Table 3.2.1-6
    {
        "MU100": (5.42, 4.80, 4.18, 2.13),
        "MU80": (4.85, 4.29, 3.73, 1.91),
        "MU60": (4.20, 3.71, 3.23, 1.65),
        "MU50": (3.83, 3.39, 2.95, 1.51),
        "MU40": (3.43, 3.04, 2.64, 1.35),
        "MU30": (2.97, 2.63, 2.29, 1.17),
        "MU20": (2.42, 2.15, 1.87, 0.95),
    }
)
_RUBBLE = _rows(  # MPa, Table 3.2.1-7
    {
        "MU100": (1.27, 1.12, 0.98, 0.34),
        "MU80": (1.13, 1.00, 0.87, 0.30),
        "MU60": (0.98, 0.87, 0.76, 0.26),
        "MU50": (0.90, 0.80, 0.69, 0.23),
        "MU40": (0.80, 0.71, 0.62, 0.21),
        "MU30": (0.69, 0.61, 0.53, 0.18),
        "MU20": (0.56, 0.51, 0.44, 0.15),
    }
)
_FINISH = {"rubble": 1.0, "squared": 1.0, "rough_dressed": 1.2, "fine_dressed": 1.4, "dry": 0.8}


def _formula(v, ctx):
    plain = v | {"reinforced": "no"}
    table = look_up(CALC_ID, _RUBBLE if v["stone"] == "rubble" else _SQUARED, v["stone_grade"], v["mortar"])
    finish = _FINISH[v["stone"]]
    grade = workmanship_factor(CALC_ID, plain, ctx)
    factor = adjustment(CALC_ID, plain, 0.9)
    if v["mortar"] == "M2.5":
        ctx.warn("weak_mortar", "GB 55007, 3.3.1 asks for mortar of at least M5 in stone masonry.")
    return {
        "strength": factor * grade * finish * table,
        "table_strength": table,
        "characteristic_strength": 1.6 * finish * table,
        "finish_factor": finish,
        "adjustment": factor,
        "material_factor": 1.6 / grade,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Compressive strength of stone masonry (GB 50003)",
        version="1.0.0",
        summary="Design compressive strength of masonry of squared stones or rubble from the grades of stone and mortar, with the factors for the finish of the stones, a small section and the class of workmanship.",
        keywords=(
            "stone masonry",
            "rubble masonry",
            "ashlar",
            "dry stone",
            "石砌体",
            "毛石",
            "毛料石",
            "粗料石",
            "细料石",
            "干砌勾缝",
            "masonry",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "stone",
                "rubble: undressed stones. squared: roughly squared stones 180 to 350 mm high. rough_dressed, fine_dressed: better dressed faces. dry: squared stones laid dry with pointed joints.",
                kind="choice",
                choices=("rubble", "squared", "rough_dressed", "fine_dressed", "dry"),
            ),
            Param(
                "stone_grade",
                "Strength grade of the stone.",
                kind="choice",
                choices=("MU100", "MU80", "MU60", "MU50", "MU40", "MU30", "MU20"),
            ),
            Param(
                "mortar",
                "Strength grade of the mortar. fresh: not hardened yet.",
                kind="choice",
                choices=("M7.5", "M5", "M2.5", "fresh"),
            ),
            WORKMANSHIP,
            AREA,
            CEMENT_MORTAR,
            STAGE,
        ),
        outputs=(
            Output("strength", "Design compressive strength.", "MPa", "f"),
            Output("table_strength", "Strength of the table, class B.", "MPa", "f_t"),
            Output("characteristic_strength", "Characteristic compressive strength.", "MPa", "f_k"),
            Output("finish_factor", "Factor for the finish of the stones.", "1", "k_s"),
            Output("adjustment", "Factor for small sections, cement mortar and the construction stage.", "1", "γ_a"),
            Output("material_factor", "Partial factor of the material.", "1", "γ_f"),
        ),
        formulas=(
            "f = γ_a·k_s·f_t·1.6/γ_f",
            "f_k = 1.6·k_s·f_t",
            "k_s = 1.4 fine, 1.2 rough dressed, 1.0 squared and rubble, 0.8 dry",
            "γ_a = A + 0.7 for A < 0.3 m²",
        ),
        assumptions=(
            "Mortar 28 days old, area of the full section.",
            "The tables hold for class B; classes A and C follow by the ratio of the partial factors.",
        ),
        limitations=(
            SCOPE,
            "Table 3.2.1-6 holds for stones 180 to 350 mm high.",
            "GB 55007 has replaced clause 3.2.1 but prints no strengths of its own; the tables of GB 50003 remain in use for design.",
            "Slenderness and eccentricity are not included (mechanical/J-2001).",
        ),
        sources=(
            gb50003(
                "3.2.1, items 7 and 8, 3.2.3", "Tables 3.2.1-6 and 3.2.1-7 with the note on the finish of the stones."
            ),
            gb55007("2.0.4, 3.3.1", "Partial factors and lowest grade of the mortar."),
        ),
        related=(
            "mechanical/J-1001",
            "mechanical/J-1006",
            "mechanical/J-2001",
        ),
        formula=_formula,
    )
)
